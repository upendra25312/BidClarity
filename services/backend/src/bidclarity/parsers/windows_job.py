"""Windows Job Object limit for the one-document parser child.

The process assigns itself before reading document bytes. Installation failure
raises, so the parent rejects the upload rather than parsing without a limit.
"""

import ctypes
import os

from bidclarity.parsers.private_limits import PARSER_MEMORY_BYTES

_JOB_HANDLE: int | None = None


class BasicLimitInformation(ctypes.Structure):
    _fields_ = [
        ("PerProcessUserTimeLimit", ctypes.c_int64),
        ("PerJobUserTimeLimit", ctypes.c_int64),
        ("LimitFlags", ctypes.c_uint32),
        ("MinimumWorkingSetSize", ctypes.c_size_t),
        ("MaximumWorkingSetSize", ctypes.c_size_t),
        ("ActiveProcessLimit", ctypes.c_uint32),
        ("Affinity", ctypes.c_size_t),
        ("PriorityClass", ctypes.c_uint32),
        ("SchedulingClass", ctypes.c_uint32),
    ]


class IoCounters(ctypes.Structure):
    _fields_ = [
        ("ReadOperationCount", ctypes.c_uint64),
        ("WriteOperationCount", ctypes.c_uint64),
        ("OtherOperationCount", ctypes.c_uint64),
        ("ReadTransferCount", ctypes.c_uint64),
        ("WriteTransferCount", ctypes.c_uint64),
        ("OtherTransferCount", ctypes.c_uint64),
    ]


class ExtendedLimitInformation(ctypes.Structure):
    _fields_ = [
        ("BasicLimitInformation", BasicLimitInformation),
        ("IoInfo", IoCounters),
        ("ProcessMemoryLimit", ctypes.c_size_t),
        ("JobMemoryLimit", ctypes.c_size_t),
        ("PeakProcessMemoryUsed", ctypes.c_size_t),
        ("PeakJobMemoryUsed", ctypes.c_size_t),
    ]


def install_memory_limit(limit_bytes: int = PARSER_MEMORY_BYTES) -> None:
    """Limit committed memory of this Windows process and its job descendants."""
    global _JOB_HANDLE
    if os.name != "nt":
        raise OSError("Windows Job Objects are unavailable on this platform")
    if _JOB_HANDLE is not None:
        raise OSError("Parser job limit was already installed")
    if limit_bytes < 64 * 1024 * 1024:
        raise ValueError("Parser memory limit is too small")

    # These ctypes names are absent from Unix stubs; this module is imported
    # only by a Windows parser child.
    kernel32 = getattr(ctypes, "WinDLL")("kernel32", use_last_error=True)  # noqa: B009
    last_error = getattr(ctypes, "get_last_error")  # noqa: B009
    kernel32.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
    kernel32.CreateJobObjectW.restype = ctypes.c_void_p
    kernel32.SetInformationJobObject.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_uint32,
    ]
    kernel32.SetInformationJobObject.restype = ctypes.c_int
    kernel32.GetCurrentProcess.argtypes = []
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    kernel32.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    kernel32.AssignProcessToJobObject.restype = ctypes.c_int
    kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
    kernel32.CloseHandle.restype = ctypes.c_int

    job = kernel32.CreateJobObjectW(None, None)
    if not job:
        raise OSError(last_error(), "Could not create parser job")
    try:
        info = ExtendedLimitInformation()
        # Official flags: JOB_OBJECT_LIMIT_PROCESS_MEMORY and
        # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE. The limit is on committed memory.
        info.BasicLimitInformation.LimitFlags = 0x00000100 | 0x00002000
        info.ProcessMemoryLimit = limit_bytes
        if not kernel32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)):
            raise OSError(last_error(), "Could not set parser memory limit")
        if not kernel32.AssignProcessToJobObject(job, kernel32.GetCurrentProcess()):
            raise OSError(last_error(), "Could not assign parser to limited job")
    except BaseException:
        kernel32.CloseHandle(job)
        raise
    # Keep the last job handle alive until process exit. Closing it would kill
    # this parser child and any descendants by design.
    _JOB_HANDLE = job
