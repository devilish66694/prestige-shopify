/* =========================================================================
   AUREA — checkout simulado
   Lee el carrito, pinta el resumen, valida el formulario y genera un número
   de pedido. No envía datos a ningún sitio: todo ocurre en el navegador.
   ========================================================================= */
(function () {
  "use strict";
  if (!document.querySelector("[data-checkout]")) return;
  const Cart = window.AureaCart;
  const Money = Cart.Money;

  function renderSummary() {
    const items = Cart.load();
    const box = document.querySelector("[data-checkout-items]");
    if (items.length === 0) {
      box.innerHTML = '<p class="muted">No hay artículos en tu bolsa.</p>';
    } else {
      box.innerHTML = items.map((i) => `
        <div class="line">
          <img src="${i.image}" alt="${i.title}">
          <div>
            <div class="line__title">${i.title}</div>
            <div class="line__variant">${i.variant || ""} · ${i.qty} ud.</div>
          </div>
          <div class="line__price">${Money(i.price * i.qty)}</div>
        </div>`).join("");
    }
    document.querySelector("[data-sum-subtotal]").textContent = Money(Cart.subtotal());
    const ship = Cart.shipping();
    document.querySelector("[data-sum-shipping]").textContent =
      ship === 0 ? "Gratis" : Money(ship);
    document.querySelector("[data-sum-total]").textContent = Money(Cart.total());
  }

  function reference() {
    const n = Math.floor(100000 + Math.random() * 900000);
    return "AUR-" + n;
  }

  function validate(form) {
    let ok = true;
    form.querySelectorAll("[required]").forEach((el) => {
      const bad = !el.value.trim() || (el.type === "email" && !/^[^@]+@[^@]+\.[^@]+$/.test(el.value));
      el.style.borderColor = bad ? "var(--wine)" : "";
      if (bad) ok = false;
    });
    return ok;
  }

  document.addEventListener("DOMContentLoaded", () => {
    renderSummary();
    document.addEventListener("cart:change", renderSummary);

    const form = document.querySelector("[data-checkout-form]");
    form?.addEventListener("submit", (e) => {
      e.preventDefault();
      if (Cart.load().length === 0) return;
      if (!validate(form)) return;

      const data = Object.fromEntries(new FormData(form).entries());
      const order = {
        reference: reference(),
        email: data.email,
        name: data.name,
        total: Cart.total(),
        items: Cart.load(),
        date: new Date().toLocaleDateString("es-ES", { day: "numeric", month: "long", year: "numeric" }),
      };
      // Persistimos el último pedido para la pantalla de confirmación
      sessionStorage.setItem("aurea_last_order", JSON.stringify(order));
      Cart.clear();
      window.location.href = "confirmacion.html";
    });
  });
})();
