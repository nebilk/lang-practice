/* Shared helpers, constants and tiny UI primitives. */

export const $ = (sel, root = document) => root.querySelector(sel);
export const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

/* ---------------------------------------------------------------- icons */

const ICONS = {
  dashboard: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  dialogue: '<path d="M21 11.5a8.4 8.4 0 0 1-9 8.4 9 9 0 0 1-3.8-.9L3 21l1.9-5.1A8.4 8.4 0 0 1 4 11.5a8.4 8.4 0 0 1 9-8.4 8.4 8.4 0 0 1 8 8.4z"/>',
  'message-circle': '<path d="M21 11.5a8.4 8.4 0 0 1-9 8.4 9 9 0 0 1-3.8-.9"/><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16a2 2 0 0 0 2-2V6c0-1.1-.9-2-2-2z"/><circle cx="12" cy="12" r="3"/>',
  pronunciation: '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0"/><path d="M12 17v5M8 22h8"/>',
  tts: '<path d="M11 5 6 9H3v6h3l5 4V5z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.5 5.5a9 9 0 0 1 0 13"/>',
  voices: '<path d="M12 3v18"/><path d="M8 7v10"/><path d="M4 10v4"/><path d="M16 7v10"/><path d="M20 10v4"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  moon: '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
  flame: '<path d="M12 22c4 0 7-2.7 7-6.5 0-3-1.8-5.3-3.6-7.2C13.8 6.6 12.5 4.6 12 2c-.5 2.6-1.8 4.6-3.4 6.3C6.8 10.2 5 12.5 5 15.5 5 19.3 8 22 12 22z"/><path d="M12 18a2.6 2.6 0 0 0 2.6-2.6c0-1.4-1.2-2.6-2.6-4-1.4 1.4-2.6 2.6-2.6 4A2.6 2.6 0 0 0 12 18z"/>',
  play: '<path d="M6 4l14 8-14 8V4z"/>',
  stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
  refresh: '<path d="M3 12a9 9 0 0 1 15.5-6.2L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-15.5 6.2L3 16"/><path d="M3 21v-5h5"/>',
  trash: '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v5M14 11v5"/>',
  arrowRight: '<path d="M5 12h14"/><path d="M13 6l6 6-6 6"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 11h18"/>',
  activity: '<path d="M3 12h4l3 8 4-16 3 8h4"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
  headphones: '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="2" y="14" width="5" height="7" rx="2"/><rect x="17" y="14" width="5" height="7" rx="2"/>',
  check: '<path d="M20 6L9 17l-5-5"/>',
  x: '<path d="M18 6L6 18M6 6l12 12"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
  alert: '<path d="M12 3L2 21h20L12 3z"/><path d="M12 10v5M12 18h.01"/>',
  sliders: '<path d="M4 6h10M18 6h2M4 12h2M10 12h10M4 18h10M18 18h2"/><circle cx="16" cy="6" r="2"/><circle cx="8" cy="12" r="2"/><circle cx="16" cy="18" r="2"/>',
  waveform: '<path d="M3 12h2M7 8v8M11 4v16M15 7v10M19 10v4M22 12h-1"/>',
  sparkles: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3z"/><path d="M19 16l.9 2.1L22 19l-2.1.9L19 22l-.9-2.1L16 19l2.1-.9L19 16z"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
  logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5"/><path d="M21 12H9"/>',
  lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  book: '<path d="M4 4h7a3 3 0 0 1 3 3v13a3 3 0 0 0-3-3H4V4z"/><path d="M20 4h-3a3 3 0 0 0-3 3v13a3 3 0 0 1 3-3h3V4z"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a15 15 0 0 1 0 18 15 15 0 0 1 0-18z"/>',
  mic: '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0"/><path d="M12 17v5M8 22h8"/>',
  chevronDown: '<path d="M6 9l6 6 6-6"/>',
  zap: '<path d="M13 2L3 14h8l-1 8 10-12h-8l1-8z"/>',
  layers: '<path d="M12 2l9 5-9 5-9-5 9-5z"/><path d="M3 12l9 5 9-5"/><path d="M3 17l9 5 9-5"/>',
};

