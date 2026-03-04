# -*- coding: utf-8 -*-
import os, sys, shutil, tempfile, glob

# ffmpeg.exe wrapper olustur
try:
    import imageio_ffmpeg
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    tmp_dir = os.path.join(tempfile.gettempdir(), 'ffmpeg_wrapper')
    os.makedirs(tmp_dir, exist_ok=True)
    ffmpeg_copy = os.path.join(tmp_dir, 'ffmpeg.exe')
    if not os.path.exists(ffmpeg_copy):
        shutil.copy2(ffmpeg_exe, ffmpeg_copy)
    os.environ['PATH'] = tmp_dir + os.pathsep + os.environ['PATH']
    print('[OK] ffmpeg hazir')
except Exception as e:
    print('[HATA] pip install imageio[ffmpeg] calistir: ' + str(e))
    sys.exit(1)

from audio_separator.separator import Separator

VLOGLAR = ['vlog_1', 'vlog_2', 'vlog_3']
KLASOR = os.path.join(os.getcwd(), 'vlog_video')

# YENİ VE HIZLI MODEL (CPU'da bile çok hızlı çalışır)
MODEL_ADI = 'UVR-MDX-NET-Voc_FT.onnx' 

print('=' * 55)
print('  MANIFEST - ARKAPLAN SES TEMİZLEME (HIZLI MOD)')
print('  Model: ' + MODEL_ADI)
print('=' * 55)

separator = Separator(output_dir=KLASOR, output_format='WAV')
print("Model yükleniyor...")
separator.load_model(model_filename=MODEL_ADI)

for vlog in VLOGLAR:
    hedef = os.path.join(KLASOR, 'vocals_' + vlog + '.wav')
    
    if os.path.exists(hedef):
        print(f'[ATLA] vocals_{vlog}.wav zaten var')
        continue
        
    olasi_dosyalar = glob.glob(os.path.join(KLASOR, f"{vlog}.*"))
    
    if not olasi_dosyalar and os.path.exists(os.path.join(KLASOR, vlog)):
        olasi_dosyalar = [os.path.join(KLASOR, vlog)]
        
    if not olasi_dosyalar:
        print(f'[ATLA] {vlog} isimli hiçbir medya dosyası bulunamadı!')
        continue
        
    giris = olasi_dosyalar[0] 
    
    mb = round(os.path.getsize(giris) / 1024 / 1024, 1)
    print(f'\n[İŞLENİYOR] Bulunan dosya: {os.path.basename(giris)} ({mb} MB)')
    print('Bu işlem çok daha hızlı sürecek...')
    
    ciktilar = separator.separate(giris)
    
    for dosya_yolu in ciktilar:
        tam_yol = os.path.join(KLASOR, dosya_yolu) if not os.path.isabs(dosya_yolu) else dosya_yolu
        
        if 'Vocals' in tam_yol or 'vocals' in tam_yol:
            if os.path.exists(hedef):
                os.remove(hedef)
            os.rename(tam_yol, hedef)
            print(f'[OK] {vlog} için vokaller başarıyla ayrıldı!')
        else:
            try: os.remove(tam_yol)
            except: pass

print('\n' + '=' * 55)
print('TAMAMLANDI! Temiz vokal dosyaları hazır:')
for f in sorted(os.listdir(KLASOR)):
    if f.startswith('vocals_'):
        mb = round(os.path.getsize(os.path.join(KLASOR, f)) / 1024 / 1024, 1)
        print(f'  {f} -> {mb} MB')
print('=' * 55)