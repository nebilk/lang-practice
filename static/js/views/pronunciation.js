import {
  api, icon, toast, escapeHtml, relativeTime, scoreClass, scoreColor,
} from "../core.js";
import { WavRecorder, blobToBase64 } from "../lib/audio.js";

const SENTENCES = [
  "I think this is the right thing to do.",
  "The weather in the north gets worse this winter.",
  "She sells sea shells by the seashore.",
  "Peter picked a peck of pickled peppers.",
  "Rory ran around the river rapidly.",
  "We want a very vivid version of the view.",
  "Three thin thieves thought they threw these things.",
  "The value of the voice vote was very visible.",
  "How much wood would a woodchuck chuck?",
  "Betty bought a bit of better butter.",
  "The lazy lion lied, then liked the light.",
  "His advice was nice but not precise.",
  "Walk along the wall and watch the whale.",
  "Could you count the candles on the couch?",
  "The angry apple was wrapped and trapped.",
  "The cat sat on the mat.",
  "I like to read books.",
  "She goes to work every day.",
  "My name is John Brown.",
  "This is my favorite song.",
  "The sun is very bright.",
  "We eat dinner at seven.",
  "He plays football on weekends.",
  "They live in a small house.",
  "Please open the window.",
  "Can you help me, please?",
  "I need a cup of coffee.",
  "Where is the nearest bank?",
  "The train leaves at nine.",
  "She bought a new dress.",
  "My father works in a hospital.",
  "The children are playing outside.",
  "I watched a movie last night.",
  "We are going to the market.",
  "Have you seen my keys?",
  "The soup is very hot.",
  "He can speak three languages.",
  "She sings very well.",
  "I cannot find my glasses.",
  "The dog is barking loudly.",
  "Winter is colder than summer.",
  "My brother drives too fast.",
  "This restaurant has great food.",
  "I usually wake up early.",
  "The sky is clear tonight.",
  "She read a story to the kids.",
  "Let's take a walk in the park.",
  "He forgot his umbrella again.",
  "I will call you tomorrow.",
  "The road is crowded today.",
  "My favorite color is blue.",
  "They are building a new school.",
  "Please turn off the lights.",
  "I have a lot of homework.",
  "The baby is sleeping now.",
  "We visited our grandmother yesterday.",
  "He wants to become a doctor.",
  "The office opens at eight.",
  "I bought some apples and oranges.",
  "She loves to paint pictures.",
  "My phone battery is low.",
  "The meeting lasted two hours.",
  "He runs five kilometers every morning.",
  "I forgot to send the email.",
  "The coffee is too strong.",
  "We had pizza for lunch.",
  "She wrote a letter to her friend.",
  "The car is parked outside.",
  "I am learning Spanish now.",
  "He fixed the broken chair.",
  "The library is very quiet.",
  "My shoes are really comfortable.",
  "We watched the news tonight.",
  "She has a beautiful voice.",
  "I finished my work early.",
  "The water is too cold.",
  "He plays the guitar well.",
  "I will meet you at the station.",
  "The flowers smell wonderful.",
  "My computer is not working.",
  "She forgot her appointment today.",
  "We celebrated his birthday.",
  "The traffic was terrible this morning.",
  "I always brush my teeth twice.",
  "He gave me a useful tip.",
  "The room looks very tidy.",
  "She is interested in history.",
  "I feel a little tired today.",
  "The birds sing in the morning.",
  "My sister studies at university.",
  "We should leave soon.",
  "The elevator is broken.",
  "He works very hard every day.",
  "I want to travel abroad.",
  "The sweater is too small for me.",
  "She speaks very quickly.",
  "They played cards all night.",
  "I need to buy some stamps.",
  "The kitchen smells like garlic.",
  "He is afraid of spiders.",
  "We laughed at the joke.",
  "My house is near the river.",
  "She picked a bunch of flowers.",
  "I drink water before meals.",
  "The exam was easier than I expected.",
];

const RING_C = 2 * Math.PI * 56;

