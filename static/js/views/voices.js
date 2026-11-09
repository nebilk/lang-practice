import { api, icon, toast, escapeHtml } from "../core.js";
import { pickMime } from "../lib/audio.js";

const REF_SAMPLE = "Merhaba, bugün kendi sesimi kaydediyorum. Bu cümleyi net ve sakin bir şekilde okuyorum.";

let root = null;
let S = null;

export function mount(el) {
  root = el;
  S = {
    available: false,
    mediaRecorder: null,
    recChunks: [],
    recordedBlob: null,
    recordedExt: "webm",
    lastUrl: null,
    history: [],
    profiles: new Set(),
  };
  root.innerHTML = template();
  cache();
  bind();
}

export async function show() {
  await checkStatus();
}

export function hide() {
  if (!S) return;
  try { S.player.pause(); } catch (_) { /* noop */ }
  try { S.recPlayer.pause(); } catch (_) { /* noop */ }
  if (S.mediaRecorder && S.mediaRecorder.state === "recording") {
    try { S.mediaRecorder.stop(); } catch (_) { /* noop */ }
  }
}

function template() {
  return `
  <div class="page-head">
    <div>
      <div class="eyebrow">${icon("voices")} VoiceStudio</div>
      <h1>Ses Stüdyosu</h1>
      <p class="sub">Yerel VoiceStudio motoruyla metni sese çevir, kendi sesini kaydet ve profil olarak kullan.</p>
    </div>
    <div class="head-actions">
      <span class="badge" id="vsBadge">kontrol ediliyor…</span>
    </div>
  </div>

  <div class="banner" id="vsOffline" hidden>
    ${icon("alert")}
    <div><b>VoiceStudio çevrimdışı.</b> Motor çalışmıyor veya erişilebilir değil. <code>./dev.sh</code> ile yeniden başlatabilir ya da <code>VOICESTUDIO_URL</code> ortam değişkenini ayarlayabilirsin.</div>
  </div>

  <div class="voices-layout">
    <section class="card voices-card">
      <h2>${icon("tts")} Seslendir</h2>
      <p class="sub">İstekler bu uygulamanın sunucusu üzerinden VoiceStudio'ya yönlendirilir.</p>

      <label class="field"><span>Metin</span>
        <textarea id="vsText" class="voices-text">Hello! This audio was generated locally by VoiceStudio.</textarea>
      </label>

      <div class="voices-row">
        <label class="field"><span>Ses</span><select id="vsVoice"><option value="default">default</option></select></label>
        <label class="field"><span>Model</span><select id="vsModel"><option value="omnivoice">omnivoice</option></select></label>
      </div>
      <div class="voices-row">
        <label class="field"><span>Format</span><select id="vsFormat">
          <option value="mp3">mp3</option>
          <option value="wav">wav</option>
          <option value="opus">opus</option>
          <option value="flac">flac</option>
        </select></label>
        <label class="field"><span>Hız · <b id="vsSpeedVal">1.00×</b></span>
          <input type="range" id="vsSpeed" min="0.25" max="2" step="0.05" value="1">
        </label>
      </div>

      <div class="voices-actions">
        <button class="btn" id="vsGo">${icon("play")} Seslendir</button>
        <span class="voices-status" id="vsStatus"></span>
      </div>
      <audio id="vsPlayer" controls style="display:none"></audio>

      <div class="history-block" id="vsHistory" hidden>
        <h3>Bu oturumdaki üretimler</h3>
        <div id="vsHistoryList"></div>
      </div>
    </section>

    <section class="card voices-card">
      <h2>${icon("mic")} Sesini kaydet ve klonla</h2>
      <p class="sub">5–20 sn arası temiz konuşma kaydet (sessiz ortam, tek kişi). Kayıt yalnızca bu bilgisayarda saklanır; klon çıktısı ticari olmayan lisans koşullarına tabidir.</p>

      <label class="field"><span>Profil adı</span>
        <input id="vsPname" type="text" placeholder="ör. Kendi Sesim">
      </label>

      <div class="clone-row" style="margin-top:14px">
        <button class="btn ghost" id="vsRecBtn">● Kaydı başlat</button>
        <span class="voices-status" id="vsRecStatus"></span>
      </div>
      <audio id="vsRecPlayer" controls style="display:none;margin-top:12px"></audio>

      <label class="field" style="margin-top:14px"><span>Referans metni — okuyacağın cümle</span>
        <textarea id="vsReftext" style="min-height:70px">${escapeHtml(REF_SAMPLE)}</textarea>
      </label>

      <div class="voices-actions">
        <button class="btn" id="vsSave" disabled>${icon("check")} Profili kaydet</button>
        <span class="voices-status" id="vsCloneStatus"></span>
      </div>

      <div class="profiles" id="vsProfilesWrap" hidden>
        <h3>Kayıtlı profiller</h3>
        <div id="vsProfileList"></div>
      </div>
    </section>
  </div>
  `;
}

