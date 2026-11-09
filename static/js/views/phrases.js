/* Phrases view — Günlük Cümleler (CEFR seviyelerine göre, kullanıcıya özel ilerlemeli) */
import { api, icon, $, escapeHtml, toast, getCurrentUser } from "../core.js";
import { showWordPopup } from "../lib/word-popup.js";

const LEVELS = ["a1", "a2", "b1", "b2", "c1", "c2"];
const LEVEL_NAMES = {
  a1: "A1 (Başlangıç)",
  a2: "A2 (Elementary)",
  b1: "B1 (Ara Düzey)",
  b2: "B2 (Üst Ara Düzey)",
  c1: "C1 (İleri)",
  c2: "C2 (İleri Düzey)",
};
const BATCH = 8;

let root = null;
let state = {
  categories: [],       // category summaries (for stats display)
  selectedLevels: ["a1"],  // multiple CEFR levels can be selected
  allSentences: [],     // all sentences for selected levels (with known)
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
        <div class="eyebrow">${icon("activity")} Günlük Cümleler</div>
        <h1>Günlük Konuşma</h1>
        <p class="sub">Sokakta, iş yerinde, restoranda ve ulaşımda kullanacağın İngilizce cümleleri CEFR seviyelerine göre öğren. 'Bildiğim' olarak işaretleyerek ilerlemeni takip et.</p>
      </div>
      <div class="head-actions">
        <a class="btn ghost" href="#/dashboard">${icon("arrowRight")} Geri dön</a>
      </div>
    </div>

    <div class="phrase-stats" id="phraseStats">
      <div class="skeleton" style="height:70px;border-radius:16px"></div>
    </div>

    <!-- Seviye bandları (standart vocabulary UI: çoklu toggle seçimi) -->
    <div class="phrase-bands" id="phraseBands"></div>

    <div class="phrase-group-card card" id="phraseGroup">
      <div class="phrase-group-head">
        <div>
          <h2 id="phraseGroupTitle">A1</h2>
          <div id="phraseGroupProgress" class="muted"></div>
        </div>
      </div>
      <div class="phrase-search">
        <label class="field">
          <span>Ara (seçili seviyelerde)</span>
          <input id="phraseSearch" type="search" placeholder="Cümle, anlam veya bağlam ara..." autocomplete="off">
        </label>
      </div>
      <div class="phrase-grid" id="phraseGrid"></div>

      <div class="phrase-actions">
        <button class="btn primary" id="phraseLoadMore">${icon("refresh")} Daha fazla yükle</button>
      </div>

      <div id="phraseEmpty" hidden>
        <div class="card card-pad" style="text-align:center">
          <h2>🎉 Seçili seviyeleri tamamladın!</h2>
          <p class="sub">Seçtiğiniz seviyelerdeki tüm cümleleri öğrendin.</p>
        </div>
      </div>
    </div>
  `;
}

function wire() {
  // Level band clicks (standard UI: multiple toggle selection)
  document.getElementById("phraseBands").addEventListener("click", (e) => {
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
    $("#phraseSearch").value = "";
    renderBands();
    loadSelectedLevels();
  });

  // Search across all items in selected levels
  $("#phraseSearch").addEventListener("input", (e) => {
    state.q = e.target.value.trim();
    state.offset = 0;
    renderPhrases();
  });

  $("#phraseLoadMore").addEventListener("click", () => renderPhrases());
}

function renderBands() {
  const container = $("#phraseBands");
  // Compute per-level stats from allSentences (loaded for current selection)
  // For unloaded levels, use categories data
  container.innerHTML = LEVELS.map((l) => {
    // Count from allSentences if we have them for this level
    const levelItems = state.allSentences.filter(s => s.cefr === l);
    const loadedLearned = levelItems.filter(isKnown).length;
    const loadedTotal = levelItems.length;

    // Use categories data for total count (more accurate)
    const cat = state.categories.find(c => c.slug === l);
    const total = cat ? cat.total : loadedTotal;
    const learned = cat ? cat.learned : loadedLearned;
    const remaining = cat ? cat.remaining : Math.max(0, total - learned);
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
      api.get("/api/phrases/stats"),
      api.get("/api/phrases/categories"),
    ]);
    state.stats = stats;
    state.categories = cats || [];
    renderStats();
    renderBands();
    await loadSelectedLevels();
  } catch (err) {
    console.error(err);
    $("#phraseStats").innerHTML = `<div class="card card-pad"><h2>Yüklenemedi</h2><p class="sub">${escapeHtml(err.message)}</p></div>`;
  }
}

function renderStats() {
  const s = state.stats || {};
  const pct = s.total ? Math.round((s.learned / s.total) * 100) : 0;
  const byCat = (s.by_category || [])
    .map((c) => `<span class="chip">${escapeHtml(c.name_tr)}: ${c.n}</span>`)
    .join(" ");
  $("#phraseStats").innerHTML = `
    <div class="stat-grid vocab-stat-grid">
      ${statChip("layers", "Toplam Cümle", s.total || 0, "Günlük yaşam listesi")}
      ${statChip("target", "Öğrendik", s.learned || 0, "%${pct} tamamlandı")}
      ${statChip("activity", "Görüldük", s.seen || 0, "En az bir kez incelendi")}
    </div>
    <div class="phrase-levels" style="margin-top:10px">${byCat}</div>
  `;
}

function statChip(iconName, label, value, sub) {
  return `<div class="stat-card"><div class="stat-icon">${icon(iconName)}</div><div class="stat-body"><div class="stat-label">${label}</div><div class="stat-value">${value}</div><div class="stat-sub">${sub}</div></div></div>`;
}

async function loadSelectedLevels() {
  const levelsParam = state.selectedLevels.join(",");
  try {
    const all = await api.get(`/api/phrases/all?levels=${encodeURIComponent(levelsParam)}`);
    state.allSentences = all || [];
    state.offset = 0;
    renderBands();
    renderGroupHeader();
    renderPhrases();
  } catch (err) {
    console.error(err);
    $("#phraseGrid").innerHTML = `<div class="card card-pad"><h2>Yüklenemedi</h2><p class="sub">${escapeHtml(err.message)}</p></div>`;
  }
}

function isKnown(p) {
  return p.known === 1 || p.known === "1" || p.known === true;
}

function renderGroupHeader() {
  const levelNames = state.selectedLevels.map(l => LEVEL_NAMES[l] || l.toUpperCase()).join(", ");
  $("#phraseGroupTitle").textContent = levelNames || "Seviye seçin";

  const totalSelected = state.allSentences.length;
  const learnedSelected = state.allSentences.filter(isKnown).length;
  const remainingSelected = totalSelected - learnedSelected;
  const pct = totalSelected ? Math.round((learnedSelected / totalSelected) * 100) : 0;
  $("#phraseGroupProgress").textContent = `${learnedSelected}/${totalSelected} öğrenildi (%${pct}) · ${remainingSelected} cümle kaldı`;
}

function renderPhrases() {
  const grid = $("#phraseGrid");
  const q = state.q.toLowerCase();

  // Filter across ALL items in selected levels (not just displayed batch)
  const candidates = q
    ? state.allSentences.filter(s =>
        (s.en || "").toLowerCase().includes(q) ||
        (s.tr || "").toLowerCase().includes(q) ||
        (s.context || "").toLowerCase().includes(q)
      )
    : state.allSentences;

  // Take next BATCH unlearned items from current offset
  const items = [];
  let i = state.offset;
  while (items.length < BATCH && i < candidates.length) {
    const s = candidates[i];
    i++;
    if (!isKnown(s)) items.push(s);
  }
  state.offset = i;

  if (items.length === 0) {
    const totalUnlearned = state.allSentences.filter(s => !isKnown(s)).length;
    if (q) {
      grid.innerHTML = `<div class="card card-pad"><h2>Bulunamadı</h2><p class="sub">Bu aramaya uygun öğrenilmemiş cümle yok.</p></div>`;
    } else if (totalUnlearned === 0) {
      grid.innerHTML = `<div class="card card-pad"><h2>🎉 Tümünü tamamladın!</h2><p class="sub">Seçili seviyelerdeki tüm cümleleri öğrendin.</p></div>`;
    } else {
      grid.innerHTML = `<div class="card card-pad"><h2>Daha fazla yok</h2><p class="sub">Gösterilecek öğrenilmemiş cümle yok.</p></div>`;
    }
    $("#phraseLoadMore").hidden = true;
    return;
  }

  grid.hidden = false;
  grid.innerHTML = items.map(s => {
    const tokens = tokenizeTextP(s.en);
    const enHtml = tokens.map((t, i) => {
      let html = "";
      if (t.type === "word") {
        html = `<span class="word-lookup" data-word="${escapeHtml(t.text.toLowerCase())}">${escapeHtml(t.text)}</span>`;
      } else {
        html = escapeHtml(t.text);
      }
      if (i < tokens.length - 1 && t.type === "word" && tokens[i + 1].type === "word") html += " ";
      if (i < tokens.length - 1 && t.type === "punct" && tokens[i + 1].type === "word") html += " ";
      return html;
    }).join("");
    return `
    <article class="phrase-card" data-id="${s.id}">
      <div class="phrase-head">
        <div class="phrase-en">${enHtml}</div>
        <div class="phrase-cefr chip cefr-${s.cefr}">${s.cefr.toUpperCase()}</div>
        <button class="phrase-toggle icon-btn" title="Bildiğim olarak işaretle" aria-label="Bildiğim olarak işaretle">
          ${icon("lock")}
        </button>
      </div>
      <div class="phrase-body">
        <div class="phrase-tr"><b>Türkçe:</b> ${escapeHtml(s.tr)}</div>
        ${s.context ? `<div class="phrase-ctx"><b>Kullanım:</b> <i>${escapeHtml(s.context)}</i></div>` : ""}
      </div>
      <div class="phrase-foot">
        <button class="btn sm soft speak-btn" data-text="${escapeHtml(s.en)}" title="Dinle">${icon("play")} Dinle</button>
      </div>
    </article>
    `;
  }).join("");

  grid.querySelectorAll(".phrase-toggle").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const id = Number(btn.closest(".phrase-card").dataset.id);
      const s = candidates.find((x) => x.id === id);
      if (!s) return;
      togglePhrase(s, true);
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

  let remainingUnlearned = 0;
  for (let j = state.offset; j < candidates.length; j++) {
    if (!isKnown(candidates[j])) remainingUnlearned++;
  }
  $("#phraseLoadMore").hidden = remainingUnlearned === 0;
}

async function togglePhrase(sentence, known) {
  try {
    await api.post("/api/phrases/progress", { sentence_id: sentence.id, known });
    await loadSelectedLevels();
    state.stats = await api.get("/api/phrases/stats");
    renderStats();
    renderBands();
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
    btn.innerHTML = `${icon("play")} Yükleniyor...`;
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
