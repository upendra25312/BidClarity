# Private pilot decision record

**Status: pending operator and client decisions. No real client files are approved for BidClarity.** This public repository records the questions and software limits only. Keep client names, approval documents, device identifiers, credentials and actual project details outside this repository in the client-approved record system.

The existing owner choices are laptop-hosted storage, named team accounts, delete on demand, no application backup and an internal certificate for optional LAN use. The application currently makes no model calls. On 2026-12-23 the owner said relevant file excerpts may be sent to Claude's model service for an optional future assistance path. This is an owner preference, not client permission or an implemented feature.

| Decision to record outside the public repository | Current state | Required owner/client record before real data |
|---|---|---|
| Processing authority and scope | Pending | Approval reference, approving party, permitted project and document types, permitted purpose, whether relevant excerpts may leave the laptop for Claude processing, allowed provider/account, and review or expiry date. |
| Host and people | Pending | Approved laptop, accountable operator, named users, whether access is loopback only or over the LAN, and the process for removing access. |
| Storage and retention | Pending | Permitted storage location, retention period, on-demand deletion process, treatment of SQLite/WAL remnants and OS snapshots. |
| Device backups and sync | No application backup; device policy pending | Whether OS backup/sync is allowed, where copies may exist, their access controls, expiry and deletion process. |
| Encryption key recovery | No built-in rotation or recovery | Who may hold a protected recovery copy, or an explicit decision to accept permanent loss of encrypted records if the key is lost. Never put the key or recovery material in Git. |
| Downloaded workbooks and source folder | Outside application deletion | Allowed download locations, access controls, copy handling and end-of-use deletion responsibility. |
| Windows host access | New native private state is restricted; this workspace's existing ignored `.local` fails preflight | Review device encryption, host ACLs, administrator/backup access, and the existing files without silently replacing their key or changing data. |
| LAN certificate and firewall, if shared | Configuration only; no two-device test | Approved hostname/IP, internal CA trust distribution and fingerprint verification, host firewall scope, and synthetic two-account acceptance result. |

Record only a non-sensitive approval reference and date in a private operational log after the decision makers complete the above. The `BC_PRIVATE_PROCESSING_APPROVED=true` setting is an operator attestation; it is not evidence of client consent. Keep it unset until the record exists. Use the synthetic acceptance procedure in [private-mode.md](private-mode.md) for the LAN path. An approved processing policy does not itself prove the software is ready for a real client pilot; the device and workflow checks must also pass.

The owner said a client's Claude-processing approval exists, but supplied no scope details here and requested sample data instead. `fixtures/synthetic/claude-manual-migration/approval-example.json` is visibly fake and cannot satisfy this gate. Before any real excerpt is used, verify the actual approval against the table above outside this public repository.
