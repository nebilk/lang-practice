/* Phrasal Verbs view — Seviyelere göre phrasal verb öğrenme (A1–C2) */
import { api, icon, $, escapeHtml, toast, getCurrentUser } from "../core.js";
import { showWordPopup } from "../lib/word-popup.js";

const BATCH = 8;

const LEVELS = ["a1", "a2", "b1", "b2", "c1", "c2"];
const LEVEL_NAMES = {
  a1: "A1 (Başlangıç)",
  a2: "A2 (Elementary)",
  b1: "B1 (Ara Düzey)",
  b2: "B2 (Üst Ara Düzey)",
  c1: "C1 (İleri)",
  c2: "C2 (İleri Düzey)",
};

let root = null;
let state = {
  categories: [],
  selectedLevels: ["a1"],   // multiple CEFR levels can be selected
  allPhrasals: [],          // all phrasal verbs for selected levels (with known)
  offset: 0,
  stats: null,
  q: "",
};

export function mount(el) {
  root = el;
  root.innerHTML = skeleton();
  wire();
}

export function show() {
  loadAll();
}

export function hide() {}

function skeleton() {
  return `
    <div class="page-head">
      <div>
        <div class="eyebrow">${icon("activity")} Phrasal Verbs</div>
        <h1>Phrasal Verbs (A1–C2)</h1>
        <p class="sub">İngilizcede sık kullanılan iki ve üç kelimelik fiilleri CEFR seviyelerine göre öğren. 'Bildiğim' olarak işaretleyerek ilerlemeni takip et.</p>
      </div>
      <div class="head-actions">
        <a class="btn ghost" href="#/dashboard">${icon("arrowRight")} Geri dön</a>
      </div>
    </div>

    <div class="phrasal-stats" id="phrasalStats">
      <div class="skeleton" style="height:70px;border-radius:16px"></div>
    </div>

    <!-- Seviye bandları (standart UI: çoklu toggle seçimi) -->
    <div class="phrasal-bands" id="phrasalBands"></div>

    <div class="phrasal-group-card card" id="phrasalGroup">
      <div class="phrasal-group-head">
        <div>
          <h2 id="phrasalGroupTitle">Seviyeler</h2>
          <div id="phrasalGroupProgress" class="muted"></div>
        </div>
      </div>
      <div class="phrasal-search">
        <label class="field">
          <span>Ara (tüm seçili seviyelerde)</span>
          <input id="phrasalSearch" type="search" placeholder="Phrasal verb, anlam veya örnek cümle ara..." autocomplete="off">
        </label>
      </div>
      <div class="phrasal-grid" id="phrasalGrid"></div>

      <div class="phrasal-actions">
        <button class="btn primary" id="phrasalLoadMore">${icon("refresh")} Daha fazla yükle</button>
      </div>

      <div id="phrasalEmpty" hidden>
        <div class="card card-pad" style="text-align:center">
          <h2>🎉 Seçili seviyeleri tamamladın!</h2>
          <p class="sub">Seçtiğiniz seviyelerdeki tüm phrasal verbleri öğrendin.</p>
        </div>
      </div>
    </div>
  `;
}

function wire() {
  // Level band clicks (standard UI: multiple toggle selection)
  document.getElementById("phrasalBands").addEventListener("click", (e) => {
    const band = e.target.closest("[data-level]");
    if (!band) return;
    const lvl = band.dataset.level;
    if (state.selectedLevels.includes(lvl)) {
      state.selectedLevels = state.selectedLevels.filter(l => l !== lvl);
      if (state.selectedLevels.length === 0) {
        state.selectedLevels = [lvl]; // keep at least one selected
      }
    } else {
      state.selectedLevels.push(lvl);
    }
    state.q = "";
    state.offset = 0;
    $("#phrasalSearch").value = "";
    renderBands();
    loadSelectedLevels();
  });

  // Search across all items in the selected levels
  $("#phrasalSearch").addEventListener("input", (e) => {
    state.q = e.target.value.trim();
    state.offset = 0;
    renderPhrasals();
  });

  $("#phrasalLoadMore").addEventListener("click", () => renderPhrasals());
}

function renderBands() {
  const container = $("#phrasalBands");
  container.innerHTML = LEVELS.map((l) => {
    const cat = state.categories.find((c) => c.slug === l);
    const total = cat ? cat.total : 0;
    const learned = cat ? cat.learned : 0;
    const remaining = cat ? cat.remaining : total;
    const done = remaining === 0 && total > 0;
    const active = state.selectedLevels.includes(l);
    const pct = total ? Math.round((learned / total) * 100) : 0;
    const cls = ["band", done ? "done" : "", active ? "active" : ""].filter(Boolean).join(" ");
    return `
      <button class="${cls}" data-level="${l}" title="${l.toUpperCase()} — ${learned}/${total} öğrenildi" aria-pressed="${active}">
        <span class="band-label">${l.toUpperCase()}</span>
        <span class="band-count">${learned}/${total} (%${pct})</span>
      </button>
    `;
  }).join("");
}