let root = null;
let S = null;

export function mount(el) {
  root = el;
  S = {
    target: "I think this is the right thing.",
    model: "small",
    voice: "af_bella",
    recorder: new WavRecorder(),
    recording: false,
    userUrl: null,
    result: null,
    audio: null,
    raf: null,
    hearData: [],
    hearSpans: [],
  };
  root.innerHTML = template();
  cache();
  bind();
  resetResults();
}

export async function show() {
  await loadRecent();
  await loadPreferences();
}

export function hide() {
  if (!S) return;
  stopHearHighlight();
  try { S.audio.pause(); } catch (_) { /* noop */ }
  if (S.recorder.recording) {
    S.recorder.cancel();
    S.recording = false;
    setRecUI(false);
  }
}

function template() {
  return `
  <div class="page-head">
    <div>
      <div class="eyebrow">${icon("target")} Telaffuz</div>
      <h1>Telaffuz testi</h1>
      <p class="sub">Hedef cümleyi oku. Kaydın hem kelime hem fonem düzeyinde karşılaştırılır.</p>
    </div>
    <div class="head-actions">
      <button class="btn ghost" id="prRandom">${icon("refresh")} Rastgele cümle</button>
      <button class="btn soft" id="prListen">${icon("play")} Referansı dinle</button>
    </div>
  </div>

  <div class="pron-layout">
    <section class="card pron-main">
      <label class="field"><span>Hedef cümle</span>
        <textarea id="prTarget" class="pron-target" spellcheck="false">${escapeHtml(S.target)}</textarea>
      </label>

      <div class="pron-actions">
        <label class="field" style="min-width:190px"><span>STT modeli</span>
          <select id="prModel">
            <option value="small">small · hızlı</option>
            <option value="base">base · en hızlı</option>
            <option value="medium">medium</option>
            <option value="large-v3-turbo">large-v3-turbo · önerilen</option>
            <option value="large-v3">large-v3 · en doğru</option>
          </select>
        </label>
        <label class="field" style="min-width:160px"><span>Ses</span>
          <select id="prVoice">
            <option value="af_bella">Bella · kadın, açık</option>
            <option value="af_heart">Heart · kadın, samimi</option>
            <option value="af_sarah">Sarah · kadın, net</option>
            <option value="af_nicole">Nicole · kadın, sıcak</option>
            <option value="af_michael">Michael · erkek</option>
            <option value="af_alloy">Alloy · erkek</option>
          </select>
        </label>
        <div class="spacer"></div>
        <button class="btn rec-btn" id="prRec">${icon("mic")} Kaydet</button>
      </div>
      <div class="pron-status" id="prStatus"></div>

      <div class="results" id="prResults">
        <div class="score-hero">
          <svg class="score-ring" viewBox="0 0 132 132">
            <circle class="ring-bg" cx="66" cy="66" r="56"></circle>
            <circle class="ring-fg" id="prRing" cx="66" cy="66" r="56" stroke-dasharray="${RING_C}" stroke-dashoffset="${RING_C}"></circle>
          </svg>
          <div class="score-meta">
            <div class="score-num" id="prScore">0<small>/100</small></div>
            <div class="score-verdict" id="prVerdict"></div>
            <div class="score-sub" id="prScoreSub"></div>
            <div class="score-stats">
              <div>Doğru kelime<b id="prOkWords">0</b></div>
              <div>Hatalı<b id="prBadWords">0</b></div>
              <div>Fonem<b id="prOkPhones">0</b></div>
            </div>
          </div>
        </div>

        <h4>Duyulan</h4>
        <div class="heard-line" id="prHeard"></div>

        <h4>Senin konuşman <button class="btn ghost sm" id="prPlayRec" disabled>${icon("play")} Sesimi dinle</button></h4>
        <div class="tokens" id="prHeardWords"></div>

        <h4>Hedef kelimeler <span style="text-transform:none;letter-spacing:0;color:var(--muted);font-weight:500">yeşil doğru · sarı ses farkı · kırmızı yanlış · turuncu eksik</span></h4>
        <div class="tokens" id="prWords"></div>

        <h4>Fonemler</h4>
        <div class="tokens" id="prPhones"></div>
      </div>
    </section>

    <aside class="card pron-side">
      <h3>Son denemeler</h3>
      <p class="sub">Skorlar otomatik kaydedilir.</p>
      <div id="prRecent"><div class="empty">Yükleniyor…</div></div>
      <div class="tip-box">
        <b>İpucu:</b> Referansı dinle, ardından yavaş ve net konuş. Fonem modeli ilk testte yüklenirken birkaç saniye bekleyebilirsin.
      </div>
    </aside>
  </div>
  <audio id="prAudio"></audio>
  `;
}

