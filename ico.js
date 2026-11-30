/* Сторінка «ICO»: публічні продажі токенів (дані: data/ico.json) */
(() => {
  const root = document.getElementById("icoFeed");
  if (!root) return;
  const $ = s => root.querySelector(s);
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const dfmt = new Intl.DateTimeFormat("uk-UA", { day: "numeric", month: "short" });
  const dfmtY = new Intl.DateTimeFormat("uk-UA", { day: "numeric", month: "short", year: "numeric" });
  const tfmt = new Intl.DateTimeFormat("uk-UA", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  const D = s => s ? new Date(s) : null;
  const fd = d => d ? (d.getFullYear() === new Date().getFullYear() ? dfmt : dfmtY).format(d) : "";
  const KIND = {
    "ICO": ["#ffd630", "Initial Coin Offering: продаж токенів напряму від проєкту"],
    "IDO": ["#38d6ff", "Initial DEX Offering: продаж через лаунчпад або децентралізовану платформу"],
    "IEO": ["#d4ff2a", "Initial Exchange Offering: продаж на біржі (лаунчпад біржі)"],
    "ICM": ["#c084fc", "Internet Capital Markets: продаж через ончейн-платформи на кшталт Sonar/Echo, Legion"],
    "Пресейл": ["#fb923c", "Ранній продаж токенів до старту основного раунду"],
    "Приватний раунд": ["#94a3b8", "Приватний або стратегічний раунд, часто з обмеженим доступом (whitelist, KYC)"],
    "IPO": ["#f472b6", "Токенізовані акції компанії під час IPO"],
  };
  const STATUS = { active: ["Йде продаж", "#34d399"], upcoming: ["Скоро", "#38d6ff"], ended: ["Завершено", "#9aa0ad"] };
  const st = { status: "active", kind: "all", q: "", data: null };

  root.innerHTML = `
    <div class="pr-bar">
      <div class="pr-row" id="icStatus"></div>
      <div class="pr-row">
        <div class="pr-row scroll" id="icKind"></div>
        <div class="pr-tools"><input id="icQ" type="search" placeholder="Пошук проєкту" autocomplete="off" aria-label="Пошук проєкту"></div>
      </div>
    </div>
    <div class="ic-grid" id="icGrid">${'<div class="sk"></div>'.repeat(6)}</div>
    <p class="ic-note">Дані збираються автоматично з ICO Drops і KuCoin Spotlight та можуть бути неповними. Частина проєктів на агрегаторах розміщена як реклама. Це не фінансова порада: перед участю перевір проєкт сам (DYOR), умови, KYC і доступність для України.</p>
    <div class="pr-src" id="icSrc"></div>`;

  const pop = document.createElement("div");
  pop.className = "ic-modal"; pop.hidden = true;
  document.body.appendChild(pop);

  const when = it => {
    const s = D(it.start), e = D(it.end), now = new Date();
    if (it.status === "ended") return e ? fd(e) : "дата невідома";
    if (it.status === "active") {
      if (e && e > now) { const d = Math.ceil((e - now) / 864e5); return `До ${fd(e)} · ще ${d} дн`; }
      if (s) return `з ${fd(s)}`;
      return it.when_txt && !/^Active$/i.test(it.when_txt) ? it.when_txt.replace(/^from/, "з") : "Іде зараз";
    }
    if (s && s > now) { const d = Math.ceil((s - now) / 864e5); return `Старт ${fd(s)} · за ${d} дн`; }
    return "Дату ще не оголосили";
  };
  const fact = (k, v, tip) => v ? `<div class="ic-f"${tip ? ` title="${esc(tip)}"` : ""}><span>${k}</span><b>${esc(v)}</b></div>` : "";
  const money = it => it.raised ? ["Зібрали", it.raised] : it.goal ? ["Збирають", it.goal] : null;
  const logo = it => it.logo
    ? `<img class="ic-logo" src="${esc(it.logo)}" alt="" loading="lazy" onerror="this.replaceWith(Object.assign(document.createElement('span'),{className:'ic-logo ph',textContent:'${esc((it.ticker || it.name || "?")[0])}'}))">`
    : `<span class="ic-logo ph">${esc((it.ticker || it.name || "?")[0])}</span>`;

  const card = it => {
    const k = KIND[it.kind] || KIND.ICO, s = STATUS[it.status], m = money(it);
    return `<article class="ic-card" data-id="${esc(it.id)}" tabindex="0">
      <div class="ic-top">${logo(it)}<div class="ic-name"><b>${esc(it.name)}</b><small>${esc([it.ticker, it.category].filter(Boolean).join(" · "))}</small></div>
        <span class="ic-kind" style="--k:${k[0]}" title="${esc(k[1])}">${esc(it.kind)}</span></div>
      <div class="ic-when" style="--s:${s[1]}"><i></i>${esc(s[0])} · ${esc(when(it))}</div>
      <div class="ic-facts">
        ${fact("Платформа", it.platform || "Напряму в проєкту")}
        ${m ? fact(m[0], m[1]) : fact("Збирають", "не вказано")}
        ${fact("Ціна токена", it.price || "—")}
        ${fact(it.valuation ? "Оцінка до раунду" : "FDV", it.valuation || it.fdv || "—", it.valuation ? "Pre-valuation: у скільки оцінено проєкт за ціною раунду" : "Повністю розбавлена капіталізація за поточною ціною")}
        ${it.status === "ended" && it.roi ? fact("ROI від ціни продажу", it.roi) : fact("Мережа", it.chain || "—")}
        ${fact("Токенів у раунді", it.tokens ? it.tokens + (it.tokens_pct ? ` (${it.tokens_pct}%)` : "") : "—", "Скільки токенів продають у цьому раунді і яка це частка від загальної емісії")}
      </div>
      <div class="ic-go"><button class="pill ghost ic-more" type="button">Детальніше</button><a class="pill" href="${esc(it.sale_url || it.url)}" target="_blank" rel="noopener">До продажу →</a></div>
    </article>`;
  };

  const row = (k, v) => v ? `<tr><th>${k}</th><td>${v}</td></tr>` : "";
  const detail = it => {
    const k = KIND[it.kind] || KIND.ICO, s = STATUS[it.status];
    const seenU = new Set();
    const links = Object.entries(it.links || {}).filter(([n, u]) => !seenU.has(u) && seenU.add(u)).map(([n, u]) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc({ website: "Сайт", whitepaper: "Whitepaper", twitter: "X (Twitter)", x: "X (Twitter)", telegram: "Telegram", "token sale": "Сторінка продажу", docs: "Документація" }[n] || n)}</a>`);
    if (it.sale_url && !Object.values(it.links || {}).includes(it.sale_url)) links.unshift(`<a href="${esc(it.sale_url)}" target="_blank" rel="noopener">Офіційне джерело</a>`);
    links.push(`<a href="${esc(it.url)}" target="_blank" rel="noopener">${esc(it.via)}</a>`);
    const tge = it.tge ? fd(D(it.tge)) + (D(it.tge) < new Date() ? " (вже був)" : "") : (it.tge_status === "Upcoming" ? "очікується, дата не оголошена" : it.tge_status === "Launched" ? "вже відбувся" : "");
    return `<div class="ic-box" role="dialog" aria-modal="true" aria-label="${esc(it.name)}">
      <button class="ic-x" type="button" aria-label="Закрити">✕</button>
      <div class="ic-top">${logo(it)}<div class="ic-name"><b>${esc(it.name)}</b><small>${esc([it.ticker, it.category].filter(Boolean).join(" · "))}</small></div>
        <span class="ic-kind" style="--k:${k[0]}" title="${esc(k[1])}">${esc(it.kind)}</span></div>
      <div class="ic-when" style="--s:${s[1]}"><i></i>${esc(s[0])} · ${esc(when(it))}</div>
      ${it.desc ? `<p class="ic-desc">${esc(it.desc)}</p>` : ""}
      <table class="ic-tab">
        ${row("Тип продажу", esc(it.sale) + ` <small>${esc(k[1])}</small>`)}
        ${row("Платформа", esc(it.platform || "Напряму в проєкту"))}
        ${row("Старт", it.start ? esc(tfmt.format(D(it.start))) : "")}
        ${row("Кінець", it.end ? esc(tfmt.format(D(it.end))) : "")}
        ${row("Ціна токена", esc(it.price))}
        ${row(it.raised ? "Зібрали" : "Мета збору", esc(it.raised || it.goal))}
        ${row("Токенів у раунді", esc(it.tokens ? it.tokens + (it.tokens_pct ? ` (${it.tokens_pct}% емісії)` : "") : ""))}
        ${row("Оцінка до раунду", esc(it.valuation))}
        ${row("Оплата", esc(it.currency))}
        ${row("Розблокування / вестинг", esc(it.vesting))}
        ${row("TGE (запуск токена)", esc(tge))}
        ${row("Мережа", esc(it.chain))}
        ${row("FDV зараз", esc(it.fdv))}
        ${row("Капіталізація зараз", esc(it.mcap))}
        ${row("ROI від ціни продажу", esc(it.roi))}
        ${row("Залучено інвестицій усього", esc(it.funding))}
        ${row("Інвестори", esc((it.investors || []).join(", ")))}
      </table>
      <div class="ic-links">${links.join("")}</div>
      <p class="ic-note">Не фінансова порада. Перевір умови участі, KYC і чи доступний продаж для України.</p>
    </div>`;
  };
  const open = id => {
    const it = st.data.items.find(x => x.id === id);
    if (!it) return;
    pop.innerHTML = detail(it); pop.hidden = false; document.body.style.overflow = "hidden";
    pop.querySelector(".ic-x").focus();
  };
  const close = () => { pop.hidden = true; document.body.style.overflow = ""; };
  pop.addEventListener("click", e => { if (e.target === pop || e.target.closest(".ic-x")) close(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !pop.hidden) close(); });

  const list = () => {
    const q = st.q.trim().toLowerCase();
    return st.data.items.filter(it => it.status === st.status && (st.kind === "all" || it.kind === st.kind) &&
      (!q || [it.name, it.ticker, it.platform, it.category, it.sale].join(" ").toLowerCase().includes(q)));
  };
  const render = () => {
    const items = st.data.items;
    const cnt = s => items.filter(i => i.status === s).length;
    $("#icStatus").innerHTML = Object.entries(STATUS).map(([k, v]) =>
      `<button class="chip ic-st ${st.status === k ? "on" : ""}" data-st="${k}"><i style="background:${v[1]}"></i>${k === "ended" ? "Нещодавно завершені" : k === "upcoming" ? "Скоро" : "Йде продаж"} <small>${cnt(k)}</small></button>`).join("");
    const pool = items.filter(i => i.status === st.status);
    const kinds = Object.keys(KIND).filter(k => pool.some(i => i.kind === k));
    $("#icKind").innerHTML = `<button class="chip ${st.kind === "all" ? "on" : ""}" data-kind="all">Усі типи <small>${pool.length}</small></button>` +
      kinds.map(k => `<button class="chip ${st.kind === k ? "on" : ""}" data-kind="${esc(k)}" title="${esc(KIND[k][1])}"><span class="dot" style="background:${KIND[k][0]}"></span>${esc(k)} <small>${pool.filter(i => i.kind === k).length}</small></button>`).join("");
    const a = list();
    $("#icGrid").innerHTML = a.length ? a.map(card).join("") : `<div class="pr-empty">Тут поки порожньо. Спробуй іншу вкладку або тип.</div>`;
  };
  root.addEventListener("click", e => {
    const s = e.target.closest("[data-st]");
    if (s) { st.status = s.dataset.st; st.kind = "all"; render(); return; }
    const k = e.target.closest("[data-kind]");
    if (k) { st.kind = k.dataset.kind; render(); return; }
    if (e.target.closest("a")) return;
    const c = e.target.closest(".ic-card");
    if (c) open(c.dataset.id);
  });
  root.addEventListener("keydown", e => { if (e.key === "Enter" && e.target.classList?.contains("ic-card")) open(e.target.dataset.id); });
  root.addEventListener("input", e => { if (e.target.id === "icQ") { st.q = e.target.value; render(); } });

  fetch("data/ico.json?v=" + Math.floor(Date.now() / 6e5), { cache: "no-cache" })
    .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(d => {
      st.data = d;
      if (!d.items.some(i => i.status === "active")) st.status = d.items.some(i => i.status === "upcoming") ? "upcoming" : "ended";
      const upd = document.getElementById("icoUpdated");
      if (upd && d.generated) upd.innerHTML = `<i></i>Оновлено ${esc(tfmt.format(new Date(d.generated)))} · ${d.items.filter(i => i.status !== "ended").length} активних і майбутніх`;
      $("#icSrc").innerHTML = "Джерела: " + Object.entries(d.sources || {}).map(([n, s]) =>
        `<a href="${esc(s.link)}" target="_blank" rel="noopener" class="${s.ok ? "" : "bad"}">${s.ok ? "✓" : "⚠"} ${esc(n)}</a>`).join("");
      render();
    })
    .catch(() => { $("#icGrid").innerHTML = `<div class="pr-empty">Не вдалося завантажити дані. Онови сторінку трохи пізніше.</div>`; });
})();
