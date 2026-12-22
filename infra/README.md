# Local containers

`npm run dev` starts this synthetic-only Compose stack. Published ports bind loopback;
PostgreSQL has no published port. The password is a deliberately public local-demo
value, never a production credential. API and worker share one image/package.

Migrations complete before API and worker start. `docker compose -f compose.dev.yml down`
stops the stack and preserves its named volume. Do not use this stack for private data.

Docker was unavailable during implementation; image builds, Compose startup and
PostgreSQL runtime are unverified locally. CI has a separate PostgreSQL check but has
not run remotely. Image tags track major supported series, not immutable digests;
pin reviewed digests before any authorized deployment. No cloud deployment is configured.
