"""Transcribe a video with local Whisper (free, no API key needed).

Drop-in replacement for transcribe.py that uses local OpenAI Whisper.
Output format is compatible with ElevenLabs Scribe JSON format,
so the rest of the video-use pipeline works without changes.

Usage:
    python helpers/transcribe_whisper.py <video_path>
    python helpers/transcribe_whisper.py <video_path> --edit-dir /custom/edit
    python helpers/transcribe_whisper.py <video_path> --language zh
    python helpers/transcribe_whisper.py <video_path> --model base
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def extract_audio(video_path: Path, dest: Path) -> None:
    cmd = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
        str(dest),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def transcribe_with_whisper(
    audio_path: Path,
    model_name: str = "base",
    language: str | None = None,
) -> dict:
    """Transcribe with Whisper and return in ElevenLabs Scribe compatible format."""
    try:
        import whisper
    except ImportError:
        print("Installing Whisper...", file=sys.stderr)
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "openai-whisper"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        import whisper

    print(f"  loading Whisper model: {model_name}", flush=True)
    model = whisper.load_model(model_name)

    print(f"  transcribing...", flush=True)
    result = model.transcribe(
        str(audio_path),
        language=language,
        word_timestamps=True,
        verbose=False,
    )

    # Convert to ElevenLabs Scribe format
    words = []
    for segment in result["segments"]:
        if "words" in segment:
            for word in segment["words"]:
                words.append({
                    "text": word["word"].strip(),
                    "start": word["start"],
                    "end": word["end"],
                    "speaker": 0,  # Simple single speaker for now
                    "confidence": word.get("probability", 0.9),
                })

    return {
        "text": result["text"],
        "words": words,
        "language": result.get("language", language or "en"),
        "duration": result["segments"][-1]["end"] if result["segments"] else 0,
    }


def transcribe_one(
    video: Path,
    edit_dir: Path,
    model_name: str = "base",
    language: str | None = None,
    verbose: bool = True,
) -> Path:
    """Transcribe a single video. Returns path to transcript JSON.

    Cached: returns existing path immediately if the transcript already exists.
    """
    transcripts_dir = edit_dir / "transcripts"
    transcripts_dir.mkdir(parents=True, exist_ok=True)
    out_path = transcripts_dir / f"{video.stem}.json"

    if out_path.exists():
        if verbose:
            print(f"cached: {out_path.name}")
        return out_path

    if verbose:
        print(f"  extracting audio from {video.name}", flush=True)

    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        audio = Path(tmp) / f"{video.stem}.wav"
        extract_audio(video, audio)
        size_mb = audio.stat().st_size / (1024 * 1024)
        if verbose:
            print(f"  audio extracted ({size_mb:.1f} MB)", flush=True)
        payload = transcribe_with_whisper(audio, model_name, language)

    out_path.write_text(json.dumps(payload, indent=2))
    dt = time.time() - t0

    if verbose:
        kb = out_path.stat().st_size / 1024
        print(f"  saved: {out_path.name} ({kb:.1f} KB) in {dt:.1f}s")
        if isinstance(payload, dict) and "words" in payload:
            print(f"    words: {len(payload['words'])}")

    return out_path


def main() -> None:
    ap = argparse.ArgumentParser(description="Transcribe a video with local Whisper")
    ap.add_argument("video", type=Path, help="Path to video file")
    ap.add_argument(
        "--edit-dir",
        type=Path,
        default=None,
        help="Edit output directory (default: <video_parent>/edit)",
    )
    ap.add_argument(
        "--language",
        type=str,
        default=None,
        help="Optional ISO language code (e.g., 'en', 'zh'). Omit to auto-detect.",
    )
    ap.add_argument(
        "--model",
        type=str,
        default="base",
        help="Whisper model size: tiny, base, small, medium, large (default: base)",
    )
    args = ap.parse_args()

    video = args.video.resolve()
    if not video.exists():
        sys.exit(f"video not found: {video}")

    edit_dir = (args.edit_dir or (video.parent / "edit")).resolve()

    transcribe_one(
        video=video,
        edit_dir=edit_dir,
        model_name=args.model,
        language=args.language,
    )


if __name__ == "__main__":
    main()
