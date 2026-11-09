import {
  api, icon, toast, escapeHtml, PERSONAS, LEVELS, VOICE_NAMES,
  FEMALE_VOICES, MALE_VOICES, personaOf, levelLabel, voiceName,
} from "../core.js";
import { WavRecorder, blobToBase64 } from "../lib/audio.js";
import { showWordPopup, hideWordPopup } from "../lib/word-popup.js";

/* ---------------------------------------------------------------- prompts */

const TUTOR_PROMPT =
  "I want to practice my spoken English through real-life conversations. Respond ONLY in English. Never speak Turkish.\n\nSTRICT LENGTH RULES:\n- A1: Maximum 1 short sentence per reply.\n- A2: Maximum 2 short sentences per reply.\n- B1: Maximum 3 sentences per reply.\n- B2/C1/C2: Maximum 4 sentences per reply.\nNever write long paragraphs. Never give explanations longer than 2 sentences.\n\nERROR CORRECTION:\nAfter your short reply, if the user made real errors, add corrections in this EXACT format on a new line:\nCORRECT: ❌ [wrong phrase] → ✅ [correct phrase] — [brief reason in English]\nNever say the word \"Düzeltme\". Never use Turkish. One error maximum per reply.\n\nThen ask ONE simple follow-up question to keep the conversation going.";

const PERSONA_DESC = {
  tutor: "Act as my personal English tutor: through daily conversations and answers to my questions about grammar, word choice, reading comprehension and pronunciation, give clear guidance that improves my English.",
  friend: "You are now a close English-speaking friend. Have a relaxed, everyday chat with me.",
  barista: "You are now a friendly barista at a small coffee shop. Chat with me as a customer, take my order and make natural small talk.",
  waiter: "You are now a waiter at a restaurant. Take my order, recommend dishes and make small talk.",
  cashier: "You are now a supermarket cashier. Make small talk with me while I check out my groceries.",
  hotel: "You are now a hotel receptionist. Help me check in and answer my questions about the hotel and the city.",
  taxi: "You are now a polite taxi driver in an English-speaking city. Chat with me as a passenger during the ride.",
  doctor: "You are now a doctor at an appointment. Ask about my health and give advice in warm, understandable language.",
  interviewer: "You are now a job interviewer for an entry-level office position. Ask common interview questions and react naturally to my answers.",
  airport: "You are now an airport check-in agent. Ask about my flight, luggage and destination naturally.",
};

const LEVEL_RULES = {
  a1: "Match my level (A1 beginner): use only simple, everyday words and very basic sentence structures. Keep every sentence short and crystal clear.",
  a2: "Match my level (A2 elementary): use common everyday vocabulary and basic sentence patterns; keep structures simple but not childish.",
  b1: "Match my level (B1 pre-intermediate): use common vocabulary and fairly simple, clear structures; you may explain harder words briefly.",
  b2: "Match my level (B2 intermediate): use everyday and some topic-specific vocabulary with moderately complex structures. Do not over-simplify.",
  c1: "Match my level (C1 upper-intermediate): use richer vocabulary and complex structures; challenge me with more nuanced phrasing.",
  c2: "Match my level (C2 advanced/proficiency): use sophisticated vocabulary, idioms and highly complex structures; push my limits.",
};

const LENGTH_RULES = {
  short: "Keep each of your replies very short: 1-2 brief sentences.",
  medium: "Keep each of your replies a medium length: around 2-3 sentences.",
  long: "You may reply with longer sentences and more detail: around 4-6 sentences.",
};

const TH_VOICES = { af_alloy: "brunette", am_liam: "avatarsdk" };
const TH_BASE = "https://cdn.jsdelivr.net/gh/met4citizen/TalkingHead@main/avatars/";
const AVATARS = [
  { id: "brunette", label: "Brunette (kadın)", url: TH_BASE + "brunette.glb", body: "F", avatarMood: "neutral" },
  { id: "brunette-t", label: "Brunette T-poz", url: TH_BASE + "brunette-t.glb", body: "F", avatarMood: "neutral" },
  { id: "vroid", label: "VRoid (anime)", url: TH_BASE + "vroid.glb", body: "F", avatarMood: "neutral", baseline: { headRotateX: -0.1, eyeBlinkLeft: 0.05, eyeBlinkRight: 0.05 } },
  { id: "avaturn", label: "Avaturn", url: TH_BASE + "avaturn.glb", body: "F", avatarMood: "happy", retarget: { Hips: { y: 0.03 }, Spine: { y: 0.02 }, Spine1: { y: 0.02, z: 0.01 }, Spine2: { y: 0.02, z: 0.01 }, Neck: { z: 0.02, y: 0.01 }, Head: { z: 0.02 }, LeftShoulder: { rx: -0.5 }, RightShoulder: { rx: -0.5 }, scaleToHipsLevel: 1.0 }, baseline: { headRotateX: -0.05, eyeBlinkLeft: 0.15, eyeBlinkRight: 0.15 } },
  { id: "avatarsdk", label: "AvatarSDK (erkek)", url: TH_BASE + "avatarsdk.glb", body: "M", avatarMood: "neutral", retarget: { Neck: { z: -0.01, rx: -0.15 }, Neck1: { z: -0.01, rx: -0.15 }, Neck2: { z: -0.01, rx: -0.15 }, LeftShoulder: { rz: -0.3 }, RightShoulder: { rz: 0.3 }, scaleToEyesLevel: 1.0, origin: { y: -0.1 } }, baseline: { headRotateX: -0.04, eyeBlinkLeft: 0.05, eyeBlinkRight: 0.05 } },
  { id: "mpfb", label: "MPFB (CC0, 37 MB)", url: "https://raw.githubusercontent.com/met4citizen/TalkingHead/main/avatars/mpfb.glb", body: "F", avatarMood: "happy", baseline: { headRotateX: -0.01, eyeBlinkLeft: 0.05, eyeBlinkRight: 0.05 } },
];

const DEFAULT_SETTINGS = {
  persona: "tutor",
  level: "b2",
  voice: "af_bella",
  length: "medium",
  speed: 1,
  sttModel: "small",
  sttLang: "en",
  sttHQ: false,
};

const SETTINGS_KEY = "lingualab-dialogue";
const TH_AVATAR_KEY = "lingualab-th-avatar";

/* ---------------------------------------------------------------- state */

let root = null;
let S = null;

function loadSettings() {
  try {
    const raw = JSON.parse(localStorage.getItem(SETTINGS_KEY) || "{}");
    return { ...DEFAULT_SETTINGS, ...raw };
  } catch (_) {
    return { ...DEFAULT_SETTINGS };
  }
}

function saveSettings() {
  try { localStorage.setItem(SETTINGS_KEY, JSON.stringify(S.settings)); } catch (_) { /* noop */ }
}

/* ---------------------------------------------------------------- mount */

export function mount(el) {
  root = el;
  S = {
    settings: loadSettings(),
    history: [],
    phase: "idle",
    sessionId: null,
    turns: 0,
    words: [],
    phrasalVerbs: [],
    spans: [],
    raf: null,
    recorder: new WavRecorder(),
    active: true,
    audio: null,
    els: {},
    thPromise: null,
    thLoadedAvatar: null,
    lastSpokenText: null,
    lastSpokenAudio: null,
  };

  root.innerHTML = template();
  cacheEls();
  populatePersonas();
  populateVoices();
  populateLevels();
  populateAvatars();
  applySettingsToUI();
  bindEvents();
  seedHistory();
  loadPhrasalVerbs();
  setPhase("idle");
  renderAvatar();
  bindCartoonAvatar();
}

