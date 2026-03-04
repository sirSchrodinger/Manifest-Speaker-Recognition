# -*- coding: utf-8 -*-
import os
import json
import yt_dlp

# --- AYARLAR ---
ana_dizin = r"D:\alpereinstein\part of my life\university\lectures\department\26'\spring\ai_projects\manifest\manifest_ses"
video_url = "https://www.youtube.com/watch?v=c5KNa2YomBY" # Test için Vlog 1
video_id = "c5KNa2YomBY"

def gercek_kelimeleri_cikar(url, vid_id):
    print("📥 YouTube'un Gizli JSON3 (Gerçek Kelime Salisesi) Verisi İndiriliyor...")

    # yt-dlp ayarları: Sadece otomatik altyazıyı JSON3 formatında indir
    ydl_opts = {
        'skip_download': True, # Videoyu indirme, sadece altyazı
        'writeautomaticsub': True, # Otomatik oluşturulanı al
        'subtitleslangs': ['tr'],
        'subtitlesformat': 'json3', # Bize kelime kelime saliseleri veren özel format
        'outtmpl': os.path.join(ana_dizin, f'{vid_id}'), 
        'quiet': True,
        'no_warnings': True
    }

    try:
        # Veriyi indir
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        # yt-dlp dosyayı genelde id.tr.json3 olarak kaydeder
        json_yolu = os.path.join(ana_dizin, f"{vid_id}.tr.json3")
        txt_yolu = os.path.join(ana_dizin, f"{vid_id}_yutub_gercek_kelimeler.txt")

        if not os.path.exists(json_yolu):
            print("❌ JSON3 dosyası bulunamadı. Video otomatik altyazıya sahip olmayabilir.")
            return

        print("⚙️ JSON3 Cerrahi Çözümlemesi Yapılıyor...")

        with open(json_yolu, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # JSON3'ten kelime saliselerini ayıkla
        yazilan_kelime = 0
        with open(txt_yolu, 'w', encoding='utf-8') as f_out:
            f_out.write("GERÇEK_SALİSE\tKELİME\n")
            f_out.write("-" * 30 + "\n")

            for event in data.get('events', []):
                # O cümlenin başlangıç zamanı (milisaniye)
                t_start_ms = event.get('tStartMs', 0)

                # Cümlenin içindeki parçalar (segmentler)
                if 'segs' in event:
                    for seg in event['segs']:
                        kelime = seg.get('utf8', '').strip()
                        
                        # Boşlukları ve anlamsız sembolleri atla
                        if not kelime or kelime == '\n':
                            continue

                        # Bu kelimenin cümlenin başlangıcından kaç milisaniye sonra söylendiği
                        t_offset_ms = seg.get('tOffsetMs', 0)

                        # Kelimenin GERÇEK söylendiği saniye
                        gercek_baslangic = (t_start_ms + t_offset_ms) / 1000.0

                        f_out.write(f"{gercek_baslangic:.3f}\t{kelime}\n")
                        yazilan_kelime += 1

        print(f"✅ İŞLEM TAMAM! Toplam {yazilan_kelime} kelimenin gerçek salisesi çıkarıldı.")
        print(f"📂 Orijinal veriyi şuradan inceleyebilirsin: {txt_yolu}")

        # Çöplük olmaması için ham JSON3'ü silebiliriz
        os.remove(json_yolu)

    except Exception as e:
        print(f"❌ HATA OLUŞTU: {e}")

# Kodu Çalıştır
gercek_kelimeleri_cikar(video_url, video_id)