function cache() {
  S.badge = document.getElementById("vsBadge");
  S.offline = document.getElementById("vsOffline");
  S.text = document.getElementById("vsText");
  S.voice = document.getElementById("vsVoice");
  S.model = document.getElementById("vsModel");
  S.format = document.getElementById("vsFormat");
  S.speed = document.getElementById("vsSpeed");
  S.speedVal = document.getElementById("vsSpeedVal");
  S.go = document.getElementById("vsGo");
  S.status = document.getElementById("vsStatus");
  S.player = document.getElementById("vsPlayer");
  S.historyWrap = document.getElementById("vsHistory");
  S.historyList = document.getElementById("vsHistoryList");
  S.pname = document.getElementById("vsPname");
  S.recBtn = document.getElementById("vsRecBtn");
  S.recStatus = document.getElementById("vsRecStatus");
  S.recPlayer = document.getElementById("vsRecPlayer");
  S.reftext = document.getElementById("vsReftext");
  S.save = document.getElementById("vsSave");
  S.cloneStatus = document.getElementById("vsCloneStatus");
  S.profilesWrap = document.getElementById("vsProfilesWrap");
  S.profileList = document.getElementById("vsProfileList");
}

function bind() {
  S.speed.addEventListener("input", () => {
    S.speedVal.textContent = Number(S.speed.value).toFixed(2) + "×";
  });

  S.go.addEventListener("click", generate);
  S.recBtn.addEventListener("click", toggleRecord);
  S.save.addEventListener("click", saveProfile);
  S.pname.addEventListener("input", updateSaveState);

  S.voice.addEventListener("change", () => {
    if (S.profiles.has(S.voice.value) && hasModel("omnivoice")) S.model.value = "omnivoice";
  });
}

async function checkStatus() {
  try {
    const data = await api.get("/vs/discover");
    S.available = true;
    S.badge.className = "badge ok";
    S.badge.textContent = `bağlı · v${data.service_version || "?"}`;
    S.offline.hidden = true;
    await Promise.all([loadVoices(), loadModels(), loadProfiles()]);
  } catch (_) {
    S.available = false;
    S.badge.className = "badge off";
    S.badge.textContent = "çevrimdışı";
    S.offline.hidden = false;
  }
}

async function loadVoices() {
  try {
    const data = await api.get("/vs/voices");
    S.voice.innerHTML = "";
    const def = document.createElement("option");
    def.value = "default";
    def.textContent = "default";
    S.voice.appendChild(def);
    const groups = {};
    (data.voices || []).forEach((v) => {
      const t = v.type || "other";
      (groups[t] = groups[t] || []).push(v);
    });
    for (const [type, list] of Object.entries(groups)) {
      const og = document.createElement("optgroup");
      og.label = type;
      list.forEach((v) => {
        const o = document.createElement("option");
        o.value = v.voice_id;
        o.textContent = v.name || v.voice_id;
        og.appendChild(o);
      });
      S.voice.appendChild(og);
    }
  } catch (_) { /* offline */ }
}

