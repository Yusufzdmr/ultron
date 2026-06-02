<div align="center">

# 🤖 ULTRON — Sesli Yapay Zeka Asistanı

**Claude destekli, ses ile kontrol edilen masaüstü asistanı**

"ultron" de, konuş — Whisper ile metne çevrilir, Claude'a gider,
Edge TTS sesiyle yanıtlar **ve bilgisayarında gerçek işler yapar:**
uygulama açar, dosya okur/yazar, ses ayarlar, ekran görüntüsü alır, web'de arar.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Claude](https://img.shields.io/badge/LLM-Anthropic%20Claude-D97757)
![Whisper](https://img.shields.io/badge/STT-faster--whisper-444)
![Edge TTS](https://img.shields.io/badge/TTS-edge--tts-0078D4)
![FastAPI](https://img.shields.io/badge/Web-FastAPI-009688?logo=fastapi&logoColor=white)

</div>

---

## 📖 Genel Bakış

Ultron, Windows üzerinde çalışan, ses ile kontrol edilen bir kişisel yapay zeka asistanıdır. **Uyandırma kelimesi** (`ultron`) ile tetiklenir; konuşma yerel **Whisper** ile metne çevrilir (STT), **Anthropic Claude** modeline gönderilir, yanıt **Edge TTS** sinirsel sesleriyle seslendirilir. Sadece sohbet etmekle kalmaz — Claude'un **araç (tool) kullanımı** sayesinde bilgisayarda gerçek eylemler gerçekleştirir.

İki çalışma modu: tamamen terminal tabanlı ses döngüsü (`main.py`) ve gerçek zamanlı durumu/konuşmayı/araç çağrılarını gösteren bir **web kontrol paneli** (`web_main.py`).

## ✨ Yetenekler

| Beceri | Açıklama |
|---|---|
| 🗣️ **Sesli sohbet** | Uyandırma kelimesi + takip sorularıyla doğal konuşma |
| 🚀 **Uygulama açma** | Chrome, VS Code, Spotify, Notepad, Terminal… (takma adlı) |
| 📂 **Dosya işlemleri** | Dosya okuma / yazma / dizin listeleme |
| 🔊 **Sistem kontrolü** | Ses seviyesi ayarı, ekran kilitleme, ekran görüntüsü |
| 🌐 **Web araması** | Claude'un yerleşik aracıyla canlı haber/hava/fiyat sorgulama |
| 💻 **Kabuk komutu** | Onaylı Windows komutu çalıştırma |
| 🖥️ **Web paneli** | Animasyonlu "orb" arayüzü, canlı durum, ses değiştirme, manuel konuşturma |

## 🛠️ Teknolojiler

`Python` · `anthropic (Claude)` · `faster-whisper (STT)` · `edge-tts (TTS)` · `SpeechRecognition + pyaudio` · `pygame` · `pycaw (ses kontrolü)` · `pyautogui` · `FastAPI + uvicorn (web)` · `WebSocket`

---

## 🚀 Çalıştırma

### Gereksinimler
- Python 3.10+ (Windows)
- Anthropic API anahtarı

### Kurulum
```bash
pip install -r requirements.txt
```

### Yapılandırma
Proje kökünde `.env` oluştur (`.env.example`'a bak):
```
ANTHROPIC_API_KEY=sk-ant-api03-...
```
> Tek zorunlu anahtar Anthropic'tir. STT (Whisper) ve TTS (Edge) **yerel ve ücretsizdir**, web araması Claude'un yerleşik aracını kullanır — ek anahtar gerekmez.

Diğer ayarlar `config.py`'de: `MODEL`, `WHISPER_MODEL`, `WHISPER_LANGUAGE`, `TTS_VOICE`, `WAKE_WORD` vb.

### İki mod
```bash
python main.py        # Terminal/ses modu (mikrofon + hoparlör)
python web_main.py    # Web kontrol paneli → http://127.0.0.1:8765
```

---

## 🏛️ Mimari

```
ultron/
├── main.py          → CLI ses modu (giriş noktası)
├── web_main.py      → Web paneli modu (giriş noktası)
├── config.py        → ayarlar + .env yükleme
├── brain/           → Claude istemcisi, araç şemaları, araç-kullanım döngüsü, geçmiş
├── skills/          → somut yetenekler: apps · files · system · web
├── voice/           → listener (Whisper STT) · speaker (edge-tts TTS)
└── web/             → FastAPI sunucu + WebSocket + animasyonlu orb arayüzü
```

**Akış:** `voice (dinle/STT) → brain (Claude + araçlar) → skills (eylem) → voice (TTS/seslendir)`
Web modunda olaylar bir **EventBus** üzerinden WebSocket ile arayüze canlı aktarılır.

## 🔒 Güvenlik Notu

`run_shell_command` ve `write_file` araçları güçlüdür. Sistem promptu yıkıcı işlemler için onay sorma kuralı koyar, ancak teknik bir kum havuzu (sandbox) yoktur — kendi makinende, bilinçli kullan.

## 📄 Lisans

MIT — bkz. [LICENSE](LICENSE).

---

<div align="center">
<sub>STT: faster-whisper · LLM: Anthropic Claude · TTS: Microsoft Edge Neural Voices</sub>
</div>