async function loadAll() {
  try {
    const [stats, cats] = await Promise.all([
      api.get("/api/phrasal-verbs/stats"),
      api.get("/api/phrasal-verbs/categories"),
    ]);
    state.stats = stats;
    state.categories = cats || [];
    renderStats();
    renderBands();
    await loadSelectedLevels();
  } catch (err) {
    console.error(err);
    $("#phrasalStats").innerHTML = `<div class="card card-pad"><h2>Yüklenemedi</h2><p class="sub">${escapeHtml(err.message)}</p></div>`;
  }
}

function renderStats() {
  const s = state.stats || {};
  const pct = s.total ? Math.round((s.learned / s.total) * 100) : 0;
  $("#phrasalStats").innerHTML = `
    <div class="stat-grid vocab-stat-grid">
      ${statChip("layers", "Toplam Phrasal Verb", s.total || 0, "A1–C2 seviyelerinde")}
      ${statChip("target", "Öğrendik", s.learned || 0, "%${pct} tamamlandı")}
      ${statChip("activity", "Görüldük", s.seen || 0, "En az bir kez incelendi")}
    </div>
  `;
}

function statChip(iconName, label, value, sub) {
  return `<div class="stat-card"><div class="stat-icon">${icon(iconName)}</div><div class="stat-body"><div class="stat-label">${label}</div><div class="stat-value">${value}</div><div class="stat-sub">${sub}</div></div></div>`;
}

async function loadSelectedLevels() {
  const levelsParam = state.selectedLevels.join(",");
  try {
    const all = await api.get(`/api/phrasal-verbs/all?levels=${encodeURIComponent(levelsParam)}`);
    state.allPhrasals = all || [];
    state.offset = 0;
    renderBands();
    renderGroupHeader();
    renderPhrasals();
  } catch (err) {
    console.error(err);
    $("#phrasalGrid").innerHTML = `<div class="card card-pad"><h2>Yüklenemedi</h2><p class="sub">${escapeHtml(err.message)}</p></div>`;
  }
}

function isKnown(p) {
  return p.known === 1 || p.known === "1" || p.known === true;
}

function renderGroupHeader() {
  const levelNames = state.selectedLevels.map(l => LEVEL_NAMES[l] || l.toUpperCase()).join(", ");
  $("#phrasalGroupTitle").textContent = levelNames || "Seviye seçin";

  const totalSelected = state.allPhrasals.length;
  const learnedSelected = state.allPhrasals.filter(isKnown).length;
  const remainingSelected = totalSelected - learnedSelected;
  const pct = totalSelected ? Math.round((learnedSelected / totalSelected) * 100) : 0;
  $("#phrasalGroupProgress").textContent = `${learnedSelected}/${totalSelected} öğrenildi (%${pct}) · ${remainingSelected} phrasal verb kaldı`;
}

