/* Daily Dialogues view — compact speech-bubble style, collapsible blocks */
import {
  api, icon, toast, escapeHtml,
} from "../core.js";
import { showWordPopup } from "./dialogue.js";

const FETCH_LIMIT = 50; // fetch all blocks from server at once, then filter client-side

let root = null;
let state = {
  scenarios: [],
  currentSlug: null,
  blocks: [],   // { cefr, lines: [...] }
  stats: null,
  openKeys: new Set(),
  phrasalVerbs: [],
  selectedLevels: ["a1"], // multiple CEFR levels can be selected
};

export function mount(el) {
  root = el;
  root.innerHTML = template();
  bind();
  loadScenarios();
  loadPhrasalVerbs();
}

export function show() {
  if (!root) return;
  if (!state.stats) loadStats();
  renderCEFRBands();
  if (state.currentSlug && state.blocks.length === 0) loadScenarioBatch(state.currentSlug);
}

export function hide() {}

function template() {
  return `
  <div class="page-head">
    <div>
      <div class="eyebrow">${icon("message-circle")} Günlük Diyaloglar</div>
      <h1>Karşılıklı Diyaloglar</h1>
      <p class="sub">Gerçek hayattan kısa diyaloglar. Konuşma balonları şeklinde; her bloğu açtıp kapatabilirsiniz.</p>
    </div>
    <div class="head-actions">
      <button class="btn ghost" id="ddStats">${icon("bar-chart-3")} İlerleme</button>
    </div>
  </div>

  <div class="dd-stats" id="ddStatsPanel" hidden>
    <div class="stat-card"><div class="stat-big" id="ddStatLearned">0</div><div class="stat-label">Edindiğiniz satır</div></div>
    <div class="stat-card"><div class="stat-big" id="ddStatSeen">0</div><div class="stat-label">Görüntülediğiniz satır</div></div>
    <div class="stat-card"><div class="stat-big" id="ddStatTotal">0</div><div class="stat-label">Toplam satır</div></div>
    <div class="stat-hint" id="ddStatHint"></div>
  </div>

  <div class="dd-bands" id="ddBands"></div>

  <div class="dd-panel" id="ddPanel" hidden>
    <div class="dd-panel-head">
      <button class="btn ghost sm" id="ddBack">${icon("arrow-left")} Geri</button>
      <h2 id="ddScenarioTitle"></h2>
      <div class="dd-level-bands" id="ddLevelBands"></div>

    </div>
    <div class="dd-blocks" id="ddBlocks"></div>
    <div class="dd-empty" id="ddEmpty" hidden><p>Bu kategoride gösterilecek yeni diyalog yok.</p></div>
  </div>
  `;
}

function bind() {
  document.getElementById("ddStats").addEventListener("click", () => {
    const p = document.getElementById("ddStatsPanel");
    p.hidden = !p.hidden;
    if (!p.hidden) loadStats();
  });

  document.getElementById("ddBack").addEventListener("click", () => {
    document.getElementById("ddPanel").hidden = true;
    document.getElementById("ddBands").hidden = false;
    state.currentSlug = null;
    state.blocks = [];
    state.openKeys.clear();
    document.getElementById("ddBlocks").innerHTML = "";
  });

  // CEFR level band toggle
  document.getElementById("ddLevelBands").addEventListener("click", (e) => {
    const band = e.target.closest(".dd-level-band");
    if (band) {
      e.stopPropagation();
      toggleLevel(band.dataset.level);
      return;
    }
  });

  document.getElementById("ddBlocks").addEventListener("click", async (e) => {
    // Block header toggle (collapsible)
    const header = e.target.closest(".dd-block-head");
    if (header) {
      e.stopPropagation();
      const key = header.dataset.key;
      const content = document.getElementById("dd-content-" + key);
      const isOpen = state.openKeys.has(key);
      if (isOpen) { state.openKeys.delete(key); content.hidden = true; }
      else { state.openKeys.add(key); content.hidden = false; }
      return;
    }

    // Mark single line known / unknown
    const mark = e.target.closest(".dd-mark");
    if (mark) {
      e.stopPropagation();
      const id = Number(mark.dataset.id);
      const line = findLine(id);
      if (!line) return;
      await toggleLine(line, !line.known);
      return;
    }

    // Play single line audio
    const play = e.target.closest(".dd-speak");
    if (play) {
      e.stopPropagation();
      const text = play.dataset.text;
      if (text) await playLine(text);
      return;
    }

    // Word lookup
    const span = e.target.closest(".word-lookup");
    if (span) {
      e.preventDefault();
      await showWordPopup(span, span.dataset.word);
      return;
    }
  });
}