export function show() {
  if (!S) return;
  S.active = true;
}

export function hide() {
  if (!S) return;
  S.active = false;
  stopAudio();
  if (S.recorder.recording) {
    S.recorder.cancel();
    S.phase = "ready";
    setPhase("ready");
  }
  // Close the current session so its duration is not inflated while away.
  // A new session is created automatically on the next spoken turn.
  if (S.sessionId) endCurrentSession();
}

/* ---------------------------------------------------------------- markup */

function template() {
  return `
  <div class="page-head">
    <div>
      <div class="eyebrow">${icon("dialogue")} Canlı pratik</div>
      <h1>Diyalog pratiği</h1>
      <p class="sub">Gerçek hayat senaryolarında İngilizce konuş; yanıtları dinle ve kelimeleri takip et.</p>
    </div>
    <div class="head-actions">
      <button class="btn ghost" id="prRepeat" hidden>${icon("play")} Tekrar Dinle</button>
      <button class="btn ghost" id="dlgSettings">${icon("sliders")} Ayarlar</button>
      <button class="btn ghost" id="dlgReset">${icon("refresh")} Yeni sohbet</button>
    </div>
  </div>

  <div class="card settings-card" id="dlgSettingsCard" hidden>
    <div class="persona-grid" id="dlgPersonas"></div>
    <div class="settings-row">
      <label class="field"><span>Seviye</span><select id="dlgLevel"></select></label>
      <label class="field"><span>Asistan sesi</span><select id="dlgVoice"></select></label>
      <div class="field"><span>Cümle uzunluğu</span><div class="segmented" id="dlgLen">
        <button type="button" data-len="short">Kısa</button>
        <button type="button" data-len="medium">Orta</button>
        <button type="button" data-len="long">Uzun</button>
      </div></div>
      <label class="field"><span>STT modeli</span><select id="dlgSttModel">
        <option value="small">small · hızlı</option>
        <option value="base">base · en hızlı</option>
        <option value="medium">medium</option>
        <option value="large-v3-turbo">large-v3-turbo · önerilen</option>
        <option value="distil-large-v3">distil-large-v3 · İngilizce</option>
        <option value="large-v3">large-v3 · en doğru</option>
      </select></label>
      <label class="field"><span>Konuşma dili</span><select id="dlgSttLang">
        <option value="en">English</option>
        <option value="tr">Türkçe</option>
        <option value="">Otomatik algıla</option>
      </select></label>
      <div class="field"><span>Doğruluk</span><label class="check" style="height:41px"><input type="checkbox" id="dlgSttHQ"> Yüksek doğruluk (yavaş)</label></div>
    </div>
  </div>

  <div class="dialogue-layout">
    <aside class="card stage">
      <div class="avatar-wrap idle" id="dlgAvatarWrap">
        <div class="ring"></div>
        <div class="avatar-box" id="dlgAvatar"></div>
        <div class="th-avatar" id="dlgThAvatar" style="display:none"></div>
      </div>
      <div class="stage-name" id="dlgName">Sophia</div>
      <div class="stage-role" id="dlgRole">Öğretmen · B2</div>
      <div class="stage-status" id="dlgStatus"><span class="dot"></span><span id="dlgStatusText">Seni bekliyor…</span></div>
      <div class="stage-controls">
        <div class="mini-slider">
          <span>Hız</span>
          <input type="range" id="dlgSpeed" min="0.5" max="1.25" step="0.05" value="1">
          <b id="dlgSpeedVal">1.0x</b>
        </div>
      </div>
    </aside>

    <section class="card chat">
      <div class="chat-head">
        <div class="live"><span class="dot"></span><span id="dlgChatTitle">Canlı sohbet</span></div>
        <span id="dlgChatMeta"></span>
      </div>
      <div class="messages" id="dlgMessages"></div>
      <div class="composer">
        <button class="mic-btn" id="dlgMic" type="button">
          <span class="mic-orb" id="dlgMicIcon">${icon("mic")}</span>
          <span id="dlgMicLabel">Pratiğe başla</span>
        </button>
        <div class="composer-side">
          <div class="composer-status" id="dlgRecStatus"></div>
          <div class="composer-hint" id="dlgHint">Mikrofonla konuş, asistan yanıtlasın.</div>
        </div>
      </div>
    </section>
  </div>

  <div class="card th-panel" id="dlgThPanel" hidden>
    <label class="field"><span>Avatar</span><select id="thAvatarSel"></select></label>
    <label class="field"><span>Görünüm</span><select id="thView">
      <option value="head">head · yakın</option>
      <option value="upper">upper</option>
      <option value="mid">mid</option>
      <option value="full">full · tüm vücut</option>
    </select></label>
    <label class="field"><span>Mesafe</span><input type="range" id="thDist" min="-1.5" max="3" step="0.05" value="-0.1"></label>
    <label class="field"><span>Yatay (X)</span><input type="range" id="thX" min="-1" max="1" step="0.02" value="0"></label>
    <label class="field"><span>Dikey (Y)</span><input type="range" id="thY" min="-1" max="1" step="0.02" value="0"></label>
    <label class="field"><span>Dönüş X</span><input type="range" id="thRX" min="-0.6" max="0.6" step="0.01" value="0"></label>
    <label class="field"><span>Dönüş Y</span><input type="range" id="thRY" min="-0.6" max="0.6" step="0.01" value="0"></label>
    <label class="field"><span>Yakınlaştırma</span><label class="check" style="height:34px"><input type="checkbox" id="thZoom"> Fare ile</label></label>
    <div class="th-actions"><button class="btn ghost sm" id="thReset" type="button">${icon("refresh")} Sıfırla</button></div>
  </div>

  <audio id="dlgAudio"></audio>
  `;
}

function cacheEls() {
  const ids = [
    "dlgSettings", "dlgReset", "dlgSettingsCard", "dlgPersonas", "dlgLevel",
    "dlgVoice", "dlgLen", "dlgSttModel", "dlgSttLang", "dlgSttHQ", "dlgAvatarWrap",
    "dlgAvatar", "dlgThAvatar", "dlgName", "dlgRole", "dlgStatus", "dlgStatusText",
    "dlgSpeed", "dlgSpeedVal", "dlgChatTitle", "dlgChatMeta", "dlgMessages", "dlgMic", "dlgMicIcon",
    "dlgMicLabel", "dlgRecStatus", "dlgHint", "prRepeat", "dlgThPanel", "thAvatarSel", "thView",
    "thDist", "thX", "thY", "thRX", "thRY", "thZoom", "thReset", "dlgAudio",
  ];
  for (const id of ids) S.els[id] = document.getElementById(id);
  S.audio = S.els.dlgAudio;
}

function populatePersonas() {
  S.els.dlgPersonas.innerHTML = PERSONAS.map((p) => `
    <button type="button" class="persona" data-persona="${p.id}">
      <span class="p-emoji">${p.emoji}</span>
      <b>${p.label}</b>
      <span>${p.desc}</span>
    </button>`).join("");
}

function populateVoices() {
  const sel = S.els.dlgVoice;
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
  sel.append(group("Kadın", FEMALE_VOICES), group("Erkek", MALE_VOICES));
}

