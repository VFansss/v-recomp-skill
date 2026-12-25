# Server and Cloudflare Worker

*Last reviewed: 2026-12-26.*

Only add a server when a feature needs one: save sync between devices, rooms, leaderboards. The game must remain fully playable offline and when the server is down.

- [Which server](#which-server)
- [Structure](#structure)
- [Design rules](#design-rules)
- [Clients](#clients)
- [Moving clients to another relay](#moving-clients-to-another-relay)
- [Online matches](#online-matches)
- [Cloudflare traps](#cloudflare-traps)
- [Operations](#operations)

## Which server

| Need | Use |
| --- | --- |
| Save sync, in a project of the same owner | The shared service [relay-save-now](https://github.com/VFansss/relay-save-now) (AGPL-3.0-only). Add the game to its `config/relay.json`; the game's repository holds only the address. No `server/` folder |
| Save sync, for anyone else | Your own copy of relay-save-now, with your games. The owner's service refuses games that are not in its list |
| Rooms, lobbies, matches | A server of the project: start from `server/` in [open-oca](https://github.com/VFansss/open-oca) |

hell2k no longer contains a server: its `server/` became relay-save-now on 2026-12-25. The last copy, with unused rooms for ad hoc play, is at hell2k's commit `dca051c`.

When copying the **clients**, change the address, the game ID and the encryption labels (`hell2k-mc-...`) in all of them: web, Windows, Android. Otherwise two games share the same labels.

## Structure

```
relay-save-now/
  config/relay.json  the registered games and every limit
  openapi.yaml, docs/websocket-v1.md   the contract the clients follow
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

Saves move between Web, Windows and Android clients written in different languages, so keep shared test vectors for the wire format. The Windows, web and Android clients are in hell2k. Each of these cost real time and deserves a test:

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
- **Restart the game after a save arrives while it runs**: it holds the old one in memory and would write it back.
- **Keep the sync screen apart from the network**: one class with states in and actions out can be tried with a pretended device in milliseconds. The real service then needs only a few trials.

**Trying clients against each other.** One small driver per client, with the same line commands (`create`, `join`, `approve`, `request`, `pair`), and a script that runs any pair, compares the verification codes and the SHA-256 of the saves, kills both and connects them again. The web client ran in Bun with a fake `FS` and `localStorage`, the Windows one as a small `main` linked with the real source.
- Fill the saves with random bytes for the worst case: gzip hides size limits. Mind the service's daily quota (5 MiB per address in relay-save-now).
- The pairing code is shown before the host's socket is open: joining at once gets `not_found`. Wait 2 s.
- In the browser two profiles on one computer are enough, with the code read from one page and typed in the other.

## Moving clients to another relay

- **The base address holds the whole prefix**, `https://<host>/v1/games/<id>`. Clients only add `/health`, `/rooms` and `/rooms/<code>`, so moving them is one constant each.
- **Write it in one file** that the page, CMake and Gradle all read, with a test that looks for a second copy (bomb2k5's `tests/test_relay.py`). Two versions with different addresses both work, and never find each other.
- **Compare the limits, not only the API.** Messages went from 160 to 64 KiB, which still works only because chunks of 44,000 characters make frames of about 59 KB. A session went from 2 to 1 MiB: about two transfers without compression.
- **A new relay splits the versions**: old clients meet on the old server. Keep it running, and publish the apps right after the site.
- **Try the published site with the new service before changing it**: the page accepts `?relay=<base address>`. Where sync is hidden by configuration this is not enough: serve a copy of the built site with the switch changed.
- **Read the consuming project first**: its real branch, its settings, how clients build the address, what already exists. One already had both clients connected to an empty address, and its old notes described multiplayer code that was no longer there.
- Before deleting the old `server/` folder, look at what else is tested in it: `server/tests` also held the tests of the web client.

## Online matches

From [open-oca](https://github.com/VFansss/open-oca), an online board game with a relay of the same design, played by real people over the internet. Good for turn-based games; it says nothing about fast action.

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

## Cloudflare traps

| Symptom | Cause and fix |
| --- | --- |
| A request works from the computer, and the deployed Worker "could not connect" | `redirect: 'error'` with a compatibility date before `2026-12-22` throws `Invalid redirect value, must be one of "follow" or "manual"`. Add the flag `fetch_redirect_error`, or use `redirect: 'manual'` and refuse a status from 300 to 399 before reading the body. Reproduce such faults with the **exact** compatibility date in `wrangler dev` |
| One message for every failure | Tell apart: setting missing or malformed (`503`), refused by the other service, not reachable (`502`). Return codes from a fixed list, only to an authenticated request. Never return or log the raw error or address when the token is part of the address, as with Telegram |
| Variables set in the dashboard are gone after a deployment | Wrangler overwrites them. `"keep_vars": true`, or keep them in the file |
| The setting is in the file and not in production | They are two different checks. `wrangler deployments status --json`, then `wrangler versions view <version> --json`, printing only names and types of the bindings. For logs and traces, `GET /accounts/{account}/workers/workers/{worker}`; the older script settings showed nothing |
| A secret shows up in the logs although the query is hidden | `redact_query_string` does not cover credentials in the **path** |
| `401` from several unrelated APIs | The Wrangler login has expired. `wrangler whoami` renews it; then see which calls still fail |
| `ECONNRESET` in the integration tests | Two runs at once on the same fixed port. Run one alone before looking for a bug |
| `npm audit --omit=dev` is clean, `npm audit` is not | The problem is in the development tools. Updating Vitest and Wrangler solved it |

**Trying a Durable Object alarm without waiting for it.** Bundle a test entry with `esbuild` (`write: false`, `format: 'esm'`, `external: ['cloudflare:workers']`) and start it with Miniflare's own class, SQLite storage and a function as `outboundService` that records the requests: nothing real is sent. Bring the counter just below the limit, pass it through the real code, check the stored alarm, then move it close to now so that the runtime fires it. Set a fake clock inside the object's constructor: while the module loads, `Date.now()` is `0`. With Miniflare 5, options in the older form go through `convertV4MiniflareOptions`. Pipe the script to `node -`: with `--input-type=module` it stopped at `require is not defined in ES module scope`.

## Operations

- Secrets via `wrangler secret put` in production and `.dev.vars` or `.env` locally, both gitignored.
- Add `build.py check server` for the server tests, include it in `chain check-all`, and have it say so when Bun is missing.
- Protect monitoring pages in the Worker, before any Durable Object: `404` when no token is configured, `401` when it is wrong. Unwanted visits then cost no object time.
- Before deploying: type checking for every `tsconfig`, the Bun tests, the same scenario against `wrangler dev` (`npm run test:cloudflare`), then `wrangler deploy --dry-run`.
- After deploying: `/health`, a request to the monitor without a token (it must be refused), and one trial with two sockets. When `Invoke-WebRequest` throws `NullReferenceException`, use `curl.exe`.
- Deploying affects live users and the owner's account: do it only when asked, after those checks.
