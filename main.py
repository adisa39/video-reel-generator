# requirements:
# pip install moviepy edge-tts pillow

import os
import sys
import asyncio
from typing import List, Tuple

if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from moviepy.config import change_settings
from moviepy.editor import (
    VideoFileClip,
    AudioFileClip,
    CompositeAudioClip,
    CompositeVideoClip,
    TextClip,
    ImageClip,
    concatenate_videoclips,
    ColorClip,
)
import edge_tts


# === Configuration ===

VOICE = "en-US-JennyNeural"   # Options: "en-NG-AbeoNeural", "en-US-AriaNeural"
VOICEOVER_PATH = "voiceover.mp3"
MUSIC_PATH = "background_music.mp3"  # Royalty-free background music
INPUT_DIR = "input_clips"
OUTPUT_VIDEO = "output_videos/proptriz_demo.mp4"
OUTPUT_SIZE = (1080, 1920)
FPS = 30
SHOW_TEXT = False  # Toggle captions

# Path to ImageMagick (adjust as needed)
change_settings({
    "IMAGEMAGICK_BINARY": r"D:\programming_files\ai\ImageMagick-7.1.2-Q16-HDRI\magick.exe"
})

SCRIPT_LINES: List[Tuple[str, int]] = [
    ("Welcome to PropTriz – a decentralized real estate platform built on Web3.", 4),
    ("PropTriz connects agents, landlords, tenants, and investors seamlessly.", 4),
    ("Unlike traditional platforms, it uses blockchain for transparency, Pi for payments, and fractional ownership to open real estate investment to everyone.", 10),
    ("Key features include map markers for property discovery, Pi-powered transactions, reviews for properties and agents, and blockchain-backed proof of ownership.", 10),
    ("Future updates will add anti-fraud verification and flexible installment payment plans.", 6),
    ("Use cases are simple: buyers and renters explore verified listings, agents and landlords showcase properties, investors buy fractions, and tenants pay rent in Pi.", 12),
    ("For the final hackathon submission, we are completing proof of ownership, backend integration, a revamped UI, Pi payment flows, and mainnet deployment.", 12),
    ("With PropTriz, real estate becomes more accessible, transparent, and decentralized – transforming how people buy, rent, and invest.", 8)
]


# === Voiceover ===

async def make_voiceover(text: str, voice: str, output_path: str) -> None:
    """Generate voiceover from text using Edge TTS."""
    communicator = edge_tts.Communicate(text, voice)
    await communicator.save(output_path)
    print(f"✅ Voiceover saved to {output_path}")


def build_full_script(script_lines: List[Tuple[str, int]]) -> str:
    """Concatenate all script text into one string."""
    return " ".join([line for line, _ in script_lines])


# === Video Utilities ===

def load_stock_clips(input_dir: str, total_duration: int) -> List[VideoFileClip]:
    """Load all video/image clips from input directory and resize with Ken Burns for images."""
    file_list = [os.path.join(input_dir, f) for f in os.listdir(input_dir)
                 if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov", ".avi"))]

    if not file_list:
        raise ValueError("❌ No valid media files found in input_clips/")

    per_clip_duration = total_duration / len(file_list)
    clips = []

    for clip_path in file_list:
        if clip_path.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            clip = (ImageClip(clip_path)
                    .set_duration(per_clip_duration)
                    .resize(width=OUTPUT_SIZE[0])
                    .on_color(size=OUTPUT_SIZE, color=(0, 0, 0)))
            # Ken Burns effect (zoom-in)
            clip = clip.resize(lambda t: 1 + 0.05 * t / per_clip_duration)
        else:
            vc = VideoFileClip(clip_path)
            vc = vc.resize(width=OUTPUT_SIZE[0])
            vc = (vc.crop(x_center=vc.w / 2, width=OUTPUT_SIZE[0],
                          y_center=vc.h / 2, height=OUTPUT_SIZE[1])
                  if vc.h >= OUTPUT_SIZE[1]
                  else vc.on_color(size=OUTPUT_SIZE, color=(0, 0, 0)))
            clip = vc.set_duration(per_clip_duration)

        clips.append(clip)

    return clips


def create_text_clip(txt: str, duration: int, size: Tuple[int, int],
                     fontsize: int = 80, color: str = "white") -> TextClip:
    """Create a text overlay with fade in/out animation."""
    return (TextClip(txt, fontsize=fontsize, color=color, font="Arial-Bold",
                     size=(size[0], None), method="caption")
            .set_duration(duration)
            .fadein(0.5)
            .fadeout(0.5))


def create_text_overlays(script_lines: List[Tuple[str, int]]) -> List[TextClip]:
    """Create text overlays timed to script lines."""
    txt_clips = []
    cum_time = 0
    for (text, dur) in script_lines:
        txt = create_text_clip(text, dur, OUTPUT_SIZE)
        txt = txt.set_position(("center", "bottom")).set_start(cum_time)
        txt_clips.append(txt)
        cum_time += dur
    return txt_clips


def create_outro() -> CompositeVideoClip:
    """Generate branded outro."""
    outro_bg = ColorClip(size=OUTPUT_SIZE, color=(0, 0, 0), duration=3)
    outro_text = (TextClip("by Haycoder", fontsize=70, color="white", font="Arial-Bold")
                  .set_duration(3)
                  .set_position("center"))
    return CompositeVideoClip([outro_bg, outro_text])


# === Reel Builder ===

def make_reel(voiceover_path: str, music_path: str,
              script_lines: List[Tuple[str, int]], output_video_path: str,
              show_text: bool = True) -> None:
    """Compose and render the full reel video."""

    # Load audio
    voice = AudioFileClip(voiceover_path)
    music = AudioFileClip(music_path).volumex(0.2) if os.path.exists(music_path) else None

    # Load stock media
    total_duration = sum(d for _, d in script_lines)
    background = concatenate_videoclips(load_stock_clips(INPUT_DIR, total_duration),
                                        method="compose")

    # Add text overlays if enabled
    overlays = create_text_overlays(script_lines) if show_text else []
    main_video = CompositeVideoClip([background] + overlays)

    # Add outro
    final_video = concatenate_videoclips([main_video, create_outro()], method="compose")
    final_video = final_video.set_fps(FPS)

    # Mix audio
    audio_clips = [voice.set_start(0)]
    if music:
        audio_clips.append(music.set_start(0))
    final_video = final_video.set_audio(CompositeAudioClip(audio_clips))

    # Export
    final_video.write_videofile(output_video_path, codec="libx264",
                                audio_codec="aac", fps=FPS)
    print(f"✅ Reel video saved to {output_video_path}")


# === Main Runner ===

def main():
    full_text = build_full_script(SCRIPT_LINES)
    asyncio.run(make_voiceover(full_text, VOICE, VOICEOVER_PATH))
    make_reel(VOICEOVER_PATH, MUSIC_PATH, SCRIPT_LINES, OUTPUT_VIDEO, show_text=SHOW_TEXT)


if __name__ == "__main__":
    main()
