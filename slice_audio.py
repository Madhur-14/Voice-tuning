import os
from pathlib import Path

# ============================================================
# FFmpeg configuration
# ============================================================

FFMPEG_DIR = r"D:\ffmpeg-9.0.1-essentials_build\bin"
FFMPEG_EXE = os.path.join(FFMPEG_DIR, "ffmpeg.exe")
FFPROBE_EXE = os.path.join(FFMPEG_DIR, "ffprobe.exe")

# Add FFmpeg to PATH for this Python process
os.environ["PATH"] = FFMPEG_DIR + os.pathsep + os.environ.get("PATH", "")

from pydub import AudioSegment
from pydub.silence import split_on_silence

# Explicitly tell pydub where FFmpeg is
AudioSegment.converter = FFMPEG_EXE
AudioSegment.ffmpeg = FFMPEG_EXE
AudioSegment.ffprobe = FFPROBE_EXE


# ============================================================
# Project paths
# ============================================================

INPUT = Path("dataset/raw/my_voice.wav")
OUTPUT = Path("dataset/sliced")

OUTPUT.mkdir(parents=True, exist_ok=True)


# ============================================================
# Check FFmpeg
# ============================================================

if not Path(FFMPEG_EXE).exists():
    raise FileNotFoundError(
        f"FFmpeg was not found at:\n{FFMPEG_EXE}"
    )

print("FFmpeg found:")
print(FFMPEG_EXE)
print()


# ============================================================
# Check input audio
# ============================================================

if not INPUT.exists():
    raise FileNotFoundError(
        f"Input audio was not found:\n{INPUT}"
    )

print(f"Loading: {INPUT}")

audio = AudioSegment.from_wav(INPUT)

# Ensure correct format
audio = audio.set_channels(1)
audio = audio.set_frame_rate(32000)
audio = audio.set_sample_width(2)

print(f"Duration: {len(audio) / 1000:.2f} seconds")
print(f"Sample rate: {audio.frame_rate} Hz")
print(f"Channels: {audio.channels}")
print(f"Sample width: {audio.sample_width * 8}-bit")
print()


# ============================================================
# Remove old sliced files
# ============================================================

for old_file in OUTPUT.glob("voice_*.wav"):
    old_file.unlink()

print("Old sliced files removed.")
print()


# ============================================================
# Split speech at natural pauses
# ============================================================

chunks = split_on_silence(
    audio,
    min_silence_len=400,
    silence_thresh=audio.dBFS - 16,
    keep_silence=200
)

print(f"Found {len(chunks)} speech segments.")
print()


# ============================================================
# Save speech segments
# ============================================================

saved = 0

for chunk in chunks:

    duration = len(chunk) / 1000

    # Ignore extremely short clips
    if duration < 1.5:
        continue

    saved += 1

    output_file = OUTPUT / f"voice_{saved:03d}.wav"

    chunk = chunk.set_channels(1)
    chunk = chunk.set_frame_rate(32000)
    chunk = chunk.set_sample_width(2)

    chunk.export(
        output_file,
        format="wav"
    )

    print(
        f"Saved: {output_file} "
        f"({duration:.2f} seconds)"
    )


# ============================================================
# Finished
# ============================================================

print()
print("=" * 50)
print("SLICING COMPLETE")
print("=" * 50)
print(f"Clips created: {saved}")
print(f"Output folder: {OUTPUT}")