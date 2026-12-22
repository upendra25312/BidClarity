# Local containers

`npm run dev` starts this synthetic-only Compose stack. Published ports bind loopback;
PostgreSQL has no published port. The password is a deliberately public local-demo
value, never a production credential. API and worker share one image/package.

Migrations complete before API and worker start. `docker compose -f compose.dev.yml down`
stops the stack and preserves its named volume. Do not use this stack for private data.

`compose.private.yml` is a separate prepared LAN stack: private API and web containers
stay internal, while Caddy serves HTTPS with an internal CA on the selected laptop LAN
address. It requires explicit processing approval, a protected encryption key, a stable
hostname and trust of the CA root on every team device. See `docs/private-mode.md`.
It has not been deployed or tested with Docker here. The current private implementation
is intake only and is not cleared for real client bids. GitHub CI has exercised the
fixture PostgreSQL path, but not the private LAN stack. Image tags track major series,
not reviewed immutable digests; pin them before a pilot.
