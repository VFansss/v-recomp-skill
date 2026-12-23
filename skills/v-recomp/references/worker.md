# Server and Cloudflare Worker

Only add a server when a feature needs one: save sync between devices, rooms, leaderboards. The game must remain fully playable offline and when the server is down.

Reference implementation: `server/` in [hell2k](https://github.com/VFansss/hell2k). Start from it instead of writing a new one.

When copying it or its clients, **change the server address and the encryption labels in every client** (web, Windows, Android). Copied as they are, they would use hell2k's live server, and two games would share the same labels.

## Structure

```
server/
  config.json        every limit, in one place
  wrangler.jsonc     Worker, Durable Objects, rate limiter
  src/core/          pure TypeScript: protocol, rooms, limits. No Bun or Cloudflare imports
  src/bun/           adapter for local development and self-hosting
  src/cloudflare/    adapter for Workers
  tests/             core and Bun tests, plus the same scenario against `wrangler dev`
```

The pure core gives fast tests and avoids lock-in. Each part has its own `tsconfig`, so a platform type used in the core fails type checking.

## Design rules

- **Relay, do not store.** The server passes messages between peers and forgets them. Saves can contain original game strings and personal data; not storing them removes a whole class of problems.
- **End-to-end encryption for saves.** Exchange keys between devices and let the user compare a short code, so the relay cannot read or swap the data. Use platform crypto (WebCrypto, Android and OS libraries), never hand-written ciphers.
- **Bound everything**: rooms per address, message size and rate, session bytes, idle and total lifetime, join attempts. Short pairing codes are safe only with few attempts and short expiry.
- **Apply the rate limiter before waking a Durable Object**; woken objects consume quota.
- Set a daily soft limit below the plan's quota so the service degrades on your terms.
- Version the protocol, and refuse unknown versions with a clear reason.
- Logs and monitoring hold counts, never payloads or personal data.

Use SQLite-backed Durable Objects and WebSocket hibernation. Check current limits and pricing in Cloudflare's documentation rather than trusting numbers written in a repository.

## Clients

Saves move between Web, Windows and Android clients written in different languages, so keep shared test vectors for the wire format. Past bugs worth a test: a 32-bit shift corrupting 64-bit WebSocket lengths in Java, key byte order in Windows CNG, and blocking socket close on a UI thread.

## Operations

- Secrets via `wrangler secret put` in production and `.dev.vars` or `.env` locally, both gitignored.
- Extend `build.py test` to run the server tests, and have it say so when Bun is missing.
- Deploying affects live users and the owner's account: do it only when asked, after tests and type checking.
