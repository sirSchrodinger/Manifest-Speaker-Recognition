# -*- coding: utf-8 -*-
import subprocess, sys

def pip(args, aciklama):
    print("aciklama")
    r = subprocess.run([sys.executable, "-m", "pip"] + args, capture_output=True, text=True)
    if r.stdout: print(r.stdout[-400:])
    return r.returncode

print("=" * 50)
print("  DEMUCS KALDIR / AUDIO-SEPARATOR KUR")
print("=" * 50)

for paket in ["demucs", "dora-search", "julius", "lameenc", "openunmix", "torchaudio"]:
    pip(["uninstall", "-y", paket], paket + " kaldiriliyor")

pip(["install", "audio-separator[cpu]"], "audio-separator kuruluyor (1-2 dk surebilir)")

r = subprocess.run([sys.executable, "-c", "import audio_separator; print(audio_separator.__version__)"], capture_output=True, text=True)
print("" + "=" * 50)
if r.returncode == 0:
    print("[OK] audio-separator " + r.stdout.strip() + " kuruldu!")
else:
    print("[HATA]")
    print(r.stderr[:400])
print("=" * 50)