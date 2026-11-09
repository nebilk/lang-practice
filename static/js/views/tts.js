import { api, icon, toast, escapeHtml, FEMALE_VOICES, MALE_VOICES, voiceName } from "../core.js";

const SAMPLES = {
  tr: "Merhaba! Bu metin okunurken kelimeler ekranda tek tek vurgulanır. Türkçe seslendirme EMA Lightning ile yapılır.",
  en: "Hello! This text is highlighted word by word while it is being spoken. English speech is generated locally with Kokoro.",
};

let root = null;
let S = null;

export function mount(el) {
  root = el;
  S = {
    lang: "en",
    voice: "af_heart",
    speed: 1,
    words: [],
    spans: [],
    raf: null,
    audio: null,
  };
  root.innerHTML = template();
  cache();
  bind();
  applyLang("en", true);
}

export function show() {}

export function hide() {
  if (!S) return;
  stopTick();
  try { S.audio.pause(); } catch (_) { /* noop */ }
  document.getElementById("ttsWave")?.classList.remove("on");
}

function template() {
  return `
  <div class="page-head">
    <div>
      <div class="eyebrow">${icon("tts")} Metin → Ses</div>
      <h1>Metin → Ses</h1>
      <p class="sub">Türkçe ve İngilizce metni yerel modellerle seslendir. Kelimeler okunurken canlı vurgulanır.</p>
    </div>
    <div class="head-actions">
      <button class="btn ghost" id="ttsClear">${icon("trash")} Temizle</button>
    </div>
  </div>

  <div class="tts-layout">
    <section class="card tts-card">
      <div class="segmented" id="ttsLang" style="margin-bottom:16px">
        <button type="button" data-lang="en" class="active">English · Kokoro</button>
        <button type="button" data-lang="tr">Türkçe · EMA</button>
      </div>

      <label class="field"><span>Metin</span>
        <textarea id="ttsText" class="tts-text" spellcheck="false"></textarea>
      </label>

      <div class="tts-controls">
        <label class="field" id="ttsVoiceWrap"><span>Ses</span><select id="ttsVoice"></select></label>
        <label class="field grow"><span>Hız · <b id="ttsSpeedVal">1.0x</b></span>
          <input type="range" id="ttsSpeed" min="0.5" max="1.5" step="0.05" value="1">
        </label>
        <button class="btn lg" id="ttsGo">${icon("tts")} Seslendir</button>
      </div>
      <div class="tts-status" id="ttsStatus"></div>

      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:18px">
        <button class="btn ghost sm" data-sample="en">İngilizce örnek</button>
        <button class="btn ghost sm" data-sample="tr">Türkçe örnek</button>
        <button class="btn ghost sm" data-sample="en2">Telaffuz cümlesi</button>
      </div>
    </section>

    <section class="card reader">
      <div class="reader-head">
        <h3>Okuma</h3>
        <div class="wave" id="ttsWave">${Array.from({ length: 16 }).map(() => "<i></i>").join("")}</div>
      </div>
      <div class="display" id="ttsDisplay"><div class="placeholder">Metni yazıp “Seslendir”e bastığında kelimeler burada belirir ve sesle birlikte vurgulanır.</div></div>
    </section>
  </div>
  <audio id="ttsAudio"></audio>
  `;
}

function cache() {
  S.audio = document.getElementById("ttsAudio");
  S.el = {
    lang: document.getElementById("ttsLang"),
    text: document.getElementById("ttsText"),
    voiceWrap: document.getElementById("ttsVoiceWrap"),
    voice: document.getElementById("ttsVoice"),
    speed: document.getElementById("ttsSpeed"),
    speedVal: document.getElementById("ttsSpeedVal"),
    go: document.getElementById("ttsGo"),
    status: document.getElementById("ttsStatus"),
    display: document.getElementById("ttsDisplay"),
    wave: document.getElementById("ttsWave"),
  };
}

function populateVoices() {
  const group = (label, keys) => {
    const og = document.createElement("optgroup");
    og.label = label;
    keys.slice().sort((a, b) => voiceName(a).localeCompare(voiceName(b), "tr")).forEach((v) => {
      const o = document.createElement("option");
      o.value = v;
      o.textContent = voiceName(v);
      og.appendChild(o);
    });
    return og;
  };
  S.el.voice.append(group("Kadın", FEMALE_VOICES), group("Erkek", MALE_VOICES));
  S.el.voice.value = S.voice;
}