function findLine(id) {
  for (const b of state.blocks) {
    const l = b.lines.find((x) => x.id === id);
    if (l) return l;
  }
  return null;
}

async function loadScenarios() {
  try {
    state.scenarios = await api.get("/api/dialogues/scenarios");
    renderBands();
  } catch (err) {
    toast("Senaryolar yüklenemedi: " + err.message, "error");
  }
}

async function loadStats() {
  try {
    state.stats = await api.get("/api/dialogues/stats");
    renderStats();
  } catch (err) {
    toast("İlerleme yüklenemedi: " + err.message, "error");
  }
}

function renderStats() {
  if (!state.stats) return;
  document.getElementById("ddStatLearned").textContent = state.stats.learned;
  document.getElementById("ddStatSeen").textContent = state.stats.seen;
  document.getElementById("ddStatTotal").textContent = state.stats.total;
  const pct = state.stats.total ? Math.round((state.stats.learned / state.stats.total) * 100) : 0;
  document.getElementById("ddStatHint").textContent = `Toplam ${state.stats.total} satırdan ${state.stats.learned}'ini öğrendiniz (%${pct}).`;
}

function renderBands() {
  const container = document.getElementById("ddBands");
  container.innerHTML = state.scenarios.map((c) => {
    const pct = c.total ? Math.round((c.learned / c.total) * 100) : 0;
    return `
    <div class="dd-band" data-slug="${c.slug}">
      <div class="dd-band-head">
        <div class="dd-band-icon">${icon(c.icon)}</div>
        <div class="dd-band-info">
          <div class="dd-band-name">${escapeHtml(c.name_tr)}</div>
          <div class="dd-band-meta">${c.learned}/${c.total} edindi · %${pct}</div>
        </div>
        <div class="dd-band-arrow">${icon("chevron-right")}</div>
      </div>
    </div>
    `;
  }).join("");

  container.querySelectorAll(".dd-band").forEach((band) => {
    band.addEventListener("click", () => {
      state.currentSlug = band.dataset.slug;
      state.offset = 0;
      state.blocks = [];
      state.openKeys.clear();
      document.getElementById("ddBlocks").innerHTML = "";
      document.getElementById("ddBands").hidden = true;
      document.getElementById("ddPanel").hidden = false;
      document.getElementById("ddScenarioTitle").textContent = state.scenarios.find(
        (c) => c.slug === state.currentSlug
      ).name_tr;
      renderCEFRBands();
      loadScenarioBatch(state.currentSlug);
    });
  });
}

const LEVELS = ["a1", "a2", "b1", "b2", "c1", "c2"];

function renderCEFRBands() {
  const container = document.getElementById("ddLevelBands");
  container.innerHTML = LEVELS.map((l) => {
    const active = state.selectedLevels.includes(l);
    const cls = ["dd-level-band", active ? "active" : ""].filter(Boolean).join(" ");
    return `
      <button class="${cls}" data-level="${l}" title="${l.toUpperCase()}" aria-pressed="${active}">
        ${l.toUpperCase()}
      </button>
    `;
  }).join("");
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
  state.offset = 0;
  state.blocks = [];
  state.openKeys.clear();
  document.getElementById("ddBlocks").innerHTML = "";
  renderCEFRBands();
  await loadScenarioBatch(state.currentSlug);
}

function groupIntoBlocks(lines) {
  const blocks = [];
  let cur = null;
  let lastOrder = null;
  for (const line of lines) {
    if (cur === null || lastOrder === null || line.line_order <= lastOrder) {
      cur = { cefr: line.cefr, lines: [] };
      blocks.push(cur);
    }
    cur.lines.push(line);
    lastOrder = line.line_order;
  }
  return blocks;
}

function sumRemaining(blocks, offset) {
  let remaining = 0;
  for (let i = offset; i < blocks.length; i++) {
    remaining += blocks[i].lines.length;
  }
  return remaining;
}

async function loadScenarioBatch(slug) {
  const container = document.getElementById("ddBlocks");
  const empty = document.getElementById("ddEmpty");

  container.innerHTML = `<div class="dd-loading">Yükleniyor…</div>`;
  empty.hidden = true;
  state.blocks = [];
  state.openKeys.clear();

  try {
    const levelsParam = state.selectedLevels.join(",");
    const data = await api.get(`/api/dialogues/next?scenario=${encodeURIComponent(slug)}&levels=${encodeURIComponent(levelsParam)}&limit=${FETCH_LIMIT}&offset=0`);
    const group = data[slug];
    if (!group || !group.lines || group.lines.length === 0) {
      container.innerHTML = "";
      empty.hidden = false;
      return;
    }

    const allBlocks = Array.isArray(group.blocks)
      ? group.blocks
      : groupIntoBlocks(group.lines);

    // Filter blocks by selected CEFR levels; all blocks load at once (max 4 per level)
    const filtered = allBlocks.filter((b) => state.selectedLevels.includes(b.cefr));
    state.blocks = filtered;

    container.innerHTML = filtered.map((b, i) => renderBlock(b, i)).join("");
  } catch (err) {
    toast("Satırlar yüklenemedi: " + err.message, "error");
  }
}