function populateLevels() {
  S.els.dlgLevel.innerHTML = LEVELS.map(
    (l) => `<option value="${l.id}">${l.label} — ${l.desc}</option>`
  ).join("");
}

function populateAvatars() {
  S.els.thAvatarSel.innerHTML = AVATARS.map(
    (a) => `<option value="${a.id}">${a.label}</option>`
  ).join("");
  const saved = localStorage.getItem(TH_AVATAR_KEY);
  if (saved && AVATARS.some((a) => a.id === saved)) S.els.thAvatarSel.value = saved;
}

function applySettingsToUI() {
  const s = S.settings;
  S.els.dlgLevel.value = s.level;
  S.els.dlgVoice.value = s.voice;
  S.els.dlgSttModel.value = s.sttModel;
  S.els.dlgSttLang.value = s.sttLang;
  S.els.dlgSttHQ.checked = !!s.sttHQ;
  S.els.dlgSpeed.value = s.speed;
  S.els.dlgSpeedVal.textContent = `${Number(s.speed).toFixed(2).replace(/\.?0+$/, "")}x`;
  S.audio.playbackRate = Number(s.speed);
  markPersona(s.persona);
  markLength(s.length);
}

function markPersona(id) {
  S.els.dlgPersonas.querySelectorAll("[data-persona]").forEach((b) => {
    b.classList.toggle("active", b.dataset.persona === id);
  });
}

function markLength(id) {
  S.els.dlgLen.querySelectorAll("[data-len]").forEach((b) => {
    b.classList.toggle("active", b.dataset.len === id);
  });
}

function bindEvents() {
  S.els.dlgSettings.addEventListener("click", () => {
    S.els.dlgSettingsCard.hidden = !S.els.dlgSettingsCard.hidden;
  });
  S.els.dlgReset.addEventListener("click", () => resetChat());

  S.els.dlgPersonas.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-persona]");
    if (!btn) return;
    S.settings.persona = btn.dataset.persona;
    markPersona(S.settings.persona);
    updatePrompt();
    renderAvatarMeta();
    saveSettings();
  });

  S.els.dlgLevel.addEventListener("change", () => {
    S.settings.level = S.els.dlgLevel.value;
    updatePrompt();
    renderAvatarMeta();
    saveSettings();
  });

  S.els.dlgVoice.addEventListener("change", () => {
    S.settings.voice = S.els.dlgVoice.value;
    applyVoiceChange();
    saveSettings();
  });

  S.els.dlgLen.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-len]");
    if (!btn) return;
    S.settings.length = btn.dataset.len;
    markLength(S.settings.length);
    updatePrompt();
    saveSettings();
  });

  S.els.dlgSttModel.addEventListener("change", () => {
    S.settings.sttModel = S.els.dlgSttModel.value;
    saveSettings();
  });
  S.els.dlgSttLang.addEventListener("change", () => {
    S.settings.sttLang = S.els.dlgSttLang.value;
    saveSettings();
  });
  S.els.dlgSttHQ.addEventListener("change", () => {
    S.settings.sttHQ = S.els.dlgSttHQ.checked;
    saveSettings();
  });

  S.els.dlgSpeed.addEventListener("input", () => {
    const v = Math.round(Number(S.els.dlgSpeed.value) * 100) / 100;
    S.settings.speed = v;
    S.els.dlgSpeedVal.textContent = `${v.toFixed(2).replace(/\.?0+$/, "")}x`;
    S.audio.playbackRate = v;
    saveSettings();
  });

  S.els.dlgMic.addEventListener("click", onMic);

  S.els.prRepeat.addEventListener("click", async () => {
    if (!S.lastSpokenAudio) return;
    try {
      S.audio.src = "data:audio/wav;base64," + S.lastSpokenAudio;
      loadSpeechPcm(S.lastSpokenAudio);
      // Hızı src atandıktan sonra uygula
      S.audio.playbackRate = Number(S.settings.speed) || 1;
      startCartoonTalk();
      setAvatar("speaking");
      if (await playDialogueAudio()) {
        cancelRaf();
        S.raf = requestAnimationFrame(tick);
      }
    } catch (err) {
      toast("Tekrar dinlenemedi: " + err.message, "error");
    }
  });

  S.els.dlgMessages.addEventListener("click", async (e) => {
    const span = e.target.closest(".word-lookup");
    if (!span) return;
    e.preventDefault();
    await showWordPopup(span, span.dataset.word);
  });

  S.audio.addEventListener("ended", () => {
    cancelRaf();
    clearActive();
    stopCartoonTalk();
    setAvatar("idle");
  });

  // If the media fails to load (blocked URL, unsupported codec…), stop the
  // "speaking" state instead of leaving the avatar talking forever.
  S.audio.addEventListener("error", () => {
    if (!S.audio.getAttribute("src")) return;
    cancelRaf();
    clearActive();
    stopCartoonTalk();
    setAvatar("idle");
  });

  bindTHControls();
}

/* ---------------------------------------------------------------- prompt */

function buildPrompt() {
  const s = S.settings;
  return `${TUTOR_PROMPT} ${PERSONA_DESC[s.persona]} Your name is ${voiceName(s.voice)}. ${LEVEL_RULES[s.level]} ${LENGTH_RULES[s.length]} Always respond in English.`;
}

function updatePrompt() {
  if (S.history.length) S.history[0] = { role: "system", content: buildPrompt() };
}

/* ---------------------------------------------------------------- chat UI */

function seedHistory() {
  S.history = [{ role: "system", content: buildPrompt() }];
  S.els.dlgMessages.innerHTML = "";
  addNote("Pratiğe başladığında asistan seni karşılayacak. Mikrofon düğmesiyle konuş.");
}

function addNote(text) {
  const div = document.createElement("div");
  div.className = "chat-note";
  div.textContent = text;
  S.els.dlgMessages.appendChild(div);
  scrollChat();
}

function scrollChat() {
  S.els.dlgMessages.scrollTop = S.els.dlgMessages.scrollHeight;
}

function addMessage(role, text) {
  const p = personaOf(S.settings.persona);
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  const av = document.createElement("div");
  av.className = "msg-avatar";
  av.textContent = role === "user" ? "S" : p.emoji;
  const body = document.createElement("div");
  body.className = "msg-body";
  const roleEl = document.createElement("div");
  roleEl.className = "msg-role";
  roleEl.textContent = role === "user" ? "Sen" : `${voiceName(S.settings.voice)} · ${p.label}`;
  const txt = document.createElement("div");
  txt.className = "msg-text";
  renderTextWithLookup(txt, text);
  body.append(roleEl, txt);
  div.append(av, body);
  S.els.dlgMessages.appendChild(div);
  scrollChat();
  return txt;
}

async function loadPhrasalVerbs() {
  try {
    const list = await api.get("/api/phrasal-verbs/list");
    if (Array.isArray(list)) {
      S.phrasalVerbs = list;
    }
  } catch (err) {
    console.warn("Phrasal verbs listesi yüklenemedi:", err);
  }
}

