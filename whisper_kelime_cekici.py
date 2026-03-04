# -*- coding: utf-8 -*-
import whisper
import os
import warnings
warnings.filterwarnings("ignore")

# --- AYARLAR ---
ana_dizin = r"D:\alpereinstein\part of my life\university\lectures\department\26'\spring\ai_projects\manifest\manifest_ses"
ses_klasoru = os.path.join(ana_dizin, "vlog_video") # Seslerin olduğu gerçek klasör

vloglar = [1, 2, 3]

def whisper_toplu_analiz():
    print("🤖 Whisper AI 'CPU' Modunda Yükleniyor... (Hafıza sorunu yaşanmayacak!)")
    model = whisper.load_model("small", device="cpu") 

    for i in vloglar:
        ses_dosyasi = os.path.join(ses_klasoru, f"vocals_vlog_{i}.wav")
        txt_yolu = os.path.join(ana_dizin, f"vlog{i}_whisper_kelimeler.txt")
        
        if not os.path.exists(ses_dosyasi):
            print(f"\n⚠️ DİKKAT: {ses_dosyasi} bulunamadı, atlanıyor...")
            continue
            
        print(f"\n🎧 VLOG {i} İŞLENİYOR... (Şimdi ekrandan canlı yayını izleyebilirsin!)")
        
        # İŞTE SİHİRLİ EKLENTİ: verbose=True
        sonuc = model.transcribe(
            ses_dosyasi, 
            language="tr", 
            word_timestamps=True, 
            fp16=False, 
            verbose=True  # Canlı ilerleme göstergesi!
        )

        print(f"\n✍️ Vlog {i} verileri dosyaya yazdırılıyor...")
        
        yazilan_kelime = 0
        with open(txt_yolu, "w", encoding="utf-8") as f:
            f.write("BASLANGIC\tBITIS\tKELIME\n")
            f.write("-" * 40 + "\n")
            
            for segment in sonuc.get("segments", []):
                for kelime_bilgisi in segment.get("words", []):
                    baslangic = kelime_bilgisi["start"]
                    bitis = kelime_bilgisi["end"]
                    kelime = kelime_bilgisi["word"].strip()
                    
                    if kelime:
                        f.write(f"{baslangic:.3f}\t{bitis:.3f}\t{kelime}\n")
                        yazilan_kelime += 1

        print(f"✅ VLOG {i} TAMAMLANDI! {yazilan_kelime} kelime milisaniyesiyle çıkarıldı.")
        print(f"📂 Kaydedildi -> {txt_yolu}")

    print("\n🎉 TÜM VLOGLAR İÇİN KELİME HARİTASI BAŞARIYLA OLUŞTURULDU!")

if __name__ == "__main__":
    whisper_toplu_analiz()