function renderPhrasals() {
  const grid = $("#phrasalGrid");
  const q = state.q.toLowerCase();

  // Filter across ALL items in selected levels (not just displayed batch)
  const candidates = q
    ? state.allPhrasals.filter(p =>
        (p.word || "").toLowerCase().includes(q) ||
        (p.tr || "").toLowerCase().includes(q) ||
        (p.en || "").toLowerCase().includes(q) ||
        (p.example || "").toLowerCase().includes(q)
      )
    : state.allPhrasals;

  // Take next BATCH unlearned items from current offset
  const items = [];
  let i = state.offset;
  while (items.length < BATCH && i < candidates.length) {
    const p = candidates[i];
    i++;
    if (!isKnown(p)) items.push(p);
  }
  state.offset = i;

  if (items.length === 0) {
    const totalUnlearned = state.allPhrasals.filter(p => !isKnown(p)).length;
    if (q) {
      grid.innerHTML = `<div class="card card-pad"><h2>Bulunamadı</h2><p class="sub">Bu aramaya uygun öğrenilmemiş phrasal verb yok.</p></div>`;
    } else if (totalUnlearned === 0) {
      grid.innerHTML = `<div class="card card-pad"><h2>🎉 Tümünü tamamladın!</h2><p class="sub">Seçili seviyelerdeki tüm phrasal verbleri öğrendin.</p></div>`;
    } else {
      grid.innerHTML = `<div class="card card-pad"><h2>Daha fazla yok</h2><p class="sub">Gösterilecek öğrenilmemiş phrasal verb yok.</p></div>`;
    }
    $("#phrasalLoadMore").hidden = true;
    return;
  }

  grid.hidden = false;
  grid.innerHTML = items.map(p => {
    const exTokens = tokenizeTextP(p.example || "");
    const exHtml = exTokens.map((t, i) => {
      let html = "";
      if (t.type === "word") {
        html = `<span class="word-lookup" data-word="${escapeHtml(t.text.toLowerCase())}">${escapeHtml(t.text)}</span>`;
      } else {
        html = escapeHtml(t.text);
      }
      if (i < exTokens.length - 1 && t.type === "word" && exTokens[i + 1].type === "word") html += " ";
      if (i < exTokens.length - 1 && t.type === "punct" && exTokens[i + 1].type === "word") html += " ";
      return html;
    }).join("");
    return `
    <article class="phrasal-card" data-id="${p.id}">
      <div class="phrasal-head">
        <div class="phrasal-word">${escapeHtml(p.word)}</div>
        <div class="phrasal-cefr chip cefr-${p.cefr}">${p.cefr.toUpperCase()}</div>
        <button class="phrasal-toggle icon-btn" title="Bildiğim olarak işaretle" aria-label="Bildiğim olarak işaretle">
          ${icon("lock")}
        </button>
      </div>
      <div class="phrasal-body">
        <div class="phrasal-tr"><b>Anlam:</b> ${escapeHtml(p.tr)}</div>
        <div class="phrasal-en"><b>İngilizce:</b> ${escapeHtml(p.en)}</div>
        <div class="phrasal-ex"><b>Örnek:</b> <i>${exHtml}</i></div>
      </div>
      <div class="phrasal-foot">
        <button class="btn sm soft speak-btn" data-text="${escapeHtml(p.word)}" title="Dinle">${icon("play")} Dinle</button>
      </div>
    </article>
    `;
  }).join("");

  grid.querySelectorAll(".phrasal-toggle").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const id = Number(btn.closest(".phrasal-card").dataset.id);
      const p = candidates.find((x) => x.id === id);
      if (!p) return;
      togglePhrasal(p, true);
    });
  });

  grid.querySelectorAll(".speak-btn").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      speak(btn.dataset.text, btn);
    });
  });

  grid.addEventListener("click", async (e) => {
    const span = e.target.closest(".word-lookup");
    if (!span) return;
    e.preventDefault();
    await showWordPopup(span, span.dataset.word);
  });

  // Hide load more if no more unlearned items remain in candidates
  let remainingUnlearned = 0;
  for (let j = state.offset; j < candidates.length; j++) {
    if (!isKnown(candidates[j])) remainingUnlearned++;
  }
  $("#phrasalLoadMore").hidden = remainingUnlearned === 0;
}

async function togglePhrasal(phrasal, known) {
  try {
    await api.post("/api/phrasal-verbs/progress", { phrasal_id: phrasal.id, known });
    await loadSelectedLevels();
    state.stats = await api.get("/api/phrasal-verbs/stats");
    renderStats();
    toast("Bildiğim olarak işaretlendi", "success", 1500);
  } catch (err) {
    toast("İşlem başarısız: " + err.message, "error");
  }
}

function tokenizeTextP(text) {
  const tokens = [];
  const regex = /(\w+|[^\w\s]+)/g;
  let match;
  while ((match = regex.exec(text)) !== null) {
    tokens.push({ type: /\w/.test(match[1]) ? "word" : "punct", text: match[1] });
  }
  return tokens;
}

// Track currently playing audio and button states to prevent overlapping
const speaking = new Map(); // text -> { audio, button }

async function speak(text, btn) {
  if (speaking.has(text)) {
    const prev = speaking.get(text);
    prev.audio.pause();
    prev.audio.currentTime = 0;
    if (prev.btn) {
      prev.btn.disabled = false;
      prev.btn.innerHTML = `${icon("play")} Dinle`;
    }
    speaking.delete(text);
    return;
  }

  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `${icon("refresh")} Yükleniyor...`;
  }

  try {
    const res = await api.post("/speak", { text, lang: "en", voice: "af_bella" });
    const audio = new Audio(`data:audio/wav;base64,${res.audio}`);

    speaking.set(text, { audio, button: btn });

    audio.play().catch(() => {});

    audio.onended = () => {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `${icon("play")} Dinle`;
      }
      speaking.delete(text);
    };
    audio.onerror = () => {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `${icon("play")} Dinle`;
      }
      speaking.delete(text);
    };
  } catch (err) {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `${icon("play")} Dinle`;
    }
    speaking.delete(text);
  }
}
