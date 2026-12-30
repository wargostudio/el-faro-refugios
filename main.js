/* Refugios de Montaña · main.js · v20261209b
   IIFE clásico (sin módulos) para que funcione en file://, Hostinger y cualquier hosting. */
(function () {
  "use strict";
  document.documentElement.classList.add("js");

  function safe(fn, name) {
    try { fn(); } catch (err) { if (window.console) console.warn("[Refugios] " + name + ":", err); }
  }
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- Splash ---------- */
  function initSplash() {
    var splash = $("[data-splash]");
    if (!splash) return;
    var hide = function () { splash.classList.add("is-out"); };
    if (document.readyState === "complete") setTimeout(hide, 500);
    else window.addEventListener("load", function () { setTimeout(hide, 300); });
    setTimeout(hide, 2600);
  }

  /* ---------- Header + botón arriba ---------- */
  function initHeader() {
    var header = $("[data-header]");
    var toTop = $("[data-totop]");
    var onScroll = function () {
      var y = window.scrollY || window.pageYOffset;
      if (header) header.classList.toggle("is-scrolled", y > 60);
      if (toTop) toTop.classList.toggle("is-visible", y > 700);
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* ---------- Menú móvil ---------- */
  function initMenu() {
    var burger = $("[data-burger]");
    var menu = $("#menu");
    if (!burger || !menu) return;
    var set = function (open) {
      menu.classList.toggle("is-open", open);
      burger.setAttribute("aria-expanded", open ? "true" : "false");
      burger.setAttribute("aria-label", open ? "Cerrar menú" : "Abrir menú");
      document.body.style.overflow = open ? "hidden" : "";
      document.body.classList.toggle("menu-open", open);
    };
    burger.addEventListener("click", function () { set(!menu.classList.contains("is-open")); });
    $$("a", menu).forEach(function (a) { a.addEventListener("click", function () { set(false); }); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") set(false); });
  }

  /* ---------- Slider del hero ---------- */
  function initHeroSlider() {
    var slides = $$(".hero-slide");
    var dots = $$("[data-dots] button");
    if (slides.length < 2) return;
    var i = 0, timer;
    // carga las imágenes diferidas apenas termina la primera
    slides.forEach(function (s) { s.loading = "eager"; });
    var go = function (n) {
      slides[i].classList.remove("is-active");
      if (dots[i]) dots[i].classList.remove("is-active");
      i = (n + slides.length) % slides.length;
      slides[i].classList.add("is-active");
      if (dots[i]) dots[i].classList.add("is-active");
    };
    var start = function () { clearInterval(timer); timer = setInterval(function () { go(i + 1); }, 6500); };
    dots.forEach(function (d, n) { d.addEventListener("click", function () { go(n); start(); }); });
    document.addEventListener("visibilitychange", function () { if (document.hidden) clearInterval(timer); else start(); });
    start();
  }

  /* ---------- Reveal al hacer scroll ---------- */
  function initReveal() {
    var els = $$("[data-reveal]");
    var show = function (el) { el.classList.add("is-revealed"); };
    if (!("IntersectionObserver" in window)) { els.forEach(show); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { show(e.target); io.unobserve(e.target); }
      });
    }, { threshold: 0.01, rootMargin: "0px 0px -6% 0px" });
    els.forEach(function (el, n) {
      // escalonado suave dentro de cada grilla
      var parent = el.parentElement;
      var siblings = parent ? $$(":scope > [data-reveal]", parent) : [];
      var idx = siblings.indexOf(el);
      if (idx > 0) el.style.transitionDelay = Math.min(idx * 0.12, 0.6) + "s";
      io.observe(el);
    });
    // red de seguridad: a los 6 s se muestra todo lo que esté en pantalla
    setTimeout(function () {
      els.forEach(function (el) {
        if (!el.classList.contains("is-revealed") && el.getBoundingClientRect().top < window.innerHeight) show(el);
      });
    }, 6000);
  }

  /* ---------- Contadores ---------- */
  function initCounters() {
    var nums = $$("[data-count]");
    if (!nums.length || !("IntersectionObserver" in window)) return;
    var run = function (el) {
      var end = parseInt(el.getAttribute("data-count"), 10) || 0;
      var t0 = null, dur = 1800;
      var step = function (t) {
        if (!t0) t0 = t;
        var p = Math.min((t - t0) / dur, 1);
        var eased = 1 - Math.pow(1 - p, 3);
        el.textContent = Math.round(end * eased).toLocaleString("es-AR");
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { run(e.target); io.unobserve(e.target); } });
    }, { threshold: 0.01 });
    nums.forEach(function (n) { io.observe(n); });
  }

  /* ---------- Parallax suave de fondos ---------- */
  function initParallax() {
    var layers = $$("[data-parallax]");
    if (!layers.length) return;
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return; // efecto intrusivo: sí se respeta
    var ticking = false;
    var update = function () {
      var vh = window.innerHeight;
      layers.forEach(function (l) {
        var r = l.parentElement.getBoundingClientRect();
        if (r.bottom < 0 || r.top > vh) return;
        var progress = (r.top + r.height / 2 - vh / 2) / (vh + r.height);
        l.style.transform = "translate3d(0," + (progress * -80).toFixed(1) + "px,0)";
      });
      ticking = false;
    };
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    window.addEventListener("resize", update);
    update();
  }

  /* ---------- Lightbox: agrupa las fotos de cada [data-gallery] visibles ---------- */
  function initLightbox() {
    var lb = $("[data-lightbox]");
    var groups = $$("[data-gallery]");
    if (!lb || !groups.length || lb.dataset.bound) return;
    lb.dataset.bound = "1";
    var img = $("[data-lb-img]", lb), cap = $("[data-lb-cap]", lb);
    var links = [], idx = 0, lastFocus = null;
    var show = function (n) {
      idx = (n + links.length) % links.length;
      var a = links[idx], thumb = $("img", a);
      img.src = a.getAttribute("href");
      img.alt = thumb ? thumb.alt : "";
      cap.textContent = (thumb ? thumb.alt : "") + "  ·  " + (idx + 1) + " / " + links.length;
    };
    var open = function (group, a) {
      links = $$("a", group).filter(function (x) { return !x.classList.contains("is-hidden"); });
      lastFocus = document.activeElement;
      show(Math.max(0, links.indexOf(a)));
      lb.hidden = false;
      document.body.style.overflow = "hidden";
      $("[data-lb-close]", lb).focus();
    };
    var close = function () { lb.hidden = true; document.body.style.overflow = ""; if (lastFocus) lastFocus.focus(); };
    groups.forEach(function (g) {
      $$("a", g).forEach(function (a) {
        a.addEventListener("click", function (e) { e.preventDefault(); open(g, a); });
      });
    });
    $("[data-lb-close]", lb).addEventListener("click", close);
    $("[data-lb-prev]", lb).addEventListener("click", function () { show(idx - 1); });
    $("[data-lb-next]", lb).addEventListener("click", function () { show(idx + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb || e.target.tagName === "FIGURE") close(); });
    document.addEventListener("keydown", function (e) {
      if (lb.hidden) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(idx - 1);
      if (e.key === "ArrowRight") show(idx + 1);
    });
    var x0 = null;
    lb.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener("touchend", function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 50) show(idx + (dx < 0 ? 1 : -1));
      x0 = null;
    });
  }

  /* ---------- Filtros de la galería ---------- */
  /* Preguntas: en equipos con mouse la tarjeta se abre al pasar por encima */
  function initFaqHover() {
    var cards = document.querySelectorAll(".faq-card");
    if (!cards.length || !window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;
    cards.forEach(function (card) {
      var t;
      card.addEventListener("mouseenter", function () { clearTimeout(t); card.open = true; });
      card.addEventListener("mouseleave", function () { t = setTimeout(function () { card.open = false; }, 120); });
      card.querySelector("summary").addEventListener("click", function (e) {
        if (e.detail > 0) e.preventDefault(); // con mouse ya está abierta; Enter/teclado sigue alternando
      });
    });
  }

  function initFilters() {
    var bar = $("[data-filters]");
    var grid = $("[data-filterable]");
    if (!bar || !grid) return;
    var btns = $$("button", bar);
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        var f = b.getAttribute("data-filter");
        btns.forEach(function (x) {
          x.classList.toggle("is-active", x === b);
          x.setAttribute("aria-pressed", x === b ? "true" : "false");
        });
        $$("a", grid).forEach(function (a) {
          var hide = f !== "todas" && (" " + a.getAttribute("data-cat") + " ").indexOf(" " + f + " ") < 0;
          a.classList.toggle("is-hidden", hide);
        });
      });
    });
  }

  /* ---------- Formulario de consulta → WhatsApp ---------- */
  function initWaForm() {
    var form = $("[data-wa-form]");
    if (!form) return;
    var err = $("[data-form-error]", form);
    var fmt = function (v) { if (!v) return ""; var p = v.split("-"); return p.length === 3 ? p[2] + "/" + p[1] + "/" + p[0] : v; };
    var today = new Date().toISOString().slice(0, 10);
    form.llegada.min = today; form.salida.min = today;
    form.llegada.addEventListener("change", function () { form.salida.min = form.llegada.value || today; });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var problems = [];
      $$("input", form).forEach(function (i) { i.classList.remove("is-invalid"); });
      var need = function (el, msg) { if (!el.value.trim()) { el.classList.add("is-invalid"); problems.push(msg); } };
      need(form.nombre, "tu nombre");
      need(form.llegada, "la fecha de llegada");
      need(form.salida, "la fecha de salida");
      if (form.llegada.value && form.salida.value && form.salida.value <= form.llegada.value) {
        form.salida.classList.add("is-invalid"); problems.push("una salida posterior a la llegada");
      }
      if (problems.length) {
        var last = problems.pop();
        err.textContent = "Completá " + (problems.length ? problems.join(", ") + " y " : "") + last + ".";
        err.hidden = false;
        return;
      }
      err.hidden = true;
      var lines = [
        "Hola! Quiero consultar disponibilidad en Refugios de Montaña.",
        "Cabaña: " + (form.cabana.value || "todavía no elegí"),
        "Nombre: " + form.nombre.value.trim(),
        "Llegada: " + fmt(form.llegada.value),
        "Salida: " + fmt(form.salida.value),
        "Adultos: " + (form.adultos.value || "-") + (parseInt(form.menores.value, 10) > 0 ? " · Menores: " + form.menores.value : "")
      ];
      if (form.mensaje.value.trim()) lines.push(form.mensaje.value.trim());
      var url = "https://wa.me/" + form.getAttribute("data-wa-num") + "?text=" + encodeURIComponent(lines.join("\n"));
      window.open(url, "_blank", "noopener");
    });
  }

  function initYear() {
    var y = $("[data-year]");
    if (y) y.textContent = new Date().getFullYear();
  }

  function boot() {
    safe(initSplash, "splash");
    safe(initHeader, "header");
    safe(initMenu, "menu");
    safe(initHeroSlider, "heroSlider");
    safe(initReveal, "reveal");
    safe(initCounters, "counters");
    safe(initParallax, "parallax");
    safe(initLightbox, "lightbox");
    safe(initFilters, "filters");
    safe(initFaqHover, "faqHover");
    safe(initWaForm, "waForm");
    safe(initYear, "year");
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
