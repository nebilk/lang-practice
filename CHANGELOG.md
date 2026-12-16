# Changelog

## [1.2.1] - 2026-12-16
### Iyilestirme
- Sohbet (/chat) artik Ollama'ya dogrudan degil, Hikaye Stüdyosu'na (story-service, `dialogue_chat`) gider; makine capindaki agir is kilidi korunur. Stüdyo kapaliysa acik bir 502 mesaji verir.
- Sol paneldeki baglanti gostergesi "Ollama" yerine "Hikaye" (Story Service) durumunu gosterir.

## [1.2.0] - 2026-12-16
### Iyilestirme
- Metin→Ses ve telaffuz referans sesi artik Ses Stüdyosu'ndan (speech-service) geliyor; uygulama icinde Kokoro/EMA yuklenmiyor. Stüdyo kapaliysa /speak ve /pronounce acik bir 503 hatasi verir.
- Ingilizce ses listesi Stüdyo'nun sundugu 12 Kokoro sesiyle sinirlandi.

## [1.1.2] - 2026-11-10

### Yeni Özellik
- A2 seviyesi diğer seviyelere esitlendi: her 8 senaryo icin 4 diyalog grubu x 8 cumle = 256 A2 cumle eklendi. Onceki 48 cumle (6 senaryo, tek grup) yerine tam kapsamli A2 icerigi mevcut.

## [1.1.1] - 2026-11-10

### Duzeltme
- A1 seviyesindeki diyaloglarda `en` (Ingilizce) sutununa Turkce metin girilmisse, Ingilizce metin ile degistirildi. Artik `en` sutunu Ingilizce orijinal, `tr` sutunu Turkce ceviri olarak dogru calisiyor.

## [1.1.0] - 2026-11-09

### Yeni Özellikler
- Günlük Diyaloglar görünümünde CEFR seviye seçimi eklendi (A1, A2, B1, B2, C1, C2)
- B1, B2, C1 ve C2 seviyeleri için her senaryoda 4 diyalog grubu × 8 cümle içerik eklendi
- Restoran ve Otel senaryoları tüm CEFR seviyelerinde eklendi
- Çoklu seviye seçimi: aynı anda birden fazla CEFR bandı seçilebiliyor
- İstemci tarafı sayfalama: tüm bloklar sunucudan alınır, seçilen sevilere göre filtrelenir ve istemci tarafı sayfalanır

### İyileştirmeler
- Veritabanı yeniden başlatıldığında özel diyalog verilerinin silinmesi engellendi (sadece sürüm değişikliğiğinde sıfırlanır)
