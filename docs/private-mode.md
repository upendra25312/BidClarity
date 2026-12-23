# Laptop private workspace: operator setup and release boundary

**Status:** experimental local document and manual clarification workflow, disabled by default. It has not been approved for real client data. The owner chose separate team accounts, no model calls, delete on demand and no application backup. Client processing approval and a team pilot test still need to be recorded before using real documents.

## What works

- An operator provisions named users locally. Passwords are entered at a hidden prompt, stored with salted scrypt hashes, and never passed as CLI arguments. Login creates a short-lived bearer session; repeated failed attempts are throttled.
- A project owner can invite existing accounts. Members can upload and read that project's documents. Only the owner can delete a document or project. Unrelated users receive a not-found response.
- PDF, DOCX and XLSX files up to 8 MB are checked for format and archive size, then parsed as text in a short-lived local subprocess. The child has a ten-second wall timeout, bounded output and no application credentials. Unix applies CPU and address-space limits. Windows applies a 512 MB committed-memory Job Object limit before loading parser libraries or reading document bytes; a synthetic allocation over a smaller test limit was blocked on this workstation. A failed or timed-out file is not stored. Originals, extracted text, project aliases and document names are encrypted before database storage. The SHA-256, extraction status and unprocessed sections remain visible to authorized members. Scanned PDF pages are marked partial; OCR is unavailable. Spreadsheet formulas are not executed or presented as evaluated answers.
- The browser accepts a selected or dropped project folder (up to 100 supported files and 128 MB per import). Subfolder paths are preserved as encrypted document names. Unsupported files are listed as skipped. Uploads are sequential and a failed import leaves earlier successful files in the project for review. The browser sends files only to the laptop-hosted private API. The original folder is not altered. The local SQLite database is `.local/bidclarity-private.db`; the prepared Docker stack stores it under `.local/private-data/` on the host.
- Members can write a client question linked to an exact excerpt in an extracted document and record the bid impact. The owner approves the exact question revision. An edit resets approval; adding a document stales approved questions. The owner previews the exact client rows before issue; the server checks the preview digest on issue. Issuing creates an encrypted, immutable XLSX snapshot containing only approved questions, source document **filenames** and blank client-response fields. Local folder names, excerpts and internal impact notes are excluded. The app does not auto-draft, determine completeness, reconcile amendments or assess whether a question is necessary. Users must review the full pack before issue.
- Deleting a document also removes its linked questions and every stored issued workbook for that project, since a workbook may contain material derived from the document. Previously downloaded copies remain outside the application's control. Project deletion removes all project records. The application creates no automatic backup. Encrypted remnants may remain in database files, WAL, filesystem snapshots or device backups; use full-disk encryption and a client-approved device disposal/backup policy. Losing `.local/private.key` makes stored documents unreadable.
- Only the fixed public fixture mode runs the automated finding pipeline. Private uploads are not sent to Microsoft Learn, a model, GitHub Pages or any provider. The private workspace has no semantic gap analysis or automatic answer reconciliation.

## Same-laptop development check

Run these only after client approval and local security review. On PowerShell, use `npm.cmd` if scripts are blocked. The key file and database stay under ignored `.local/`. On a new laptop with no private database or key, the one-time setup command creates the key, applies migrations and prompts for the first account password. If a private database exists but its key is missing, setup stops so it cannot silently replace the key.

```powershell
$env:BC_PRIVATE_PROCESSING_APPROVED = 'true'
$env:BC_PRIVATE_ENCRYPTION_KEY_FILE = '.local/private.key'
$env:BC_PRIVATE_HOSTNAME = '127.0.0.1'
npm.cmd run private:setup -- architect
npm.cmd run private:admin -- add-user reviewer
npm.cmd run dev:private
```

Open `http://127.0.0.1:3000/private` only on the host laptop. Use the owner account to create a customer project alias, choose or drop the project folder, inspect the document inventory and extraction warnings, then open a source document and draft a question using its exact excerpt. Approve, preview the client workbook and issue only after human review. Do not share that HTTP address across the network. `npm.cmd run private:health` checks the local API. Stop with Ctrl+C. Password resets and account removal are local operator commands (`reset-password`, `remove-user`); an owner with projects must delete those projects before removal.

## Prepared LAN HTTPS configuration

`compose.private.yml` puts Caddy in front of the private Next.js and API containers, publishes only TCP 443 on the chosen laptop LAN IP, and asks Caddy for an internal certificate. The API and web containers have no published ports. Choose a stable LAN DNS name that every team computer resolves to that IP; do not forward the port to the internet. Each client must trust only the Caddy **root certificate**, verified out of band with its fingerprint. Never distribute the CA private key or `.local/private.key`.

Example operator variables, after approval and trust setup:

```powershell
$env:BC_PRIVATE_PROCESSING_APPROVED = 'true'
$env:BC_PRIVATE_HOSTNAME = 'bidclarity.internal'
$env:BC_PRIVATE_LAN_IP = '192.168.1.10'
docker compose -f compose.private.yml up --build -d
docker compose -f compose.private.yml run --rm api python -m bidclarity.private_admin add-user architect
```

The browser URL would be `https://bidclarity.internal/private` if that hostname and certificate are correctly configured. The hostname and IP above are examples, not a deployed service. Inspect the generated root certificate at `/data/caddy/pki/authorities/local/root.crt` in the Caddy container and distribute it through an approved channel. Verify hostname resolution, certificate trust, login, cross-account denial, upload, deletion and backup settings on the actual team devices before pilot use. Docker/Caddy were unavailable locally during implementation, so this network path remains unverified.

The `BC_PRIVATE_PROCESSING_APPROVED` flag is an operator attestation, not proof of client permission. Do not set it until the relevant contract/policy permits this host, users, file types and storage arrangement. Device backup or sync software must be reviewed separately; the app does not create backups and cannot disable OS backups. Protect the key file with OS access controls and full-disk encryption. Rotate/revoke team access using the operator CLI; key rotation for existing encrypted records is not implemented.

On native Windows, `private:setup` now creates the key file empty, removes inherited access, grants the current account, SYSTEM and Administrators access, verifies that ACL, then writes the key. Every native private startup checks the key file again and refuses inherited permissions or any additional allowed account. A direct environment key is rejected. An older key with broad permissions must be reviewed and restricted by the operator; the app does not silently change an existing key's ACL. This check does not secure the containing directory or SQLite files, prevent administrators or backup privileges from accessing files, or inspect Windows host ACLs from inside a Linux Docker container. Verify the actual host key, directory and database ACLs before a LAN pilot.

Project/document deletion removes application rows and denies later API access; metadata-only audit events remain. It does not securely erase SQLite/WAL remnants, copied exports, the original source folder, OS backups or snapshots. A lost key cannot currently be recovered or rotated by the app. These device and retention decisions require the operator and client before real use.
