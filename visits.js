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
  fetch(`${API}/${fresh ? "hit" : "get"}/${NS}/${KEY}`)
    .then(r => r.ok ? r.json() : fetch(`${API}/hit/${NS}/${KEY}`).then(x => x.json()))
    .then(d => { if (d && d.value != null) el.querySelector("b").textContent = Number(d.value).toLocaleString("uk-UA"); else el.remove(); })
    .catch(() => el.remove());
})();
