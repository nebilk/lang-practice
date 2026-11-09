/* Vocabulary view — Kelime Öğrenme (seviyeli, kullanıcıya özel ilerlemeli) */
import { api, icon, $, escapeHtml, toast, getCurrentUser } from "../core.js";
import { showWordPopup } from "../lib/word-popup.js";

const LEVELS = ["a1", "a2", "b1", "b2", "c1", "c2"];
const BATCH = 12;

let root = null;
let state = {
  groups: {},     // cefr -> {label, words, returned, matching, remaining, total, learned}
  selectedLevels: ["a1"],  // multiple levels can be selected
  words: [],      // currently displayed words for selectedLevels + filter
  progress: [],
  stats: null,
  q: "",
  filter: "unlearned", // unlearned | learned | all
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
        <div class="eyebrow">${icon("book")} Kelime Öğrenme</div>
        <h1>Kelime Defteri</h1>
        <p class="sub">Oxford core kelimelerle kelime hazneni genişlet. Her kartta <b>Öğrendim</b> ile kelimeyi öğrendiklerine ekle; kelimeye tıklayarak anlamına ve aynı işlemlere ulaşabilirsin. Kelimeler yalnızca <b>Daha fazla yükle</b> dediğinde değişir; öğrendiklerini de filtreleyebilirsin.</p>
      </div>
      <div class="head-actions">
        <a class="btn ghost" href="#/dashboard">${icon("arrowRight")} Geri dön</a>
      </div>
    </div>

    <div class="vocab-stats" id="vocabStats">
      <div class="skeleton" style="height:70px;border-radius:16px"></div>
    </div>

    <div class="vocab-bands" id="vocabBands"></div>

    <div class="vocab-group-card card" id="vocabGroup">
      <div class="vocab-group-head">
        <div>
          <h2 id="vocabGroupTitle">A1</h2>
          <div id="vocabGroupProgress" class="muted"></div>
        </div>
      </div>
      <div class="vocab-controls">
        <div class="vocab-search">
          <label class="field">
            <span>Bu seviyede ara</span>
            <input id="vocabSearch" type="search" placeholder="Kelime veya çeviri ara..." autocomplete="off">
          </label>
        </div>
        <div class="vocab-filter" id="vocabFilter" role="group" aria-label="Kelime filtresi">
          <button type="button" class="active" data-filter="unlearned" aria-pressed="true">Öğrenmediklerim</button>
          <button type="button" data-filter="bilmiyorum" aria-pressed="false">Bilmiyorum</button>
          <button type="button" data-filter="learned" aria-pressed="false">Öğrendiklerim</button>
          <button type="button" data-filter="all" aria-pressed="false">Tümü</button>
        </div>
      </div>
      <div class="vocab-grid" id="vocabGrid"></div>

      <div class="vocab-actions">
        <button class="btn primary" id="vocabLoadMore">${icon("refresh")} Daha fazla yükle</button>
      </div>

      <div id="vocabEmpty" hidden>
        <div class="card card-pad" style="text-align:center">
          <h2>🎉 Seviyeyi tamamladın!</h2>
          <p class="sub">Bu seviyedeki tüm kelimeleri öğrendin. Sonraki seviyeye geçebilirsin.</p>
        </div>
      </div>
    </div>
  `;
}

function wire() {
  $("#vocabSearch").addEventListener("input", (e) => {
    state.q = e.target.value.trim();
    renderWords();
  });
  $("#vocabLoadMore").addEventListener("click", () =>
    loadLevelsBatch(state.selectedLevels, { append: true })
  );
  $("#vocabFilter").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-filter]");
    if (!btn || btn.dataset.filter === state.filter) return;
    state.filter = btn.dataset.filter;
    state.q = "";
    $("#vocabSearch").value = "";
    renderFilterButtons();
    loadLevelsBatch(state.selectedLevels);
  });

  // Bind once: the grid element survives re-renders, so binding inside
  // renderWords() would stack duplicate listeners on every render.
  $("#vocabGrid").addEventListener("click", async (e) => {
    const span = e.target.closest(".word-lookup");
    if (!span) return;
    e.preventDefault();
    await showWordPopup(span, span.dataset.word, {
      onChange: async ({ known, entry }) => {
        try {
          state.stats = await api.get("/api/vocab/stats");
          renderStats();
          const normalized = String(entry?.word || "").toLowerCase();
          const word = state.words.find(
            (w) => String(w.word || "").toLowerCase() === normalized
          );
          if (word) applyKnownState(word, known);
        } catch (_) { /* keep popup feedback even if refresh fails */ }
      },
    });
  });

  renderFilterButtons();
}

function renderFilterButtons() {
  document.querySelectorAll("#vocabFilter [data-filter]").forEach((btn) => {
    const active = btn.dataset.filter === state.filter;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-pressed", active ? "true" : "false");
  });
}

function filterLabel() {
  if (state.filter === "learned") return "Öğrendiklerim";
  if (state.filter === "all") return "Tümü";
  if (state.filter === "bilmiyorum") return "Bilmiyorum";
  return "Öğrenmediklerim";
}

function matchesFilter(word, filter) {
  if (filter === "learned") return !!word.known;
  if (filter === "unlearned") return !word.known;
  if (filter === "bilmiyorum") return !word.known;
  return true;
}

async function loadAll() {
  try {
    const [stats, progress, next] = await Promise.all([
      api.get("/api/vocab/stats"),
      api.get("/api/vocab/progress"),
      api.get("/api/vocab/next?known=0&limit=1"),
    ]);
    state.stats = stats;
    state.progress = progress;
    state.groups = next.groups || {};
    renderStats();
    renderBands();
    await loadLevelsBatch(state.selectedLevels);
  } catch (err) {
    console.error(err);
    $("#vocabStats").innerHTML = `<div class="card card-pad"><h2>Yüklenemedi</h2><p class="sub">${escapeHtml(err.message)}</p></div>`;
  }
}

function pickStartLevel() {
  for (const l of LEVELS) {
    const g = state.groups[l];
    if (g && g.remaining > 0) return l;
  }
  return LEVELS[0];
}

async function toggleLevel(level) {
  if (state.selectedLevels.includes(level)) {
    state.selectedLevels = state.selectedLevels.filter(l => l !== level);
    if (state.selectedLevels.length === 0) {
      state.selectedLevels = [level]; // keep at least one selected
    }
  } else {
    state.selectedLevels.push(level);
  }
  state.q = "";
  state.words = [];
  $("#vocabSearch").value = "";
  renderBands();
  await loadLevelsBatch(state.selectedLevels);
}

async function loadLevelsBatch(levels, { append = false } = {}) {
  const grid = $("#vocabGrid");
  const empty = $("#vocabEmpty");
  const loadMore = $("#vocabLoadMore");
  const cefrParam = levels.join(",");

  // "Bilmiyorum" and "Öğrendiklerim" filters span all CEFR levels at once.
  const crossLevel = state.filter === "bilmiyorum" || state.filter === "learned";

  if (!append) {
    state.words = [];
    state.crossLevelOffset = 0;
    state.crossLevelWords = null;
    state.crossLevelStats = null;
  }

  const knownMap = { unlearned: false, learned: true, all: null, bilmiyorum: false };
  const explicitMap = { bilmiyorum: true };
  const known = knownMap[state.filter];
  const explicitUnknown = explicitMap[state.filter] === true;

  grid.innerHTML = `<div class="skeleton" style="height:140px;border-radius:16px;margin-bottom:10px"></div>`;
  empty.hidden = true;
  loadMore.hidden = true;

  try {
    if (crossLevel) {
      // Fetch all selected levels once, then paginate locally.
      if (!state.crossLevelWords) {
        const qs = new URLSearchParams({ limit: 200, offset: "0" });
        qs.set("cefr", cefrParam);
        if (known !== null) qs.set("known", known ? "1" : "0");
        if (explicitUnknown) qs.set("explicit_unknown", "1");

        const res = await api.get(`/api/vocab/next?${qs.toString()}`);

        const allWords = [];
        let totalMatching = 0;
        let totalLearned = 0;
        let totalTotal = 0;
        for (const l of levels) {
          const g = res.groups[l];
          if (g) {
            state.groups[l] = g;
            allWords.push(...(g.words || []));
            totalMatching += g.matching || 0;
            totalLearned += g.learned || 0;
            totalTotal += g.total || 0;
          }
        }
        state.crossLevelWords = allWords;
        state.crossLevelStats = { totalMatching, totalLearned, totalTotal };
      }

      const stats = state.crossLevelStats;
      const allWords = state.crossLevelWords;
      const offset = state.crossLevelOffset || 0;

      const pageWords = allWords.slice(offset, offset + BATCH);
      if (append) {
        state.words = [...state.words, ...pageWords];
      } else {
        state.words = pageWords;
      }
      state.crossLevelOffset = (state.crossLevelOffset || 0) + pageWords.length;

      renderBands();
      const levelNames = levels.map(l => l.toUpperCase()).join(", ");
      $("#vocabGroupTitle").textContent = levelNames;
      const pct = stats.totalTotal ? Math.round((stats.totalLearned / stats.totalTotal) * 100) : 0;
      $("#vocabGroupProgress").textContent = `${filterLabel()}: ${stats.totalMatching} kelime · Öğrenildi: ${stats.totalLearned}/${stats.totalTotal} (%${pct})`;

      renderWords();

      const hasMore = stats.totalMatching > state.crossLevelOffset;
      loadMore.hidden = !hasMore;

      if (state.words.length === 0) {
        grid.hidden = true;
        loadMore.hidden = true;
        empty.hidden = false;
        return;
      }
      grid.hidden = false;
      return;
    }

    // ---- Seviye bazlı yükleme (Öğrenmediklerim / Tümü) ----
    const qs = new URLSearchParams({
      cefr: cefrParam,
      limit: BATCH,
      offset: String(state.words.filter((w) => matchesFilter(w, state.filter)).length),
    });
    if (known !== null) qs.set("known", known ? "1" : "0");
    if (explicitUnknown) qs.set("explicit_unknown", "1");

    const res = await api.get(`/api/vocab/next?${qs.toString()}`);

    const newWords = [];
    let totalMatching = 0;
    for (const l of levels) {
      const g = res.groups[l];
      if (g) {
        state.groups[l] = g;
        newWords.push(...(g.words || []));
        totalMatching += g.matching || 0;
      }
    }

    if (append) {
      state.words = [...state.words, ...newWords];
    } else {
      state.words = newWords;
    }

    renderBands();
    const levelNames = levels.map(l => l.toUpperCase()).join(", ");
    $("#vocabGroupTitle").textContent = levelNames;

    const shown = state.words.filter((w) => matchesFilter(w, state.filter)).length;
    const hasMore = totalMatching > shown;
    loadMore.hidden = !hasMore;

    renderWords();

    if (state.words.length === 0) {
      grid.hidden = true;
      loadMore.hidden = true;
      empty.hidden = false;
      return;
    }
    grid.hidden = false;
  } catch (err) {
    grid.innerHTML = `<div class="card card-pad"><h2>Yüklenemedi</h2><p class="sub">${escapeHtml(err.message)}</p></div>`;
  }
}

function renderStats() {
  const s = state.stats || {};
  const pct = s.total_words ? Math.round((s.learned / s.total_words) * 100) : 0;
  const byLevel = (s.by_level || []).map((l) => `<span class="chip">${l.cefr.toUpperCase()}: ${l.n}</span>`).join(" ");
  $("#vocabStats").innerHTML = `
    <div class="stat-grid vocab-stat-grid">
      ${statChip("layers", "Toplam kelime", s.total_words || 0, "Oxford core listesi")}
      ${statChip("target", "Öğrendik", s.learned || 0, "%${pct} tamamlandı")}
      ${statChip("activity", "Görüldük", s.seen || 0, "En az bir kez incelendi")}
    </div>
    <div class="vocab-levels" style="margin-top:10px">${byLevel}</div>
  `;
}

function statChip(iconName, label, value, sub) {
  return `<div class="stat-card"><div class="stat-icon">${icon(iconName)}</div><div class="stat-body"><div class="stat-label">${label}</div><div class="stat-value">${value}</div><div class="stat-sub">${sub}</div></div></div>`;
}

function renderBands() {
  const bands = $("#vocabBands");
  bands.innerHTML = LEVELS.map((l) => {
    const g = state.groups[l];
    const learned = g ? g.learned : 0;
    const total = g ? g.total : 0;
    const remaining = g ? g.remaining : 0;
    const done = remaining === 0 && total > 0;
    const active = state.selectedLevels.includes(l);
    const cls = ["band", done ? "done" : "", active ? "active" : ""].filter(Boolean).join(" ");
    const pct = total ? Math.round((learned / total) * 100) : 0;
    return `
      <button class="${cls}" data-level="${l}" title="${l.toUpperCase()} — ${learned}/${total} öğrenildi" aria-pressed="${active}">
        <span class="band-label">${l.toUpperCase()}</span>
        <span class="band-count">${learned}/${total} (%${pct})</span>
      </button>
    `;
  }).join("");
  bands.querySelectorAll(".band").forEach((b) => {
    b.addEventListener("click", () => toggleLevel(b.dataset.level));
  });
}

function renderGroupHeader(g) {
  $("#vocabGroupTitle").textContent = g.label;
  const pct = g.total ? Math.round((g.learned / g.total) * 100) : 0;
  $("#vocabGroupProgress").textContent = `${filterLabel()}: ${g.matching} kelime · Öğrenildi: ${g.learned}/${g.total} (%${pct})`;
}

function renderWords() {
  const grid = $("#vocabGrid");
  let words = state.words.filter((w) => matchesFilter(w, state.filter));
  if (state.q) {
    const q = state.q.toLowerCase();
    words = words.filter(
      (w) =>
        (w.word || "").toLowerCase().includes(q) ||
        (w.tr || "").toLowerCase().includes(q) ||
        (w.en || "").toLowerCase().includes(q)
    );
  }

  if (words.length === 0) {
    if (state.q) {
      grid.innerHTML = `<div class="card card-pad"><h2>Bulunamadı</h2><p class="sub">Bu aramaya uygun kelime yok.</p></div>`;
    } else if (state.filter === "learned") {
      grid.innerHTML = `<div class="card card-pad"><h2>Henüz öğrenilmiş kelime yok</h2><p class="sub">Kartlarda "Öğrendim" diyerek kelimeleri öğrendiklerinize ekleyebilirsiniz.</p></div>`;
    } else if (state.filter === "bilmiyorum") {
      grid.innerHTML = `<div class="card card-pad"><h2>Henüz bilmediğiniz kelime yok</h2><p class="sub">Kelime kartlarında "Bilmiyorum" diyettiğiniz kelimeler buraya gelir.</p></div>`;
    } else {
      grid.innerHTML = `<div class="card card-pad"><h2>Kelime yok</h2><p class="sub">Bu seviyede şu anda gösterilecek kelime yok.</p></div>`;
    }
    return;
  }

  grid.innerHTML = words.map((w) => `
    <article class="vocab-card${w.known ? " is-learned" : ""}" data-id="${w.id}">
      <div class="vocab-head">
        <div class="vocab-word"><span class="word-lookup" data-word="${escapeHtml(w.word.toLowerCase())}">${escapeHtml(w.word)}</span></div>
        <div class="vocab-head-chips">
          <div class="vocab-cefr chip cefr-${w.cefr}">${w.cefr.toUpperCase()}</div>
          ${w.known ? `<span class="vocab-known-chip">Öğrenildi</span>` : ""}
        </div>
      </div>
      <div class="vocab-body">
        <div class="vocab-tr"><b>Türkçe:</b> ${escapeHtml(w.tr)}</div>
        <div class="vocab-en"><b>İngilizce:</b> ${escapeHtml(w.en)}</div>
        ${w.example ? `<div class="vocab-ex"><b>Örnek:</b> <i>${escapeHtml(w.example)}</i></div>` : ""}
      </div>
      <div class="vocab-foot">
        <span class="muted">Görüntüleme: ${w.times_seen || 0}</span>
        <div class="vocab-foot-actions">
          <button class="btn sm soft speak-btn" data-word="${escapeHtml(w.word)}" title="Dinle">${icon("play")} Dinle</button>
          <button class="btn sm ${w.known ? "soft" : "primary"} learn-btn" data-id="${w.id}" data-known="${w.known}" title="${w.known ? "Bu kelimeyi tekrar öğrenme listesine al" : "Bu kelimeyi öğrendim olarak işaretle"}">${icon(w.known ? "refresh" : "check")} ${w.known ? "Tekrar öğren" : "Öğrendim"}</button>
        </div>
      </div>
    </article>
  `).join("");

  grid.querySelectorAll(".learn-btn").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const id = Number(btn.dataset.id);
      const w = state.words.find((x) => x.id === id);
      if (!w) return;
      toggleWord(w, !w.known);
    });
  });

  grid.querySelectorAll(".speak-btn").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      speak(btn.dataset.word, btn);
    });
  });
}

async function toggleWord(word, known) {
  try {
    await api.post("/api/vocab/progress", { word_id: word.id, known });
    applyKnownState(word, known);
    state.stats = await api.get("/api/vocab/stats");
    renderStats();
    renderBands();
    toast(
      known ? `"${word.word}" öğrendin olarak işaretlendi` : `"${word.word}" öğrenme listene eklendi`,
      "success",
      1800
    );
  } catch (err) {
    toast("İşlem başarısız: " + err.message, "error");
  }
}

function applyKnownState(word, known) {
  word.known = known;
  if (known) {
    word.times_seen = (word.times_seen || 0) + 1;
  }

  // Update the correct CEFR level's group stats.
  const level = word.cefr ? String(word.cefr).toLowerCase() : state.selectedLevels[0];
  const g = state.groups[level];
  if (g) {
    if (known) {
      g.learned = (g.learned || 0) + 1;
      g.matching = Math.max(0, (g.matching || 0) - 1);
    } else {
      g.learned = Math.max(0, (g.learned || 0) - 1);
      g.matching = (g.matching || 0) + 1;
    }
  }

  // Update cross-level cached stats if in cross-level mode.
  if (state.crossLevelStats) {
    if (known) {
      state.crossLevelStats.totalLearned = (state.crossLevelStats.totalLearned || 0) + 1;
      state.crossLevelStats.totalMatching = Math.max(0, (state.crossLevelStats.totalMatching || 0) - 1);
    } else {
      state.crossLevelStats.totalLearned = Math.max(0, (state.crossLevelStats.totalLearned || 0) - 1);
      state.crossLevelStats.totalMatching = (state.crossLevelStats.totalMatching || 0) + 1;
    }
  }

  renderWords();
  if (state.filter === "bilmiyorum" || state.filter === "learned") {
    // Cross-level header.
    $("#vocabGroupTitle").textContent = "Tüm Seviyeler";
    const stats = state.crossLevelStats;
    const pct = stats.totalTotal ? Math.round((stats.totalLearned / stats.totalTotal) * 100) : 0;
    $("#vocabGroupProgress").textContent = `${filterLabel()}: ${stats.totalMatching} kelime · Öğrenildi: ${stats.totalLearned}/${stats.totalTotal} (%${pct})`;
  } else {
    renderGroupHeader(g);
  }
  const shown = state.words.filter((w) => matchesFilter(w, state.filter)).length;
  const hasMore = state.crossLevelStats
    ? state.crossLevelStats.totalMatching > state.crossLevelOffset
    : (g ? g.matching : 0) > shown;
  $("#vocabLoadMore").hidden = !hasMore;
}

// Track currently playing audio and button states to prevent overlapping
const speaking = new Map(); // text -> { audio, button }

async function speak(word, btn) {
  // If already playing this text, stop it
  if (speaking.has(word)) {
    const prev = speaking.get(word);
    prev.audio.pause();
    prev.audio.currentTime = 0;
    if (prev.btn) {
      prev.btn.disabled = false;
      prev.btn.innerHTML = `${icon("play")} Dinle`;
    }
    speaking.delete(word);
    return;
  }

  // Disable button and show loading state
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `${icon("refresh")} Yükleniyor...`;
  }

  try {
    const res = await api.post("/speak", { text: word, lang: "en", voice: "af_bella" });
    const audio = new Audio(`data:audio/wav;base64,${res.audio}`);

    // Track this playback
    speaking.set(word, { audio, button: btn });

    audio.play().catch(() => {});

    audio.onended = () => {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `${icon("play")} Dinle`;
      }
      speaking.delete(word);
    };
    audio.onerror = () => {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `${icon("play")} Dinle`;
      }
      speaking.delete(word);
    };
  } catch (err) {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `${icon("play")} Dinle`;
    }
    speaking.delete(word);
  }
}
