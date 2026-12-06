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
