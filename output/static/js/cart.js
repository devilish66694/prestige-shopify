/* =========================================================================
   AUREA — carrito
   Estado persistido en localStorage (la tienda corre en el navegador del
   usuario, no es un sandbox restringido). Maneja el drawer lateral, el
   contador del header y el render de líneas.
   ========================================================================= */
(function () {
  "use strict";
  const KEY = "aurea_cart_v1";
  const SHIPPING_FREE_FROM = 150;
  const SHIPPING_FLAT = 9;

  const Money = (n) =>
    new Intl.NumberFormat("es-ES", { style: "currency", currency: "EUR" }).format(n);

  const load = () => {
    try { return JSON.parse(localStorage.getItem(KEY)) || []; }
    catch (e) { return []; }
  };
  const save = (items) => {
    localStorage.setItem(KEY, JSON.stringify(items));
    render();
  };

  const lineKey = (it) => `${it.handle}::${it.variant || ""}`;

  function add(item) {
    // Normaliza la imagen a URL absoluta para que se vea bien en el drawer
    // y en el checkout, sin importar la profundidad de la página actual.
    if (item.image) {
      try { item.image = new URL(item.image, document.baseURI).href; } catch (e) {}
    }
    const items = load();
    const found = items.find((i) => lineKey(i) === lineKey(item));
    if (found) found.qty += item.qty || 1;
    else items.push(Object.assign({ qty: 1 }, item));
    save(items);
    openDrawer();
  }

  function setQty(key, qty) {
    let items = load();
    items = items
      .map((i) => (lineKey(i) === key ? Object.assign({}, i, { qty }) : i))
      .filter((i) => i.qty > 0);
    save(items);
  }

  function remove(key) {
    save(load().filter((i) => lineKey(i) !== key));
  }

  const count = () => load().reduce((s, i) => s + i.qty, 0);
  const subtotal = () => load().reduce((s, i) => s + i.price * i.qty, 0);
  const shipping = () =>
    load().length === 0 || subtotal() >= SHIPPING_FREE_FROM ? 0 : SHIPPING_FLAT;
  const total = () => subtotal() + shipping();

  // -------- DOM --------
  function updateCount() {
    document.querySelectorAll(".cart-count").forEach((el) => {
      const c = count();
      el.textContent = c;
      el.style.display = c > 0 ? "" : "none";
    });
  }

  function renderDrawerItems() {
    const wrap = document.querySelector("[data-cart-items]");
    if (!wrap) return;
    const items = load();
    if (items.length === 0) {
      wrap.innerHTML = '<div class="drawer__empty">Tu bolsa está vacía.<br>Descubre nuestras colecciones.</div>';
    } else {
      wrap.innerHTML = items.map((i) => {
        const k = lineKey(i);
        return `
        <div class="line">
          <img src="${i.image}" alt="${i.title}">
          <div>
            <div class="line__title">${i.title}</div>
            <div class="line__variant">${i.variant || ""}</div>
            <div class="qty" data-key="${k}">
              <button data-act="dec" aria-label="Quitar uno">−</button>
              <span>${i.qty}</span>
              <button data-act="inc" aria-label="Añadir uno">+</button>
            </div>
            <button class="line__remove" data-remove="${k}">Eliminar</button>
          </div>
          <div class="line__price">${Money(i.price * i.qty)}</div>
        </div>`;
      }).join("");
    }
    const sub = document.querySelector("[data-cart-subtotal]");
    if (sub) sub.textContent = Money(subtotal());
    const note = document.querySelector("[data-cart-note]");
    if (note) {
      const remaining = SHIPPING_FREE_FROM - subtotal();
      note.textContent = items.length && remaining > 0
        ? `Te faltan ${Money(remaining)} para el envío gratuito.`
        : "Envío gratuito incluido. Impuestos calculados al pagar.";
    }
    const checkoutBtn = document.querySelector("[data-checkout-btn]");
    if (checkoutBtn) checkoutBtn.toggleAttribute("disabled", items.length === 0);
  }

  function render() {
    updateCount();
    renderDrawerItems();
    document.dispatchEvent(new CustomEvent("cart:change"));
  }

  // -------- Drawer --------
  function openDrawer() {
    document.querySelector("[data-drawer]")?.classList.add("is-open");
    document.querySelector("[data-drawer-backdrop]")?.classList.add("is-open");
    document.body.style.overflow = "hidden";
  }
  function closeDrawer() {
    document.querySelector("[data-drawer]")?.classList.remove("is-open");
    document.querySelector("[data-drawer-backdrop]")?.classList.remove("is-open");
    document.body.style.overflow = "";
  }

  // -------- Eventos globales --------
  document.addEventListener("click", (e) => {
    const addBtn = e.target.closest("[data-add-to-cart]");
    if (addBtn) {
      e.preventDefault();
      let payload = {};
      try { payload = JSON.parse(addBtn.getAttribute("data-add-to-cart")); }
      catch (_) {}
      // si hay variante seleccionada en la página, úsala
      const sel = document.querySelector("[data-selected-variant]");
      if (sel && sel.value) payload.variant = sel.value;
      if (payload.requiresVariant && !payload.variant) {
        const hint = document.querySelector("[data-variant-hint]");
        if (hint) { hint.style.color = "var(--wine)"; hint.textContent = "Selecciona una opción"; }
        return;
      }
      add(payload);
    }
    if (e.target.closest("[data-open-cart]")) { e.preventDefault(); render(); openDrawer(); }
    if (e.target.closest("[data-close-cart]")) closeDrawer();

    const rem = e.target.closest("[data-remove]");
    if (rem) remove(rem.getAttribute("data-remove"));

    const qbtn = e.target.closest(".qty button");
    if (qbtn) {
      const box = qbtn.closest(".qty");
      const key = box.getAttribute("data-key");
      const cur = load().find((i) => lineKey(i) === key);
      if (cur) setQty(key, cur.qty + (qbtn.dataset.act === "inc" ? 1 : -1));
    }
  });

  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDrawer(); });

  // API pública para checkout.js
  window.AureaCart = {
    load, save, clear: () => save([]),
    subtotal, shipping, total, count, Money,
    lineKey, render,
  };

  document.addEventListener("DOMContentLoaded", render);
})();
