/* Сторінка «Промки»: завантажує data/promos.json (оновлює GitHub Actions щогодини) і малює картки з фільтрами. */
(() => {
  const root = document.getElementById("promoFeed");
  if (!root) return;

  const EXC = {
    Binance: { c: "#f0b90b", fg: "#17141f" }, OKX: { c: "#f5f6f8", fg: "#000" },
    Bybit: { c: "#17141f", fg: "#f7a600" }, Bitget: { c: "#00c4c4", fg: "#fff" },
    KuCoin: { c: "#23af91", fg: "#fff" }, Gate: { c: "#2354e6", fg: "#fff" },
    BingX: { c: "#2a54ff", fg: "#fff" }, WhiteBIT: { c: "#e9e9ef", fg: "#111" },
  };
  const ORDER = ["Binance", "OKX", "Bybit", "Bitget", "WhiteBIT", "KuCoin", "Gate", "BingX"];
  const TYPES = {
    competition: ["Торговий турнір", "#ffd630", "🏆"], airdrop: ["Аірдроп / клейм", "#d4ff2a", "🎁"],
    rewards: ["Нагороди нараховано", "#38d6ff", "💸"], earn: ["Earn / стейкінг", "#b69cff", "📈"],
    quiz: ["Квіз / завдання", "#ff9f43", "🧩"], newuser: ["Для нових", "#ff6bcb", "✨"],
    referral: ["Запроси друга", "#4ade80", "🤝"], cashback: ["Кешбек / знижка", "#2dd4bf", "💳"],
    other: ["Акція", "#9aa0ad", "📣"],
  };
  const PAGE = 24;
  const st = { ex: "all", type: "all", sort: "new", q: "", shown: PAGE, data: null };

  const esc = s => String(s ?? "").replace(/[&<>"']/g, m => "&#" + m.charCodeAt(0) + ";");
  const fmt = new Intl.DateTimeFormat("uk-UA", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  const fmtDay = new Intl.DateTimeFormat("uk-UA", { day: "numeric", month: "short" });
  const $ = s => root.querySelector(s);

  const left = iso => {
    const ms = new Date(iso) - Date.now();
    if (ms <= 0) return "завершено";
    const h = Math.floor(ms / 36e5), d = Math.floor(h / 24);
    if (h < 1) return "менше години";
    if (d < 1) return `${h} год`;
    if (d < 7) return `${d} дн ${h % 24} год`;
    return `${d} дн`;
  };
  const logo = ex => {
    const e = EXC[ex] || { c: "#333", fg: "#fff" };
    return `<span class="logo" style="background:${e.c};color:${e.fg}">${esc(ex[0])}</span>`;
  };

  root.innerHTML = `
    <div class="pr-bar">
      <div class="pr-row scroll" id="prEx"></div>
      <div class="pr-row">
        <div class="pr-row scroll" id="prType"></div>
        <div class="pr-tools">
          <input id="prQ" type="search" placeholder="Пошук акції" autocomplete="off" aria-label="Пошук акції">
          <select id="prSort" aria-label="Сортування">
            <option value="new">Спершу нові</option>
            <option value="deadline">Скоро дедлайн</option>
            <option value="prize">Призовий фонд</option>
          </select>
        </div>
      </div>
    </div>
    <div class="pr-grid" id="prGrid">${'<div class="sk"></div>'.repeat(6)}</div>
    <button class="pill ghost pr-more" id="prMore" hidden>Показати ще</button>
    <div class="pr-src" id="prSrc"></div>`;

  const prizeValue = (p, usd) => {
    if (usd) return usd;
    if (!p) return 0;
    const m = p.match(/([\d\s.]+)\s*(млн)?/);
    if (!m) return 0;
    let v = parseFloat(m[1].replace(/\s/g, "")) * (m[2] ? 1e6 : 1);
    if (!/\$|USDT|USDC|USD/.test(p)) v /= 1000; // токени важко порівняти: ставимо нижче за стейбли
    return v;
  };

  const filtered = () => {
    const q = st.q.trim().toLowerCase();
    let a = st.data.items.filter(it =>
      (st.ex === "all" || it.exchange === st.ex) &&
      (st.type === "all" || it.type === st.type) &&
      (!q || (it.title + " " + it.exchange + " " + it.summary + " " + (it.excerpt || "")).toLowerCase().includes(q)));
    if (st.sort === "deadline") a = a.slice().sort((x, y) => (x.deadline ? +new Date(x.deadline) : 9e15) - (y.deadline ? +new Date(y.deadline) : 9e15));
    else if (st.sort === "prize") a = a.slice().sort((x, y) => prizeValue(y.prize, y.prize_usd) - prizeValue(x.prize, x.prize_usd));
    return a;
  };

  const chips = () => {
    const items = st.data.items;
    const cnt = k => items.filter(i => i.exchange === k).length;
    const exs = ORDER.filter(cnt).concat([...new Set(items.map(i => i.exchange))].filter(x => !ORDER.includes(x)));
    $("#prEx").innerHTML = `<button class="chip ${st.ex === "all" ? "on" : ""}" data-ex="all">Усі біржі <small>${items.length}</small></button>` +
      exs.map(x => { const e = EXC[x] || {}; return `<button class="chip ${st.ex === x ? "on" : ""}" data-ex="${esc(x)}"><span class="dot" style="background:${e.c};color:${e.fg}">${esc(x[0])}</span>${esc(x)} <small>${cnt(x)}</small></button>`; }).join("");
    const base = items.filter(i => st.ex === "all" || i.exchange === st.ex);
    const tcount = t => base.filter(i => i.type === t).length;
    $("#prType").innerHTML = `<button class="chip ${st.type === "all" ? "on" : ""}" data-type="all">Усі типи</button>` +
      Object.keys(TYPES).filter(tcount).map(t => `<button class="chip ${st.type === t ? "on" : ""}" data-type="${t}">${TYPES[t][2]} ${TYPES[t][0]} <small>${tcount(t)}</small></button>`).join("");
  };

  const card = it => {
    const [tName, tCol, tIc] = TYPES[it.type] || TYPES.other;
    const isNew = Date.now() - new Date(it.published) < 36e5 * 36;
    const dl = it.deadline;
    let dlHtml;
    if (it.status === "upcoming" && it.start) dlHtml = `<div class="pc-fact soon"><b>Старт</b><span>${esc(fmt.format(new Date(it.start)))}</span></div>`;
    else if (dl) dlHtml = `<div class="pc-fact ${it.status === "ending" ? "hot" : ""}" title="${esc(fmt.format(new Date(dl)))}"><b>Дедлайн · ${esc(left(dl))}</b><span>до ${esc(fmt.format(new Date(dl)))}</span></div>`;
    else dlHtml = `<div class="pc-fact"><b>Дедлайн</b><span>див. умови</span></div>`;
    const prize = it.prize ? `<div class="pc-fact"><b>Призовий фонд</b><span title="${esc(it.prize)}">${esc(it.prize)}</span>${it.prize_usd_fmt ? `<small class="usd" title="За курсом на момент оновлення">(≈ ${esc(it.prize_usd_fmt)})</small>` : ""}</div>`
      : `<div class="pc-fact"><b>Опубліковано</b><span>${esc(fmtDay.format(new Date(it.published)))}</span></div>`;
    return `<article class="pc">
      <div class="pc-top"><span class="pc-ex">${logo(it.exchange)}${esc(it.exchange)}</span>${isNew ? '<span class="pc-new">Нове</span>' : ""}</div>
      <span class="pc-type" style="--t:${tCol}">${tIc} ${esc(tName)}</span>
      <h3>${esc(it.title)}</h3>
      <p class="sum">${esc(it.summary)}</p>
      ${it.excerpt ? `<p class="ex-txt" lang="en">${esc(it.excerpt)}</p>` : ""}
      <div class="pc-facts">${prize}${dlHtml}</div>
      ${it.payout ? `<div class="pc-pay">Виплата нагород: <b>${it.payout_approx ? "орієнтовно " : ""}до ${esc(fmtDay.format(new Date(it.payout)))}</b></div>` : ""}
      <div class="pc-go"><a class="pill" href="${esc(it.url)}" target="_blank" rel="noopener nofollow">До акції →</a><small>${it.via === "telegram" ? "з Telegram біржі" : esc(fmtDay.format(new Date(it.published)))}</small></div>
    </article>`;
  };

  const render = () => {
    chips();
    const list = filtered();
    $("#prGrid").innerHTML = list.length ? list.slice(0, st.shown).map(card).join("")
      : `<div class="pr-empty">Під ці фільтри зараз немає активних акцій. Спробуй інші або зазирни пізніше.</div>`;
    $("#prMore").hidden = list.length <= st.shown;
  };

  const sources = d => {
    const s = d.sources || {};
    $("#prSrc").innerHTML = "Джерела: " + ORDER.filter(n => s[n]).map(n =>
      `<a href="${esc(s[n].link)}" target="_blank" rel="noopener" class="${s[n].ok ? "" : "bad"}" title="${s[n].ok ? "Працює" : "Тимчасово недоступне, показуємо останні дані"}">${s[n].ok ? "✓" : "⚠"} ${esc(n)}</a>`).join("");
  };

  root.addEventListener("click", e => {
    const ex = e.target.closest("[data-ex]");
    if (ex) { st.ex = ex.dataset.ex; st.type = "all"; st.shown = PAGE; render(); return; }
    const ty = e.target.closest("[data-type]");
    if (ty) { st.type = ty.dataset.type; st.shown = PAGE; render(); return; }
    if (e.target.closest("#prMore")) { st.shown += PAGE; render(); }
  });
  root.addEventListener("input", e => {
    if (e.target.id === "prQ") { st.q = e.target.value; st.shown = PAGE; render(); }
  });
  root.addEventListener("change", e => {
    if (e.target.id === "prSort") { st.sort = e.target.value; render(); }
  });

  fetch("data/promos.json?v=" + Math.floor(Date.now() / 6e5), { cache: "no-cache" })
    .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(d => {
      st.data = d;
      const upd = document.getElementById("promoUpdated");
      if (upd && d.generated) upd.innerHTML = `<i></i>Оновлено ${esc(fmt.format(new Date(d.generated)))} · ${d.items.length} акцій`;
      sources(d);
      render();
    })
    .catch(() => {
      $("#prGrid").innerHTML = `<div class="pr-empty">Не вдалося завантажити акції. Онови сторінку трохи пізніше.</div>`;
    });
})();
