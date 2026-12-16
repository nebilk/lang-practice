# LinguaLab — Dil Pratiği Stüdyosu

Tek bir yerel uygulamada İngilizce konuşma pratiği, telaffuz testi, metin→ses ve ses stüdyosu.

## Özellikler

- **Hesaplar** — kullanıcı adı + şifre ile hızlı üyelik; herkes kendi geçmişini ve istatistiklerini görür.
- **Genel Bakış** — günlük seri, 14 günlük etkinlik grafiği, oturum geçmişi ve telaffuz skorları.
- **Diyalog** — 10 persona, 6 seviye, 12 Kokoro sesi (Ses Stüdyosu'ndan), canlı avatar + dudak senkronu, Whisper ile konuşma tanıma.
- **Telaffuz** — kaydını kelime ve fonem düzeyinde karşılaştırır, 100 üzerinden skor verir.
- **Metin → Ses** — Türkçe (EMA) ve İngilizce (Kokoro) seslendirme, Ses Stüdyosu (speech-service :7100) üzerinden; `SPEECH_SERVICE_URL` ile değişir, stüdyo kapalıysa /speak 503 döner, kelime kelime vurgulama.
- **Ses Stüdyosu** — VoiceStudio sesleri, model seçimi, ses kaydı ve klon profilleri.

Geçmiş ve istatistikler `data/lang-practice.db` (SQLite) içinde kullanıcı bazında tutulur.
Şifreler PBKDF2-SHA256 ile hash'lenir; oturumlar HttpOnly çerezle 30 gün sürer.

> Aynı ağdaki herkes `http://<bilgisayarın-ip>:8010/` adresinden kendi hesabını açabilir.
> Uygulama HTTP üzerinden çalışır; şifreler yalnızca güvendiğin yerel ağlarda kullanılmalı.

## Gereksinimler

- macOS (Apple Silicon önerilir) ve Python 3.10+
- Hikaye Stüdyosu (story-service, `:7300`, `STORY_SERVICE_URL`) — sohbet buradan gelir; Ollama modelini stüdyo yönetir
- Ses Stüdyosu (speech-service, `:7100`) — seslendirme
- VoiceStudio (yalnızca Ses Stüdyosu için, `:3900`)
- İlk çalıştırmada modeller indirilir (faster-whisper, wav2vec2); Kokoro/EMA artık Ses Stüdyosu'nda.

Python bağımlılıkları:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`lang-practice` kendi venv'ine sahip değilse `dev.sh` otomatik olarak
`../python-playground/.venv` içindeki Python'u kullanır.

## Çalıştırma

```bash
./dev.sh            # ollama + voicestudio + uygulama
./dev.sh status     # port durumu
./dev.sh logs app   # uygulama logu
./dev.sh down       # durdur
./dev.sh open       # tarayıcıda aç
```

Uygulama: **http://127.0.0.1:8010/**

Yalnızca uygulamayı çalıştırmak için:

```bash
python3 app.py          # varsayılan port 8010
PORT=8020 python3 app.py
```

Diğer ortam değişkenleri: `OLLAMA_URL`, `OLLAMA_MODEL`, `VOICESTUDIO_URL`,
`VOICESTUDIO_API_KEY`, `LANG_PRACTICE_DB`.

Servisleri atlamak için: `SKIP_OLLAMA=1 ./dev.sh`, `SKIP_VS=1 ./dev.sh`.

## API

| Yol | Açıklama |
| --- | --- |
| `GET /api/health` | Ollama / VoiceStudio durumu |
| `GET /api/stats` | Dashboard istatistikleri |
| `GET /api/history?limit=30` | Oturum ve telaffuz geçmişi |
| `GET /api/sessions/<id>` | Oturum mesajları |
| `POST /api/sessions` | Yeni diyalog oturumu |
| `POST /api/sessions/<id>/turns` | Mesaj kaydı |
| `POST /api/sessions/<id>/end` | Oturumu bitir |
| `DELETE /api/history` | Tüm geçmişi temizle |
| `POST /speak` | `{text, lang, voice}` → base64 WAV + kelime zamanları |
| `POST /transcribe` | base64 WAV → metin |
| `POST /chat` | Ollama sohbeti |
| `POST /pronounce` | Telaffuz analizi + otomatik kayıt |
| `/vs/*` | VoiceStudio proxy |