function cache() {
  S.audio = document.getElementById("prAudio");
  S.el = {
    target: document.getElementById("prTarget"),
    model: document.getElementById("prModel"),
    voice: document.getElementById("prVoice"),
    rec: document.getElementById("prRec"),
    status: document.getElementById("prStatus"),
    results: document.getElementById("prResults"),
    ring: document.getElementById("prRing"),
    score: document.getElementById("prScore"),
    verdict: document.getElementById("prVerdict"),
    scoreSub: document.getElementById("prScoreSub"),
    okWords: document.getElementById("prOkWords"),
    badWords: document.getElementById("prBadWords"),
    okPhones: document.getElementById("prOkPhones"),
    heard: document.getElementById("prHeard"),
    heardWords: document.getElementById("prHeardWords"),
    words: document.getElementById("prWords"),
    phones: document.getElementById("prPhones"),
    playRec: document.getElementById("prPlayRec"),
    recent: document.getElementById("prRecent"),
  };
}

function bind() {
  document.getElementById("prRandom").addEventListener("click", () => {
    const current = S.el.target.value.trim();
    const list = SENTENCES.filter((s) => s !== current);
    S.el.target.value = list[Math.floor(Math.random() * list.length)];
    resetResults();
    S.el.status.textContent = "";
  });

  document.getElementById("prListen").addEventListener("click", listenReference);

  S.el.model.addEventListener("change", () => {
    S.model = S.el.model.value;
    setPreference("model", S.model);
  });

  S.el.voice.addEventListener("change", () => {
    S.voice = S.el.voice.value;
    setPreference("voice", S.voice);
  });

  S.el.rec.addEventListener("click", toggleRecord);
  S.el.playRec.addEventListener("click", playRecording);

  S.audio.addEventListener("ended", stopHearHighlight);
}

async function loadPreferences() {
  try {
    const prefs = await api.get("/api/preferences");
    if (prefs.model && S.el.model) {
      S.model = prefs.model;
      S.el.model.value = prefs.model;
    }
    if (prefs.voice && S.el.voice) {
      S.voice = prefs.voice;
      S.el.voice.value = prefs.voice;
    }
  } catch (_) {
    // preferences isteği başarısız olsa da sayfayı çalışmaya devam et
  }
}

async function setPreference(key, value) {
  try {
    await api.post("/api/preferences", { key, value });
  } catch (_) {
    // silent
  }
}

function resetResults() {
  S.el.results.classList.remove("show");
  S.el.playRec.disabled = !S.userUrl;
  S.el.ring.style.strokeDashoffset = RING_C;
  S.el.ring.style.stroke = "var(--accent)";
}

async function listenReference() {
  const text = S.el.target.value.trim();
  if (!text) return;
  const btn = document.getElementById("prListen");
  btn.disabled = true;
  S.el.status.textContent = "Referans üretiliyor…";
  try {
    const data = await api.post("/speak", { text, lang: "en", voice: S.voice || "af_heart" });
    stopHearHighlight();
    S.audio.src = "data:audio/wav;base64," + data.audio;
    await S.audio.play().catch(() => {});
    S.el.status.textContent = "Referans çalınıyor.";
  } catch (err) {
    toast(err.message, "error");
    S.el.status.textContent = "";
  } finally {
    btn.disabled = false;
  }
}

