/* Кружечок-лічильник у шапці: коли сайт востаннє перевіряв біржі і скільки до наступного оновлення */
(() => {
  const right = document.querySelector("header .right");
  if (!right) return;
  const el = document.createElement("a");
  el.className = "pulse"; el.href = "#promo";
  el.innerHTML = `<svg viewBox="0 0 36 36" aria-hidden="true"><circle class="bg" cx="18" cy="18" r="15"/><circle class="fg" cx="18" cy="18" r="15"/></svg><span class="pt"><b>…</b><small>оновлення</small></span>`;
  right.prepend(el);
  const fg = el.querySelector(".fg"), b = el.querySelector("b"), sm = el.querySelector("small");
  const C = 2 * Math.PI * 15; fg.style.strokeDasharray = C;
  const hm = new Intl.DateTimeFormat("uk-UA", { hour: "2-digit", minute: "2-digit" });
  let checked = null, every = 30, info = null, lastPoll = 0;

  const load = () => {
    lastPoll = Date.now();
    return fetch("data/status.json?t=" + Math.floor(Date.now() / 6e4), { cache: "no-cache" })
      .then(r => r.ok ? r.json() : Promise.reject())
      .catch(() => fetch("data/promos.json?v=" + Math.floor(Date.now() / 6e5)).then(r => r.json()).then(d => ({ checked: d.generated })))
      .then(d => { const c = new Date(d.checked); if (!checked || c > checked) { checked = c; info = d; } every = d.every_min || 30; tick(); })
      .catch(() => {});
  };

  const tick = () => {
    if (!checked) return;
    const now = Date.now(), period = every * 6e4;
    const next = checked.getTime() + period;
    const left = next - now;
    let frac;
    if (left > 0) {
      const m = Math.ceil(left / 6e4);
      b.textContent = m + " хв";
      sm.textContent = "до оновлення";
      frac = 1 - left / period;
      el.classList.remove("due");
    } else {
      b.textContent = "зараз";
      sm.textContent = "оновлюється…";
      frac = 1;
      el.classList.add("due");
      if (now - lastPoll > 120000) load(); // GitHub інколи запускає з затримкою: перевіряємо кожні 2 хв
    }
    fg.style.strokeDashoffset = C * (1 - Math.min(1, Math.max(0, frac)));
    const age = Math.round((now - checked) / 6e4);
    el.title = `Останнє оновлення о ${hm.format(checked)} (${age < 1 ? "щойно" : age + " хв тому"}). ` +
      (left > 0 ? `Наступне приблизно о ${hm.format(new Date(next))}.` : "Наступне оновлення вже запускається, дані підтягнуться за кілька хвилин.") +
      (info && info.total ? ` Джерел працює: ${info.ok} з ${info.total}.` : "") + (info && info.x_total ? ` X (Twitter): читається ${info.x_ok} з ${info.x_total} акаунтів${info.x_ok ? "" : ", тимчасово недоступний, сайт сам пробує інші способи"}.` : "") + " Оновлення автоматичне, кожні 30 хвилин.";
    el.setAttribute("aria-label", el.title);
  };
  load(); setInterval(tick, 15000);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) load(); });
})();
