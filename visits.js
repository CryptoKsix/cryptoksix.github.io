/* Лічильник відвідувань (око внизу ліворуч на головній). Безкоштовний сервіс Abacus, без акаунта.
   Один візит рахується раз за сесію браузера (повторні переходи сторінками не накручують). */
(() => {
  const home = document.getElementById("p-home");
  if (!home) return;
  const el = document.createElement("div");
  el.className = "visits"; el.title = "Скільки разів відвідували сайт";
  el.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M1.5 12S5.5 4.5 12 4.5 22.5 12 22.5 12 18.5 19.5 12 19.5 1.5 12 1.5 12z"/><circle cx="12" cy="12" r="3.2"/></svg><b>…</b>`;
  home.appendChild(el);
  const API = "https://abacus.jasoncameron.dev", NS = "cryptoksix-github-io", KEY = "visits";
  let fresh = false;
  try { fresh = !sessionStorage.getItem("ck_visit"); if (fresh) sessionStorage.setItem("ck_visit", "1"); } catch (e) { fresh = false; }
  const b = el.querySelector("b");
  const show = d => { if (d && d.value != null) { b.textContent = Number(d.value).toLocaleString("uk-UA"); return true; } return false; };
  const get = path => fetch(`${API}/${path}/${NS}/${KEY}`, { cache: "no-store" }).then(r => r.ok ? r.json() : Promise.reject(r.status));
  // око видно завжди; якщо сервіс недоступний (наприклад, блокувальник реклами), показуємо «—»
  get(fresh ? "hit" : "get")
    .catch(() => get("hit"))
    .then(d => { if (!show(d)) b.textContent = "—"; })
    .catch(() => { b.textContent = "—"; el.title = "Лічильник тимчасово недоступний"; });
})();
