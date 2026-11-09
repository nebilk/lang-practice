import {
  api, icon, toast, escapeHtml, greeting, formatDate, relativeTime,
  durationLabel, personaOf, levelLabel, scoreClass, scoreColor, getCurrentUser,
} from "../core.js";

let root = null;

export function mount(el) {
  root = el;
  root.innerHTML = skeleton();
}

export async function show() {
  await load();
}

export function hide() {}

async function load() {
  try {
    const stats = await api.get("/api/stats");
    render(stats);
  } catch (err) {
    root.innerHTML = `
      <div class="page-head"><div><div class="eyebrow">${icon("activity")} Genel bakış</div><h1>Genel Bakış</h1></div></div>
      <div class="card card-pad">
        <h2>İstatistikler yüklenemedi</h2>
        <p class="sub" style="margin-top:8px">${escapeHtml(err.message)}</p>
        <button class="btn" id="dashRetry" style="margin-top:16px">${icon("refresh")} Tekrar dene</button>
      </div>`;
    root.querySelector("#dashRetry")?.addEventListener("click", load);
  }
}

function skeleton() {
  return `
    <div class="page-head"><div><div class="skeleton" style="width:110px;height:12px;margin-bottom:12px"></div><div class="skeleton" style="width:280px;height:32px"></div></div></div>
    <div class="skeleton" style="height:190px;margin-bottom:20px;border-radius:20px"></div>
    <div class="stat-grid">${Array.from({ length: 4 }).map(() => '<div class="skeleton" style="height:118px;border-radius:20px"></div>').join("")}</div>
    <div class="dash-grid"><div class="skeleton" style="height:280px;border-radius:20px"></div><div class="skeleton" style="height:280px;border-radius:20px"></div></div>`;
}

function render(stats) {
  const t = stats.totals;
  const streak = stats.streak || 0;
  const max = Math.max(1, ...stats.activity.map((d) => d.count));
  const today = stats.today;

  const heroCopy = streak > 0
    ? "Serini bozma. Kısa bir konuşma bile günü tamamlar."
    : "Bugün henüz pratik yapmadın. Birkaç dakikalık konuşma yeterli.";

  const sessions = stats.recent_sessions || [];
  const prons = stats.recent_pronunciations || [];
  const user = getCurrentUser();

  root.innerHTML = `
    <div class="page-head">
      <div>
        <div class="eyebrow">${icon("activity")} Genel bakış</div>
        <h1>${greeting()}${user ? `, ${escapeHtml(user.username)}` : ""}</h1>
        <p class="sub">Pratik geçmişin, günlük serin ve telaffuz gelişimin tek yerde.</p>
      </div>
      <div class="head-actions">
        <button class="btn ghost" id="dashClear">${icon("trash")} Geçmişi temizle</button>
        <a class="btn" href="#/dialogue">${icon("play")} Pratiğe başla</a>
      </div>
    </div>

    <div class="hero card">
      <div class="hero-content">
        <div class="eyebrow">${icon("flame")} Günlük seri</div>
        <h2><span class="flame">${streak > 0 ? "🔥" : "🌱"}</span> ${streak > 0 ? `${streak} gün üst üste` : "Bugün ilk adımı at"}</h2>
        <p>${heroCopy}</p>
        <div class="hero-actions">
          <a class="btn" href="#/dialogue">${icon("mic")} Diyaloğa başla</a>
          <a class="btn ghost" href="#/pronunciation">${icon("target")} Telaffuz dene</a>
        </div>
      </div>
      <div class="streak-orb">
        <div class="streak-orb-inner"><b>${streak}</b><span>gün</span></div>
      </div>
    </div>

    <div class="stat-grid">
      ${statCard("layers", "Toplam oturum", t.sessions, "diyalog oturumu")}
      ${statCard("dialogue", "Konuşma sırası", t.turns, "senin mesajların")}
      ${statCard("target", "Telaffuz testi", t.pronunciations, t.avg_score != null ? `ortalama ${t.avg_score}/100` : "henüz sonuç yok")}
      ${statCard("zap", "En iyi skor", t.best_score != null ? `${t.best_score}` : "—", t.best_score != null ? "telaffuz /100" : "ilk testini yap")}
    </div>

    <div class="dash-grid">
      <section class="card">
        <div class="section-head">
          <h3>Son 14 gün</h3>
          <span class="muted">konuşma + telaffuz</span>
        </div>
        <div class="section-body">
          <div class="chart">
            ${stats.activity.map((d) => `
              <div class="bar-col ${d.date === today ? "today" : ""}" title="${d.date} · ${d.count} etkinlik">
                <div class="bar-track"><div class="bar" style="--h:${Math.round((d.count / max) * 100)}"></div></div>
                <span class="bar-day">${d.date === today ? "Bugün" : d.label}</span>
              </div>`).join("")}
          </div>
          <div class="chart-legend">
            <span><i></i>Etkinlik</span>
            <span>${stats.activity.reduce((a, d) => a + d.count, 0)} toplam kayıt</span>
          </div>
        </div>
      </section>

      <section class="card">
        <div class="section-head">
          <h3>Telaffuz gelişimi</h3>
          <a class="muted" href="#/pronunciation" style="text-decoration:none">Tümü →</a>
        </div>
        <div class="section-body">
          ${prons.length ? `<div class="list">${prons.map((p) => `
            <div class="list-row">
              <div class="list-main">
                <div class="list-title" title="${escapeHtml(p.target)}">${escapeHtml(p.target)}</div>
                <div class="list-sub">${relativeTime(p.created_at)}</div>
              </div>
              <div class="list-end">
                <div class="score-bar"><i style="width:${p.score}%;background:${scoreColor(p.score)}"></i></div>
                <span class="score-pill ${scoreClass(p.score)}">${p.score}</span>
              </div>
            </div>`).join("")}</div>`
            : emptyState("target", "Henüz telaffuz sonucu yok.", "İlk testini yaparak gelişimini takip et.")}
        </div>
      </section>
    </div>

    <div class="dash-grid">
      <section class="card">
        <div class="section-head">
          <h3>Son diyaloglar</h3>
          <a class="muted" href="#/dialogue" style="text-decoration:none">Yeni sohbet →</a>
        </div>
        <div class="section-body">
          ${sessions.length ? `<div class="list">${sessions.map((s) => {
            const p = personaOf(s.persona);
            return `
            <div class="list-row clickable" data-session="${s.id}" tabindex="0" role="button">
              <div class="list-avatar">${p.emoji}</div>
              <div class="list-main">
                <div class="list-title">${escapeHtml(p.label)} <span style="color:var(--muted);font-weight:500">· ${levelLabel(s.level)}</span></div>
                <div class="list-sub">${s.user_turns} soru · ${durationLabel(s.duration_sec)} · ${relativeTime(s.started_at)}</div>
              </div>
              <div class="list-end"><span class="badge">${escapeHtml(s.persona_name || p.label)}</span></div>
            </div>`;
          }).join("")}</div>`
            : emptyState("dialogue", "Henüz diyalog yok.", "Bir persona seç ve ilk sohbetine başla.")}
        </div>
      </section>

      <section class="card">
        <div class="section-head"><h3>Hızlı erişim</h3></div>
        <div class="section-body">
          <div class="quick-grid">
            <a class="quick" href="#/pronunciation">
              <span class="qi">${icon("target")}</span>
              <b>Telaffuz testi</b>
              <span>Kelime ve fonem düzeyinde skor al.</span>
            </a>
            <a class="quick" href="#/tts">
              <span class="qi">${icon("tts")}</span>
              <b>Metin → Ses</b>
              <span>Türkçe ve İngilizce metni seslendir.</span>
            </a>
            <a class="quick" href="#/voices">
              <span class="qi">${icon("voices")}</span>
              <b>Ses Stüdyosu</b>
              <span>VoiceStudio sesleri ve klonlama.</span>
            </a>
            <a class="quick" href="#/dialogue">
              <span class="qi">${icon("dialogue")}</span>
              <b>Diyalog</b>
              <span>10 persona, 6 seviye, canlı avatar.</span>
            </a>
          </div>
        </div>
      </section>
    </div>
  `;

  root.querySelector("#dashClear")?.addEventListener("click", async () => {
    if (!confirm("Tüm diyalog ve telaffuz geçmişi silinsin mi? Bu işlem geri alınamaz.")) return;
    try {
      await api.del("/api/history");
      toast("Geçmiş temizlendi.", "success");
      await load();
    } catch (err) {
      toast(err.message, "error");
    }
  });

  root.querySelectorAll("[data-session]").forEach((row) => {
    const open = () => openSession(Number(row.dataset.session));
    row.addEventListener("click", open);
    row.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); }
    });
  });
}

