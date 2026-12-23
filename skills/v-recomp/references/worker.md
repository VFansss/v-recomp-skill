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

Saves move between Web, Windows and Android clients written in different languages, so keep shared test vectors for the wire format. Each of these cost real time in hell2k and deserves a test:

| Symptom | Cause and fix |
| --- | --- |
| Windows derives a different key | `BCryptDeriveKey` with `BCRYPT_KDF_RAW_SECRET` returns the shared secret in little-endian; WebCrypto and Java use big-endian. Reverse the bytes on Windows |
| Large messages break only on Android | In Java `int >>> 32` or more wraps around and corrupts the 64-bit WebSocket length. Convert to `long` first. Chunks of at most 44,000 Base64 characters also keep each frame under 65,535 bytes |
| Android crashes on Back or Cancel | `NetworkOnMainThreadException`: closing a TLS socket is network work. Mark it closed at once, then close on another thread, and ignore answers that belong to an older session number |
| Windows shows "Not responding" on cancel | `WinHttpWebSocketClose()` or a thread `join()` on the main thread while another is receiving. Close the handles from a separate thread that shares their ownership |
| Session limit reached too early | Base64 inside encryption inside Base64 is about 1.78 times the file, in each direction |
| One client cannot read compressed data | Not every native build links zlib. Announce gzip support in the first message |

- **Add fields in the right order.** A server that accepts only known keys rejects new clients. Make the field optional, deploy the server first, then the clients.
- Identify shared content by hash, not by name and version: two files with the same name can differ.
- **Pairing codes**: leave out look-alike characters (`ABCDEFGHJKLMNPQRSTUVWXYZ23456789`). With a gamepad use one slot per character: left and right to move, up and down to change, confirm to go on.

## Online matches

From an online board game with a relay of the same design as hell2k's, played by real people over the internet. Good for turn-based games; it says nothing about fast action.

- **Relay first.** Direct links between browsers (WebRTC) failed between a computer and a phone in our tests: browsers hide local addresses, and some networks never connect. A relay works everywhere; add the direct link later, only as an improvement the player does not notice.
- **One player's device decides.** It sends accepted *actions*, not the state, with their position in the log and a hash of the result. The others replay them, and a difference is found at the exact action. This needs a [deterministic](testing.md#deterministic-simulations) game.
- **Joining, returning and watching are the same thing**: send the whole log, replay it, continue. Show the present at once, not the whole match again.
- Accept from guests only a few kinds of action, only for their own seat.
- Give each browser a secret token per room, so a player who dropped out gets the same seat back. Decide what happens meanwhile: wait, computer player, or remove.
- Say why a connection failed: no server, wrong code, room full, different version, daily limit.
- A code of six characters shown as `K7Q-2MF`, and one link for everyone (`#room=K7Q2MF`: what follows `#` is not sent to the server).
- **Slow it down.** The first real match was "too fast, it plays by itself": others' moves need time to be read, and whose turn it is must be obvious. Only real players showed this.

**Limits.** A match for four was about 200 messages and 15 kB. Cloudflare's `ratelimits` binding has windows of 10 or 60 seconds only: use it as first filter in the Worker, and keep hourly limits in your own code. At the daily soft limit refuse new rooms and let the open ones finish. Keep in SQLite whatever must survive: a Durable Object can be removed from memory at any moment.

**Order of deployment:** the server before the clients. An old server drops messages it does not know.

## Operations

- Secrets via `wrangler secret put` in production and `.dev.vars` or `.env` locally, both gitignored.
- Add `build.py check server` for the server tests, include it in `chain check-all`, and have it say so when Bun is missing.
- Protect monitoring pages in the Worker, before any Durable Object: `404` when no token is configured, `401` when it is wrong. Unwanted visits then cost no object time.
- Before deploying: type checking for every `tsconfig`, the Bun tests, then the tests against real Durable Objects (`@cloudflare/vitest-pool-workers`).
- Deploying affects live users and the owner's account: do it only when asked, after those checks.
