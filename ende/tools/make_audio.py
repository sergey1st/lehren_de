"""TextLernen: turn one phrase per line into speech followed by study pauses."""
from __future__ import annotations

import argparse
import asyncio
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "MP3"
SAMPLE_RATE = 24000
BYTES_PER_SAMPLE = 2  # Mono, signed 16-bit PCM.
VOICES = {
    "ryan": "en-GB-RyanNeural",
    "sonia": "en-GB-SoniaNeural",
    "guy": "en-US-GuyNeural",
    "jenny": "en-US-JennyNeural",
    "katja": "de-DE-KatjaNeural",
    "conrad": "de-DE-ConradNeural",
    "svetlana": "ru-RU-SvetlanaNeural",
    "dmitry": "ru-RU-DmitryNeural",
}
WORD = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*", re.UNICODE)


def pause_details(text: str, pause_rate: float = 100.0) -> tuple[int, int, float, float]:
    text = unicodedata.normalize("NFC", text)
    words = len(WORD.findall(text))
    letters = sum(char.isalpha() for char in text)
    punctuation = sum(
        0.35 if char == "," else 0.5 if char in ";:.?!" else 0.0
        for char in text
    )
    seconds = (max(words * 0.65, letters * 0.11) + punctuation) * pause_rate / 100
    return words, letters, punctuation, seconds


def percentage(value: str) -> float:
    try:
        result = float(value.strip().rstrip("%").replace(",", "."))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use a percentage such as 100, 120 or 80.") from exc
    if not math.isfinite(result) or result < 0:
        raise argparse.ArgumentTypeError("Percentage must be a finite number >= 0.")
    return result


def speech_rate(value: str) -> str:
    if not re.fullmatch(r"[+-]?\d+%?", value.strip()):
        raise argparse.ArgumentTypeError("Use an integer, e.g. --rate -5.")
    number = int(value.strip().rstrip("%"))
    if number < -100:
        raise argparse.ArgumentTypeError("Speech rate must be >= -100.")
    return f"{number:+d}%"


def load_phrases(filename: str) -> tuple[Path, list[tuple[int, str]]]:
    source = Path(filename).expanduser()
    if not source.is_absolute() and not source.exists():
        source = HERE / source
    source = source.resolve()
    if source.suffix.lower() != ".txt":
        raise ValueError("Input must be a .txt file.")
    try:
        content = source.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Save the TXT file in UTF-8 encoding (BOM is also supported).") from exc
    phrases = []
    for line_number, line in enumerate(content.splitlines(), 1):
        text = unicodedata.normalize("NFC", line.strip())
        if not text:
            continue
        if not any(char.isalnum() for char in text):
            raise ValueError(f"Line {line_number} contains no letters or numbers.")
        phrases.append((line_number, text))
    if not phrases:
        raise ValueError("The TXT file contains no phrases.")
    return source, phrases


