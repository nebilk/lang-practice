/* Shared, interactive word lookup popup.
 *
 * Every `.word-lookup` span in the app (dialogue bubbles, daily dialogues,
 * phrases and the vocabulary cards) opens this popup. Unlike the old static
 * tooltip it stays open until the user closes it and it offers real actions:
 * "Bilmiyorum" adds the word to the learning list, "Öğrendim" marks it known.
 */
import { api, icon, escapeHtml, toast } from "../core.js";

const cache = new Map();

let popup = null;
let anchor = null;
let onOutside = null;
let onKey = null;

function teardown() {
  if (onOutside) document.removeEventListener("pointerdown", onOutside, true);
  if (onKey) document.removeEventListener("keydown", onKey, true);
  onOutside = null;
  onKey = null;
  if (anchor && anchor.classList) anchor.classList.remove("word-popup-open");
  if (popup) popup.remove();
  popup = null;
  anchor = null;
}

export function hideWordPopup() {
  teardown();
}

async function lookup(word) {
  const key = word.toLowerCase();
  if (cache.has(key)) return cache.get(key);
  const data = await api.get(`/api/vocab/lookup?word=${encodeURIComponent(word)}`);
  const entry = {
    id: data.id ?? null,
    word: data.word || word,
    tr: data.tr || "",
    en: data.en || "",
    cefr: data.cefr ? String(data.cefr).toUpperCase() : "",
    found: data.found !== false,
    known: data.known === true,
  };
  cache.set(key, entry);
  return entry;
}

function place(el, anchorEl) {
  const margin = 8;
  const rect = anchorEl.getBoundingClientRect();
  const w = el.offsetWidth;
  const h = el.offsetHeight;
  let left = Math.min(Math.max(margin, rect.left), window.innerWidth - w - margin);
  let top = rect.top - h - 8;
  if (top < margin) top = rect.bottom + 8;
  if (top + h > window.innerHeight - margin) top = Math.max(margin, window.innerHeight - h - margin);
  el.style.left = `${Math.round(left)}px`;
  el.style.top = `${Math.round(top)}px`;
}

function bodyFor(entry, cleanWord) {
  if (!entry.found) {
    return `
      <div class="word-popup-body">Bu kelime sözlükte bulunamadı.</div>
      <div class="word-popup-actions">
        <button class="wp-btn" type="button" data-act="add-word">${icon("plus")} Sözlüğe ekle</button>
        <button class="wp-btn" type="button" data-act="close">${icon("x")} Kapat</button>
      </div>`;
  }

  const state = entry.known
    ? `<span class="wp-state">${icon("check")} Öğrendim</span>
       <button class="wp-btn" type="button" data-act="unknown" title="Bu kelimeyi tekrar öğrenme listesine al">${icon("refresh")} Tekrar öğren</button>`
    : `<button class="wp-btn" type="button" data-act="unknown" title="Bu kelimeyi bilmiyorum, öğrenme listeme ekle">${icon("x")} Bilmiyorum</button>
       <button class="wp-btn primary" type="button" data-act="known" title="Bu kelimeyi öğrendim olarak işaretle">${icon("check")} Öğrendim</button>`;

  return `
    <div class="word-popup-body">${escapeHtml(entry.tr || cleanWord)}</div>
    <div class="word-popup-actions">${state}</div>`;
}

function headFor(entry, cleanWord, cefr) {
  return `
    <div class="word-popup-head">
      <b>${escapeHtml(cleanWord)}</b>
      ${cefr ? `<span class="wp-cefr">${escapeHtml(cefr)}</span>` : ""}
    </div>`;
}

export async function showWordPopup(anchorEl, rawWord, opts = {}) {
  teardown();
  const cleanWord = String(rawWord || "").replace(/[^a-zA-Z']/g, "");
  if (!cleanWord) return;

  anchor = anchorEl;
  if (anchorEl && anchorEl.classList) anchorEl.classList.add("word-popup-open");

  popup = document.createElement("div");
  popup.className = "word-popup";
  popup.setAttribute("role", "dialog");
  popup.innerHTML = `${headFor(null, cleanWord, "")}
    <div class="word-popup-body muted">Aranıyor…</div>`;
  document.body.appendChild(popup);
  place(popup, anchorEl);

  onOutside = (e) => {
    if (popup && !popup.contains(e.target) && e.target !== anchorEl && !anchorEl?.contains(e.target)) {
      teardown();
    }
  };
  onKey = (e) => {
    if (e.key === "Escape") teardown();
  };
  document.addEventListener("pointerdown", onOutside, true);
  document.addEventListener("keydown", onKey, true);

  let entry;
  try {
    entry = await lookup(cleanWord);
  } catch (err) {
    if (!popup) return;
    popup.innerHTML = `${headFor(null, cleanWord, "")}
      <div class="word-popup-body">Kelime aranamadı: ${escapeHtml(err.message)}</div>
      <div class="word-popup-actions">
        <button class="wp-btn" type="button" data-act="close">${icon("x")} Kapat</button>
      </div>`;
    popup.addEventListener("click", (e) => {
      if (e.target.closest('[data-act="close"]')) teardown();
    });
    return;
  }

  // The word/span may have been removed while the request was in flight.
  if (!popup) return;

  popup.innerHTML = `${headFor(entry, cleanWord, entry.cefr)}${bodyFor(entry, cleanWord)}`;

  popup.addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-act]");
    if (!btn) return;
    const act = btn.dataset.act;
    if (act === "close") {
      teardown();
      return;
    }
    if (act === "add-word") {
      const tr = prompt(`${cleanWord} için Türkçe anlamı girin:`);
      if (!tr) return;
      btn.disabled = true;
      try {
        const added = await api.post("/api/vocab/add-word", {
          word: cleanWord,
          tr,
        });
        // Add to learning pool (known = 0 / Bilmiyorum)
        await api.post("/api/vocab/progress", { word_id: added.id, known: false });
        teardown();
        toast(
          `"${cleanWord}" sözlüğe eklendi ve öğrenme listenize alındı`,
          "success",
          2400
        );
        if (typeof opts.onChange === "function") {
          Promise.resolve(
            opts.onChange({
              word: cleanWord,
              known: false,
              entry: {
                ...entry,
                id: added.id,
                found: true,
                tr,
              },
            })
          ).catch(() => {});
        }
      } catch (err) {
        btn.disabled = false;
        toast("Eklenemedi: " + err.message, "error");
      }
      return;
    }
    if (!entry.id) {
      toast("Bu kelime kelime havuzunda yok.", "error");
      return;
    }
    const known = act === "known";
    btn.disabled = true;
    try {
      await api.post("/api/vocab/progress", { word_id: entry.id, known });
      entry.known = known;
      cache.set(cleanWord.toLowerCase(), entry);
      if (anchor && anchor.classList) {
        anchor.classList.toggle("is-known", known);
        anchor.classList.toggle("is-unknown", !known);
      }
      teardown();
      toast(
        known
          ? `"${cleanWord}" öğrendin olarak işaretlendi`
          : `"${cleanWord}" öğrenme listene eklendi`,
        "success",
        2400
      );
      if (typeof opts.onChange === "function") {
        Promise.resolve(opts.onChange({ word: cleanWord, known, entry })).catch(() => {});
      }
    } catch (err) {
      btn.disabled = false;
      toast("İşaretlenemedi: " + err.message, "error");
    }
  });
}
