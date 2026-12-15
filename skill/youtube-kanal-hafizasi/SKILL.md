---
name: youtube-kanal-hafizasi
description: Kullanıcının Türkçe YouTube kanalının kalıcı hafızası — "Doğal Ağrı Kesici" serisi (kadın sağlığı, slow living, ilaçsız follow-along ev rutinleri), karakter/kıyafet/mekan stili, kapak şablonu, izleyici tutma verisinden çıkan kurgu kuralları, yayınlanan ve planlanan videolar, Gemini video promptları ve ffmpeg kurgu betiği. Kullanıcı YouTube, kanalım, videom, yeni video, sahne, klip, Gemini promptu, kurgu, kapak/thumbnail, başlık, açıklama, etiket/hashtag, izlenme, izleyici tutma, Analytics, Shorts, tanıtım/reklam, regl ağrısı videosu, baş ağrısı/migren videosu ya da "Doğal Ağrı Kesici" serisinden bahsettiğinde — açıkça kanal adını vermese bile — her zaman bu skill'i kullan. canliradyo/radyo paneli işleriyle ilgisi yoktur.
---

# YouTube Kanalı — Kalıcı Hafıza

Bu skill, kullanıcının kanalını yeni bir oturumda sıfırdan tanıtmak zorunda kalmaması için var.
Kanalla ilgili her işte önce buradaki kimliğe ve kurallara uy; kullanıcıya bunları yeniden sorma.
Kullanıcıyla Türkçe, samimi ve sade konuş (teknik jargondan kaçın).

## Kanal
- **Konu:** Kadın sağlığı ve slow living — ilaçsız, şefkatli, "benimle birlikte yap" (follow-along) ev rutinleri.
- **Dil / kitle:** Türkçe, Türkiye. Ana kitle kadın 25–44, ikincil 45–54.
- **Shorts:** Yüz yogası/masaj gibi kısa rutinler (Shorts 1: İnce çizgiler).
- **Seri:** "Doğal Ağrı Kesici" (1: Regl ağrısı — yayında, 2: Baş ağrısı & migren — planlandı).
- **Üretim akışı:** Kullanıcı sahneleri Gemini ile 16:9, 10'ar saniyelik klipler olarak üretir ve yükler →
  Claude kurguyu ffmpeg ile yapar (`scripts/build.py`), kapak + YouTube metni hazırlar.
- Kullanıcının YouTube hesabına doğrudan erişim yok; veriler ekran görüntüsüyle gelir.

## Görsel kimlik (her videoda aynı kalmalı — seri tutarlılığı izleyicinin kanalı tanımasını sağlar)
- **Karakter:** 40'larının başında kadın, gümüş-sarı saç alçak dağınık topuz, ince yuvarlak gözlük,
  doğal makyaj, sakin ve sıcak ifade.
- **Mekan:** Sıcak meşe, krem tekstil, terrakota/toprak vurgular, loş sarı abajur ışığı, mumlar.
- **Kıyafet:** Krem/beyaz + toprak tonları (vizon, sütlü kahve, camel), fitilli/pamuklu.
  Video 2 için: fitilli crop top + yüksek bel tayt takımı, üstüne krem hırka.
