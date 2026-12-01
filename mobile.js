/* Меню на телефоні гортається вбік: стрілки по краях і шкала під ним показують, де ти зараз */
(() => {
  const wrap = document.querySelector(".navwrap"), nav = document.getElementById("nav");
  if (!wrap || !nav) return;
  const thumb = wrap.querySelector(".nav-track i");
  const upd = () => {
    const max = nav.scrollWidth - nav.clientWidth, x = nav.scrollLeft;
    wrap.classList.toggle("fits", max <= 2);
    wrap.classList.toggle("at-start", x <= 2);
    wrap.classList.toggle("at-end", x >= max - 2);
    if (!thumb || max <= 2) return;
    const track = thumb.parentElement.clientWidth, w = Math.max(28, track * nav.clientWidth / nav.scrollWidth);
    thumb.style.width = w + "px";
    thumb.style.transform = `translateX(${(track - w) * x / max}px)`;
  };
  const step = d => nav.scrollBy({ left: d * nav.clientWidth * 0.7 });
  wrap.querySelector(".nav-arr.l")?.addEventListener("click", () => step(-1));
  wrap.querySelector(".nav-arr.r")?.addEventListener("click", () => step(1));
  nav.addEventListener("scroll", upd, { passive: true });
  addEventListener("resize", upd);
  // вибраний розділ підкручуємо в поле зору
  const toActive = () => { const a = nav.querySelector("a.on"); if (a && nav.scrollWidth > nav.clientWidth) nav.scrollTo({ left: a.offsetLeft - (nav.clientWidth - a.offsetWidth) / 2 }); upd(); };
  addEventListener("hashchange", () => setTimeout(toActive, 30));
  addEventListener("load", upd);
  setTimeout(toActive, 50); upd();
})();
