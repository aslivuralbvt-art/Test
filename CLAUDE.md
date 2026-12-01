# YouTube Kanalı — Kalıcı Hafıza

Bu dosya her yeni Claude Code oturumunda otomatik okunur. Kanalla ilgili yeni bir karar, veri
ya da video eklendiğinde **bu dosyayı güncelle** (en alttaki "Video kayıtları" bölümüne satır ekle).

## Kanal
- **Konu:** Kadın sağlığı ve slow living — ilaçsız, şefkatli, "benimle birlikte yap" (follow-along) ev rutinleri.
- **Dil / kitle:** Türkçe, Türkiye. Ana kitle kadın 25–44, ikincil 45–54.
- **Seri:** "Doğal Ağrı Kesici" serisi (1: Regl ağrısı, 2: Baş ağrısı & migren — planlandı).
- **Üretim:** Sahneler Gemini ile 16:9, 10'ar saniyelik klipler olarak üretiliyor; kurgu bu repodaki
  `kurgu/build.py` (ffmpeg) ile yapılıyor.

## Görsel kimlik (her videoda aynı kalmalı)
- **Karakter:** 30'lu yaşlarında kadın (kullanıcının isteği — yaşı 40'a çıkarma; promptlarda "in her 30s"), gümüş-sarı saç alçak dağınık topuz, ince yuvarlak gözlük,
  doğal makyaj, sakin ve sıcak ifade.
- **Mekan:** Sıcak meşe, krem tekstil, terrakota/toprak vurgular, loş sarı abajur ışığı, mumlar.
- **Kıyafet:** Krem/beyaz + toprak tonları (vizon, sütlü kahve, camel), fitilli/pamuklu.
- **Video:** Fon müziği yok; karakterin sesi + oda sessizliği. Tüm kliplere hafif sıcak filtre (%15).
- **Ekran yazıları:** Inter Light, krem (#FFF8EE), sağ alt köşede "N. Adım: …"; sayaçlar sağ üstte.
- **Kapak:** Solda büyük krem harflerle "DOĞAL AĞRI KESİCİ", altında terrakota şerit içinde konu
  (ör. "Endorfin & Dopamin Rutini"). Kapaktaki an, videonun ilk 3 saniyesinde de görünmeli.

## Veriden öğrenilenler (uy!)
- **Video 1 izleyici tutma:** İlk 15 sn'de sert düşüş, 0:30'da %38; sonrasında eğri neredeyse düz
  (0:30'da kalanların ~3/4'ü sonuna kadar izliyor). → Sorun içerikte değil, **girişte**.
- **Kurallar:**
  1. Siyah ekrandan/kararmadan açılış YOK.
  2. İlk 0–3 sn: kapakla aynı an + hook yazısı ("2 dakika benimle kal, …"), altında konuşma sesi başlar (J-cut).
  3. İlk rutin adımı en geç 0:10'da başlasın. Yavaş/sessiz ritüel sahneleri (çay vb.) ortaya-sona, normal hızda.
  4. Follow-along bölümleri (esneme, nefes) klibi ileri-geri döngüyle uzatıp sayaçla ver — izleyici burada kalıyor.
  - Konuşan klip ileri-geri döngüyle UZATILMAZ (dudak oynar, ses yok — kullanıcı fark etti). Uzatma için konuşmasız klip kullan.

## Sağlık içeriği kuralları
- Tedavi iddiası yok: "iyileştirir/damarları açar/kan basıncını çeker" gibi ifadeler yerine
  "rahatlamaya / hafifletmeye yardımcı olur".
- Açıklamada her zaman doktor uyarısı. Reklamda (Google Ads) sağlık durumuna göre kitle hedefleme yapılamaz;
  yaşam tarzı ilgi alanlarıyla hedefle (yoga/meditasyon, wellness, slow living, ev dekoru, bitki çayı).
- Açıklamaya en fazla 15 hashtag; ilk 3'ü başlığın üstünde görünür.

## Repo düzeni
- `kurgu/build.py` — kurgu betiği. `python3 kurgu/build.py <klip_klasörü> cikti [v2]`
  (klip eşlemesi dosyadaki `SCENES` listesinde; yeni video için yeni liste/sıra eklenmeli).
- `cikti/` — final videolar, kapak, `youtube_aciklama.md` (başlık, açıklama, bölümler, etiketler).

## Video kayıtları
| # | Video | Süre | Durum / Veri |
|---|---|---|---|
| 1 | Regl Döneminde Doğal Ağrı Kesici: Endorfin ve Dopamin Yükselten Ev Rutini | 2:25 | Yayında. 1,6B izlenme, 24,1 saat izlenme süresi. Tutma: 0:30'da %38. |
| 1-v2 | Aynı video, yeni giriş kurgusu (`cikti/regl_agrisi_follow_along_v2_1080p.mp4`) | 2:15 | Hazır, yüklenmesi bekleniyor. |
| 2 | Baş Ağrısı ve Migren Ataklarını Hafifleten Doğal Rahatlama Rutini | ~2:40 hedef | Plan + 10 Gemini promptu hazır (`kanal/video2_bas_agrisi_plan.md`). Klipler bekleniyor. |
| 3 | Regl Öncesi Şişkinlik ve Halsizlik İçin 3 Dakikalık Enerji Rutini ("Doğal Enerji" serisi) | ~3:00 hedef | **Şimdilik iptal (askıda).** Gemini "gerçek kişi" gerekçesiyle üretimi reddetti (muhtemelen gerçek kişi referans fotoğrafı + bedene odaklı dar, ten rengi kıyafet). Sahne 1–2 klipleri `kanal/klipler/video3/`. Yeniden ele alınırsa: AI üretimi karakter referansı + kapalı kıyafet (bol krem üst + camel jogger) ya da kullanıcı kendisi çeker. |
| S | Shorts serisi (7 fikir: 3 hazır malzemeden, 4 yeni) | 20–40 sn | Fikirler hazır (`kanal/shorts_fikirleri.md`). Kullanıcı sabah Shorts üretimine odaklanacak. |