function bind() {
  populateVoices();

  S.el.lang.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-lang]");
    if (!btn) return;
    applyLang(btn.dataset.lang);
  });

  S.el.voice.addEventListener("change", () => { S.voice = S.el.voice.value; });

  S.el.speed.addEventListener("input", () => {
    const v = Math.round(Number(S.el.speed.value) * 100) / 100;
    S.speed = v;
    S.el.speedVal.textContent = `${v.toFixed(2).replace(/\.?0+$/, "")}x`;
    S.audio.playbackRate = v;
  });

  S.el.go.addEventListener("click", speak);
  document.getElementById("ttsClear").addEventListener("click", () => {
    S.el.text.value = "";
    S.el.status.textContent = "";
    S.el.display.innerHTML = `<div class="placeholder">Metni yazıp “Seslendir”e bastığında kelimeler burada belirir ve sesle birlikte vurgulanır.</div>`;
    stopTick();
    try { S.audio.pause(); } catch (_) { /* noop */ }
    S.el.wave.classList.remove("on");
  });

  root.querySelectorAll("[data-sample]").forEach((b) => {
    b.addEventListener("click", () => {
      const kind = b.dataset.sample;
      if (kind === "tr") {
        applyLang("tr");
        S.el.text.value = SAMPLES.tr;
      } else if (kind === "en2") {
        applyLang("en");
        S.el.text.value = "She sells sea shells by the seashore. Three thin thieves thought they threw these things.";
      } else {
        applyLang("en");
        S.el.text.value = SAMPLES.en;
      }
    });
  });

  S.audio.addEventListener("ended", () => {
    stopTick();
    clearActive();
    S.el.wave.classList.remove("on");
  });
}

function applyLang(lang, initial = false) {
  S.lang = lang;
  S.el.lang.querySelectorAll("[data-lang]").forEach((b) => {
    b.classList.toggle("active", b.dataset.lang === lang);
  });
  S.el.voiceWrap.style.display = lang === "en" ? "" : "none";
  if (!initial) {
    S.el.text.value = SAMPLES[lang];
    S.el.status.textContent = "";
    S.el.display.innerHTML = `<div class="placeholder">Metni yazıp “Seslendir”e bastığında kelimeler burada belirir ve sesle birlikte vurgulanır.</div>`;
    stopTick();
    try { S.audio.pause(); } catch (_) { /* noop */ }
    S.el.wave.classList.remove("on");
  }
  if (initial) S.el.text.value = SAMPLES[lang];
}

function stopTick() {
  if (S.raf) cancelAnimationFrame(S.raf);
  S.raf = null;
}

function clearActive() {
  for (const s of S.spans) s.classList.remove("active");
}

function buildDisplay(list) {
  S.el.display.innerHTML = "";
  S.spans = list.map((w) => {
    const span = document.createElement("span");
    span.className = "word";
    span.textContent = w.text;
    S.el.display.appendChild(span);
    S.el.display.appendChild(document.createTextNode(" "));
    return span;
  });
}

function tick() {
  const t = S.audio.currentTime;
  clearActive();
  for (let i = 0; i < S.words.length; i++) {
    if (t >= S.words[i].start && t < S.words[i].end) {
      S.spans[i]?.classList.add("active");
      break;
    }
  }
  S.raf = requestAnimationFrame(tick);
}

async function speak() {
  const text = S.el.text.value.trim();
  if (!text) {
    toast("Önce bir metin yaz.", "error");
    return;
  }
  S.el.go.disabled = true;
  S.el.status.textContent = "Ses üretiliyor… (ilk istekte model yüklenebilir)";
  stopTick();
  S.el.wave.classList.remove("on");
  try {
    const payload = { text, lang: S.lang };
    if (S.lang === "en") payload.voice = S.el.voice.value;
    const data = await api.post("/speak", payload);
    S.words = data.words || [];
    buildDisplay(S.words);
    S.audio.playbackRate = S.speed;
    S.audio.src = "data:audio/wav;base64," + data.audio;
    S.el.wave.classList.add("on");
    await S.audio.play().catch(() => {});
    S.el.status.textContent = `${data.duration.toFixed(1)} sn · ${S.lang === "tr" ? "EMA Lightning" : voiceName(S.el.voice.value) + " · Kokoro"}`;
    S.raf = requestAnimationFrame(tick);
  } catch (err) {
    toast(err.message, "error");
    S.el.status.textContent = "";
    S.el.wave.classList.remove("on");
  } finally {
    S.el.go.disabled = false;
  }
}