function renderBlock(block, idx) {
  const key = idx;
  const isOpen = state.openKeys.has(key);
  const cefrLabel = block.cefr.toUpperCase();
  const title = block.title_tr || `Diyalog ${block.dialogue_no || ""}`;
  const nKnown = block.lines.filter((l) => l.known).length;
  const nTotal = block.lines.length;
  return `
  <article class="dd-block">
    <div class="dd-block-head" data-key="${key}">
      <span class="dd-cefr chip cefr-${block.cefr}">${cefrLabel}</span>
      <span class="dd-block-title">${escapeHtml(title)}</span>
      <span class="dd-block-progress">${nKnown}/${nTotal}</span>
      <span class="dd-block-toggle">${isOpen ? icon("chevron-down") : icon("chevron-right")}</span>
    </div>
    <div id="dd-content-${key}" class="dd-block-content" ${isOpen ? "" : "hidden"}>
      ${block.lines.map((l) => renderBubble(l, key)).join("")}
    </div>
  </article>
  `;
}

function renderBubble(l, blockIdx) {
  const isA = l.speaker === "A";
  const side = isA ? "dd-bubble-a" : "dd-bubble-b";
  const markIcon = l.known ? icon("unlock") : icon("lock");
  const markTitle = l.known ? "Bilinmediği olarak işaretle" : "Bildiğim olarak işaretle";
  return `
  <div class="dd-bubble ${side}" data-id="${l.id}">
    <div class="dd-bubble-speaker">${isA ? "A" : "B"}</div>
    <div class="dd-bubble-main">
      <div class="dd-bubble-text">
        ${renderEnWords(l.en)}
      </div>
      <div class="dd-bubble-tr">${escapeHtml(l.tr)}</div>
      <div class="dd-bubble-foot">
        <button class="dd-speak btn sm soft" data-text="${escapeHtml(l.en)}" title="Dinle">${icon("play")}</button>
        <button class="dd-mark icon-btn" data-id="${l.id}" title="${markTitle}" aria-label="${markTitle}">${markIcon}</button>
      </div>
    </div>
  </div>
  `;
}

function renderEnWords(text) {
  const tokens = tokenizeText(text);
  let html = "";
  for (let i = 0; i < tokens.length; i++) {
    const t = tokens[i];
    if (t.type === "word") {
      html += `<span class="word-lookup" data-word="${escapeHtml(t.text.toLowerCase())}">${escapeHtml(t.text)}</span>`;
    } else {
      html += escapeHtml(t.text);
    }
    if (i < tokens.length - 1 && t.type === "word" && tokens[i + 1].type === "word") html += " ";
    if (i < tokens.length - 1 && t.type === "punct" && tokens[i + 1].type === "word") html += " ";
  }
  return html;
}

async function loadPhrasalVerbs() {
  try {
    const list = await api.get("/api/phrasal-verbs/list");
    if (Array.isArray(list)) {
      state.phrasalVerbs = list;
    }
  } catch (err) {
    console.warn("Phrasal verbs listesi yüklenemedi:", err);
  }
}

function tokenizeText(text) {
  const phrasalVerbs = state.phrasalVerbs || [];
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

async function toggleLine(line, known) {
  try {
    await api.post("/api/dialogues/progress", { line_id: line.id, known });
    state.stats = await api.get("/api/dialogues/stats");
    renderStats();
    // Re-render current blocks so mark icons update
    renderCurrentBlocks();
    toast(line.known ? "Bilinmediği olarak işaretlendi" : "Bildiğim olarak işaretlendi", "success", 1500);
  } catch (err) {
    toast("İşlem başarısız: " + err.message, "error");
  }
}

function renderCurrentBlocks() {
  const container = document.getElementById("ddBlocks");
  container.innerHTML = state.blocks.map((b, i) => renderBlock(b, i)).join("");
}

async function playLine(text) {
  const res = await api.post("/speak", { text, lang: "en", voice: "af_bella" });
  const audio = new Audio(`data:audio/wav;base64,${res.audio}`);
  audio.play().catch(() => {});
}
