# Meeting Transcriber — How to Use

Transcribes any meeting video (Teams, Zoom, etc.) to a text file.
Includes **who said what** (speaker labels) when set up with a HuggingFace token.
You handle the summary — this tool handles everything up to the raw transcript.

---

## How to Run

### Drag and Drop (normal use)
1. Drag your video file onto `transcribe_meeting.bat`.
2. It asks two questions:
   - **Effort level** — how accurate you want it (1–4, default is Good/medium)
   - **Language** — type `en`, `nl`, `fr`, etc. (Enter = English)
3. It runs. When done, the transcript appears **next to your video**:
   ```
   My Meeting.mp4
   My Meeting_transcript.txt   ← generated here
   ```

### Double-Click (no video ready yet)
1. Double-click `transcribe_meeting.bat`.
2. Answer the effort and language questions.
3. It then asks you to drag or paste the video path.

### From Terminal (with extra options)
```
python transcribe_meeting.py "myvideo.mp4" --model large-v2 --language nl
```

---

## Effort Levels

| Choice | Model | Size | Best for |
|--------|-------|------|----------|
| 1 — Fast | base | 145 MB | Quick draft, not very accurate |
| 2 — Balanced | small | 465 MB | Decent accuracy |
| **3 — Good** | **medium** | **1.5 GB** | **Default — good balance** |
| 4 — Best | large-v2 | 3 GB | Most accurate, slowest |

> Models download automatically on first use and are cached locally. You only pay the download cost once.

---

## Speaker Detection (Who Said What)

By default the transcript is one block of text. To get speaker labels like:

```
[00:00] SPEAKER_1: Hi, welcome everyone.
[00:05] SPEAKER_2: Thanks, happy to be here.
```

You need a free HuggingFace token. **One-time setup:**

### Step 1 — Install whisperx
```
pip install whisperx
```

### Step 2 — Get a HuggingFace token
1. Go to [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Create a free account if needed, then click **New token** → Read access is enough.
3. Copy the token (starts with `hf_...`).

### Step 3 — Accept the speaker model terms
Go to this page while logged into HuggingFace and click **Agree**:
> https://huggingface.co/pyannote/speaker-diarization-3.1

### Step 4 — Run the tool
Next time you run the tool it will ask for your token. Paste it in and choose **y** to save it. The token is stored in `.hf_token` in the same folder — you won't be asked again.

**That's it.** Every run after that automatically detects speakers.

---

## How Long Does It Take?

| Step | Time |
|------|------|
| Audio extraction | ~1 second |
| Model download (first time only) | 2–10 min depending on model |
| Transcription of a 20-min video | ~3–10 min on CPU |
| Speaker detection (extra) | ~2–5 min |

---

## Language Codes

| Language | Code |
|----------|------|
| English | `en` |
| Dutch | `nl` |
| French | `fr` |
| German | `de` |
| Spanish | `es` |
| Italian | `it` |

---

## Troubleshooting

**No speaker labels, just a plain transcript**
→ Install whisperx (`pip install whisperx`) and provide a HuggingFace token when prompted.

**"File not found"**
→ Make sure the path is correct. If it has spaces, the drag-and-drop handles it automatically.

**Transcript is inaccurate**
→ Use effort level 4 (large-v2 model).

**Wrong language**
→ Set the language explicitly, e.g. `nl` for Dutch.

**"ffmpeg not found"**
```
winget install Gyan.FFmpeg
```
Then restart the terminal.

**"No module named 'whisper'"**
```
pip install openai-whisper
```

---

## Supported Video Formats

`.mp4`, `.mkv`, `.mov`, `.avi`, `.webm`, `.wmv`, `.m4v` — anything ffmpeg can read.

---

## Files in This Folder

| File | Purpose |
|------|---------|
| `transcribe_meeting.bat` | Launcher — drag your video onto this |
| `transcribe_meeting.py` | The actual script |
| `.hf_token` | Your saved HuggingFace token (created after first use) |
| `HOW_TO_USE.md` | This file |
