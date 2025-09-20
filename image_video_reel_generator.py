import os
import asyncio
from moviepy.editor import (
    VideoFileClip, 
    AudioFileClip, 
    CompositeAudioClip, 
    CompositeVideoClip, 
    TextClip, 
    concatenate_videoclips, 
    ImageClip, 
    ColorClip
)
import edge_tts

# === Config ===
VOICE = "en-NG-AbeoNeural"  # Nigerian male neural voice
VOICEOVER_PATH = "voiceover.mp3"
MUSIC_PATH = "background_music.mp3"  # You supply royalty-free track
STOCK_CLIPS = [
    "image1.jpg",
    "clip1.mp4",
    "image2.png",
    "clip2.mp4",
]
OUTPUT_VIDEO = "nigeria2027_reel.mp4"
OUTPUT_SIZE = (1080, 1920)
FPS = 30

# Script text with durations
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
    return " ".join([line for line, _ in s_lines])

# === Step 2: Load media with Ken Burns ===
def load_media_clips(media_paths, total_duration, output_size):
    """Load images/videos and apply zoom for images"""
    clips = []
    per_clip_duration = total_duration / len(media_paths)

    for path in media_paths:
        if not os.path.exists(path):
            print(f"⚠️ Missing file: {path}")
            continue

        if path.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            # Image with Ken Burns zoom-in
            clip = (ImageClip(path)
                    .set_duration(per_clip_duration)
                    .resize(width=output_size[0])
                    .on_color(size=output_size, color=(0,0,0)))
            clip = clip.fx(lambda c: c.resize(lambda t: 1 + 0.05*t/per_clip_duration))  # 5% zoom-in
        else:
            # Video
            clip = VideoFileClip(path).resize(width=output_size[0])
            clip = (clip.crop(x_center=clip.w/2, width=output_size[0],
                              y_center=clip.h/2, height=output_size[1]) 
                    if clip.h >= output_size[1] else 
                    clip.on_color(size=output_size, color=(0,0,0)))
            clip = clip.set_duration(per_clip_duration)

        clips.append(clip)

    return concatenate_videoclips(clips, method="compose")

# === Step 3: Streaming text (typewriter) ===
def streaming_text(text, duration, size, fontsize=80, color='white', stroke_color='black', stroke_width=2):
    chars = list(text)
    per_char = max(duration / len(chars), 0.05)  # at least 0.05s per char
    clips = []

    for i in range(1, len(chars)+1):
        sub = text[:i]
        txt_clip = (TextClip(sub, fontsize=fontsize, color=color, font='Arial-Bold',
                             stroke_color=stroke_color, stroke_width=stroke_width,
                             size=(size[0]-100, None), method='caption')
                    .set_duration(per_char))
        clips.append(txt_clip)

    stream = concatenate_videoclips(clips).set_duration(duration)
    return stream

# === Step 4: Build video ===
def make_reel(voiceover_path, music_path, stock_clips, script_lines, output_video_path):
    # Load audio
    voice = AudioFileClip(voiceover_path)
    music = None
    if os.path.exists(music_path):
        music = AudioFileClip(music_path).volumex(0.2)

    # Background media
    total_duration = sum(d for _, d in script_lines)
    background = load_media_clips(stock_clips, total_duration, OUTPUT_SIZE)

    # Streaming text overlays
    txt_clips = []
    cum_time = 0
    for (text, dur) in script_lines:
        txt = streaming_text(text, dur, OUTPUT_SIZE, fontsize=70, color='white', stroke_color='black', stroke_width=3)
        txt = txt.set_position(('center', OUTPUT_SIZE[1]*0.7)).set_start(cum_time)
        txt_clips.append(txt)
        cum_time += dur

    # Outro branding
    outro_bg = ColorClip(size=OUTPUT_SIZE, color=(0,0,0), duration=3)
    outro_text = (TextClip("by Haycoder\n@haycoder", fontsize=70, color="white", font="Arial-Bold")
                  .set_duration(3)
                  .set_position("center"))
    outro = CompositeVideoClip([outro_bg, outro_text])

    # Assemble
    full_video = concatenate_videoclips([CompositeVideoClip([background] + txt_clips), outro], method="compose").set_fps(FPS)

    # Audio mix
    audio_clips = [voice.set_start(0)]
    if music: audio_clips.append(music.set_start(0))
    full_video = full_video.set_audio(CompositeAudioClip(audio_clips))

    # Export
    full_video.write_videofile(output_video_path, codec='libx264', audio_codec='aac', fps=FPS)
    print(f"✅ Reel video saved to {output_video_path}")

# === Runner ===
def main():
    full_text = build_full_script(SCRIPT_LINES)
    asyncio.run(make_voiceover(full_text, VOICE, VOICEOVER_PATH))
    make_reel(VOICEOVER_PATH, MUSIC_PATH, STOCK_CLIPS, SCRIPT_LINES, OUTPUT_VIDEO)

if __name__ == "__main__":
    main()