function tokenizeText(text) {
  const phrasalVerbs = (S && S.phrasalVerbs) || [];
  if (!phrasalVerbs.length || !text) {
    return simpleTokenize(text);
  }

  // Sort phrasal verbs by word count descending so longer phrases match first
  const pvList = phrasalVerbs
    .map((p) => p.word.trim().toLowerCase().split(/\s+/))
    .filter((words) => words.length > 0)
    .sort((a, b) => b.length - a.length);

  const tokens = [];
  let i = 0;
  const n = text.length;

  while (i < n) {
    // Skip whitespace
    if (/\s/.test(text[i])) {
      i++;
      continue;
    }

    // Try to match a phrasal verb at this position (longest match first)
    let matched = false;
    for (const pvWords of pvList) {
      let pos = i;
      let ok = true;

      for (let w = 0; w < pvWords.length; w++) {
        // Skip whitespace before each phrasal word
        while (pos < n && /\s/.test(text[pos])) pos++;
        if (pos >= n) { ok = false; break; }

        const remaining = text.slice(pos);
        if (!remaining.toLowerCase().startsWith(pvWords[w])) { ok = false; break; }

        pos += pvWords[w].length;

        // Word boundary: non-last word must be followed by whitespace
        if (w < pvWords.length - 1) {
          if (pos >= n || !/\s/.test(text[pos])) { ok = false; break; }
        } else {
          // Last word must be followed by non-word char or end of string
          if (pos < n && /\w/.test(text[pos])) { ok = false; break; }
        }
      }

      if (ok) {
        tokens.push({ type: "word", text: text.slice(i, pos), phrasal: true });
        i = pos;
        matched = true;
        break;
      }
    }

    if (!matched) {
      // Fall back to single word/punct token
      const regex = /(\w+|[^\w\s]+)/g;
      regex.lastIndex = i;
      const match = regex.exec(text);
      if (match && match.index === i) {
        tokens.push({ type: /\w/.test(match[1]) ? "word" : "punct", text: match[1] });
        i = match.index + match[1].length;
      } else {
        i++;
      }
    }
  }

  return tokens;
}

function simpleTokenize(text) {
  const tokens = [];
  const regex = /(\w+|[^\w\s]+)/g;
  let match;
  while ((match = regex.exec(text)) !== null) {
    tokens.push({ type: /\w/.test(match[1]) ? "word" : "punct", text: match[1] });
  }
  return tokens;
}

function renderTextWithLookup(container, text) {
  container.textContent = "";
  const tokens = tokenizeText(text);
  for (let i = 0; i < tokens.length; i++) {
    const tok = tokens[i];
    if (tok.type === "word") {
      const span = document.createElement("span");
      span.className = "word-lookup";
      span.dataset.word = tok.text.toLowerCase();
      span.textContent = tok.text;
      container.appendChild(span);
    } else {
      container.appendChild(document.createTextNode(tok.text));
    }
    // Kelime-kelime arasına boşluk ekle
    if (i < tokens.length - 1 && tokens[i + 1].type === "word" && tok.type === "word") {
      container.appendChild(document.createTextNode(" "));
    }
    // Noktalama sonrası kelime varsa boşluk ekle (örn: "me, where")
    if (i < tokens.length - 1 && tok.type === "punct" && tokens[i + 1].type === "word") {
      container.appendChild(document.createTextNode(" "));
    }
  }
}

function addTyping() {
  const p = personaOf(S.settings.persona);
  const div = document.createElement("div");
  div.className = "msg assistant typing";
  div.innerHTML = `<div class="msg-avatar">${p.emoji}</div>
    <div class="msg-body"><div class="msg-role">${escapeHtml(voiceName(S.settings.voice))}</div>
    <div class="msg-text"><span class="typing-dots"><i></i><i></i><i></i></span></div></div>`;
  S.els.dlgMessages.appendChild(div);
  scrollChat();
  return div;
}

function buildDisplay(container, list) {
  container.textContent = "";
  S.spans = list.map((w) => {
    const span = document.createElement("span");
    span.className = "word word-lookup";
    span.dataset.word = w.text.toLowerCase();
    span.textContent = w.text;
    container.appendChild(span);
    container.appendChild(document.createTextNode(" "));
    return span;
  });
}

function clearActive() {
  for (const s of S.spans) s.classList.remove("active");
}

