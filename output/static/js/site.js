/* =========================================================================
   AUREA — interacciones de interfaz (no relacionadas con el carrito)
   ========================================================================= */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", () => {
    // ---- Galería PDP ----
    const main = document.querySelector("[data-gallery-main]");
    document.querySelectorAll("[data-thumb]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-thumb]").forEach((b) => b.classList.remove("is-active"));
        btn.classList.add("is-active");
        if (main) main.src = btn.querySelector("img").src;
      });
    });

    // ---- Selección de variante ----
    const hidden = document.querySelector("[data-selected-variant]");
    document.querySelectorAll("[data-variant]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-variant]").forEach((b) => b.classList.remove("is-active"));
        btn.classList.add("is-active");
        if (hidden) hidden.value = btn.dataset.variant;
        const hint = document.querySelector("[data-variant-hint]");
        if (hint) { hint.style.color = ""; hint.textContent = hint.dataset.default || ""; }
      });
    });

    // ---- Acordeón ----
    document.querySelectorAll(".acc__head").forEach((head) => {
      head.addEventListener("click", () => head.closest(".acc").classList.toggle("is-open"));
    });

    // ---- Ordenar productos (cliente) ----
    const sort = document.querySelector("[data-sort]");
    if (sort) {
      sort.addEventListener("change", () => {
        const grid = document.querySelector("[data-grid]");
        const cards = Array.from(grid.children);
        const val = sort.value;
        cards.sort((a, b) => {
          const pa = parseFloat(a.dataset.price), pb = parseFloat(b.dataset.price);
          if (val === "price-asc") return pa - pb;
          if (val === "price-desc") return pb - pa;
          return parseInt(a.dataset.pos) - parseInt(b.dataset.pos);
        });
        cards.forEach((c) => grid.appendChild(c));
      });
    }

    // ---- Menú móvil ----
    const toggle = document.querySelector("[data-nav-toggle]");
    const nav = document.querySelector(".nav");
    toggle?.addEventListener("click", () => {
      const open = nav.style.display === "flex";
      nav.style.display = open ? "" : "flex";
      if (!open) {
        nav.style.position = "absolute";
        nav.style.flexDirection = "column";
        nav.style.background = "var(--ivory)";
        nav.style.top = "100%"; nav.style.left = "0"; nav.style.right = "0";
        nav.style.padding = "20px var(--gut)";
        nav.style.borderBottom = "1px solid var(--line)";
        nav.style.gap = "16px";
      }
    });

    // ---- Reveal al hacer scroll ----
    const els = document.querySelectorAll(".reveal");
    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver((entries) => {
        entries.forEach((en) => {
          if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
        });
      }, { threshold: 0.12 });
      els.forEach((el) => io.observe(el));
    } else {
      els.forEach((el) => el.classList.add("is-in"));
    }

    // ---- Newsletter (simulado) ----
    document.querySelector("[data-newsletter]")?.addEventListener("submit", (e) => {
      e.preventDefault();
      const f = e.currentTarget;
      f.innerHTML = '<p style="margin:0;letter-spacing:.04em">Gracias. Revisa tu correo para confirmar la suscripción.</p>';
    });
  });
})();