function setRecUI(recording) {
  S.recording = recording;
  S.el.rec.classList.toggle("recording", recording);
  S.el.rec.innerHTML = recording ? `${icon("stop")} Bitir` : `${icon("mic")} Kaydet`;
}

async function toggleRecord() {
  if (!S.recording) {
    try {
      await S.recorder.start();
      setRecUI(true);
      S.el.status.textContent = "Kaydediliyor… Bitirince analiz edilecek.";
    } catch (err) {
      toast("Mikrofon açılamadı: " + err.message, "error");
    }
    return;
  }
  const rec = S.recorder.stop();
  setRecUI(false);
  if (rec.duration < 0.35) {
    URL.revokeObjectURL(rec.url);
    toast("Kayıt çok kısa. Biraz daha uzun konuş.", "error");
    S.el.status.textContent = "";
    return;
  }
  S.el.rec.disabled = true;
  S.el.status.textContent = "Analiz ediliyor… (fonem modeli ilk seferde yüklenir)";
  try {
    if (S.userUrl) URL.revokeObjectURL(S.userUrl);
    S.userUrl = rec.url;
    S.el.playRec.disabled = false;
    const b64 = await blobToBase64(rec.blob);
    const data = await api.post("/pronounce", {
      audio: b64,
      target: S.el.target.value.trim(),
      model: S.el.model.value,
      compute_type: "int8",
    });
    S.result = data;
    renderResult(data);
    S.el.status.textContent = "";
    loadRecent();
  } catch (err) {
    toast(err.message, "error");
    S.el.status.textContent = "";
  } finally {
    S.el.rec.disabled = false;
  }
}

function playRecording() {
  if (!S.userUrl) return;
  stopHearHighlight();
  S.audio.src = S.userUrl;
  S.audio.play().catch(() => {});
  if (S.hearData.length) S.raf = requestAnimationFrame(tickHear);
}

function stopHearHighlight() {
  if (S.raf) cancelAnimationFrame(S.raf);
  S.raf = null;
  for (const s of S.hearSpans) s.classList.remove("active");
}

function tickHear() {
  const t = S.audio.currentTime;
  for (const s of S.hearSpans) s.classList.remove("active");
  for (let i = 0; i < S.hearData.length; i++) {
    if (t >= S.hearData[i].start && t < S.hearData[i].end) {
      S.hearSpans[i]?.classList.add("active");
      break;
    }
  }
  S.raf = requestAnimationFrame(tickHear);
}

function tok(parent, cls, main, heard) {
  const d = document.createElement("span");
  d.className = "tok " + cls;
  d.textContent = main;
  if (heard) {
    const h = document.createElement("span");
    h.className = "heard";
    h.textContent = "→ " + heard;
    d.appendChild(h);
  }
  parent.appendChild(d);
  return d;
}

function addChips(d, chips) {
  if (!chips.length) return;
  const box = document.createElement("span");
  box.className = "chips";
  box.textContent = chips
    .map((p) => (p.status === "miss" ? p.phone + "→–" : p.phone + "→" + (p.heard || "–")))
    .join(", ");
  d.appendChild(box);
}

