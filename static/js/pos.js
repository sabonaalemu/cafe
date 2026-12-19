(function () {
  const data = JSON.parse(document.getElementById("pos-data").textContent);
  const initial = data.initial;
  const $ = (id) => document.getElementById(id);
  const cart = new Map(initial.items.map((i) => [i.id, { ...i }]));
  let category = "";
  let busy = false;

  // work in cents so the preview matches the server's half-up rounding
  const cents = (v) => Math.round(Number(v || 0) * 100);
  const show = (c) => (c / 100).toFixed(2);
  const percentOf = (amount, percent) => Math.round((amount * cents(percent)) / 10000);

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function renderProducts() {
    const term = $("productSearch").value.trim().toLowerCase();
    const grid = $("productGrid");
    grid.replaceChildren();
    data.products
      .filter((p) => (!category || String(p.category) === category) && p.name.toLowerCase().includes(term))
      .forEach((p) => {
        const card = el("button", "product-tile");
        card.type = "button";
        if (p.image) {
          const img = el("img");
          img.src = p.image;
          img.alt = "";
          card.append(img);
        } else {
          card.append(el("span", "placeholder-icon", "☕"));
        }
        card.append(el("strong", "", p.name), el("span", "", data.currency + " " + p.price));
        card.addEventListener("click", () => add(p));
        grid.append(card);
      });
    if (!grid.children.length) grid.append(el("p", "text-muted", "No products found."));
  }

  function add(p) {
    const line = cart.get(p.id);
    if (line) line.qty = Math.min(line.qty + 1, 999);
    else cart.set(p.id, { id: p.id, name: p.name, price: p.price, qty: 1 });
    renderCart();
  }

  function step(id, delta) {
    const line = cart.get(id);
    line.qty = Math.min(line.qty + delta, 999);
    if (line.qty < 1) cart.delete(id);
    renderCart();
  }

  function totals() {
    let subtotal = 0;
    cart.forEach((l) => { subtotal += cents(l.price) * l.qty; });
    const discount = percentOf(subtotal, Math.min(Math.max(Number($("discount").value) || 0, 0), 100));
    const tax = percentOf(subtotal - discount, data.taxPercent);
    return { subtotal, discount, tax, total: subtotal - discount + tax };
  }

  function renderTotals() {
    const t = totals();
    $("subtotal").textContent = show(t.subtotal);
    $("discountAmount").textContent = "-" + show(t.discount);
    $("tax").textContent = show(t.tax);
    $("total").textContent = data.currency + " " + show(t.total);
    if ($("change")) {
      const cash = $("method").value === "cash";
      $("change").textContent = show(cash ? Math.max(cents($("tendered").value) - t.total, 0) : 0);
    }
  }

  function renderCart() {
    const box = $("cartItems");
    box.replaceChildren();
    cart.forEach((line) => {
      const row = el("div", "cart-line");
      const label = el("div", "flex-grow-1");
      label.append(el("div", "", line.name), el("small", "text-muted", line.price));
      const minus = el("button", "btn btn-sm btn-light", "−");
      const plus = el("button", "btn btn-sm btn-light", "+");
      minus.type = plus.type = "button";
      minus.setAttribute("aria-label", "Decrease quantity");
      plus.setAttribute("aria-label", "Increase quantity");
      minus.addEventListener("click", () => step(line.id, -1));
      plus.addEventListener("click", () => step(line.id, 1));
      row.append(label, minus, el("span", "qty", line.qty), plus, el("span", "amount", show(cents(line.price) * line.qty)));
      box.append(row);
    });
    if (!cart.size) box.append(el("p", "text-muted text-center", "Cart is empty"));
    renderTotals();
  }

  async function submit(action) {
    if (busy) return;
    busy = true;
    $("posError").classList.add("d-none");
    const body = {
      action,
      orderId: initial.orderId,
      items: [...cart.values()].map((l) => ({ id: l.id, qty: l.qty })),
      orderType: $("orderType").value,
      tableId: $("tableId").value,
      customerId: $("customerId").value,
      discount: $("discount").value,
      notes: $("notes").value,
    };
    if (action === "pay") {
      body.method = $("method").value;
      body.tendered = $("tendered").value;
      body.reference = $("reference").value;
    }
    try {
      const response = await fetch(data.checkoutUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": document.querySelector("[name=csrfmiddlewaretoken]").value,
        },
        body: JSON.stringify(body),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "Could not save the order.");
      window.location.assign(result.redirect);
    } catch (error) {
      $("posError").textContent = error instanceof SyntaxError
        ? "Server error. Reload the page and check the order list." : error.message;
      $("posError").classList.remove("d-none");
      busy = false;
    }
  }

  $("orderType").value = initial.orderType;
  $("tableId").value = String(initial.tableId);
  $("customerId").value = String(initial.customerId);
  $("discount").value = initial.discount;
  $("notes").value = initial.notes;
  const syncTable = () => { $("tableId").disabled = $("orderType").value !== "dine_in"; };
  $("orderType").addEventListener("change", syncTable);
  $("productSearch").addEventListener("input", renderProducts);
  $("discount").addEventListener("input", renderTotals);
  $("categoryFilter").addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    category = button.dataset.category;
    $("categoryFilter").querySelectorAll("button").forEach((b) => {
      b.className = "btn btn-sm " + (b === button ? "btn-brand" : "btn-outline-secondary");
    });
    renderProducts();
  });
  if ($("payButton")) {
    $("payButton").addEventListener("click", () => submit("pay"));
    $("tendered").addEventListener("input", renderTotals);
    $("method").addEventListener("change", () => {
      const cash = $("method").value === "cash";
      $("tendered").classList.toggle("d-none", !cash);
      $("reference").classList.toggle("d-none", cash);
      renderTotals();
    });
  }
  $("holdButton").addEventListener("click", () => submit("hold"));
  syncTable();
  renderProducts();
  renderCart();
})();
