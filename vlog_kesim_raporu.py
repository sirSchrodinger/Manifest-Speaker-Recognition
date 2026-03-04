# -*- coding: utf-8 -*-
import os
import re
import glob
import difflib

# --- AYARLAR ---
ana_dizin = r"D:\alpereinstein\part of my life\university\lectures\department\26'\spring\ai_projects\manifest\manifest_ses"
vloglar = [1, 2, 3]

def eski_raporlari_sil():
    print("🧹 Eski karmaşık rapor dosyaları siliniyor...")
    # Sadece rapor dosyalarını siler, gerçek verilerine (cumleler.txt vb.) dokunmaz.
    raporlar = glob.glob(os.path.join(ana_dizin, "*_kesim_raporu*.txt"))
    for r in raporlar:
        try:
            os.remove(r)
        except:
            pass
    print("✅ Temizlik tamam!\n")

def metin_temizle(metin):
    # Parantez içindeki dış sesleri veya notları yok et (Örn: "(Beni göremezsin)")
    metin = re.sub(r'\(.*?\)', '', metin)
    metin = re.sub(r'\[.*?\]', '', metin)
    # Noktalama işaretlerini sil ve küçük harfe çevir
    metin = metin.lower()
    kelimeler = re.sub(r'[^\w\s]', '', metin).split()
    return kelimeler

def simulasyon_v3_kusursuz():
    print("🔍 V3 KUSURSUZ HİZALAMA (SLIDING WINDOW) BAŞLIYOR...\n")
    
    for v in vloglar:
        cumle_dosyasi = os.path.join(ana_dizin, f"vlog{v}_cumleler.txt")
        whisper_dosyasi = os.path.join(ana_dizin, f"vlog{v}_whisper_kelimeler.txt")
        rapor_dosyasi = os.path.join(ana_dizin, f"vlog{v}_KUSURSUZ_kesim_raporu.txt")
        
        if not os.path.exists(cumle_dosyasi) or not os.path.exists(whisper_dosyasi):
            continue
            
        print(f"⚙️ VLOG {v} analiz ediliyor... (Bütün kombinasyonlar deneniyor)")
        
        # Whisper kelimelerini hafızaya al
        w_kelimeler = []
        with open(whisper_dosyasi, 'r', encoding='utf-8') as f_w:
            for satir in f_w.readlines()[2:]: 
                parcalar = satir.strip().split('\t')
                if len(parcalar) == 3:
                    temiz_k = metin_temizle(parcalar[2])
                    if temiz_k:
                        w_kelimeler.append({
                            'bas': float(parcalar[0]),
                            'bit': float(parcalar[1]),
                            'kelime': temiz_k[0]
                        })
                    
        basarili_kesim = 0
        toplam_cumle = 0
        
        with open(cumle_dosyasi, 'r', encoding='utf-8') as f_c, open(rapor_dosyasi, 'w', encoding='utf-8') as f_r:
            
            f_r.write("KİŞİ\tYT SÜRE\t\t\tWHISPER KESİN SÜRE\t\tDURUM\tMETİN\n")
            f_r.write("-" * 90 + "\n")
            
            for satir in f_c:
                eslesme = re.match(r'\[([\d.]+) - ([\d.]+)\] \[([^\]]+)\] : (.*)', satir)
                if not eslesme: continue
                
                yt_bas, yt_bit, kisi, orj_metin = eslesme.groups()
                yt_bas, yt_bit = float(yt_bas), float(yt_bit)
                
                if kisi == "BOS" or kisi == "None": continue
                
                hedef_kelimeler = metin_temizle(orj_metin)
                if len(hedef_kelimeler) < 2: continue # Tek kelimelik çok kısa bağlaçları eliyoruz
                toplam_cumle += 1
                
                hedef_metin = " ".join(hedef_kelimeler)
                
                # Arama aralığını iyice esnettik: YouTube süresinden 5 saniye öncesi ve 5 saniye sonrası!
                adaylar = [w for w in w_kelimeler if w['bas'] >= yt_bas - 5.0 and w['bit'] <= yt_bit + 5.0]
                
                en_iyi_skor = 0
                kesin_bas = None
                kesin_bit = None
                en_iyi_metin = ""
                
                # Cümlenin tüm olası alt kombinasyonlarını test et (Matematiksel Hizalama)
                for i in range(len(adaylar)):
                    for j in range(i, len(adaylar)):
                        alt_metin = " ".join([w['kelime'] for w in adaylar[i:j+1]])
                        
                        skor = difflib.SequenceMatcher(None, hedef_metin, alt_metin).ratio()
                        if skor > en_iyi_skor:
                            en_iyi_skor = skor
                            kesin_bas = adaylar[i]['bas']
                            kesin_bit = adaylar[j]['bit']
                            en_iyi_metin = alt_metin
                            
                # KABUL KRİTERLERİ:
                # 1. En az %50 benzerlik (Yarısı eşleşse yeterli)
                # 2. Ses parçasının en az 1.0 saniye olması (Yapay zekanın eğitilmesi için minimum kalite)
                if en_iyi_skor >= 0.50 and kesin_bas is not None and kesin_bit is not None and (kesin_bit - kesin_bas) >= 1.0:
                    f_r.write(f"[{kisi.upper()[:3]}]\t[{yt_bas:.3f}-{yt_bit:.3f}]\t->\t[{kesin_bas:.3f}-{kesin_bit:.3f}]\t\t✅\t{orj_metin[:40]}...\n")
                    basarili_kesim += 1
                else:
                    f_r.write(f"[{kisi.upper()[:3]}]\t[{yt_bas:.3f}-{yt_bit:.3f}]\t->\t[ ELENDİ/KISA/GÜRÜLTÜ ]\t❌\t{orj_metin[:40]}...\n")
                    
        basari_orani = int((basarili_kesim / toplam_cumle) * 100) if toplam_cumle > 0 else 0
        print(f"  👉 VLOG {v} BİTTİ: {toplam_cumle} cümlenin {basarili_kesim} adedi (%{basari_orani}) kusursuz kurtarıldı.")
        
    print("\n🎉 İŞLEM TAMAM! Yepyeni 'vlogX_KUSURSUZ_kesim_raporu.txt' dosyaların hazır.")

if __name__ == "__main__":
    eski_raporlari_sil()
    simulasyon_v3_kusursuz()