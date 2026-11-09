import { icon, $, api, setCurrentUser } from "./core.js";
import * as dashboard from "./views/dashboard.js";
import * as dialogue from "./views/dialogue.js";
import * as pronunciation from "./views/pronunciation.js";
import * as tts from "./views/tts.js";
import * as voices from "./views/voices.js";
import * as vocabulary from "./views/vocabulary.js";
import * as phrases from "./views/phrases.js";
import * as phrasalVerbs from "./views/phrasal-verbs.js";
import * as dailyDialogues from "./views/daily-dialogues.js";

const VIEWS = [
  { id: "dashboard", label: "Genel Bakış", icon: "dashboard", mod: dashboard },
  { id: "dialogue", label: "Diyalog", icon: "dialogue", mod: dialogue, badge: "Canlı" },
  { id: "pronunciation", label: "Telaffuz", icon: "pronunciation", mod: pronunciation },
  { id: "tts", label: "Metin → Ses", icon: "tts", mod: tts },
  { id: "voices", label: "Ses Stüdyosu", icon: "voices", mod: voices },
  { id: "vocabulary", label: "Kelime Öğrenme", icon: "book", mod: vocabulary },
  { id: "phrases", label: "Günlük Cümleler", icon: "activity", mod: phrases },
  { id: "phrasal-verbs", label: "Phrasal Verbs", icon: "git-branch", mod: phrasalVerbs },
  { id: "daily-dialogues", label: "Günlük Diyaloglar", icon: "message-circle", mod: dailyDialogues },
];

const mounted = new Map();
let current = null;

/* ---------------------------------------------------------------- theme */

const THEME_KEY = "lingualab-theme";

function preferredTheme() {
  const saved = localStorage.getItem(THEME_KEY);
  if (saved === "light" || saved === "dark") return saved;
  return window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
}

function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  localStorage.setItem(THEME_KEY, theme);
  const btn = $("#themeToggle");
  if (btn) {
    btn.innerHTML = theme === "dark"
      ? `${icon("sun")}<span>Açık tema</span>`
      : `${icon("moon")}<span>Koyu tema</span>`;
  }
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute("content", theme === "dark" ? "#080b11" : "#f4f6fb");
}

/* ---------------------------------------------------------------- shell */

function buildShell() {
  $("#brandMark").innerHTML = icon("waveform");
  $("#brandMarkMobile").innerHTML = icon("waveform");
  $("#menuBtn").innerHTML = icon("menu");

  const nav = $("#nav");
  nav.innerHTML = VIEWS.map(
    (v) => `<a class="nav-item" href="#/${v.id}" data-view="${v.id}">
      ${icon(v.icon)}<span>${v.label}</span>${v.badge ? `<span class="nav-badge">${v.badge}</span>` : ""}
    </a>`
  ).join("");

  $("#themeToggle").addEventListener("click", () => {
    applyTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
  });

  const sidebar = $("#sidebar");
  const scrim = $("#scrim");
  const closeMenu = () => {
    sidebar.classList.remove("open");
    scrim.classList.remove("show");
  };
  $("#menuBtn").addEventListener("click", () => {
    sidebar.classList.toggle("open");
    scrim.classList.toggle("show", sidebar.classList.contains("open"));
  });
  scrim.addEventListener("click", closeMenu);
  nav.addEventListener("click", (e) => {
    if (e.target.closest("a")) closeMenu();
  });

  $("#logoutBtn").addEventListener("click", async () => {
    try { await api.post("/api/auth/logout"); } catch (_) { /* noop */ }
    location.reload();
  });
}

/* ---------------------------------------------------------------- health */

async function refreshHealth() {
  const setDot = (dotId, stateId, ok) => {
    const dot = document.getElementById(dotId);
    const state = document.getElementById(stateId);
    if (!dot || !state) return;
    dot.classList.toggle("on", ok);
    dot.classList.toggle("off", !ok);
    state.textContent = ok ? "hazır" : "kapalı";
  };
  try {
    const health = await api.get("/api/health");
    setDot("dotOllama", "ollamaState", health.ollama);
    setDot("dotVS", "vsState", health.voicestudio);
    window.dispatchEvent(new CustomEvent("lingua:health", { detail: health }));
  } catch (_) {
    setDot("dotOllama", "ollamaState", false);
    setDot("dotVS", "vsState", false);
  }
}

/* ---------------------------------------------------------------- router */

