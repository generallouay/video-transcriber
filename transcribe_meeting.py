import sys
import os
import subprocess
import argparse
import shutil

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN_FILE = os.path.join(SCRIPT_DIR, ".hf_token")


def find_ffmpeg():
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        return ffmpeg
    candidate = (
        r"C:\Users\maste\AppData\Local\Microsoft\WinGet\Packages"
        r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
        r"\ffmpeg-8.1-full_build\bin\ffmpeg.exe"
    )
    if os.path.exists(candidate):
        return candidate
    raise FileNotFoundError("ffmpeg not found. Install it with: winget install Gyan.FFmpeg")


def extract_audio(ffmpeg_path, video_path, audio_path):
    print(f"[1/2] Extracting audio ...")
    result = subprocess.run([
        ffmpeg_path, "-i", video_path,
        "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
        audio_path, "-y"
    ], capture_output=True, text=True)
    if result.returncode != 0:
        print("ffmpeg error:", result.stderr)
        sys.exit(1)


def load_hf_token():
    """Return HuggingFace token from file, env var, or user prompt. None = skip diarization."""
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "r") as f:
            token = f.read().strip()
        if token:
            return token

    token = os.environ.get("HF_TOKEN", "").strip()
    if token:
        return token

    print("\n  Speaker detection needs a free HuggingFace token.")
    print("  Get one at: https://huggingface.co/settings/tokens")
    print("  Then accept the model terms at:")
    print("    https://huggingface.co/pyannote/speaker-diarization-3.1")
    print("  (Press Enter to skip speaker detection and get a plain transcript)\n")
    token = input("  HuggingFace token: ").strip()
    if not token:
        return None

    save = input("  Save token for next time? (y/n): ").strip().lower()
    if save == "y":
        with open(TOKEN_FILE, "w") as f:
            f.write(token)
        print(f"  Token saved to {TOKEN_FILE}")

    return token


def format_segments_with_speakers(segments):
    """Group consecutive segments by speaker and format with timestamps."""
    lines = []
    current_speaker = None
    current_text = []
    current_start = 0

    for seg in segments:
        speaker = seg.get("speaker", "SPEAKER_?")
        text = seg["text"].strip()
        start = seg.get("start", 0)

        if speaker != current_speaker:
            if current_text and current_speaker is not None:
                ts = f"[{int(current_start // 60):02d}:{int(current_start % 60):02d}]"
                lines.append(f"{ts} {current_speaker}: {' '.join(current_text)}")
            current_speaker = speaker
            current_text = [text]
            current_start = start
        else:
            current_text.append(text)

    if current_text and current_speaker is not None:
        ts = f"[{int(current_start // 60):02d}:{int(current_start % 60):02d}]"
        lines.append(f"{ts} {current_speaker}: {' '.join(current_text)}")

    return "\n".join(lines)


def transcribe_with_diarization(audio_path, model_name, language, hf_token):
    import whisperx
    import torch

    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute_type = "float16" if device == "cuda" else "int8"
    print(f"[2/2] Transcribing + detecting speakers (whisperx, device={device}) ...")
    print("      First run downloads models — may take several minutes.\n")

    model = whisperx.load_model(model_name, device, compute_type=compute_type)
    audio = whisperx.load_audio(audio_path)
    result = model.transcribe(audio, language=language, batch_size=8)

    # Align for word-level timestamps (needed for diarization)
    align_model, metadata = whisperx.load_align_model(language_code=language, device=device)
    result = whisperx.align(result["segments"], align_model, metadata, audio, device=device)

    # Diarize
    diarize_pipeline = whisperx.DiarizationPipeline(use_auth_token=hf_token, device=device)
    diarize_segments = diarize_pipeline(audio)
    result = whisperx.assign_word_speakers(diarize_segments, result)

    return format_segments_with_speakers(result["segments"])


def transcribe_plain(audio_path, model_name, language):
    import whisper

    print(f"[2/2] Transcribing with Whisper model '{model_name}' (no speaker detection) ...")
    print("      First run downloads the model — may take several minutes.\n")

    model = whisper.load_model(model_name)
    result = model.transcribe(audio_path, language=language, verbose=False)
    return result["text"].strip()


def main():
    parser = argparse.ArgumentParser(description="Transcribe a meeting video to text.")
    parser.add_argument("video", nargs="?", help="Path to the video file")
    parser.add_argument("--model", default="medium",
                        choices=["tiny", "base", "small", "medium", "large", "large-v2"],
                        help="Whisper model size (default: medium)")
    parser.add_argument("--language", default="en",
                        help="Language code e.g. en, nl, fr (default: en)")
    args = parser.parse_args()

    # Resolve video path
    video_path = args.video
    if not video_path:
        video_path = input("Drag and drop your video file here (or type path): ").strip().strip('"')
    video_path = os.path.abspath(video_path)
    if not os.path.exists(video_path):
        print(f"File not found: {video_path}")
        sys.exit(1)

    base = os.path.splitext(video_path)[0]
    audio_path = base + "_audio.wav"
    output_txt = base + "_transcript.txt"

    # Extract audio
    ffmpeg_path = find_ffmpeg()
    extract_audio(ffmpeg_path, video_path, audio_path)

    # Transcribe — try whisperx (diarization), fall back to plain whisper
    transcript = None
    try:
        import whisperx  # noqa: F401
        hf_token = load_hf_token()
        if hf_token:
            transcript = transcribe_with_diarization(audio_path, args.model, args.language, hf_token)
        else:
            print("  Skipping speaker detection — running plain transcription.\n")
    except ImportError:
        print("  whisperx not installed — running plain transcription (no speaker labels).")
        print("  To enable speaker detection: pip install whisperx\n")
    except Exception as e:
        print(f"  Speaker detection failed ({e})")
        print("  Falling back to plain transcription.\n")

    if transcript is None:
        try:
            transcript = transcribe_plain(audio_path, args.model, args.language)
        except ImportError:
            print("Whisper not installed. Run: pip install openai-whisper")
            sys.exit(1)

    # Save
    with open(output_txt, "w", encoding="utf-8") as f:
        f.write(transcript)

    # Cleanup audio
    if os.path.exists(audio_path):
        os.remove(audio_path)

    # Print
    print("\n=== TRANSCRIPT ===\n")
    print(transcript)
    print("\n==================")
    print(f"\nSaved: {output_txt}")
    print("\nDone.")


if __name__ == "__main__":
    main()
