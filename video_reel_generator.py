# Requirements:
# pip install moviepy edge-tts pillow

import os
import sys
import asyncio
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
from moviepy.config import change_settings
from moviepy.editor import (
    VideoFileClip,
    AudioFileClip,
    CompositeAudioClip,
    CompositeVideoClip,
    TextClip,
    concatenate_videoclips,
    ColorClip,
)
import edge_tts

# === Config ===

VOICE = "en-NG-AbeoNeural"  # Nigerian male neural voice
VOICEOVER_PATH = "voiceover.mp3"
MUSIC_PATH = "background_music.mp3"  # Provide a royalty-free track
STOCK_CLIPS = [
    "clip1.mp4",
    "clip2.mp4",
    "clip3.mp4",
]
OUTPUT_VIDEO = "nigeria2027_reel.mp4"
OUTPUT_SIZE = (1080, 1900)
FPS = 30

# Point to your magick.exe (adjust if different)
change_settings({"IMAGEMAGICK_BINARY": r"D:\programming_files\ai\ImageMagick-7.1.2-Q16-HDRI\magick.exe"})

SCRIPT_LINES = [
    ("Come 2027…", 2),
    ("You will still realize… that no politician truly loves Nigeria, or her people enough to fix the country.", 5),
    ("Because leadership in Nigeria, and across Africa, is more about royalty… than service to the people.", 5),
    ("But there’s a way…", 3),
    ("Creating a good autonomous system… will do.", 4),
    ("…It will fix what leaders never could.", 5),
    ("The future is systems… not politicians.", 3)
]

# === Step 1: Generate voiceover ===

async def make_voiceover(text, voice, output_path):
    communicator = edge_tts.Communicate(text, voice)
    await communicator.save(output_path)
    print(f"Voiceover saved to {output_path}")

def build_full_script(s_lines):
    texts = [line for line, _ in s_lines]
    return " ".join(texts)

# === Step 2: Build video ===

from moviepy.editor import TextClip

def create_text_clip(txt, duration, size, fontsize=80, color='white'):
    """Creates a transparent background text clip with fade in/out"""
    txt_clip = (TextClip(txt, fontsize=fontsize, color=color, font='Arial-Bold', size=(size[0], None), method='caption')
                 .set_duration(duration)
                 .fadein(0.5)
                 .fadeout(0.5))
    return txt_clip

def make_reel(voiceover_path, music_path, stock_clips, script_lines, output_video_path):
    # Load voiceover audio
    voice = AudioFileClip(voiceover_path)
    
    # Subtle background music (lower volume)
    music = None
    if os.path.exists(music_path):
        music = AudioFileClip(music_path).volumex(0.2)  # 20% volume so voice leads
    
    # Load / combine video clips
    vids = []
    for clip_path in stock_clips:
        if os.path.exists(clip_path):
            vc = VideoFileClip(clip_path)
            # Resize / crop / pad to OUTPUT_SIZE
            vc = vc.resize(width=OUTPUT_SIZE[0])
            vc = vc.crop(x_center=vc.w/2, width=OUTPUT_SIZE[0],
                         y_center=vc.h/2, height=OUTPUT_SIZE[1]) if vc.h >= OUTPUT_SIZE[1] else vc.on_color(size=OUTPUT_SIZE, color=(0,0,0))
            vids.append(vc.set_duration(sum(d for _, d in script_lines) / len(stock_clips)))
    if not vids:
        raise ValueError("No stock clips found. Make sure STOCK_CLIPS paths are valid.")
    background = concatenate_videoclips(vids, method="compose")
    
    # Create text overlays timed
    txt_clips = []
    cum_time = 0
    for (text, dur) in script_lines:
        txt = create_text_clip(text, dur, OUTPUT_SIZE, fontsize=80, color='white')
        txt = txt.set_position(('center', OUTPUT_SIZE[1] * 0.4))
        txt = txt.set_start(cum_time)
        txt_clips.append(txt)
        cum_time += dur

    # === Outro Branding ===
    outro_bg = ColorClip(size=OUTPUT_SIZE, color=(0,0,0), duration=3)  # 3 seconds black screen
    outro_text = (TextClip("by Haycoder", fontsize=70, color="white", font="Arial-Bold")
                  .set_duration(3)
                  .set_position("center"))
    outro = CompositeVideoClip([outro_bg, outro_text])

    # Full video (main + outro)
    full_video = concatenate_videoclips([CompositeVideoClip([background] + txt_clips), outro], method="compose")
    full_video = full_video.set_fps(FPS)

    # Audio composition
    audio_clips = [voice.set_start(0)]
    if music:
        audio_clips.append(music.set_start(0))
    audio_mix = CompositeAudioClip(audio_clips)
    full_video = full_video.set_audio(audio_mix)

    # Output
    full_video.write_videofile(output_video_path, codec='libx264', audio_codec='aac', fps=FPS)
    print(f"✅ Reel video saved to {output_video_path}")
# === Main Runner ===

def main():
    full_text = build_full_script(SCRIPT_LINES)
    asyncio.run(make_voiceover(full_text, VOICE, VOICEOVER_PATH))
    make_reel(VOICEOVER_PATH, MUSIC_PATH, STOCK_CLIPS, SCRIPT_LINES, OUTPUT_VIDEO)

if __name__ == "__main__":
    main()