function route() {
  const raw = location.hash.replace(/^#\/?/, "").split("?")[0] || "dashboard";
  const view = VIEWS.find((v) => v.id === raw) || VIEWS[0];

  if (current && current !== view.id) {
    const prev = mounted.get(current);
    try { prev?.mod.hide?.(); } catch (err) { console.warn(err); }
    document.getElementById(`view-${current}`)?.setAttribute("hidden", "");
  }

  let section = document.getElementById(`view-${view.id}`);
  if (!section) {
    section = document.createElement("section");
    section.className = "view";
    section.id = `view-${view.id}`;
    $("#view").appendChild(section);
    try {
      view.mod.mount(section);
      mounted.set(view.id, view);
    } catch (err) {
      console.error("Görünüm yüklenemedi:", err);
      section.innerHTML = `<div class="card card-pad"><h2>Görünüm yüklenemedi</h2><p class="sub">${String(err)}</p></div>`;
    }
  }

  section.removeAttribute("hidden");
  current = view.id;

  document.querySelectorAll(".nav-item").forEach((a) => {
    a.classList.toggle("active", a.dataset.view === view.id);
  });
  document.title = `${view.label} · LinguaLab`;

  try { view.mod.show?.(); } catch (err) { console.warn(err); }

  // Scroll main content back to top on navigation
  $("#main").scrollTo({ top: 0, behavior: "auto" });
}

/* ---------------------------------------------------------------- auth */

const AUTH_COPY = {
  login: {
    title: "Tekrar hoş geldin",
    sub: "Kendi hesabınla giriş yap; geçmişin ve serin sana kalsın.",
    submit: "Giriş yap",
    busy: "Giriş yapılıyor…",
    autocomplete: "current-password",
  },
  register: {
    title: "Hesap oluştur",
    sub: "Kullanıcı adı ve şifre yeterli. İlerlemen bu hesaba kaydedilir.",
    submit: "Kayıt ol",
    busy: "Hesap oluşturuluyor…",
    autocomplete: "new-password",
  },
};

let authMode = "login";
let appStarted = false;

function setAuthMode(mode) {
  authMode = mode === "register" ? "register" : "login";
  const copy = AUTH_COPY[authMode];
  $("#authTitle").textContent = copy.title;
  $("#authSub").textContent = copy.sub;
  $("#authSubmit").textContent = copy.submit;
  $("#authPassword").setAttribute("autocomplete", copy.autocomplete);
  $("#authTabs").querySelectorAll("button").forEach((b) => {
    b.classList.toggle("active", b.dataset.mode === authMode);
  });
  $("#authError").hidden = true;
}

function showAuthError(message) {
  const box = $("#authError");
  box.textContent = message;
  box.hidden = !message;
  if (message) {
    box.classList.remove("shake");
    void box.offsetWidth;
    box.classList.add("shake");
  }
}

function showAuth(message) {
  $("#app").hidden = true;
  $("#authScreen").hidden = false;
  if (message) showAuthError(message);
  setTimeout(() => $("#authUsername").focus(), 80);
}

function buildAuth() {
  $("#authMark").innerHTML = icon("waveform");
  $("#authTabs").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-mode]");
    if (btn) setAuthMode(btn.dataset.mode);
  });
  $("#authForm").addEventListener("submit", submitAuth);
  setAuthMode("login");
}

async function submitAuth(e) {
  e.preventDefault();
  const username = $("#authUsername").value.trim();
  const password = $("#authPassword").value;
  if (!username || !password) {
    showAuthError("Kullanıcı adı ve şifre gerekli.");
    return;
  }
  const copy = AUTH_COPY[authMode];
  const btn = $("#authSubmit");
  btn.disabled = true;
  btn.textContent = copy.busy;
  showAuthError("");
  try {
    const res = await api.post(`/api/auth/${authMode}`, { username, password });
    $("#authPassword").value = "";
    startApp(res.user);
  } catch (err) {
    showAuthError(err.message);
    btn.disabled = false;
    btn.textContent = copy.submit;
  }
}

function startApp(user) {
  setCurrentUser(user);
  $("#authScreen").hidden = true;
  $("#app").hidden = false;
  $("#userName").textContent = user.username;
  $("#userAvatar").textContent = user.username.slice(0, 1).toUpperCase();
  $("#userCard").hidden = false;

  if (appStarted) return;
  appStarted = true;

  buildShell();
  window.addEventListener("hashchange", route);
  route();
  refreshHealth();
  setInterval(refreshHealth, 15000);
  window.addEventListener("beforeunload", () => {
    for (const view of mounted.values()) {
      try { view.mod.hide?.(); } catch (_) { /* noop */ }
    }
  });
}

window.addEventListener("lingua:unauthorized", () => {
  if (!$("#app").hidden) location.reload();
});

/* ---------------------------------------------------------------- boot */

async function boot() {
  applyTheme(preferredTheme());
  buildAuth();
  try {
    const res = await api.get("/api/auth/me");
    if (res.user) startApp(res.user);
    else showAuth();
  } catch (_) {
    showAuth();
  }
}

boot();