async function loadModels() {
  try {
    const data = await api.get("/vs/models");
    const tts = (data.data || []).filter((m) => m.voicestudio && m.voicestudio.kind === "tts");
    if (!tts.length) return;
    S.model.innerHTML = "";
    tts.forEach((m) => {
      const o = document.createElement("option");
      o.value = m.id;
      o.textContent = m.id;
      S.model.appendChild(o);
    });
    const prefer = ["kittentts", "mlx-audio", "tts-1", "omnivoice", "tts-1-hd"];
    S.model.value = prefer.find((p) => tts.some((m) => m.id === p)) || tts[0].id;
  } catch (_) { /* offline */ }
}

function hasModel(id) {
  return [...S.model.options].some((o) => o.value === id);
}

async function loadProfiles() {
  try {
    const list = await api.get("/vs/profiles");
    S.profiles.clear();
    S.profileList.innerHTML = "";
    for (const p of list) {
      S.profiles.add(p.id);
      const row = document.createElement("div");
      row.className = "list-row";
      const name = document.createElement("div");
      name.className = "list-main";
      name.innerHTML = `<div class="profile-name">${escapeHtml(p.name)}${p.is_demo ? ' <span class="badge">demo</span>' : ""}</div>`;
      const use = document.createElement("button");
      use.className = "btn ghost sm";
      use.textContent = "Kullan";
      use.addEventListener("click", () => {
        S.voice.value = p.id;
        if (hasModel("omnivoice")) S.model.value = "omnivoice";
        toast(`“${p.name}” sesi seçildi.`, "success");
      });
      const del = document.createElement("button");
      del.className = "btn danger sm";
      del.textContent = "Sil";
      del.addEventListener("click", async () => {
        if (!confirm(`Profil silinsin mi: ${p.name}?`)) return;
        try {
          await fetch("/vs/profile/" + encodeURIComponent(p.id), { method: "DELETE" });
          await loadVoices();
          await loadProfiles();
          toast("Profil silindi.", "success");
        } catch (err) {
          toast(err.message, "error");
        }
      });
      row.append(name, use, del);
      S.profileList.appendChild(row);
    }
    S.profilesWrap.hidden = list.length === 0;
  } catch (_) { /* offline */ }
}

function errMessage(j, fallback) {
  if (!j) return fallback;
  const e = j.error;
  if (typeof e === "string") return e;
  if (e && typeof e.message === "string") return e.message;
  if (typeof j.detail === "string") return j.detail;
  if (j.detail && typeof j.detail.message === "string") return j.detail.message;
  if (typeof j.message === "string") return j.message;
  return fallback;
}

async function generate() {
  const text = S.text.value.trim();
  if (!text) {
    toast("Önce bir metin yaz.", "error");
    return;
  }
  S.go.disabled = true;
  S.status.textContent = "üretiliyor… (ilk istekte model yüklenirken uzun sürebilir)";
  try {
    const res = await fetch("/vs/speech", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        input: text,
        voice: S.voice.value,
        model: S.model.value,
        response_format: S.format.value,
        speed: Number(S.speed.value),
      }),
    });
    if (!res.ok) {
      let msg = "HTTP " + res.status;
      try { msg = errMessage(await res.json(), msg); } catch (_) { /* noop */ }
      throw new Error(msg);
    }
    const blob = await res.blob();
    finalize(blob, text);
  } catch (err) {
    toast(err.message, "error");
    S.status.textContent = "";
  } finally {
    S.go.disabled = false;
  }
}

function finalize(blob, text) {
  if (S.lastUrl) URL.revokeObjectURL(S.lastUrl);
  S.lastUrl = URL.createObjectURL(blob);
  S.player.src = S.lastUrl;
  S.player.style.display = "block";
  S.player.play().catch(() => {});
  S.status.textContent = Math.round(blob.size / 1024) + " KB";
  addHistory(text, blob);
}

