---
name: bedenine-yolculuk
description: Yoga duruşlarını ve egzersiz hareketlerini "Bedenine Yolculuk" formatında AI video promptuna çevirir — kamera bedenin içine girer, omurga/kas/eklemlerin çalışmasını saydam anatomik görselleştirmeyle gösterir. Kullanıcı bir hareket/duruş tarifi verip "bedenine yolculuk", "bedenine yolculuk formatında", "anatomik video promptu" dediğinde ya da yoga/egzersiz hareketini AI video promptuna çevirmek istediğinde kullan.
---

# Bedenine Yolculuk

Bir hareket tarifini (başlangıç, el yerleşimi, yükselme, çıkış vb.) 9:16, ~30 sn'lik,
çekim çekim AI video promptuna (Kling, Seedance, Runway, Higgsfield vb.) dönüştürür.
Konsept: gerçek beden → kamera cildin içine dalar → saydam, ışıldayan anatomi ile
hareketin içeriden etkisi → tekrar gerçek bedene dönüş.

## Varsayılanlar (kullanıcı aksini söylemedikçe)
- Platform: Reels/TikTok, 9:16, ~30 sn, 6–8 çekim, her çekim 4–6 sn
- Ton: sakin, bilgilendirici, nefes ritmine uyan
- Promptlar **İngilizce**, her çekimin altına tek satır *Türkçe açıklama*
- Seslendirme ve ekran yazısı **Türkçe**

## Sabit bloklar (her bölümde aynı kalır)

### Karakter kartı (tutarlılık için her çekimde aynen kullan)
```
CHARACTER: Lina, 30-year-old woman, athletic slim build, oval face, calm expression,
dark hair in a low bun, warm light skin, wearing a sage-green fitted yoga set,
barefoot, on a natural cork yoga mat
```
Kullanıcı farklı bir karakter tanımlarsa onu kullan ve seri boyunca koru.

### Görsel dil — [STYLE]
```
STYLE: cinematic medical visualization, semi-transparent glowing human body,
anatomically accurate skeleton and muscles, active muscles glow warm amber,
spine glows soft cyan, dark minimal studio background with subtle particles,
smooth slow motion, 4K, aspect ratio 9:16. No text, no watermark.
```
Renk kodu: aktif kas = amber, omurga/eklem = cyan, gerginlik = kırmızı → çözülünce mavi.

## Çekim yapısı

| # | Bölüm | İçerik |
|---|---|---|
| 1 | Giriş | Gerçekçi beden, başlangıç pozisyonu, yavaş push-in |
| 2 | Bedenin içine geçiş | Kamera cilde dalar, beden saydam anatomiye dönüşür (dinlenme hâli) |
| 3 | Yerleşim | El/ayak/eklem yerleşimi; ilgili eklemler hafifçe vurgulanır |
| 4 | Ana hareket | Nefesle birlikte hareket; çalışan kaslar amber yanar, omurga dalga gibi hareket eder (en uzun çekim, ~6 sn) |
| 5 | Etki bölgesi | Faydanın görüldüğü bölgeye yakın plan (ör. omuz/boyun gerginliği kırmızıdan maviye) |
| 6 | Kontrollü çıkış | Nefes verirken iniş; ışıklar söner, nötr pozisyon |
| 7 | Dönüş + dinlenme | Anatomi gerçek cilde döner; varsa telafi/dinlenme duruşu (ör. Balasana) |

Hareketin adım sayısına göre çekimleri birleştir/böl ama 2 (içeri giriş) ve 7 (geri dönüş) her zaman olsun.

### Çekim şablonu
```
SHOT [n] ([süre] s): [Lina (see character) / Anatomical view of Lina] [tek net eylem].
[Hangi kas/kemik/eklem nasıl ışıldıyor]. Camera: [tek kamera hareketi].
Motion: [hız ve nitelik, nefesle bağlantı]. [STYLE]
```
Kurallar: her çekimde tek ana eylem + tek kamera hareketi; 1. ve 7. çekim photorealistic
(STYLE bloğu yerine gerçekçi stil), aradakiler [STYLE].

## Çıktı biçimi (sırayla)
1. Başlık: `🧬 Bedenine Yolculuk: [Sanskritçe ad] ([Türkçe ad])`
2. Karakter kartı + STYLE bloğu (kod bloğunda)
3. Çekimler: her biri kod bloğunda + altında italik Türkçe açıklama
4. **Seslendirme ve ekran yazısı** tablosu: `Sn | Seslendirme | Ekran yazısı`
   - İlk satır hook: "[Duruş]ta bedeninin içinde neler oluyor?" tarzı; "Merhaba" ile başlama
   - Son satır CTA: "Kaydet, yarın tekrar dene." gibi tek net çağrı
5. 3 alternatif hook
6. Müzik önerisi (tarif et, şarkı adı uydurma)
7. Negatif prompt:
   ```
   blurry, distorted anatomy, extra limbs, extra fingers, hyperextended neck,
   shoulders raised to ears, text, watermark, low quality, gore, realistic organs
   ```
   (harekete özgü hatalı formu da ekle, ör. "knees locked", "lower back collapsed")
8. ⚠️ Hatırlatmalar:
   - Sağlık notu: ilgili kontrendikasyonlar (bel fıtığı, hamilelik, sakatlık vb.) + "uzmana danış"
   - Gerçekçi AI insan görüntüsü için "AI ile üretildi" etiketi
9. Sonraki adım (en fazla 2 satır): caption/hashtag veya serinin sonraki duruşu

## Sınırlar
- Fayda iddialarını kullanıcının verdiği metinle sınırlı tut; tıbbi vaat ekleme.
- Gerçek kişi/ünlü yüzü kullanma; kurgusal karakter.
- Anatomi doğru olsun: hareketi gerçekten çalıştıran kası göster (ör. Kobra'da erector spinae).
