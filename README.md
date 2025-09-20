# 🎬 Reel Generator

This project allows you to generate **animated reels** with:
- Streaming text captions  
- Background videos/images  
- Voiceover narration  
- A branded outro  

Perfect for **social media content** (Instagram, TikTok, YouTube Shorts, etc.).

---

## 🚀 Features
- ⌨️ Streaming text animation (**typing effect**).  
- 🎥 Supports both **videos and images** as background.  
- 🖼️ Automatic **Ken Burns zoom effect** for still images.  
- 🎙️ Male **voiceover narration** (with subtle background mix).  
- 🏷️ **Branded outro** (custom name / handle / logo).  

---

## ⚙️ Setup Guide

### **Step 1. Install ImageMagick**
1. Go to 👉 [ImageMagick Download](https://imagemagick.org/script/download.php#windows)  
2. Download **Q16 x64 dynamic binaries** (most compatible).  
3. During installation:  
   - ✅ Check **“Add to PATH”**  
   - ✅ Check **“Install legacy utilities (convert.exe)”**  

---

### **Step 2. Add Background Media**
- Download free stock **clips/images** from [Pexels](https://www.pexels.com) or any source.  
- Save them in the **project folder**.  
- Update the `STOCK_CLIPS` list in `reel.py` with your filenames:

```python
STOCK_CLIPS = [
    "abuja1.mp4",
    "abuja2.mp4",
    "market.jpg",
    "street.png"
]

### **Step 3. Install Dependencies**
1. Run the following in your project folder:

2. pip install -r requirements.txt

### **Step 4. Run the Script**
  Generate your reel with:
   - python reel.py
  The script will export a reel_output.mp4 file in the project folder.