function cancelRaf() {
  if (S.raf) cancelAnimationFrame(S.raf);
  S.raf = null;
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

/* ---------------------------------------------------------------- phase */

const STATUS_TEXT = {
  idle: "Seni bekliyor…",
  speaking: "Konuşuyor…",
  listening: "Dinliyor…",
  thinking: "Yanıt düşünüyor…",
};

function setAvatar(status) {
  if (!S) return;
  S.els.dlgAvatarWrap.className = `avatar-wrap ${status}`;
  S.els.dlgStatus.className = `stage-status ${status}`;
  S.els.dlgStatusText.textContent = STATUS_TEXT[status] || "";
}

function setPhase(phase) {
  S.phase = phase;
  const mic = S.els.dlgMic;
  const label = S.els.dlgMicLabel;
  const ic = S.els.dlgMicIcon;
  mic.classList.toggle("recording", phase === "recording");
  mic.disabled = phase === "busy";
  if (phase === "idle") {
    label.textContent = "Pratiğe başla";
    ic.innerHTML = icon("mic");
    S.els.dlgHint.textContent = "Mikrofonla konuş, asistan yanıtlasın.";
  } else if (phase === "ready") {
    label.textContent = "Konuş";
    ic.innerHTML = icon("mic");
    S.els.dlgHint.textContent = "Düğmeye bas, konuş, tekrar bas ve gönder.";
  } else if (phase === "recording") {
    label.textContent = "Bitir ve gönder";
    ic.innerHTML = icon("stop");
    S.els.dlgHint.textContent = "Kayıt sürüyor. Bitirince metne çevrilecek.";
  } else {
    label.textContent = "İşleniyor…";
    ic.innerHTML = icon("refresh", "spin");
    S.els.dlgHint.textContent = "Ses çözümleniyor, lütfen bekle.";
  }
}

function renderAvatarMeta() {
  const p = personaOf(S.settings.persona);
  S.els.dlgName.textContent = voiceName(S.settings.voice);
  S.els.dlgRole.textContent = `${p.label} · ${levelLabel(S.settings.level)}`;
  S.els.dlgChatTitle.textContent = `${p.emoji} ${p.label}`;
  S.els.dlgChatMeta.textContent = `${levelLabel(S.settings.level)} · ${S.turns} soru`;
}

/* ---------------------------------------------------------------- actions */

async function onMic() {
  if (!S || S.phase === "busy") return;
  if (S.phase === "idle") { await startPractice(); return; }
  if (S.phase === "ready") { await beginRecording(); return; }
  if (S.phase === "recording") { await finishRecording(); }
}

async function startPractice() {
  setPhase("busy");
  S.els.dlgRecStatus.textContent = "Sohbet başlatılıyor…";
  try {
    if (S.sessionId) await endCurrentSession();
    const res = await api.post("/api/sessions", {
      persona: S.settings.persona,
      persona_name: voiceName(S.settings.voice),
      level: S.settings.level,
      voice: S.settings.voice,
      length: S.settings.length,
    });
    S.sessionId = res.id;
    S.turns = 0;
    seedHistory();
    renderAvatarMeta();
    S.history.push({
      role: "user",
      content: "Let us begin. Greet me and start a daily-conversation practice session matching my level, and ask me one question.",
    });
    await runAssistant();
  } catch (err) {
    toast(err.message, "error");
    S.els.dlgRecStatus.textContent = "";
    setAvatar("idle");
    setPhase("idle");
  }
}

async function runAssistant() {
  setAvatar("thinking");
  S.els.dlgRecStatus.textContent = "Yanıt bekleniyor…";
  const typing = addTyping();
  try {
    const data = await api.post("/chat", { messages: S.history });
    typing.remove();
    const reply = (data.reply || "").trim();
    if (!reply) throw new Error("Asistan boş yanıt döndürdü.");

    // TTS'e sadece konuşma kısmını gönder; "CORRECT:" sonrası sadece ekranda görünür
    const correctIdx = reply.indexOf("\nCORRECT:");
    const spokenPart = correctIdx === -1 ? reply : reply.slice(0, correctIdx).trim();

    S.history.push({ role: "assistant", content: reply });
    const body = addMessage("assistant", reply);
    recordTurn("assistant", reply);
    S.els.dlgRecStatus.textContent = "Okunuyor…";
    if (S.active) {
      await speak(spokenPart, body);
    } else {
      setAvatar("idle");
    }
    S.els.dlgRecStatus.textContent = "";
  } catch (err) {
    typing.remove();
    toast(err.message, "error");
    setAvatar("idle");
  } finally {
    setPhase("ready");
  }
}

async function assistantTurn(userText) {
  S.history.push({ role: "user", content: userText });
  addMessage("user", userText);
  await ensureSession();
  recordTurn("user", userText);
  S.turns += 1;
  renderAvatarMeta();
  await runAssistant();
}

async function ensureSession() {
  if (S.sessionId) return;
  try {
    const res = await api.post("/api/sessions", {
      persona: S.settings.persona,
      persona_name: voiceName(S.settings.voice),
      level: S.settings.level,
      voice: S.settings.voice,
      length: S.settings.length,
    });
    S.sessionId = res.id;
  } catch (err) {
    toast("Oturum kaydedilemedi: " + err.message, "error");
  }
}

async function beginRecording() {
  try {
    await S.recorder.start();
    setPhase("recording");
    setAvatar("listening");
    S.els.dlgRecStatus.textContent = "Kaydediliyor…";
  } catch (err) {
    toast("Mikrofon açılamadı: " + err.message, "error");
  }
}

async function finishRecording() {
  const rec = S.recorder.stop();
  if (rec.duration < 0.35) {
    URL.revokeObjectURL(rec.url);
    toast("Kayıt çok kısa. Biraz daha uzun konuş.", "error");
    setAvatar("idle");
    setPhase("ready");
    return;
  }
  setPhase("busy");
  setAvatar("thinking");
  S.els.dlgRecStatus.textContent = "Metne çevriliyor… (model ilk seferde yüklenir)";
  try {
    const b64 = await blobToBase64(rec.blob);
    URL.revokeObjectURL(rec.url);
    const data = await api.post("/transcribe", {
      audio: b64,
      sample_rate: rec.sampleRate,
      model: S.settings.sttModel,
      language: S.settings.sttLang,
      compute_type: S.settings.sttHQ ? "float32" : "int8",
    });
    const pct = Math.round((data.language_probability || 0) * 100);
    S.els.dlgRecStatus.textContent = `Dil: ${data.language} (%${pct}) · ${S.settings.sttModel}`;
    if (data.text) {
      await assistantTurn(data.text);
    } else {
      toast("Ses anlaşılamadı. Tekrar dene.", "error");
      setAvatar("idle");
      setPhase("ready");
    }
  } catch (err) {
    toast(err.message, "error");
    setAvatar("idle");
    setPhase("ready");
  }
}

async function playDialogueAudio() {
  try {
    await S.audio.play();
    return true;
  } catch (err) {
    cancelRaf();
    stopCartoonTalk();
    setAvatar("idle");
    const name = err && err.name;
    if (name === "NotAllowedError") {
      toast("Tarayıcı sesi otomatik başlatmayı engelledi. “Tekrar Dinle”ye bas.", "error");
    } else if (name === "NotSupportedError") {
      toast("Ses yüklenemedi. Sayfayı yenileyip tekrar dene.", "error");
    } else {
      toast("Ses çalınamadı: " + (err && err.message ? err.message : err), "error");
    }
    return false;
  }
}

async function speak(text, container) {
  const data = await api.post("/speak", {
    text,
    lang: "en",
    voice: S.settings.voice,
  });

  // Son konuşulanı tekrardan dinlemek için sakla
  S.lastSpokenText = text;
  S.lastSpokenAudio = data.audio;
  if (S.els.prRepeat) S.els.prRepeat.hidden = !S.lastSpokenText;

  if (!S.active) return data;

  // Hız ayarını her seferinde settings'ten uygula (persist edilmesi için)
  S.audio.playbackRate = Number(S.settings.speed) || 1;

  if (container) {
    S.words = data.words || [];
    buildDisplay(container, S.words);
  }

  if (window.__th && isTHVoice()) {
    setAvatar("speaking");
    await thSpeak(data);
    return data;
  }

  S.audio.src = "data:audio/wav;base64," + data.audio;
  loadSpeechPcm(data.audio);
  // Hızı src atandıktan sonra uygula (bazı tarayıcılar src değişiminde sıfırlayabilir)
  S.audio.playbackRate = Number(S.settings.speed) || 1;
  startCartoonTalk();
  setAvatar("speaking");
  if (await playDialogueAudio()) {
    cancelRaf();
    S.raf = requestAnimationFrame(tick);
  }
  return data;
}

function stopAudio() {
  try { S.audio.pause(); } catch (_) { /* noop */ }
  try { S.audio.currentTime = 0; } catch (_) { /* noop */ }
  cancelRaf();
  clearActive();
  stopCartoonTalk();
  if (window.__th && typeof window.__th.stopSpeaking === "function") {
    try { window.__th.stopSpeaking(); } catch (_) { /* noop */ }
  }
  setAvatar("idle");
}

async function resetChat() {
  stopAudio();
  if (S.recorder.recording) S.recorder.cancel();
  if (S.sessionId) await endCurrentSession();
  S.sessionId = null;
  S.turns = 0;
  seedHistory();
  renderAvatarMeta();
  S.els.dlgRecStatus.textContent = "";
  setAvatar("idle");
  setPhase("idle");
  toast("Yeni sohbet hazır.", "success");
}

function recordTurn(role, content) {
  if (!S.sessionId) return;
  api.post(`/api/sessions/${S.sessionId}/turns`, { role, content }).catch(() => {});
}

async function endCurrentSession() {
  if (!S.sessionId) return;
  const id = S.sessionId;
  S.sessionId = null;
  try { await api.post(`/api/sessions/${id}/end`, {}); } catch (_) { /* noop */ }
}

/* ---------------------------------------------------------------- voice / avatar */

function isTHVoice() {
  return Object.prototype.hasOwnProperty.call(TH_VOICES, S.settings.voice);
}

function applyVoiceChange() {
  if (isTHVoice()) {
    const target = TH_VOICES[S.settings.voice];
    if (AVATARS.some((a) => a.id === target)) {
      S.els.thAvatarSel.value = target;
      localStorage.setItem(TH_AVATAR_KEY, target);
    }
  }
  renderAvatar();
  updatePrompt();
  renderAvatarMeta();
}

function renderAvatar() {
  const female = !S.settings.voice.startsWith("am");
  const th = isTHVoice();
  S.els.dlgThPanel.hidden = !th;

  if (th) {
    S.els.dlgThAvatar.style.display = "";
    S.els.dlgThAvatar.style.opacity = window.__th ? "1" : "0";
    if (window.__th) {
      S.els.dlgAvatar.style.display = "none";
      if (S.thLoadedAvatar !== currentTHAvatar().id) {
        loadTHAvatar(window.__th).then(() => {
          S.els.dlgThAvatar.style.opacity = "1";
          S.els.dlgAvatar.style.display = "none";
          applyTHView();
        }).catch((err) => console.warn("Avatar yüklenemedi:", err));
      } else {
        applyTHView();
      }
    } else {
      // Cartoon fallback while the 3D module loads
      S.els.dlgAvatar.style.display = "";
      S.els.dlgAvatar.innerHTML = avatarCartoonSVG(female ? "woman" : "man");
      bindCartoonAvatar();
      ensureTH().then((head) => {
        if (head && isTHVoice()) {
          S.els.dlgThAvatar.style.opacity = "1";
          S.els.dlgAvatar.style.display = "none";
        }
      });
    }
  } else {
    S.els.dlgThAvatar.style.display = "none";
    S.els.dlgAvatar.style.display = "";
    S.els.dlgAvatar.innerHTML = avatarCartoonSVG(female ? "woman" : "man");
    bindCartoonAvatar();
  }
  renderAvatarMeta();
}

/* ---------------------------------------------------------------- TalkingHead */

function currentTHAvatar() {
  return AVATARS.find((a) => a.id === S.els.thAvatarSel.value) || AVATARS[0];
}

async function loadTHAvatar(head) {
  const a = currentTHAvatar();
  await head.showAvatar({
    url: a.url,
    body: a.body,
    avatarMood: a.avatarMood || "neutral",
    lipsyncLang: "en",
    baseline: a.baseline || {},
    retarget: a.retarget || {},
  }, (ev) => {
    if (ev && ev.total) {
      S.els.dlgRecStatus.textContent = `Avatar yükleniyor: ${Math.min(100, Math.round((ev.loaded / ev.total) * 100))}%`;
    }
  });
  S.thLoadedAvatar = a.id;
  S.els.dlgRecStatus.textContent = "";
}

function ensureTH() {
  if (window.__th) return Promise.resolve(window.__th);
  if (S.thPromise) return S.thPromise;
  S.thPromise = (async () => {
    const { TalkingHead } = await import("talkinghead");
    const head = new TalkingHead(S.els.dlgThAvatar, {
      lipsyncModules: ["en"],
      lipsyncLang: "en",
      mixerGainSpeech: 3,
      cameraView: "head",
      cameraDistance: -0.1,
    });
    await loadTHAvatar(head);
    window.__th = head;
    applyTHView();
    setAvatar("idle");
    return head;
  })().catch((err) => {
    console.warn("TalkingHead yüklenemedi:", err);
    S.thPromise = null;
    return null;
  });
  return S.thPromise;
}

async function thSpeak(data) {
  const head = window.__th;
  if (!head) return;
  const bin = atob(data.audio);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  let buffer;
  try {
    buffer = await head.audioCtx.decodeAudioData(bytes.buffer);
  } catch (err) {
    console.warn("Ses çözülemedi:", err);
    return;
  }
  const list = data.words || [];
  const markers = [];
  const mtimes = [];
  list.forEach((w, i) => {
    markers.push(() => {
      clearActive();
      if (S.spans[i]) S.spans[i].classList.add("active");
    });
    mtimes.push(Math.max(0, (w.start || 0) * 1000));
  });
  markers.push(() => { clearActive(); setAvatar("idle"); });
  mtimes.push(buffer.duration * 1000);
  setAvatar("speaking");
  head.speakAudio({
    audio: buffer,
    words: list.map((w) => w.text),
    wtimes: list.map((w) => Math.max(0, (w.start || 0) * 1000)),
    wdurations: list.map((w) => Math.max(40, ((w.end || 0) - (w.start || 0)) * 1000)),
    markers,
    mtimes,
  }, { lipsyncLang: "en" });
}

function applyTHView() {
  const head = window.__th;
  if (!head) return;
  try {
    head.setView(S.els.thView.value, {
      cameraDistance: Number(S.els.thDist.value),
      cameraX: Number(S.els.thX.value),
      cameraY: Number(S.els.thY.value),
      cameraRotateX: Number(S.els.thRX.value),
      cameraRotateY: Number(S.els.thRY.value),
    });
    if (head.controls) head.controls.enableZoom = S.els.thZoom.checked;
  } catch (err) {
    console.warn("Görünüm uygulanamadı:", err);
  }
}

function bindTHControls() {
  [S.els.thView, S.els.thDist, S.els.thX, S.els.thY, S.els.thRX, S.els.thRY].forEach((el) => {
    el.addEventListener("input", applyTHView);
  });
  S.els.thZoom.addEventListener("change", applyTHView);
  S.els.thAvatarSel.addEventListener("change", async () => {
    localStorage.setItem(TH_AVATAR_KEY, S.els.thAvatarSel.value);
    const head = window.__th;
    if (!head) { ensureTH(); return; }
    S.els.dlgRecStatus.textContent = "Avatar yükleniyor…";
    try {
      await loadTHAvatar(head);
      applyTHView();
      setAvatar("idle");
    } catch (err) {
      console.warn("Avatar yüklenemedi:", err);
      S.els.dlgRecStatus.textContent = "Avatar yüklenemedi";
    }
  });
  S.els.thReset.addEventListener("click", () => {
    S.els.thView.value = "head";
    S.els.thDist.value = "-0.1";
    S.els.thX.value = "0";
    S.els.thY.value = "0";
    S.els.thRX.value = "0";
    S.els.thRY.value = "0";
    S.els.thZoom.checked = false;
    applyTHView();
  });
}

/* ================================================================
   Cartoon avatar + lip-sync engine (ported from practice.html)
   ================================================================ */

const CARTOON_CHARS = {
  man: {
    img: "/resources/avatar_man.png",
    pivot: 1100, lash: "#2b1a14", skin: "#fabb87",
    geom: {
      CX: 626, CORNER_Y: 827.5, SMILE_Y: 853, HALF_W: 140,
      EYES: { L: { cx: 490, top: 541 }, R: { cx: 775, top: 546 } },
      LID_H: 88, EYE_RX: 80, EYE_RY: 44, SENSITIVITY: 18, SMOOTHING: 0.4, MAX_OPEN: 88,
    },
    body: "M408 1085 C330 1100 200 1120 140 1200 L140 1270 L1110 1270 L1110 1200 C1050 1120 920 1100 850 1085 Z",
    bodyFill: "#d9604a",
  },
  woman: {
    img: "/resources/avatar_woman_test.svg",
    pivot: 1120, lash: "#241326", skin: "#fcc098",
    lineCol: "#a56446", lineWidth: 5,
    lipFill: "#dc7f62", lipEdge: "#a56446", shadeFill: "#eda47b",
    lipW: { up: 22, lo: 30 },
    geom: {
      shape: "jaw", CX: 624, CORNER_Y: 790, TOP_PEAK: 805, HALF_W: 92,
      OPEN_GAIN: 45, TEETH_MAX: 26, LIP_TH: 30,
      PATCH: { cy: 810, rx: 100, ry: 48 },
      EYES: { L: { cx: 493, top: 548 }, R: { cx: 754, top: 548 } },
      LID_H: 62, EYE_RX: 62, EYE_RY: 36, SENSITIVITY: 16, SMOOTHING: 0.45,
      talkFloor: 0.3,
    },
    body: "M360 1090 C300 1105 200 1125 150 1210 L150 1270 L1090 1270 L1090 1210 C1040 1125 940 1105 880 1090 Z",
    bodyFill: "#4a7a86",
  },
};

const CT = {
  pcm: null,
  pcmRate: 0,
  mouth: 0,
  kind: "man",
  talking: false,
  nextBlink: 2,
  blink: 0,
  blinkPhase: 0,
  last: 0,
  bound: false,
  el: null,
};

let CT_GEOM = CARTOON_CHARS.man.geom;

function avatarCartoonSVG(kind) {
  const c = CARTOON_CHARS[kind] || CARTOON_CHARS.man;
  const G = c.geom;
  return `
  <svg viewBox="140 20 970 1250" xmlns="http://www.w3.org/2000/svg" aria-label="Avatar">
    <defs>
      <clipPath id="clipL"><ellipse cx="${G.EYES.L.cx}" cy="${G.EYES.L.top + G.LID_H * 0.4}" rx="${G.EYE_RX}" ry="${G.EYE_RY}"/></clipPath>
      <clipPath id="clipR"><ellipse cx="${G.EYES.R.cx}" cy="${G.EYES.R.top + G.LID_H * 0.4}" rx="${G.EYE_RX}" ry="${G.EYE_RY}"/></clipPath>
      <clipPath id="mouthClip"><path id="mouthClipPath" d=""/></clipPath>
      <filter id="soft" x="-20%" y="-30%" width="140%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>
    </defs>
    <g id="ctBody">
      <path d="${c.body}" fill="${c.bodyFill}"/>
    </g>
    <g id="ctHead">
      <image href="${c.img}" x="0" y="0" width="1254" height="1254"/>
      <g clip-path="url(#clipL)">
        <g filter="url(#soft)"><path id="ctLidL" d="" fill="${c.skin}"/></g>
        <path id="ctLashL" d="" fill="none" stroke="${c.lash}" stroke-width="8" stroke-linecap="round" opacity="0"/>
      </g>
      <g clip-path="url(#clipR)">
        <g filter="url(#soft)"><path id="ctLidR" d="" fill="${c.skin}"/></g>
        <path id="ctLashR" d="" fill="none" stroke="${c.lash}" stroke-width="8" stroke-linecap="round" opacity="0"/>
      </g>
      <g id="ctMouth" opacity="0">
        ${G.shape === "jaw" ? `<ellipse id="ctErase" cx="${G.CX}" cy="${G.PATCH.cy}" rx="${G.PATCH.rx}" ry="${G.PATCH.ry}" fill="${c.skin}"/>
        <ellipse id="ctShade" cx="${G.CX}" cy="840" rx="76" ry="13" fill="${c.shadeFill || "rgba(150,70,55,.30)"}" filter="url(#soft)"/>` : ""}
        <path id="ctMouthFill" d="" fill="#5a1f2b"/>
        <g clip-path="url(#mouthClip)">
          <rect id="ctTeeth" x="0" y="0" width="0" height="0" fill="#fffaf3"/>
          <ellipse id="ctTongue" cx="${G.CX}" cy="900" rx="10" ry="1" fill="#e8737f"/>
        </g>
        ${G.shape === "jaw" ? `<path id="ctUpLip" d="" fill="none" stroke="${c.lipFill || "#e87d67"}" stroke-width="${(c.lipW && c.lipW.up) || 22}" stroke-linecap="round"/>
        <path id="ctLowLip" d="" fill="none" stroke="${c.lipFill || "#e87d67"}" stroke-width="${(c.lipW && c.lipW.lo) || 30}" stroke-linecap="round"/>` : ""}
        <path id="ctMouthLine" d="" fill="none" stroke="${c.lineCol || "#2b1a14"}" stroke-width="${c.lineWidth || 6}" stroke-linejoin="round" stroke-linecap="round"/>
      </g>
    </g>
  </svg>`;
}

function bindCartoonAvatar() {
  const kind = S.settings.voice.startsWith("am") ? "man" : "woman";
  CT.kind = kind;
  CT_GEOM = (CARTOON_CHARS[kind] || CARTOON_CHARS.man).geom;
  const g = (id) => document.getElementById(id);
  CT.el = {
    head: g("ctHead"), body: g("ctBody"), mouth: g("ctMouth"),
    mouthFill: g("ctMouthFill"), mouthLine: g("ctMouthLine"), mouthClip: g("mouthClipPath"),
    teeth: g("ctTeeth"), tongue: g("ctTongue"),
    lipLow: g("ctLowLip"), lipUp: g("ctUpLip"), shade: g("ctShade"),
    lidL: g("ctLidL"), lashL: g("ctLashL"), lidR: g("ctLidR"), lashR: g("ctLashR"),
  };
  CT.mouth = 0;
  CT.blink = 0;
  CT.blinkPhase = 0;
  CT.nextBlink = performance.now() / 1000 + 2;
  if (CT.bound) return;
  CT.bound = true;
  CT.last = performance.now();
  requestAnimationFrame(ctAnimate);
}

function ctDrawMouth(m, t) {
  const E = CT.el;
  if (!E) return;
  const G = CT_GEOM;
  if (m < 0.03) { E.mouth.setAttribute("opacity", 0); return; }
  E.mouth.setAttribute("opacity", Math.min(1, (m - 0.03) * 20));
  const eff = m;
  const r = 0.5 + 0.5 * Math.sin(t * 7.3);

  if (G.shape === "jaw") {
    const hw = G.HALF_W * (0.97 + 0.05 * r);
    const up = G.TOP_PEAK - 6 * eff;
    const open = Math.max(3, (3 + G.OPEN_GAIN * eff) * (1 - 0.18 * r));
    const ctrlU = 2 * up - G.CORNER_Y;
    const ctrlL = 2 * (up + open) - G.CORNER_Y;
    const x0 = G.CX - hw, x1 = G.CX + hw;
    const upper = `M${x0} ${G.CORNER_Y} Q${G.CX} ${ctrlU} ${x1} ${G.CORNER_Y}`;
    const lower = `M${x0} ${G.CORNER_Y} Q${G.CX} ${ctrlL} ${x1} ${G.CORNER_Y}`;
    const d = `${upper} Q${G.CX} ${ctrlL} ${x0} ${G.CORNER_Y} Z`;
    E.mouthFill.setAttribute("d", d);
    E.mouthClip.setAttribute("d", d);
    E.mouthLine.setAttribute("d", "");
    E.teeth.setAttribute("x", x0);
    E.teeth.setAttribute("width", 2 * hw);
    E.teeth.setAttribute("y", up);
    E.teeth.setAttribute("height", Math.max(0, Math.min(G.TEETH_MAX || 26, open * 0.5)));
    E.tongue.setAttribute("cy", up + open * 0.8);
    E.tongue.setAttribute("rx", hw * 0.5);
    E.tongue.setAttribute("ry", Math.max(1, open * 0.32));
    if (E.lipUp) {
      E.lipUp.setAttribute("d", upper);
      E.lipUp.setAttribute("transform", `translate(0 ${-((E.lipUp.getAttribute("stroke-width") || 22) / 2)})`);
    }
    if (E.lipLow) {
      E.lipLow.setAttribute("d", lower);
      E.lipLow.setAttribute("transform", `translate(0 ${(E.lipLow.getAttribute("stroke-width") || 30) / 2})`);
    }
    if (E.shade) {
      E.shade.setAttribute("cy", up + open + G.LIP_TH + 8);
      E.shade.setAttribute("rx", hw * 0.8);
    }
    return;
  }

  const hw = G.HALF_W * (1 + 0.05 * eff * (1 - r) - 0.25 * eff * r);
  const up = G.SMILE_Y - 8 * eff;
  const open = G.MAX_OPEN * eff * (1 - 0.2 * r);
  const ctrlUp = 2 * up - G.CORNER_Y, ctrlLo = 2 * (up + open) - G.CORNER_Y;
  const d = `M${G.CX - hw} ${G.CORNER_Y} Q${G.CX} ${ctrlUp} ${G.CX + hw} ${G.CORNER_Y} Q${G.CX} ${ctrlLo} ${G.CX - hw} ${G.CORNER_Y} Z`;
  E.mouthFill.setAttribute("d", d);
  E.mouthClip.setAttribute("d", d);
  E.mouthLine.setAttribute("d", d);
  const teethBottom = up + Math.min(30, open * 0.5), teethTop = G.CORNER_Y - 6;
  E.teeth.setAttribute("x", G.CX - hw);
  E.teeth.setAttribute("width", 2 * hw);
  E.teeth.setAttribute("y", teethTop);
  E.teeth.setAttribute("height", Math.max(0, teethBottom - teethTop));
  E.tongue.setAttribute("cy", up + open * 0.85);
  E.tongue.setAttribute("rx", hw * 0.5);
  E.tongue.setAttribute("ry", Math.max(0.1, open * 0.35));
}

function ctSetLid(lid, lash, eye, t) {
  if (!lid) return;
  if (t <= 0.01) { lid.setAttribute("d", ""); lash.setAttribute("opacity", 0); return; }
  const G = CT_GEOM;
  const x0 = eye.cx - (G.EYE_RX + 10), x1 = eye.cx + (G.EYE_RX + 10), top = eye.top;
  const yEnd = top + t * G.LID_H * 0.5, yC = top + t * G.LID_H * 0.98, ctrl = 2 * yC - yEnd;
  lid.setAttribute("d", `M${x0} ${top - 12} L${x1} ${top - 12} L${x1} ${yEnd} Q${eye.cx} ${ctrl} ${x0} ${yEnd} Z`);
  lash.setAttribute("d", `M${x1} ${yEnd} Q${eye.cx} ${ctrl} ${x0} ${yEnd}`);
  lash.setAttribute("opacity", Math.min(1, t * 3));
}

function ctAnimate(now) {
  requestAnimationFrame(ctAnimate);
  const E = CT.el;
  if (!E) return;
  const dt = Math.min(0.05, (now - CT.last) / 1000);
  CT.last = now;
  const t = now / 1000;
  // Lip-sync reads the decoded WAV samples directly instead of routing the
  // <audio> element through Web Audio. Capturing the element mutes it whenever
  // the AudioContext stays suspended (browsers block audio without a gesture),
  // so the avatar would "speak" in silence.
  let level = 0;
  if (CT.talking) {
    if (CT.pcm && CT.pcmRate && S?.audio) {
      const pos = Math.floor(S.audio.currentTime * CT.pcmRate);
      const win = Math.max(256, Math.round(CT.pcmRate * 0.03));
      const end = Math.min(CT.pcm.length, pos + win);
      let sum = 0;
      let n = 0;
      for (let i = Math.max(0, pos); i < end; i++) {
        sum += CT.pcm[i] * CT.pcm[i];
        n++;
      }
      if (n) level = Math.min(1, Math.sqrt(sum / n) * 2.4);
    }
    if (level < 0.02) {
      // Decoding not ready yet (or failed): keep a subtle natural mouth motion.
      level = 0.18 + 0.32 * Math.abs(Math.sin(t * 9.5)) + 0.18 * Math.abs(Math.sin(t * 17.3));
    }
  }
  const base = CT.talking ? (CT_GEOM.talkFloor || 0) : 0;
  const target = CT.talking ? base + (1 - base) * level : 0;
  CT.mouth += (target - CT.mouth) * CT_GEOM.SMOOTHING;
  ctDrawMouth(CT.mouth, t);
  if (t > CT.nextBlink && CT.blinkPhase === 0) CT.blinkPhase = 1;
  if (CT.blinkPhase === 1) {
    CT.blink += dt * 16;
    if (CT.blink >= 1) { CT.blink = 1; CT.blinkPhase = 2; }
  } else if (CT.blinkPhase === 2) {
    CT.blink -= dt * 11;
    if (CT.blink <= 0) { CT.blink = 0; CT.blinkPhase = 0; CT.nextBlink = t + 2 + Math.random() * 4; }
  }
  ctSetLid(E.lidL, E.lashL, CT_GEOM.EYES.L, CT.blink);
  ctSetLid(E.lidR, E.lashR, CT_GEOM.EYES.R, CT.blink);
  const c = CARTOON_CHARS[CT.kind] || CARTOON_CHARS.man;
  const rot = Math.sin(t * 0.6) * 1.2 + Math.sin(t * 5) * CT.mouth * 0.8;
  const dy = Math.sin(t * 1.3) * 3 + CT.mouth * 8;
  if (E.head) E.head.setAttribute("transform", `translate(0 ${dy.toFixed(2)}) rotate(${rot.toFixed(2)} 626 ${c.pivot})`);
  if (E.body) E.body.setAttribute("transform", `translate(0 ${(Math.sin(t * 1.3) * 3).toFixed(2)})`);
}

/* Decode the base64 WAV sent by /speak into mono float samples. This lets the
   mouth animation use the real waveform without touching the audio element. */
function loadSpeechPcm(b64) {
  try {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const dv = new DataView(bytes.buffer);
    if (bytes.length < 12 || dv.getUint32(0, false) !== 0x52494646) {
      throw new Error("Geçersiz WAV");
    }
    let offset = 12;
    let fmt = null;
    let dataOffset = -1;
    let dataLen = 0;
    while (offset + 8 <= bytes.length) {
      const id = String.fromCharCode(bytes[offset], bytes[offset + 1], bytes[offset + 2], bytes[offset + 3]);
      const size = dv.getUint32(offset + 4, true);
      const body = offset + 8;
      if (id === "fmt ") {
        fmt = {
          channels: dv.getUint16(body + 2, true),
          sampleRate: dv.getUint32(body + 4, true),
          bits: dv.getUint16(body + 14, true),
        };
      } else if (id === "data") {
        dataOffset = body;
        dataLen = size;
        break;
      }
      offset = body + size + (size % 2);
    }
    if (!fmt || !fmt.sampleRate || fmt.bits !== 16 || dataOffset < 0) {
      throw new Error("Desteklenmeyen WAV biçimi");
    }
    const frames = Math.floor(dataLen / (2 * fmt.channels));
    const pcm = new Float32Array(frames);
    for (let i = 0; i < frames; i++) {
      let sum = 0;
      for (let c = 0; c < fmt.channels; c++) {
        sum += dv.getInt16(dataOffset + (i * fmt.channels + c) * 2, true);
      }
      pcm[i] = sum / (32768 * fmt.channels);
    }
    CT.pcm = pcm;
    CT.pcmRate = fmt.sampleRate;
  } catch (err) {
    console.warn("Konuşma sesi çözülemedi:", err);
    CT.pcm = null;
    CT.pcmRate = 0;
  }
}

function startCartoonTalk() {
  if (!CT.el) return;
  CT.talking = true;
}

function stopCartoonTalk() {
  CT.talking = false;
  CT.mouth = 0;
}

export { showWordPopup, hideWordPopup };
