# Local private intake: operator setup and release boundary

**Status:** experimental intake, disabled by default. It is not a complete private bid-analysis workflow and has not been approved for real client data. The owner chose separate team accounts, no model calls, delete on demand and no application backup. Client processing approval, a trusted hostname and a team pilot test still need to be recorded before using real documents.

## What works

- An operator provisions named users locally. Passwords are entered at a hidden prompt, stored with salted scrypt hashes, and never passed as CLI arguments. Login creates a short-lived bearer session; repeated failed attempts are throttled.
- A project owner can invite existing accounts. Members can upload and read that project's documents. Only the owner can delete a document or project. Unrelated users receive a not-found response.
- PDF, DOCX and XLSX files up to 8 MB are checked for format and archive size, then parsed as text. Originals, extracted text, project aliases and document names are encrypted before database storage. The SHA-256, extraction status and unprocessed sections remain visible to authorized members. Scanned PDF pages are marked partial; OCR is unavailable. Spreadsheet formulas are not executed or presented as evaluated answers.
- Delete removes records from the application database and makes them inaccessible through the API. The application creates no automatic backup. Encrypted remnants may remain in database files, WAL, filesystem snapshots or device backups; use full-disk encryption and a client-approved device disposal/backup policy. Losing `.local/private.key` makes stored documents unreadable.
- Only the fixed public fixture mode runs the finding pipeline. Private uploads are not sent to Microsoft Learn, a model, GitHub Pages or any provider. The private intake has no semantic gap analysis, clarification approval or XLSX export yet.

## Same-laptop development check

Run these only after client approval and local security review. On PowerShell, use `npm.cmd` if scripts are blocked. The key file and database stay under ignored `.local/`.

```powershell
npm.cmd run private:admin -- generate-key
$env:BC_PRIVATE_PROCESSING_APPROVED = 'true'
$env:BC_PRIVATE_ENCRYPTION_KEY_FILE = '.local/private.key'
$env:BC_PRIVATE_HOSTNAME = '127.0.0.1'
npm.cmd run db:migrate
npm.cmd run private:admin -- add-user architect
npm.cmd run private:admin -- add-user reviewer
npm.cmd run dev:private
```

Open `http://127.0.0.1:3000/private` only on the host laptop. Use the owner account to create a project and add the reviewer. Do not share that HTTP address across the network. `npm.cmd run private:health` checks the local API. Stop with Ctrl+C. Password resets and account removal are local operator commands (`reset-password`, `remove-user`); an owner with projects must delete those projects before removal.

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
