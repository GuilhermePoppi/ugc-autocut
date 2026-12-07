# ugc-autocut: case study

A production pipeline I built and run for TikTok Shop creators: they film selfie videos talking about a product, drop the raw files in a shared folder or a chat, and get back finished, posted-ready edits, with no editor in the loop for most videos.

**This repo documents the system and shares a few of its building blocks. The full pipeline is private; it is available for client work.**

<!-- before/after: add media/before-after.gif (raw take vs edit, side by side) -->

## Numbers

- **~700 videos a month** for a single creator account
- **64-video batch cut in ~75 minutes**, unattended, overnight
- **~US$ 0.85 per 100 videos** in LLM cost for take decisions
- Raw footage in, 1080×1920 edit out, delivered back to the creator automatically

## What a raw take looks like, and what the edit fixes

Creators record long, messy takes on a phone: false starts, repeated sentences, pauses while they swap the product, walking to and from the camera, sometimes several takes stitched together on the phone. The edit has to feel fast and native to TikTok:

- zero dead air, no breath between takes, product swaps cut invisibly
- the best version of each repeated sentence kept, the others dropped
- alternating punch-ins every 1.6–3 s so a static selfie shot feels edited
- burned-in captions (karaoke style optional) and a hook title in the safe zone
- loudness leveled, voice tempo nudged up slightly
- a **B version** for a secondary account: the strongest line from the middle moved to the start, so the platform does not read it as the same video

## Pipeline

```mermaid
flowchart LR
  A[Raw takes<br/>shared folder or chat] --> B[Watcher<br/>launchd, every 10 min]
  B --> C[Whisper large-v3-turbo<br/>word timestamps, batched]
  C --> D[LLM take decisions<br/>repeats, false starts, hook]
  D --> E[Cut engine<br/>silence + transit + flash-frame detection]
  E --> F[Render<br/>punch-ins, captions, hook, loudnorm]
  F --> G[Self-check<br/>re-transcribe and diff]
  G -->|pass| H[Delivery back to creator]
  G -->|fail| D
  H --> I[Creator reacts ✅ / ❌ + note]
  I -->|❌| D
```

**Decisions are rules first, model second.** Silence, transit and cut detection are deterministic (FFmpeg + NumPy on tiny grayscale frames). The language model only decides what a person would: which of three repeated sentences to keep and what the hook should say. Its decisions are written to a per-video JSON that a human can edit and re-run.

**The system checks its own work.** Every edit is transcribed again and diffed against the words that should have survived. A cut that ate speech, an ending cut short or a 2-frame flash from another take gets flagged before anything is delivered.

**Feedback closes the loop.** The creator reacts ❌ to a video and explains in a text or voice note; the note is transcribed, merged with the original decision and the video is re-edited and re-sent as a new version. A guard refuses to send a "fix" that comes out identical to a previous version.

**Built for unattended runs.** Batches close by themselves after a quiet window, delivery retries with backoff, files already delivered are never re-sent, and disk space is managed so an overnight batch does not die on a full drive.

## Building blocks shared here

| File | What it solves |
|---|---|
| [`snippets/whisper_edge_hallucinations.py`](snippets/whisper_edge_hallucinations.py) | Whisper invents stray words in the silence at the start and end of a take. Drops isolated word groups. |
| [`snippets/flash_frames.py`](snippets/flash_frames.py) | Finds 1–4 frame flashes of another take leaking through a cut, and hard cuts inside the raw footage, using 24×32 grayscale thumbnails. |
| [`snippets/self_check.py`](snippets/self_check.py) | Diffs the transcript of the finished edit against the words that should have survived. |

Requires Python 3.10+, NumPy and FFmpeg.

## Stack

Python · FFmpeg · mlx-whisper (Apple Silicon) · NumPy · Pillow · an LLM for take decisions · Swift (Vision face detection for title placement) · launchd · Node.js for delivery

## License

Snippets: MIT
