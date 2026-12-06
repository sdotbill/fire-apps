# TOOLS.md - Local Notes

Short, durable notes that make external tools work reliably in this
particular setup: device nicknames, host aliases, preferred voices, and
environment-specific quirks. Skills describe how tools work in general; this
file holds only what is unique here. Leave it empty until there is something
worth recording.

## faster-whisper transcription (2026-09-29)
- `pip install` is blocked by PEP 668 externally-managed environment; faster-whisper is already installed — don't try to install it.
- Before running faster-whisper/huggingface_hub code: `unset no_proxy NO_PROXY http_proxy https_proxy HTTP_PROXY HTTPS_PROXY` (bracketed IPv6 entries in no_proxy crash httpx client creation) and set `HF_HUB_OFFLINE=1` — a cached base model lives at `~/.cache/huggingface/hub/models--Systran--faster-whisper-base`.

## TTS backend deterministic trigger (2026-09-29)
- If `tts synthesize-script` fails repeatedly on the same chunk with 576-byte truncated responses, bisect to the failing paragraph — it can be a deterministic text trigger (e.g. the exact string "No staging. No cocktail."), not a transient failure. Workaround: synthesize the track in parts split at paragraph boundaries (same voice/speed) and ffmpeg-concat in order — no book text changes needed.

## hatch_gws_cli drive files create — folder creation does NOT work as expected (2026-10-22)
- `drive files create --params '{"name":"X","mimeType":"application/vnd.google-apps.folder"}'` silently creates an empty FILE named "Untitled" (application/octet-stream), NOT a folder — and `--params` parents/name on upload creates are likewise unreliable (uploads land in Drive ROOT with name "Untitled"; rename afterwards with files update --json '{"name":"..."}', which DOES work).
- Working pattern: upload with --upload (lands in root as Untitled) → files update to rename → share individually with permissions create (works, role reader confirmed). For real folders, use an existing folder id or create the folder in the Drive UI via a browser task.

## Video generation — length limits + still camera (Bill, updated 2026-10-24)
- **The 8-second cap is STRUCK for Dave-made cartoon video (Bill, 2026-10-24 08:45):** it was an artifact of the hyper-realistic Jillian generations on Gemini (per-generation realism limit). Baby Dave is an animated cartoon produced by Dave's OWN in-house pipeline (no Gemini — Bill no longer uses Gemini for anything) — length is set by the pitch's need and the pipeline's MEASURED single-generation ceiling, which the production must test and report, never assume. One CONTINUOUS video: never concatenate separate clips into one deliverable — the seam, the reframe, and the doubled length all read as amateur (Bill's verdict on the 20s spokesperson join, 2026-10-23 19:00, still stands). The old 8s social format (daily episodes, ~19-22 words) remains a format choice for short social cuts, not a technical law.
- **Camera stays STILL and on him:** locked-off framing, no pan, no zoom, no push-in — Bill rejected the push-in outright. State it explicitly in every video prompt. (Stands unchanged.)
- **Skin shine:** the first spokesperson take rendered with too much light shine on the face; the second take (from the landscape reference still) read better — softer/matte. Prefer the softer-light look in prompts.
