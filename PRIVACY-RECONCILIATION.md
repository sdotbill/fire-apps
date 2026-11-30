# Privacy reconciliation — what the policy says vs. what the site does

**Status: November 30, 2026 (RC3 pass).** Bill chose option 2 below on
November 30, 2026 — remove the beacon, keep the policy. **The beacon
was removed from all 604 HTML files in RC3; zero beacon script tags
remain in the tree** (verified by grep after removal; the first-party
pageview counter stays). The privacy policy text (`privacy.html`) has
NOT been changed, per Bill's decision. This note is the record.

## What the policy says

`privacy.html` (verified November 30, 2026):

- Line 73 — "The seal: what you tell Dave is never shared, never sold,
  never leaving."
- Line 74 — "Never sold, never shared: your data is not sold, rented,
  or shared with anyone. There are no advertising SDKs and no
  third-party trackers in Dave."
- Line 120 — "No advertising SDKs, no third-party trackers — in Dave
  or in the apps."
- Meta description (lines 8, 13, 17) — "conversations are sealed under
  your own identity key, never sold or shared."

## What the site actually does

### 1. A third-party analytics beacon was present — site-wide (REMOVED Nov 30, 2026)

`privacy.html` line 153 loaded the Cloudflare Insights beacon (a script
tag loading beacon.min.js from static.cloudflareinsights.com with a site
token).

That beacon was on **604 HTML files** (verified November 30, 2026) —
effectively the whole site, including the privacy page itself. It loaded
JavaScript from Cloudflare's domain and reported pageviews to
Cloudflare. Cloudflare Insights is a third-party analytics service: the
script comes from a third party and the data goes to a third party.

**Conflict (now resolved by removal):** the policy says "no third-party
trackers in Dave" (lines 74, 120). A third-party analytics beacon that
loads and reports on every page is a third-party tracker in the ordinary
sense of the words, even though it is not an advertising SDK and does
not serve ads. The policy as written was not true of the site as built
— so the beacon was removed (Bill's decision, November 30, 2026) and
the site now matches the policy. **Note:** a second beacon token
appeared in one file (the PMS homepage, root `index.html`); the removal
covered both tokens — 604 files, 604 lines removed, zero remaining.

### 2. The first-party pageview beacon is consistent with the policy

`privacy.html` line 141 documents a first-party pageview beacon:
"counts only: door, path, referrer host, day. No cookies, no storage,
no identifiers. Endpoint + counters are ours (KV)." A first-party,
identifier-free counter that stays on Aldred's own infrastructure does
not contradict the policy. This one is fine as written — it is the
Cloudflare Insights beacon beside it that is not.

### 3. "Never leaving" is not true of the chat as written

The chat on the home page and on Meet Dave POSTs the visitor's message
to Dave's own Cloudflare worker
(`https://dave-chat.william-ced.workers.dev/chat`), with credentials
included. A message must leave the visitor's device to reach Dave —
that is how a chat works. The policy's "never leaving" (line 73), read
plainly, says the conversation never leaves the device, which the chat
contradicts. The intended meaning is presumably "never leaves Aldred's
control / never goes to a third party" — but that is not what the words
say, and the policy names no worker, no hosting provider, and no
inference provider anywhere, so a reader cannot tell where the
conversation actually goes.

**Conflict:** the policy does not describe the real data flow
(device → Dave's Cloudflare worker → the model that answers), and its
strongest phrase ("never leaving") reads against that flow.

## Bill's decision (November 30, 2026) — option 2, executed in RC3

Bill chose **option 2: remove the Cloudflare Insights beacon (all 604
files) and keep the policy as written.** The first-party counter stays.
Done in RC3: 604 beacon lines removed, zero remain, first-party counter
(64 `sendBeacon` pageview calls) verified intact. The policy text was
not changed.

**Still open, recorded not fixed:** the "never leaving" phrase (section
3) still reads against the chat's real data flow, and the policy still
carries no data-flow sentence naming where a chat message goes. Bill
chose to keep the policy as-is; adding that sentence is his call if he
wants it. The support route for privacy questions is the support email
on the Contact page (`/dave-contact/`):
william@premiummarketingsolutionsllc.com (Bill's decision, Nov 30, 2026).

## The options as they stood before the decision

Two options, mutually exclusive — pick one, then change the policy
and/or the site to match:

1. **Narrow the policy to what is true.** Rewrite lines 73, 74, and 120
   so the claims match the site: conversations are never sold or
   shared with advertisers or other parties, but they do travel to
   Dave's own server to be answered; analytics are limited to the
   first-party counter plus Cloudflare Insights pageviews (or name
   exactly what is collected). This keeps the beacon and tells the
   truth about it.
2. **Remove the Cloudflare Insights beacon** (all 604 files) and keep
   the policy as written. The first-party counter stays. This keeps
   the strong claims and makes the site match them — but it loses the
   Cloudflare analytics, and the "never leaving" phrase still needs
   the data-flow sentence (option 1's chat wording) either way. **—
   CHOSEN by Bill, November 30, 2026; executed in RC3.**