def run_ffmpeg(executable: str, *args: str) -> None:
    result = subprocess.run(
        [executable, "-hide_banner", "-loglevel", "error", "-nostdin", "-y", *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if result.returncode:
        raise RuntimeError("FFmpeg failed: " + result.stderr.decode("utf-8", errors="replace")[-3000:])


def append_silence(stream, seconds: float) -> None:
    # Write in small chunks, without allocating an entire pause in memory.
    remaining = round(seconds * SAMPLE_RATE) * BYTES_PER_SAMPLE
    chunk = bytes(SAMPLE_RATE * BYTES_PER_SAMPLE)
    while remaining:
        size = min(remaining, len(chunk))
        stream.write(chunk[:size])
        remaining -= size


async def synthesize(text: str, target: Path, voice: str, rate: str) -> None:
    import edge_tts

    for attempt in range(1, 4):
        try:
            target.unlink(missing_ok=True)
            await edge_tts.Communicate(text, voice=voice, rate=rate).save(str(target))
            if not target.is_file() or target.stat().st_size == 0:
                raise RuntimeError("The speech service returned no audio.")
            return
        except Exception as exc:
            target.unlink(missing_ok=True)
            if attempt == 3:
                raise RuntimeError(f"Speech synthesis failed: {exc}") from exc
            print(f"  Retry {attempt}/3: {exc}", flush=True)
            await asyncio.sleep(2 * attempt)


async def generate(args: argparse.Namespace) -> Path | None:
    source, phrases = load_phrases(args.filename)
    voice = VOICES.get(args.voice.lower(), args.voice)
    print(f"Input: {source}\nVoice: {voice}\nPause rate: {args.pause_rate:g}%", flush=True)
    if args.dry_run:
        total = 0.0
        for number, text in phrases:
            words, letters, punctuation, seconds = pause_details(text, args.pause_rate)
            total += seconds
            print(f"Line {number}: W={words}, L={letters}, P={punctuation:.2f}s; pause={seconds:.3f}s | {text}")
        print(f"Phrases: {len(phrases)}. Total inserted silence: {total:.3f}s")
        return None

    destination = OUTPUT / (source.stem + ".mp3")
    if destination.exists() and not args.force:
        raise FileExistsError(f"Already exists: {destination}. Use --force to replace it.")
    try:
        import edge_tts  # noqa: F401
        import imageio_ffmpeg
    except ImportError as exc:
        raise RuntimeError("Dependencies are missing. Launch run_generator.cmd or install requirements.txt.") from exc
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    OUTPUT.mkdir(exist_ok=True)
    # A single PCM timeline gives exact silent intervals, without MP3 join gaps.
    # Only the final complete MP3 replaces the destination; errors preserve old output.
    with tempfile.TemporaryDirectory(prefix=".textlernen-", dir=OUTPUT) as folder:
        work = Path(folder)
        pcm_path = work / "combined.pcm"
        with pcm_path.open("wb") as combined:
            for index, (number, text) in enumerate(phrases, 1):
                seconds = pause_details(text, args.pause_rate)[3]
                print(f"[{index}/{len(phrases)}] Line {number}; pause {seconds:.3f}s: {text}", flush=True)
                speech = work / "phrase.mp3"
                decoded = work / "phrase.pcm"
                try:
                    await synthesize(text, speech, voice, args.rate)
                    run_ffmpeg(ffmpeg, "-i", str(speech), "-f", "s16le", "-acodec", "pcm_s16le",
                               "-ar", str(SAMPLE_RATE), "-ac", "1", str(decoded))
                    if not decoded.stat().st_size:
                        raise RuntimeError("Decoded speech is empty.")
                    with decoded.open("rb") as audio:
                        shutil.copyfileobj(audio, combined)
                    append_silence(combined, seconds)
                except Exception as exc:
                    raise RuntimeError(f"Line {number}: {exc}") from exc
        result = work / "result.mp3"
        run_ffmpeg(ffmpeg, "-f", "s16le", "-ar", str(SAMPLE_RATE), "-ac", "1", "-i", str(pcm_path),
                   "-c:a", "libmp3lame", "-b:a", "96k", str(result))
        if not result.is_file() or result.stat().st_size == 0:
            raise RuntimeError("MP3 encoding produced an empty file.")
        os.replace(result, destination)
    print(f"SUCCESS: {destination}", flush=True)
    return destination


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("filename", help="UTF-8 TXT file: one phrase per line")
    parser.add_argument("--pause_rate", type=percentage, default=100.0,
                        help="Pause percentage: 100=normal, 120=20 percent longer, 0=no inserted silence")
    parser.add_argument("--voice", default="ryan", help="ryan (default), sonia, guy, jenny, or full Edge voice ID")
    parser.add_argument("--rate", type=speech_rate, default="-5%", help="Speech speed adjustment, e.g. --rate -5")
    parser.add_argument("--force", action="store_true", help="Replace an existing MP3")
    parser.add_argument("--dry-run", action="store_true", help="Calculate pauses without network or dependencies")
    args = parser.parse_args()
    try:
        asyncio.run(generate(args))
    except KeyboardInterrupt:
        print("Stopped. No incomplete MP3 was saved.", file=sys.stderr)
        return 130
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
