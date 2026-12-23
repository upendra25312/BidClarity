"""Conservative Windows ACL gate for a locally stored private encryption key.

The Windows file is created empty, restricted, verified, then populated. The
check accepts only the current account, SYSTEM and Administrators as DACL
allow trustees. It does not override OS backup privileges or disk snapshots.
"""

import json
import os
import stat
import subprocess
from pathlib import Path

_SID_SYSTEM = "S-1-5-18"
_SID_ADMINS = "S-1-5-32-544"

_INSPECT = r"""
$ErrorActionPreference = 'Stop'
$acl = Get-Acl -LiteralPath $env:BIDCLARITY_KEY_ACL_PATH
$identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
[pscustomobject]@{
    Current = $identity.User.Value
    Owner = $acl.GetOwner([System.Security.Principal.SecurityIdentifier]).Value
    Protected = $acl.AreAccessRulesProtected
    Rules = @($acl.GetAccessRules($true, $true, [System.Security.Principal.SecurityIdentifier]) |
        ForEach-Object { [pscustomobject]@{
            Sid = $_.IdentityReference.Value
            Type = $_.AccessControlType.ToString()
            Rights = [int]$_.FileSystemRights
            Inherited = $_.IsInherited
        } })
} | ConvertTo-Json -Compress -Depth 4
"""

_RESTRICT = r"""
$ErrorActionPreference = 'Stop'
$path = $env:BIDCLARITY_KEY_ACL_PATH
$acl = Get-Acl -LiteralPath $path
$acl.SetAccessRuleProtection($true, $false)
foreach ($rule in @($acl.GetAccessRules($true, $false, [System.Security.Principal.SecurityIdentifier]))) {
    $acl.RemoveAccessRuleSpecific($rule)
}
$current = [System.Security.Principal.WindowsIdentity]::GetCurrent().User
$acl.SetOwner($current)
foreach ($sid in @($current.Value, 'S-1-5-18', 'S-1-5-32-544')) {
    $trustee = [System.Security.Principal.SecurityIdentifier]::new($sid)
    $rule = [System.Security.AccessControl.FileSystemAccessRule]::new(
        $trustee, [System.Security.AccessControl.FileSystemRights]::FullControl,
        [System.Security.AccessControl.AccessControlType]::Allow)
    $acl.AddAccessRule($rule)
}
Set-Acl -LiteralPath $path -AclObject $acl
"""


def _run_windows_acl(path: Path, script: str) -> str:
    if os.name != "nt":
        raise OSError("Windows ACL inspection is unavailable on this platform")
    system_root = Path(os.environ.get("SystemRoot", r"C:\Windows"))
    executable = system_root / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    env = {
        "SystemRoot": str(system_root),
        "WINDIR": str(system_root),
        "PATH": str(system_root / "System32"),
        "BIDCLARITY_KEY_ACL_PATH": str(path),
    }
    try:
        result = subprocess.run(
            [str(executable), "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
            env=env,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError("Could not inspect Windows private key permissions") from exc
    if result.returncode != 0 or len(result.stdout) > 65536:
        raise ValueError("Could not inspect Windows private key permissions")
    return result.stdout.strip()


def validate_windows_key_acl(path: Path) -> None:
    """Reject a key with inherited or unrecognized Windows allow trustees."""
    if os.name != "nt":
        return
    details = path.lstat()
    if not stat.S_ISREG(details.st_mode) or getattr(details, "st_file_attributes", 0) & 0x400:
        raise ValueError("Private key must be a regular file without a reparse point")
    try:
        acl = json.loads(_run_windows_acl(path, _INSPECT))
        current = acl["Current"]
        allowed = {current, _SID_SYSTEM, _SID_ADMINS}
        rules = acl["Rules"]
        safe = (
            isinstance(current, str)
            and current.startswith("S-1-")
            and acl["Owner"] == current
            and acl["Protected"] is True
            and isinstance(rules, list)
            and any(
                rule["Sid"] == current and rule["Type"] == "Allow" and rule["Rights"] & 1
                for rule in rules
            )
            and all(
                rule["Type"] in {"Allow", "Deny"}
                and rule["Inherited"] is False
                and (rule["Type"] != "Allow" or rule["Sid"] in allowed)
                for rule in rules
            )
        )
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise ValueError("Could not validate Windows private key permissions") from exc
    if not safe:
        raise ValueError(
            "Private key permissions allow other accounts or inherit access; restrict its Windows ACL"
        )


def restrict_new_key(path: Path) -> None:
    """Restrict a newly created empty key before writing any key bytes."""
    if os.name == "nt":
        _run_windows_acl(path, _RESTRICT)
        validate_windows_key_acl(path)
    else:
        path.chmod(0o600)