function norm(s) {
  return (s || "").toLowerCase().replace(/[^a-z0-9']/g, "");
}

function renderResult(data) {
  S.el.results.classList.add("show");
  const score = data.score || 0;
  S.el.score.innerHTML = `${score}<small>/100</small>`;
  S.el.score.style.color = scoreColor(score);
  S.el.ring.style.stroke = scoreColor(score);
  S.el.ring.style.strokeDashoffset = RING_C * (1 - score / 100);
  S.el.verdict.textContent = score >= 90 ? "Harika telaffuz!" : score >= 70 ? "İyi — biraz daha çalış." : "Tekrar denemeye değer.";
  S.el.scoreSub.textContent = data.heard ? "Kaydın çözümlendi." : "Ses anlaşılamadı.";
  S.el.heard.textContent = data.heard || "(anlaşılamadı)";

  const okWords = (data.words || []).filter((w) => w.status === "ok").length;
  const badWords = (data.words || []).filter((w) => w.status === "wrong" || w.status === "miss").length;
  const okPhones = (data.phones || []).filter((p) => p.status === "ok").length;
  S.el.okWords.textContent = okWords;
  S.el.badWords.textContent = badWords;
  S.el.okPhones.textContent = okPhones;

  S.hearData = data.heard_words || [];
  S.hearSpans = [];
  S.el.heardWords.innerHTML = "";
  for (const seg of S.hearData) {
    const d = document.createElement("span");
    let cls = seg.status === "ok" ? "ok" : "wrong";
    const wp = (data.word_phones || []).find((w) => norm(w.word) === norm(seg.text));
    if (cls === "ok" && wp && wp.phones.some((p) => p.status !== "ok")) cls = "close";
    d.className = "tok " + cls;
    d.textContent = seg.text;
    const bad = (data.words || []).find(
      (w) => (w.status === "wrong" || w.status === "miss") && norm(w.heard) === norm(seg.text)
    );
    if (bad) {
      d.title = "hedef: " + bad.word + (wp
        ? "  " + wp.phones.filter((p) => p.status !== "ok").map((p) => p.phone + "→" + (p.heard || "–")).join(", ")
        : "");
    }
    S.el.heardWords.appendChild(d);
    S.hearSpans.push(d);
  }

  S.el.words.innerHTML = "";
  let wpIdx = 0;
  for (const w of data.words || []) {
    if (w.status === "extra") { tok(S.el.words, "extra", w.heard, ""); continue; }
    const wp = (data.word_phones || [])[wpIdx];
    wpIdx++;
    const badPhones = (wp ? wp.phones : []).filter((p) => p.status !== "ok");
    if (w.status === "ok") {
      if (badPhones.length) addChips(tok(S.el.words, "close", w.word, ""), badPhones);
      else tok(S.el.words, "ok", w.word, "");
    } else if (w.status === "miss") {
      tok(S.el.words, "miss", w.word, "");
    } else {
      addChips(tok(S.el.words, "wrong", w.word, w.heard || ""), badPhones);
    }
  }

  S.el.phones.innerHTML = "";
  for (const p of data.phones || []) {
    if (p.status === "extra") tok(S.el.phones, "extra", p.heard, "");
    else if (p.status === "ok") tok(S.el.phones, "ok", p.phone, "");
    else tok(S.el.phones, p.status, p.phone, p.heard || "—");
  }
}

async function loadRecent() {
  try {
    const stats = await api.get("/api/stats");
    const list = stats.recent_pronunciations || [];
    if (!list.length) {
      S.el.recent.innerHTML = `<div class="empty">${icon("target")}<div style="font-weight:600;color:var(--text-2);margin-bottom:2px">Henüz deneme yok</div><div>İlk kaydını yaptığında burada görünecek.</div></div>`;
      return;
    }
    S.el.recent.innerHTML = `<div class="list">${list.map((p) => `
      <div class="list-row clickable" data-pr-target="${escapeHtml(p.target)}" tabindex="0" role="button" title="Bu cümleyi tekrar dene">
        <div class="list-main">
          <div class="list-title">${escapeHtml(p.target)}</div>
          <div class="list-sub">${relativeTime(p.created_at)}</div>
        </div>
        <div class="list-end"><span class="score-pill ${scoreClass(p.score)}">${p.score}</span></div>
      </div>`).join("")}</div>`;
    S.el.recent.querySelectorAll("[data-pr-target]").forEach((row) => {
      const use = () => {
        S.el.target.value = row.dataset.prTarget;
        resetResults();
        S.el.status.textContent = "Cümle seçildi. Kaydetmeye hazır.";
        S.el.target.focus();
      };
      row.addEventListener("click", use);
      row.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); use(); }
      });
    });
  } catch (err) {
    S.el.recent.innerHTML = `<div class="empty">Son denemeler yüklenemedi.</div>`;
  }
}