export function icon(name, cls = "") {
  const body = ICONS[name] || ICONS.info;
  return `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
}

/* ---------------------------------------------------------------- constants */

export const PERSONAS = [
  { id: "tutor", emoji: "🎓", label: "Öğretmen", desc: "Kişisel İngilizce öğretmeni" },
  { id: "friend", emoji: "🧑‍🤝‍🧑", label: "Arkadaş", desc: "Rahat günlük sohbet" },
  { id: "barista", emoji: "☕", label: "Barista", desc: "Kahve dükkanı" },
  { id: "waiter", emoji: "🍽️", label: "Garson", desc: "Restoran siparişi" },
  { id: "cashier", emoji: "🛒", label: "Kasiyer", desc: "Market kasası" },
  { id: "hotel", emoji: "🛎️", label: "Resepsiyon", desc: "Otel girişi" },
  { id: "taxi", emoji: "🚕", label: "Taksi", desc: "Şehir içi yolculuk" },
  { id: "doctor", emoji: "🩺", label: "Doktor", desc: "Sağlık randevusu" },
  { id: "interviewer", emoji: "💼", label: "Görüşmeci", desc: "İş görüşmesi" },
  { id: "airport", emoji: "✈️", label: "Havalimanı", desc: "Check-in görevlisi" },
];

export const VOICE_NAMES = {
  af_alloy: "Emma", af_aoede: "Olivia", af_bella: "Sophia", af_heart: "Isabella",
  af_jessica: "Mia", af_kore: "Amelia", af_nicole: "Charlotte", af_nova: "Ava",
  af_river: "Grace", af_sarah: "Lily", af_sky: "Elena",
  am_adam: "Oliver", am_echo: "Liam", am_eric: "William", am_fenrir: "James",
  am_liam: "Henry", am_michael: "Jack", am_onyx: "Leo", am_puck: "Thomas",
  am_santa: "Samuel",
};

export const FEMALE_VOICES = [
  "af_alloy", "af_aoede", "af_bella", "af_heart", "af_jessica", "af_kore",
  "af_nicole", "af_nova", "af_river", "af_sarah", "af_sky",
];
export const MALE_VOICES = [
  "am_adam", "am_echo", "am_eric", "am_fenrir", "am_liam", "am_michael",
  "am_onyx", "am_puck", "am_santa",
];

export const LEVELS = [
  { id: "a1", label: "A1", desc: "Başlangıç" },
  { id: "a2", label: "A2", desc: "Temel" },
  { id: "b1", label: "B1", desc: "Orta-alt" },
  { id: "b2", label: "B2", desc: "Orta" },
  { id: "c1", label: "C1", desc: "Orta-üst" },
  { id: "c2", label: "C2", desc: "İleri" },
];

export function personaOf(id) {
  return PERSONAS.find((p) => p.id === id) || PERSONAS[0];
}

export function levelLabel(id) {
  const l = LEVELS.find((x) => x.id === String(id || "").toLowerCase());
  return l ? l.label : String(id || "").toUpperCase();
}

export function voiceName(id) {
  return VOICE_NAMES[id] || id || "Asistan";
}

/* ---------------------------------------------------------------- api */

async function request(method, path, body) {
  const init = { method, credentials: "include", headers: {} };
  if (body !== undefined) {
    init.headers["Content-Type"] = "application/json";
    init.body = JSON.stringify(body);
  }
  let res;
  try {
    res = await fetch(path, init);
  } catch (err) {
    throw new Error("Sunucuya ulaşılamadı. Uygulama çalışıyor mu?");
  }
  if (!res.ok) {
    if (res.status === 401 && !path.startsWith("/api/auth/")) {
      window.dispatchEvent(new CustomEvent("lingua:unauthorized"));
    }
    let msg = `HTTP ${res.status}`;
    try {
      const data = await res.json();
      msg = data.error || data.detail || data.message || msg;
    } catch (_) { /* ignore */ }
    throw new Error(msg);
  }
  const ct = res.headers.get("content-type") || "";
  if (ct.includes("application/json")) return res.json();
  return res.text();
}

export const api = {
  get: (path) => request("GET", path),
  post: (path, body = {}) => request("POST", path, body),
  del: (path) => request("DELETE", path),
};

/* ---------------------------------------------------------------- account */

let currentUser = null;

export function setCurrentUser(user) {
  currentUser = user || null;
}

export function getCurrentUser() {
  return currentUser;
}

/* ---------------------------------------------------------------- formatting */

export function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

export function formatDate(iso, withTime = false) {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "—";
  const opts = { day: "numeric", month: "short" };
  if (withTime) Object.assign(opts, { hour: "2-digit", minute: "2-digit" });
  return d.toLocaleDateString("tr-TR", opts);
}

export function relativeTime(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  const diff = Date.now() - d.getTime();
  const min = Math.floor(diff / 60000);
  if (min < 1) return "az önce";
  if (min < 60) return `${min} dk önce`;
  const hr = Math.floor(min / 60);
  if (hr < 24) return `${hr} sa önce`;
  const day = Math.floor(hr / 24);
  if (day === 1) return "dün";
  if (day < 7) return `${day} gün önce`;
  return formatDate(iso);
}

export function durationLabel(seconds) {
  const s = Math.max(0, Math.round(seconds || 0));
  if (s < 60) return `${s} sn`;
  const m = Math.round(s / 60);
  if (m < 60) return `${m} dk`;
  const h = Math.floor(m / 60);
  return `${h} sa ${m % 60} dk`;
}

export function scoreClass(score) {
  if (score >= 85) return "";
  if (score >= 65) return "mid";
  return "low";
}

export function greeting() {
  const h = new Date().getHours();
  if (h < 6) return "İyi geceler";
  if (h < 12) return "Günaydın";
  if (h < 18) return "İyi günler";
  return "İyi akşamlar";
}

/* ---------------------------------------------------------------- toast */

const TOAST_ICON = { info: "info", success: "check", error: "alert" };

export function toast(message, kind = "info", ms = 4200) {
  const stack = document.getElementById("toasts");
  if (!stack) return;
  const node = document.createElement("div");
  node.className = `toast ${kind}`;
  node.innerHTML = `${icon(TOAST_ICON[kind] || "info")}<span>${escapeHtml(message)}</span>`;
  stack.appendChild(node);
  const remove = () => {
    node.classList.add("out");
    setTimeout(() => node.remove(), 220);
  };
  setTimeout(remove, ms);
  node.addEventListener("click", remove);
}

/* ---------------------------------------------------------------- misc */

export function debounce(fn, wait = 200) {
  let t = null;
  return (...args) => {
    clearTimeout(t);
    t = setTimeout(() => fn(...args), wait);
  };
}

export function scoreColor(score) {
  if (score >= 85) return "var(--accent)";
  if (score >= 65) return "var(--warn)";
  return "var(--danger)";
}