function statCard(ic, label, value, foot) {
  return `
    <div class="card stat">
      <div class="stat-top">
        <span class="stat-label">${label}</span>
        <span class="stat-icon">${icon(ic)}</span>
      </div>
      <div class="stat-value">${value}</div>
      <div class="stat-foot">${foot}</div>
    </div>`;
}

function emptyState(ic, title, sub) {
  return `<div class="empty">${icon(ic)}<div style="font-weight:600;color:var(--text-2);margin-bottom:2px">${title}</div><div>${sub}</div></div>`;
}

async function openSession(id) {
  let detail;
  try {
    detail = await api.get(`/api/sessions/${id}`);
  } catch (err) {
    toast(err.message, "error");
    return;
  }
  const p = personaOf(detail.persona);
  const overlay = document.createElement("div");
  overlay.className = "modal-backdrop";
  overlay.innerHTML = `
    <div class="modal" role="dialog" aria-modal="true" aria-label="Sohbet detayı">
      <div class="modal-head">
        <div>
          <h2>${p.emoji} ${escapeHtml(p.label)} <span style="color:var(--muted);font-weight:500">· ${levelLabel(detail.level)}</span></h2>
          <div class="sub">${formatDate(detail.started_at, true)} · ${durationLabel(detail.duration_sec)} · ${detail.messages.length} mesaj</div>
        </div>
        <button class="icon-btn" data-close aria-label="Kapat">${icon("x")}</button>
      </div>
      <div class="modal-body">
        ${detail.messages.length ? detail.messages.map((m) => `
          <div class="modal-msg ${m.role}">
            <span class="role">${m.role === "user" ? "Sen" : escapeHtml(detail.persona_name || p.label)}</span>
            <div class="body">${escapeHtml(m.content)}</div>
          </div>`).join("") : '<div class="empty">Bu oturumda kayıtlı mesaj yok.</div>'}
      </div>
    </div>`;
  document.body.appendChild(overlay);
  const close = () => overlay.remove();
  overlay.addEventListener("click", (e) => { if (e.target === overlay) close(); });
  overlay.querySelector("[data-close]").addEventListener("click", close);
  const onKey = (e) => {
    if (e.key === "Escape") { close(); document.removeEventListener("keydown", onKey); }
  };
  document.addEventListener("keydown", onKey);
}
