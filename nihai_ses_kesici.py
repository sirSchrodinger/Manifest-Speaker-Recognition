# -*- coding: utf-8 -*-
import os
import re
import glob
from scipy.io import wavfile

# --- AYARLAR ---
ana_dizin = r"D:\alpereinstein\part of my life\university\lectures\department\26'\spring\ai_projects\manifest\manifest_ses"
ses_klasoru = os.path.join(ana_dizin, "vlog_video") # Demucs vokallerinin olduğu yer
rapor_klasoru = os.path.join(ana_dizin, "metin_verileri") # YENİ YOL: Grupladığımız klasör
hedef_klasor = os.path.join(ana_dizin, "girls")
vloglar = [1, 2, 3]

isim_haritasi = {
    "ZOK": "zoktay", "ESI": "esin", "LID": "lidya", 
    "HIL": "hilal", "SUE": "sueda", "MIN": "mina"
}

def klasorleri_hazirla():
    print("🧹 'girls' klasörü ve alt klasörleri hazırlanıyor...")
    if not os.path.exists(hedef_klasor):
        os.makedirs(hedef_klasor)
        
    for kiz in isim_haritasi.values():
        kiz_yolu = os.path.join(hedef_klasor, kiz)
        if not os.path.exists(kiz_yolu):
            os.makedirs(kiz_yolu)
        else:
            for f in glob.glob(os.path.join(kiz_yolu, "*.wav")):
                try: os.remove(f)
                except: pass
    print("✅ Hedef klasörler tertemiz!\n")

def sesleri_birlestir_ve_kes():
    toplam_kesilen = {kiz: 0 for kiz in isim_haritasi.values()}
    
    for v in vloglar:
        # ARTIK RAPORLARI YENİ KLASÖRDEN OKUYORUZ
        rapor_dosyasi = os.path.join(rapor_klasoru, f"vlog{v}_KUSURSUZ_kesim_raporu.txt")
        vokal_dosyasi = os.path.join(ses_klasoru, f"vocals_vlog_{v}.wav")
        
        if not os.path.exists(rapor_dosyasi) or not os.path.exists(vokal_dosyasi):
            print(f"⚠️ VLOG {v} için rapor veya ses dosyası eksik, atlanıyor...")
            continue
            
        print(f"✂️ VLOG {v} kesiliyor...")
        
        ham_bloklar = []
        with open(rapor_dosyasi, 'r', encoding='utf-8') as f:
            for satir in f:
                if '✅' not in satir: continue
                eslesme = re.search(r'\[([A-Z]{3})\]\t\[[\d.]+-[ \d.]+\]\t->\t\[([\d.]+)-([\d.]+)\]', satir)
                if eslesme:
                    kisi_kod, bas, bit = eslesme.groups()
                    if kisi_kod in isim_haritasi:
                        ham_bloklar.append({
                            'kisi': isim_haritasi[kisi_kod],
                            'bas': float(bas),
                            'bit': float(bit)
                        })
        
        ham_bloklar.sort(key=lambda x: x['bas'])
        
        # Art arda gelenleri birleştir
        birlesik_bloklar = []
        for blok in ham_bloklar:
            if not birlesik_bloklar:
                birlesik_bloklar.append(blok)
                continue
                
            onceki = birlesik_bloklar[-1]
            if onceki['kisi'] == blok['kisi'] and (blok['bas'] - onceki['bit']) <= 1.5:
                onceki['bit'] = max(onceki['bit'], blok['bit'])
            else:
                birlesik_bloklar.append(blok)
                
        # 2 Saniyenin altındaki kırpıntıları at
        final_bloklar = [b for b in birlesik_bloklar if (b['bit'] - b['bas']) >= 2.0]
        
        sr, veri = wavfile.read(vokal_dosyasi)
        
        for blok in final_bloklar:
            kisi = blok['kisi']
            bas_idx = int(blok['bas'] * sr)
            bit_idx = int(blok['bit'] * sr)
            
            if bit_idx <= len(veri):
                kesilen_ses = veri[bas_idx:bit_idx]
                dosya_adi = f"vlog{v}_{blok['bas']:.2f}_{blok['bit']:.2f}.wav"
                kiz_yolu = os.path.join(hedef_klasor, kisi)
                
                wavfile.write(os.path.join(kiz_yolu, dosya_adi), sr, kesilen_ses)
                toplam_kesilen[kisi] += 1
                
        print(f"  👉 Vlog {v} tamamlandı.")

    print("\n" + "="*40)
    print("🎉 BÜYÜK HASAT TAMAMLANDI! VERİ SETİ RAPORU:")
    print("="*40)
    toplam = 0
    for kiz, adet in toplam_kesilen.items():
        print(f"👧 {kiz.capitalize():<10} : {adet} adet uzun/kaliteli ses dosyası")
        toplam += adet
    print("-" * 40)
    print(f"🚀 TOPLAM KUSURSUZ DOSYA: {toplam}")

if __name__ == "__main__":
    klasorleri_hazirla()
    sesleri_birlestir_ve_kes()