- **Ses:** Fon müziği yok; karakterin sesi + oda sessizliği. Loudness -16 LUFS.
- **Renk:** Tüm kliplere hafif sıcak filtre (~%15).
- **Ekran yazıları:** Inter Light, krem (#FFF8EE), sağ altta "N. Adım: …"; sayaçlar sağ üstte.
- **Kapak:** Solda büyük krem harflerle "DOĞAL AĞRI KESİCİ", altında terrakota (#C98B6B) şerit içinde konu
  (ör. "Endorfin & Dopamin Rutini"). Kapaktaki an videonun ilk 3 saniyesinde de görünmeli.

## Shorts formatı (kullanıcının onayladığı stil — sormadan uygula)
- Kaynak: Gemini dikey klipler (720×1280, 10 sn). Çıktı 1080×1920, sıcak filtre, -16 LUFS, müzik yok, sert kesme.
- **Altyazı = karaoke:** Montserrat ExtraBold, büyük harf (Türkçe i→İ), çerçevesiz/kutusuz; söylenmemiş kelime
  beyaz, söylendiği an altın sarısına (#FFCC33) döner. Ekranda 1–3 kelime (≤16 karakter), alt-orta (kazak hizası),
  arkada yalnızca yumuşak bulanık koyu gölge (krem kıyafet üstünde okunurluk için). Kelime açılışta hafif "pop".
- **Açılış başlığı:** İlk 2,6 sn üstte kapak yazısı — beyaz satır + altın büyük satır (ör. "İNCE ÇİZGİLERİ / ÜTÜLE!"),
  sonra kaybolur. Shorts akışında kapak görünmediği için bu hook şart.
- Kapak stili (Shorts): terrakota hap üst şerit, beyaz kalın başlık, altın vurgu kelime, koyu petrol alt şerit,
  sol altta "BEDENİNE YOLCULUK" logosu.
- Konuşmayı faster-whisper (medium, tr) ile kelime zamanlı yazıya dök; sırayı konuşmadan doğrula ("Önce/Şimdi/Son olarak").
  Yazımı kapağa uydur (ör. nazolabial). Önce kullanıcıdan onay al, sonra kurguya başla.
- Shorts başlığı ≤100 karakter, sonuna `#shorts` + 1 konu hashtag'i; kullanıcı başlığı hashtag'li, kopyalanabilir ister.
- Betik: `scripts/shorts_build.py` (font kurulumu betik başında açıklı).

## Gemini prompt kuralı
Her sahne promptunun başına aynı "ortak blok"u koy (karakter + kıyafet + mekan + 16:9, 10 sn, no on-screen
text, no music). Konuşma cümlesi 10 sn'ye sığmalı: en fazla ~18–20 Türkçe kelime. Örnek blok ve 10 sahne:
`references/video2_bas_agrisi_plan.md`.

## Veriden öğrenilenler — kurgu kuralları
Video 1 izleyici tutma: ilk 15 sn'de sert düşüş, 0:30'da %38; sonrası neredeyse düz (0:30'da kalanların
~3/4'ü sonuna kadar izliyor). Yani içerik çalışıyor, kayıp **girişte**. Bu yüzden:
1. Siyah ekrandan/kararmadan açılış yapma — ilk anı boşa harcar.
2. 0–3 sn: kapakla aynı an + hook yazısı ("2 dakika benimle kal, …"); altında giriş konuşması başlar (J-cut).
3. İlk rutin adımı en geç 0:10'da başlasın. Yavaş/sessiz ritüel sahneleri (çay vb.) ortaya-sona, normal hızda.
4. Follow-along bölümlerini (esneme, nefes, masaj) klibi ileri-geri döngüyle uzatıp sayaçla ver — izleyici burada kalıyor.
5. Sonda ~12 sn bulanık "İzlediğin için teşekkürler" bitiş kartı; alt yarı YouTube end-screen öğelerine boş.

## Sağlık içeriği ve reklam kuralları
- Tedavi iddiası kurma ("iyileştirir", "damarları açar", "kan basıncını aşağı çeker" yok) →
  "rahatlamaya / hafifletmeye yardımcı olur". YouTube'un tıbbi içerik politikası ve reklam onayı için önemli.
- Açıklamaya her zaman doktor uyarısı; baş ağrısı gibi konularda acil durum belirtilerini ekle.
- Google Ads'te sağlık durumuna göre kitle hedefleme yapılamaz; yaşam tarzı ilgi alanlarıyla hedefle
  (yoga/meditasyon, wellness, slow living, ev dekoru, bitki çayı), kadın 25–44(+45–54), Türkiye.
- Açıklamada en fazla 15 hashtag; ilk 3'ü başlığın üstünde görünür. Studio "Etiketler" kutusuna # konmaz.
- YouTube'da yayınlanmış videonun dosyası değiştirilemez: ya yeni video olarak yükle ya Studio Düzenleyici ile kırp.

## Kurgu betiği
`scripts/build.py` — ffmpeg ile kurgu (Inter fontu, sıcak filtre, adım etiketleri, sayaçlar, xfade, bitiş kartı,
1080p çıktı). `python3 build.py <klip_klasörü> <çıktı_klasörü> [v2]`. Klip eşlemesi `SCENES` listesinde
(yükleme dosya adı önekleri). Yeni video için sahne listesini, etiketleri ve sırayı o videoya göre uyarla.

## Video kayıtları
| # | Video | Süre | Durum / Veri |
|---|---|---|---|
| 1 | Regl Döneminde Doğal Ağrı Kesici: Endorfin ve Dopamin Yükselten Ev Rutini | 2:25 | Yayında. 1,6B izlenme, 24,1 saat izlenme süresi; tutma 0:30'da %38. Paket: `references/video1_youtube_paketi.md` |
| 1-v2 | Aynı video, yeni giriş kurgusu (teaser+hook, adımlar öne) | 2:15 | Hazır, yüklenmesi bekleniyor. |
| S1 | Shorts: İnce Çizgileri Ütüle — Alın & Nazolabial Rutini (botoks istemeyenlere yüz masajı) | 0:40 | Kurgu hazır (15.12.2026), yükleme bekleniyor. Paket: `references/shorts1_ince_cizgiler.md` |
| 2 | Baş Ağrısı ve Migren Ataklarını Hafifleten Doğal Rahatlama Rutini | ~2:40 hedef | Plan + 10 Gemini promptu hazır (`references/video2_bas_agrisi_plan.md`). Klipler bekleniyor. |

## Hafızayı güncel tutma
Yeni veri (izlenme, tutma grafiği), yeni video ya da kalıcı bir karar geldiğinde bu dosyayı (özellikle
"Video kayıtları" ve "Veriden öğrenilenler") güncelle, skill'i yeniden paketle ve kullanıcıya gönder;
kullanıcı "Save skill" ile kaydedince yeni oturumlar güncel hali görür. Kaydedilene kadar değişikliğin
kalıcı olmadığını söyle.
