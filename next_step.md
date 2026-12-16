# Sıradaki adımlar: LinguaLab (lang-practice)

Durum: 2026-12-16. Python `http.server` (tek `app.py`, ~3500 satır) + vanilla JS, SQLite, kullanıcı adı/şifre hesapları, sürüm 1.2.0,
`main` dalı. Ses artık Ses Stüdyosu'ndan (speech-service); konuşma tanıma (Whisper), fonem (wav2vec2) ve sohbet (Ollama) hâlâ yerelde.
Çalışma ağacında commit edilmemiş: `data/` (veritabanı yedekleri) ve `gen_*_dialogues.py` betikleri.

## 1. Hemen
1. **`data/` içeriğini commit etme** (`*.db`, `*.yedek*` kullanıcı verisi). `.gitignore`a `data/` ekle; `gen_*_dialogues.py` ya commit
   edilsin ya `scripts/`a taşınsın.
2. `AGENTS.md` başka bir projeden (Vite/Supabase, `src/lib/changelog.ts`, `IMPLEMENTED.md`) kopya gibi görünüyor ve bu repoya uymuyor:
   bu proje için gerçek kurallarla yeniden yaz.
3. `/chat` hâlâ Ollama'yı doğrudan çağırıyor (`OLLAMA_URL`, `llama3.2:3b`). Hikaye Stüdyosu'na bir `dialogue_chat` görevi ekleyip
   buradan çağır; sonra `dev.sh`teki Ollama servis satırı ve `OLLAMA_*` ayarları kalkar.
4. Whisper/wav2vec2'yi de stüdyoya (Ses Stüdyosu STT) taşımak istersen önce speech-service'e bir STT ucu eklemek gerekir; şu an yok.
5. Playwright testi tek dosya (`daily-dialogues.spec.js`); `tests/test_speech_studio.py` stüdyo sesi için var. Ses, hesap, telaffuz, sohbet
   rotaları için API testleri ekle.

## 2. İyileştirme
- 8 Kokoro sesi stüdyoda yok (af_jessica, af_nova, af_river, af_sarah, am_echo, am_onyx, am_puck, am_santa): ya Ses Stüdyosu'na eklensin
  ya da arayüz 12 sesle kalsın (şu an 12).
- `app.py`yi modüllere böl (auth, içerik, ses, telaffuz, sohbet): tek dosya testi ve incelemeyi zorlaştırıyor.
- Telaffuz puanı için sabit test sesleri ve beklenen çıktılar (regresyon).
- Stüdyo kapalıyken arayüzde açık hata ve "yeniden dene" (şu an API 503 döner).

## 3. Public / yayın (web) için — şu an buna hazır DEĞİL
- **Ağ ve kimlik:** `HOST` varsayılanı `0.0.0.0`; yerel ağda herkese açık. Üretimde yalnız ters vekil (Caddy/Cloudflare Tunnel) arkasında,
  HTTPS, `Secure; HttpOnly; SameSite` çerez, CSRF koruması, giriş denemesi hız sınırı, parola politikası ve oturum sona erdirme.
  Kendi imzalı sertifikalar (`*.pem`) `.gitignore`da kalsın, asla paylaşma.
- **Maliyet/kötüye kullanım:** `/speak`, `/transcribe`, `/pronounce`, `/chat` ağır CPU/GPU kullanır: kullanıcı başına kota, kuyruk, istek boyutu sınırı.
- **Gizlilik:** ses kayıtları (telaffuz) kişisel veridir; saklama süresi, silme ve açık rıza metni. Gizlilik politikası ve KVKK/GDPR metni.
- **Lisans:** VoiceStudio **AGPL-3.0**; ona ağdan bağlanan bir hizmeti herkese açarsan ve onu değiştirdiysen kaynağı sunma yükümlülüğü doğar.
  Kokoro/EMA/Piper ses lisanslarını (özellikle ticari kullanım) Ses Stüdyosu'nun `commercial_use` bayrağıyla doğrula.
- İçerik: diyalog/cümle veri setlerinin kaynağı ve telifi (kendi ürettiklerin mi, dış kaynak mı) belgelensin.
- Mağazaya gidecekse (PWA/WebView): Apple 4.2 ve hesap silme (5.1.1(v)) şartları; mikrofon izni metni ve ses verisinin işlenmesi gizlilik etiketinde.

---

# Ajanlar için bulgular (2026-12-16): kod, tasarım, çizim

Etiketler: **[doğrulandı]** komut/ekran görüntüsüyle bu oturumda görüldü; **[incelenecek]** yapılandırma/kod sayımından çıkarım, önce doğrula, sonra düzelt.

## Kod / güvenlik
- **[doğrulandı]** `app.py` 3472 satır tek dosya; `static/css/styles.css` 2047 satır; `views/dialogue.js` 1434 satır. Modüllere böl (auth, content, speech, pronunciation, chat; css bileşen bazlı).
- **[doğrulandı]** `static/js` içinde 101 `innerHTML` ataması var, kaçış (`esc`/`escapeHtml`) çağrısı 59: her `innerHTML` şablonunda kullanıcı kaynaklı alanı (kullanıcı adı, sohbet metni, diyalog içeriği) gözle denetle; mümkünse `textContent`/DOM API'ye geç. Yanıtlarda CSP var (`script-src 'self' cdn.jsdelivr.net`): `'unsafe-inline'` olmadığından emin ol, CDN'i yerel dosyaya taşı ve SRI ekle.
- 5 geniş `except`; ses/telaffuz hataları kullanıcıya anlamlı mesajla dönsün.
- Sunucu TLS ile (mkcert `.pem`) çalışıyor, `HOST` 0.0.0.0: yerel kullanım dışında bu yapılandırma değişmeli (bkz. yukarıdaki bölüm 3).
## Tasarım
- **[doğrulandı]** Erişilebilirlik: `index.html`de 2, `core.js`de 1 `aria-*` kullanımı var; uygulama neredeyse tamamen div/düğme ile kurulu: düğmeler gerçek `<button>`, sekmeler `role=tab`, canlı bölgeler (`aria-live`) ve odak yönetimi ekle; klavye ile test et.
- **[incelenecek]** Mobil düzen, yazı boyutu %200, koyu/açık tema kontrastı, ses kaydı sırasında görsel geri bildirim (seviye çubuğu), ses yok/izin reddedildi durumları. Playwright ile ekran görüntüsü regresyon testi ekle.
- **[incelenecek]** Diyalog görünümü (1400+ satır) iç içe iş mantığı + DOM: bileşenlere ayır, durum yönetimini tek yerde topla.