function addHistory(text, blob) {
  S.historyWrap.hidden = false;
  const url = URL.createObjectURL(blob);
  const item = document.createElement("div");
  item.className = "history-item";
  const txt = document.createElement("span");
  txt.className = "txt";
  txt.textContent = text;
  txt.title = text;
  const meta = document.createElement("span");
  meta.className = "meta";
  meta.textContent = Math.round(blob.size / 1024) + " KB";
  const play = document.createElement("button");
  play.className = "btn ghost sm";
  play.innerHTML = `${icon("play")} Oynat`;
  play.addEventListener("click", () => { new Audio(url).play().catch(() => {}); });
  item.append(txt, meta, play);
  S.historyList.prepend(item);
}

/* ---------------------------------------------------------------- cloning */

function resetRecorder() {
  S.recordedBlob = null;
  S.recPlayer.style.display = "none";
  S.recBtn.textContent = "● Kaydı başlat";
  S.recBtn.classList.remove("recording");
  updateSaveState();
}

async function toggleRecord() {
  if (S.mediaRecorder && S.mediaRecorder.state === "recording") {
    S.mediaRecorder.stop();
    return;
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const mime = pickMime();
    S.mediaRecorder = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
    S.recChunks = [];
    S.mediaRecorder.ondataavailable = (e) => { if (e.data.size) S.recChunks.push(e.data); };
    S.mediaRecorder.onstop = () => {
      stream.getTracks().forEach((t) => t.stop());
      const type = S.mediaRecorder.mimeType || "audio/webm";
      S.recordedBlob = new Blob(S.recChunks, { type });
      S.recordedExt = type.includes("mp4") ? "mp4" : type.includes("ogg") ? "ogg" : "webm";
      S.recPlayer.src = URL.createObjectURL(S.recordedBlob);
      S.recPlayer.style.display = "block";
      S.recBtn.textContent = "● Tekrar kaydet";
      S.recBtn.classList.remove("recording");
      S.recStatus.textContent = `kayıt hazır (${Math.round(S.recordedBlob.size / 1024)} KB)`;
      updateSaveState();
    };
    S.mediaRecorder.start();
    S.recBtn.innerHTML = '<span class="rec-dot"></span> Kaydı bitir';
    S.recBtn.classList.add("recording");
    S.recStatus.textContent = "kaydediliyor…";
  } catch (err) {
    toast("Mikrofon hatası: " + err.message, "error");
  }
}

function updateSaveState() {
  S.save.disabled = !(S.recordedBlob && S.pname.value.trim());
}

async function saveProfile() {
  if (!S.recordedBlob) return;
  const name = S.pname.value.trim();
  if (!name) return;
  S.save.disabled = true;
  S.cloneStatus.textContent = "kaydediliyor…";
  try {
    const fd = new FormData();
    fd.append("name", name);
    fd.append("kind", "clone");
    const rt = S.reftext.value.trim();
    if (rt) fd.append("ref_text", rt);
    fd.append("ref_audio", S.recordedBlob, "reference." + S.recordedExt);
    const res = await fetch("/vs/profiles", { method: "POST", body: fd });
    const j = await res.json().catch(() => ({}));
    if (!res.ok) {
      S.cloneStatus.textContent = "hata: " + errMessage(j, "HTTP " + res.status);
      S.save.disabled = false;
      return;
    }
    S.cloneStatus.textContent = "kaydedildi ✓";
    toast("Ses profili kaydedildi.", "success");
    S.pname.value = "";
    S.reftext.value = REF_SAMPLE;
    resetRecorder();
    await loadVoices();
    await loadProfiles();
    if (j && j.id) {
      S.voice.value = j.id;
      if (hasModel("omnivoice")) S.model.value = "omnivoice";
    }
  } catch (err) {
    S.cloneStatus.textContent = "hata: " + err.message;
    S.save.disabled = false;
  }
}
