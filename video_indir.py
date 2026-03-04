# -*- coding: utf-8 -*-
import os, subprocess, sys

VIDEOLAR = {
    "vlog_1": "c5KNa2YomBY",
    "vlog_2": "Psnbu6F81R0",
    "vlog_3": "Ua8STve39Bs",
}

hedef = os.path.join(os.getcwd(), "vlog_video")
if not os.path.exists(hedef):
    os.makedirs(hedef)

try:
    subprocess.run(["yt-dlp", "--version"], capture_output=True, check=True)
except FileNotFoundError:
    subprocess.run([sys.executable, "-m", "pip", "install", "yt-dlp"], check=True)

print("=" * 55)
print("  MANIFEST SES INDIRICI (sadece audio, cok daha hizli!)")
print("=" * 55)

for isim, vid in VIDEOLAR.items():
    out = os.path.join(hedef, isim + ".wav")
    url = "https://www.youtube.com/watch?v=" + vid
    if os.path.exists(out):
        mb = os.path.getsize(out)/1024/1024
        print(f"[ATLA] {isim}.wav zaten var ({mb:.1f} MB)")
        continue
    print(f"[INDIRILIYOR] {isim} - {url}")
    r = subprocess.run([
        "yt-dlp",
        "-f", "bestaudio",
        "--extract-audio",
        "--audio-format", "wav",
        "--audio-quality", "0",
        "-o", out,
        url
    ])
    if r.returncode == 0:
        mb = os.path.getsize(out)/1024/1024
        print(f"[OK] {isim}.wav - {mb:.1f} MB")
    else:
        print(f"[HATA] {isim} indirilemedi!")

print()
print("Bitti! Simdi demucs pipeline calistir.")
