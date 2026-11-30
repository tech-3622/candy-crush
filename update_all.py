import os

# 1. UPGRADED CONSUMER STORE (SEARCH, CATEGORY PILLS, SORT, MODERN UI)
store_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>Store Catalog</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Roboto, sans-serif; -webkit-tap-highlight-color: transparent; }
    body { background: radial-gradient(circle at 50% 10%, #200833, #090212); color: #fff; min-height: 100vh; padding: 14px; overflow-x: hidden; }

    /* Frosted Sticky Nav */
    .nav-bar {
      position: sticky; top: 0; z-index: 50;
      display: flex; gap: 8px; overflow-x: auto; padding: 10px 0; margin-bottom: 16px;
      background: rgba(13, 3, 22, 0.75); backdrop-filter: blur(16px);
      border-bottom: 1px solid rgba(255,255,255,0.12);
    }
    .nav-bar::-webkit-scrollbar { display: none; }
    .nav-link {
      padding: 8px 18px; border-radius: 999px; text-decoration: none; font-size: 13px; font-weight: 700;
      color: #cbd5e1; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1);
      white-space: nowrap; transition: all 0.2s;
    }
    .nav-link.active {
      background: linear-gradient(135deg, #9333ea, #ec4899); color: #fff;
      border-color: transparent; box-shadow: 0 4px 15px rgba(236, 72, 153, 0.4);
    }

    /* Search & Filter Toolbar */
    .toolbar-card {
      background: linear-gradient(135deg, rgba(255,255,255,0.06), rgba(255,255,255,0.02));
      border: 1px solid rgba(255,255,255,0.12); backdrop-filter: blur(12px);
      border-radius: 20px; padding: 14px; margin-bottom: 18px;
      box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    }
    .search-box {
      display: flex; align-items: center; background: rgba(0,0,0,0.45);
      border: 1px solid rgba(255,255,255,0.18); border-radius: 12px;
      padding: 10px 14px; margin-bottom: 12px; transition: border-color 0.2s, box-shadow 0.2s;
    }
    .search-box:focus-within { border-color: #c084fc; box-shadow: 0 0 12px rgba(192,132,252,0.4); }
    .search-input {
      background: none; border: none; outline: none; color: #fff; font-size: 14px; width: 100%; margin-left: 8px;
    }
    .filter-pills-row {
      display: flex; gap: 8px; overflow-x: auto; padding-bottom: 4px;
    }
    .filter-pills-row::-webkit-scrollbar { display: none; }
    .filter-pill {
      background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14);
      color: #cbd5e1; font-size: 11px; font-weight: 800; padding: 6px 14px;
      border-radius: 999px; cursor: pointer; white-space: nowrap; transition: all 0.18s;
    }
    .filter-pill.active {
      background: linear-gradient(135deg, #a855f7, #ec4899); color: #fff;
      border-color: transparent; box-shadow: 0 3px 10px rgba(168,85,247,0.4);
    }
    .sort-row {
      display: flex; justify-content: space-between; align-items: center; margin-top: 10px; font-size: 12px; color: #cbd5e1;
    }
    .sort-select {
      background: rgba(0,0,0,0.45); border: 1px solid rgba(255,255,255,0.2);
      color: #e9d5ff; padding: 6px 10px; border-radius: 8px; font-size: 12px; outline: none;
    }

    /* Goods Grid */
    .goods-grid { display: grid; grid-template-columns: 1fr; gap: 16px; }
    @media (min-width: 480px) { .goods-grid { grid-template-columns: repeat(2, 1fr); } }
    @media (min-width: 800px) { .goods-grid { grid-template-columns: repeat(3, 1fr); } }

    .card {
      background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.12);
      border-radius: 20px; overflow: hidden; display: flex; flex-direction: column;
      box-shadow: 0 12px 25px rgba(0,0,0,0.4); transition: transform 0.2s, box-shadow 0.2s;
    }
    .card:active { transform: scale(0.98); }
    .card-img-wrap { position: relative; width: 100%; height: 170px; background: #0c0214; }
    .card-img { width: 100%; height: 100%; object-fit: cover; }
    .price-badge {
      position: absolute; bottom: 10px; right: 10px;
      background: rgba(10,2,18,0.85); backdrop-filter: blur(8px);
      border: 1px solid #10b981; color: #34d399;
      font-size: 16px; font-weight: 900; padding: 4px 10px; border-radius: 8px;
    }
    .card-body { padding: 14px; display: flex; flex-direction: column; flex-grow: 1; gap: 6px; }
    .card-title { font-size: 16px; font-weight: 800; color: #fff; }
    .tags-row { display: flex; gap: 6px; margin: 4px 0 10px 0; flex-wrap: wrap; }
    .tag { font-size: 10px; font-weight: 800; padding: 4px 8px; border-radius: 6px; }
    .tag-quality { background: rgba(192,132,252,0.18); border: 1px solid #c084fc; color: #e9d5ff; }
    .tag-stock { background: rgba(59,130,246,0.18); border: 1px solid #60a5fa; color: #bfdbfe; }
    .tag-out { background: rgba(239,68,68,0.18); border: 1px solid #ef4444; color: #fca5a5; }

    .btn-add {
      background: linear-gradient(135deg, #9333ea, #ec4899); color: #fff; border: none;
      padding: 12px; border-radius: 10px; font-weight: 800; font-size: 13px;
      cursor: pointer; margin-top: auto; box-shadow: 0 4px 14px rgba(236,72,153,0.35);
      transition: opacity 0.15s, transform 0.15s;
    }
    .btn-add:active { transform: scale(0.96); }
    .btn-add:disabled { background: #334155; box-shadow: none; cursor: not-allowed; }
  </style>
</head>
<body>
  <nav class="nav-bar">
    <a href="/consumer/store" class="nav-link active">🛍️ Store</a>
    <a href="/consumer/cart" class="nav-link" id="cart-nav">🛒 Cart (0)</a>
    <a href="/consumer/wallet" class="nav-link">💳 Wallet</a>
    <a href="/consumer/history" class="nav-link">📜 History</a>
    <a href="/logout" class="nav-link" style="color:#fca5a5;">Log Out</a>
  </nav>

  <!-- SEARCH & FILTER TOOLBAR -->
  <section class="toolbar-card">
    <div class="search-box">
      <span>🔍</span>
      <input type="text" id="search-input" class="search-input" placeholder="Search goods or quality..." oninput="onSearchChange(this.value)">
    </div>
    
    <div id="pills-container" class="filter-pills-row">
      <button class="filter-pill active" onclick="setFilter('ALL')">All</button>
      <button class="filter-pill" onclick="setFilter('IN_STOCK')">In Stock</button>
    </div>

    <div class="sort-row">
      <span id="results-count" style="color:#94a3b8;">Showing goods...</span>
      <div>
        <label for="sort-select" style="margin-right:4px;">Sort:</label>
        <select id="sort-select" class="sort-select" onchange="onSortChange(this.value)">
          <option value="default">Default</option>
          <option value="price_asc">Price: Low to High</option>
          <option value="price_desc">Price: High to Low</option>
          <option value="qty_desc">Most Stock</option>
        </select>
      </div>
    </div>
  </section>

  <div id="goods-container" class="goods-grid"></div>

  <script src="/autologout.js"></script>
  <script>
    let allGoods = [];
    let currentFilter = 'ALL';
    let searchQuery = '';
    let currentSort = 'default';

    function updateCartBadge() {
      const cart = JSON.parse(localStorage.getItem('cart') || '{}');
      const count = Object.values(cart).reduce((a, b) => a + b.qty, 0);
      document.getElementById('cart-nav').textContent = `🛒 Cart (${count})`;
    }

    async function loadCatalog() {
      const res = await fetch('/api/goods');
      allGoods = await res.json();
      buildDynamicPills();
      filterAndRender();
    }

    function buildDynamicPills() {
      const pillsContainer = document.getElementById('pills-container');
      const qualities = new Set();
      allGoods.forEach(g => {
        if (g.quality && g.quality.trim()) qualities.add(g.quality.trim().toUpperCase());
      });

      let html = `
        <button class="filter-pill ${currentFilter === 'ALL' ? 'active' : ''}" onclick="setFilter('ALL')">All</button>
        <button class="filter-pill ${currentFilter === 'IN_STOCK' ? 'active' : ''}" onclick="setFilter('IN_STOCK')">In Stock</button>
      `;

      qualities.forEach(q => {
        html += `<button class="filter-pill ${currentFilter === q ? 'active' : ''}" onclick="setFilter('${q}')">${q}</button>`;
      });

      pillsContainer.innerHTML = html;
    }

    function setFilter(cat) {
      currentFilter = cat;
      buildDynamicPills();
      filterAndRender();
    }

    function onSearchChange(val) {
      searchQuery = val.trim().toLowerCase();
      filterAndRender();
    }

    function onSortChange(val) {
      currentSort = val;
      filterAndRender();
    }

    function filterAndRender() {
      let filtered = allGoods.filter(g => {
        const matchSearch = g.name.toLowerCase().includes(searchQuery) ||
                            g.quality.toLowerCase().includes(searchQuery) ||
                            g.price.toString().includes(searchQuery);

        let matchCat = true;
        if (currentFilter === 'IN_STOCK') matchCat = g.quantity > 0;
        else if (currentFilter !== 'ALL') matchCat = g.quality.trim().toUpperCase() === currentFilter;

        return matchSearch && matchCat;
      });

      if (currentSort === 'price_asc') filtered.sort((a,b) => a.price - b.price);
      else if (currentSort === 'price_desc') filtered.sort((a,b) => b.price - a.price);
      else if (currentSort === 'qty_desc') filtered.sort((a,b) => b.quantity - a.quantity);

      renderCards(filtered);
    }

    function renderCards(list) {
      const container = document.getElementById('goods-container');
      document.getElementById('results-count').textContent = `${list.length} item${list.length === 1 ? '' : 's'} found`;

      if (list.length === 0) {
        container.innerHTML = '<p style="color:#94a3b8;grid-column:span 3;text-align:center;padding:30px 0;">No matching goods found.</p>';
        return;
      }

      container.innerHTML = list.map(g => `
        <div class="card">
          <div class="card-img-wrap">
            <img src="/uploads/${g.image_filename}" class="card-img" alt="${g.name}">
            <div class="price-badge">$${parseFloat(g.price).toFixed(2)}</div>
          </div>
          <div class="card-body">
            <h3 class="card-title">${g.name}</h3>
            <div class="tags-row">
              <span class="tag tag-quality">${g.quality}</span>
              ${g.quantity > 0 ? `<span class="tag tag-stock">Stock: ${g.quantity}</span>` : `<span class="tag tag-out">Sold Out</span>`}
            </div>
            <button class="btn-add" ${g.quantity <= 0 ? 'disabled' : ''} onclick="addToCart(${g.id})">
              ${g.quantity > 0 ? 'Add to Cart 🛒' : 'Out of Stock'}
            </button>
          </div>
        </div>
      `).join('');
    }

    function addToCart(id) {
      const good = allGoods.find(g => g.id === id);
      if (!good) return;
      const cart = JSON.parse(localStorage.getItem('cart') || '{}');

      if (!cart[id]) cart[id] = { id: good.id, name: good.name, price: good.price, qty: 1, max: good.quantity };
      else if (cart[id].qty < good.quantity) cart[id].qty++;
      else return alert('Stock limit reached for this good.');

      localStorage.setItem('cart', JSON.stringify(cart));
      updateCartBadge();
    }

    updateCartBadge();
    loadCatalog();
  </script>
</body>
</html>
"""

# 2. UPGRADED CONSUMER CART (+/- QTY CONTROLS & WALLET FUNDS COMPARISON)
cart_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>Shopping Cart</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Roboto, sans-serif; -webkit-tap-highlight-color: transparent; }
    body { background: radial-gradient(circle at 50% 10%, #200833, #090212); color: #fff; min-height: 100vh; padding: 14px; overflow-x: hidden; }

    .nav-bar {
      position: sticky; top: 0; z-index: 50; display: flex; gap: 8px; overflow-x: auto; padding: 10px 0; margin-bottom: 16px;
      background: rgba(13, 3, 22, 0.75); backdrop-filter: blur(16px); border-bottom: 1px solid rgba(255,255,255,0.12);
    }
    .nav-bar::-webkit-scrollbar { display: none; }
    .nav-link {
      padding: 8px 18px; border-radius: 999px; text-decoration: none; font-size: 13px; font-weight: 700;
      color: #cbd5e1; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); white-space: nowrap;
    }
    .nav-link.active {
      background: linear-gradient(135deg, #9333ea, #ec4899); color: #fff;
      border-color: transparent; box-shadow: 0 4px 15px rgba(236,72,153,0.4);
    }

    .card {
      background: linear-gradient(135deg, rgba(255,255,255,0.07), rgba(255,255,255,0.02));
      border: 1px solid rgba(255,255,255,0.14); backdrop-filter: blur(14px);
      border-radius: 20px; padding: 20px; box-shadow: 0 15px 35px rgba(0,0,0,0.5);
    }
    .cart-row {
      display: flex; justify-content: space-between; align-items: center;
      padding: 12px 0; border-bottom: 1px solid rgba(255,255,255,0.08);
    }
    .qty-controls {
      display: flex; align-items: center; gap: 8px; background: rgba(0,0,0,0.45);
      border: 1px solid rgba(255,255,255,0.18); border-radius: 8px; padding: 4px 8px;
    }
    .qty-btn {
      background: none; border: none; color: #fff; font-size: 16px; font-weight: 900;
      cursor: pointer; padding: 0 4px;
    }

    .funds-pill {
      display: flex; justify-content: space-between; padding: 10px 14px;
      border-radius: 12px; margin: 16px 0 8px 0; font-size: 13px; font-weight: 700;
    }
    .funds-sufficient { background: rgba(16,185,129,0.15); border: 1px solid #10b981; color: #34d399; }
    .funds-insufficient { background: rgba(239,68,68,0.15); border: 1px solid #ef4444; color: #fca5a5; }

    .btn-pay {
      background: linear-gradient(135deg, #059669, #10b981); color: #fff; border: none;
      padding: 14px; border-radius: 999px; font-weight: 900; font-size: 15px;
      cursor: pointer; width: 100%; box-shadow: 0 4px 18px rgba(16,185,129,0.35);
      transition: all 0.2s;
    }
    .btn-pay:active { transform: scale(0.97); }
    .btn-pay:disabled { background: #334155; box-shadow: none; cursor: not-allowed; }

    .pin-box {
      background: rgba(0,0,0,0.6); border: 2px dashed #34d399; border-radius: 14px;
      padding: 16px; text-align: center; margin: 14px 0;
    }
    .pin-digits {
      font-size: 40px; font-weight: 900; letter-spacing: 6px; color: #34d399;
      text-shadow: 0 0 16px rgba(52,211,153,0.6); margin-top: 4px;
    }
  </style>
</head>
<body>
  <nav class="nav-bar">
    <a href="/consumer/store" class="nav-link">🛍️ Store</a>
    <a href="/consumer/cart" class="nav-link active">🛒 Cart</a>
    <a href="/consumer/wallet" class="nav-link">💳 Wallet</a>
    <a href="/consumer/history" class="nav-link">📜 History</a>
    <a href="/logout" class="nav-link" style="color:#fca5a5;">Log Out</a>
  </nav>

  <div class="card">
    <h2 style="color:#c084fc;margin-bottom:14px;">Review Cart Items</h2>
    <div id="cart-list"></div>

    <div style="display:flex;justify-content:space-between;margin-top:16px;font-size:18px;font-weight:900;">
      <span>Cart Total:</span>
      <span id="cart-total" style="color:#34d399;">$0.00</span>
    </div>

    <!-- WALLET COMPARISON -->
    <div id="funds-box" class="funds-pill funds-sufficient">
      <span id="funds-msg">Wallet Balance: $0.00</span>
      <span id="funds-diff">--</span>
    </div>

    <button class="btn-pay" id="pay-btn" type="button" onclick="checkout()">Pay With Wallet & Confirm</button>
  </div>

  <!-- PICKUP REVEAL CARD -->
  <div id="pickup-card" class="card" style="display:none;margin-top:20px;border-color:#10b981;background:rgba(16,185,129,0.12);">
    <h3 style="color:#10b981;margin-bottom:6px;">🎉 ORDER COMPLETED!</h3>
    <div class="pin-box">
      <div style="font-size:11px;color:#cbd5e1;font-weight:800;letter-spacing:1px;">YOUR COLLECTION PIN:</div>
      <div id="pickup-pin-display" class="pin-digits">----</div>
      <div style="font-size:11px;color:#94a3b8;">Show this PIN at pickup to collect</div>
    </div>
    <div id="pickup-addr" style="font-weight:800;font-size:14px;"></div>
    <p id="pickup-note" style="color:#94a3b8;font-size:12px;margin:6px 0 12px 0;"></p>
    <img id="pickup-img" style="width:100%;height:180px;object-fit:cover;border-radius:12px;display:none;">
    <a href="/consumer/history" style="display:block;margin-top:14px;color:#c084fc;font-weight:800;text-decoration:none;">View in Order History →</a>
  </div>

  <script src="/autologout.js"></script>
  <script>
    let userBalance = 0;

    async function initCart() {
      const p = await (await fetch('/api/consumer/profile')).json();
      userBalance = parseFloat(p.wallet_balance || 0);
      renderCart();
    }

    function renderCart() {
      const cart = JSON.parse(localStorage.getItem('cart') || '{}');
      const container = document.getElementById('cart-list');
      const items = Object.values(cart);
      const payBtn = document.getElementById('pay-btn');
      const fundsBox = document.getElementById('funds-box');

      if (items.length === 0) {
        container.innerHTML = '<p style="color:#94a3b8;text-align:center;padding:20px 0;">Your cart is empty.</p>';
        document.getElementById('cart-total').textContent = '$0.00';
        payBtn.style.display = 'none';
        fundsBox.style.display = 'none';
        return;
      }

      payBtn.style.display = 'block';
      fundsBox.style.display = 'flex';

      let total = 0;
      container.innerHTML = items.map(i => {
        const cost = i.price * i.qty;
        total += cost;
        return `
          <div class="cart-row">
            <div>
              <strong>${i.name}</strong>
              <div style="font-size:12px;color:#34d399;font-weight:800;">$${cost.toFixed(2)}</div>
            </div>
            <div style="display:flex;align-items:center;gap:12px;">
              <div class="qty-controls">
                <button class="qty-btn" onclick="changeQty(${i.id}, -1)">−</button>
                <span style="font-weight:800;font-size:13px;">${i.qty}</span>
                <button class="qty-btn" onclick="changeQty(${i.id}, 1)">+</button>
              </div>
              <button onclick="removeItem(${i.id})" style="background:none;border:none;color:#ef4444;font-size:16px;cursor:pointer;">✕</button>
            </div>
          </div>
        `;
      }).join('');

      document.getElementById('cart-total').textContent = `$${total.toFixed(2)}`;

      // Wallet comparison calculation
      const diff = userBalance - total;
      if (diff >= 0) {
        fundsBox.className = 'funds-pill funds-sufficient';
        document.getElementById('funds-msg').textContent = `Wallet: $${userBalance.toFixed(2)}`;
        document.getElementById('funds-diff').textContent = `Remaining: +$${diff.toFixed(2)}`;
        payBtn.disabled = false;
      } else {
        fundsBox.className = 'funds-pill funds-insufficient';
        document.getElementById('funds-msg').textContent = `Wallet: $${userBalance.toFixed(2)}`;
        document.getElementById('funds-diff').textContent = `Need: $${Math.abs(diff).toFixed(2)} more`;
        payBtn.disabled = true;
      }
    }

    function changeQty(id, delta) {
      const cart = JSON.parse(localStorage.getItem('cart') || '{}');
      if (!cart[id]) return;
      cart[id].qty += delta;
      if (cart[id].qty <= 0) delete cart[id];
      else if (cart[id].qty > cart[id].max) {
        alert('Stock limit reached.');
        cart[id].qty = cart[id].max;
      }
      localStorage.setItem('cart', JSON.stringify(cart));
      renderCart();
    }

    function removeItem(id) {
      const cart = JSON.parse(localStorage.getItem('cart') || '{}');
      delete cart[id];
      localStorage.setItem('cart', JSON.stringify(cart));
      renderCart();
    }

    async function checkout() {
      const btn = document.getElementById('pay-btn');
      btn.disabled = true;
      btn.textContent = 'Processing Payment...';

      try {
        const cart = JSON.parse(localStorage.getItem('cart') || '{}');
        const items = Object.values(cart).map(i => ({ id: i.id, qty: i.qty }));

        const res = await fetch('/api/consumer/checkout', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ cart: items })
        });
        const data = await res.json();

        if (data.success) {
          localStorage.removeItem('cart');
          renderCart();

          const box = document.getElementById('pickup-card');
          document.getElementById('pickup-pin-display').textContent = data.pin || '----';
          document.getElementById('pickup-addr').textContent = `📍 Address: ${data.pickup.pickup_address || 'Confirmed'}`;
          document.getElementById('pickup-note').textContent = `Note: ${data.pickup.pickup_instructions || 'Collect at desk'}`;
          if (data.pickup.pickup_image) {
            const img = document.getElementById('pickup-img');
            img.src = '/uploads/' + data.pickup.pickup_image;
            img.style.display = 'block';
          }
          box.style.display = 'block';
          box.scrollIntoView({ behavior: 'smooth' });
        } else {
          alert(data.message || 'Payment failed');
          btn.disabled = false;
          btn.textContent = 'Pay With Wallet & Confirm';
        }
      } catch (err) {
        alert('Checkout error: ' + err.message);
        btn.disabled = false;
        btn.textContent = 'Pay With Wallet & Confirm';
      }
    }

    initCart();
  </script>
</body>
</html>
"""

# 3. UPGRADED CONSUMER WALLET (1-TAP ACCOUNT COPY, MODERN CARDS)
wallet_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>Wallet & Deposit</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Roboto, sans-serif; -webkit-tap-highlight-color: transparent; }
    body { background: radial-gradient(circle at 50% 10%, #200833, #090212); color: #fff; min-height: 100vh; padding: 14px; overflow-x: hidden; }

    .nav-bar {
      position: sticky; top: 0; z-index: 50; display: flex; gap: 8px; overflow-x: auto; padding: 10px 0; margin-bottom: 16px;
      background: rgba(13, 3, 22, 0.75); backdrop-filter: blur(16px); border-bottom: 1px solid rgba(255,255,255,0.12);
    }
    .nav-bar::-webkit-scrollbar { display: none; }
    .nav-link {
      padding: 8px 18px; border-radius: 999px; text-decoration: none; font-size: 13px; font-weight: 700;
      color: #cbd5e1; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); white-space: nowrap;
    }
    .nav-link.active {
      background: linear-gradient(135deg, #9333ea, #ec4899); color: #fff;
      border-color: transparent; box-shadow: 0 4px 15px rgba(236,72,153,0.4);
    }

    .card {
      background: linear-gradient(135deg, rgba(255,255,255,0.07), rgba(255,255,255,0.02));
      border: 1px solid rgba(255,255,255,0.14); backdrop-filter: blur(14px);
      border-radius: 20px; padding: 20px; margin-bottom: 16px; box-shadow: 0 15px 35px rgba(0,0,0,0.5);
    }

    .balance-card {
      text-align: center; background: radial-gradient(circle at 50% 20%, rgba(147,51,234,0.3), rgba(0,0,0,0.4));
      border: 1px solid rgba(168,85,247,0.35); padding: 24px; border-radius: 24px;
    }
    .balance-val {
      font-size: 38px; font-weight: 900; color: #34d399; text-shadow: 0 0 18px rgba(52,211,153,0.5); margin-top: 6px;
    }

    .bank-card {
      background: rgba(0,0,0,0.45); border: 1px dashed rgba(255,255,255,0.22);
      border-radius: 16px; padding: 14px; margin-bottom: 16px; line-height: 1.8; font-size: 13px;
    }
    .copy-pill {
      background: rgba(168,85,247,0.2); border: 1px solid #a855f7; color: #e9d5ff;
      padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 800;
      cursor: pointer; margin-left: 8px; transition: all 0.2s;
    }
    .copy-pill:active { transform: scale(0.95); }

    .input {
      width: 100%; padding: 12px 14px; background: rgba(0,0,0,0.45);
      border: 1px solid rgba(255,255,255,0.18); border-radius: 12px;
      color: #fff; font-size: 14px; margin-bottom: 14px; outline: none;
    }
    .input:focus { border-color: #ec4899; box-shadow: 0 0 10px rgba(236,72,153,0.4); }

    .btn-submit {
      background: linear-gradient(135deg, #9333ea, #ec4899); color: #fff; border: none;
      padding: 14px; border-radius: 999px; font-weight: 800; font-size: 14px;
      cursor: pointer; width: 100%; box-shadow: 0 4px 16px rgba(236,72,153,0.35);
    }
    .btn-submit:active { transform: scale(0.97); }
  </style>
</head>
<body>
  <nav class="nav-bar">
    <a href="/consumer/store" class="nav-link">🛍️ Store</a>
    <a href="/consumer/cart" class="nav-link">🛒 Cart</a>
    <a href="/consumer/wallet" class="nav-link active">💳 Wallet</a>
    <a href="/consumer/history" class="nav-link">📜 History</a>
    <a href="/logout" class="nav-link" style="color:#fca5a5;">Log Out</a>
  </nav>

  <div class="card balance-card">
    <div style="font-size:11px;color:#c084fc;font-weight:800;letter-spacing:1.5px;">ACTIVE WALLET BALANCE</div>
    <div id="bal" class="balance-val">$0.00</div>
  </div>

  <div class="card">
    <h3 style="color:#c084fc;margin-bottom:12px;">Top-Up Bank Details</h3>
    <div class="bank-card">
      <div>Bank: <strong id="b-name" style="color:#e2e8f0;">-</strong></div>
      <div>
        Account #: <strong id="b-acc" style="color:#34d399;font-size:15px;letter-spacing:1px;">-</strong>
        <button class="copy-pill" id="copy-btn" onclick="copyAccount()">📋 Copy</button>
      </div>
      <div>Name: <strong id="b-holder" style="color:#e2e8f0;">-</strong></div>
    </div>

    <form id="dep-form">
      <label style="font-size:11px;color:#cbd5e1;display:block;margin-bottom:4px;font-weight:700;">AMOUNT TRANSFERRED ($)</label>
      <input type="number" step="0.01" id="amount" class="input" required placeholder="e.g. 150.00">

      <label style="font-size:11px;color:#cbd5e1;display:block;margin-bottom:4px;font-weight:700;">UPLOAD PAYMENT RECEIPT PHOTO</label>
      <input type="file" id="receipt" class="input" accept="image/*" required>

      <button type="submit" class="btn-submit">Submit Receipt for Approval</button>
    </form>
  </div>

  <script src="/autologout.js"></script>
  <script>
    let rawAccNumber = '';

    async function loadData() {
      const p = await (await fetch('/api/consumer/profile')).json();
      document.getElementById('bal').textContent = `$${parseFloat(p.wallet_balance || 0).toFixed(2)}`;

      const s = await (await fetch('/api/settings')).json();
      document.getElementById('b-name').textContent = s.bank_name || 'Not set';
      document.getElementById('b-acc').textContent = s.account_number || 'Not set';
      document.getElementById('b-holder').textContent = s.account_name || 'Not set';
      rawAccNumber = s.account_number || '';
    }

    function copyAccount() {
      if (!rawAccNumber) return;
      navigator.clipboard.writeText(rawAccNumber);
      const btn = document.getElementById('copy-btn');
      btn.textContent = '✓ Copied!';
      btn.style.borderColor = '#10b981';
      btn.style.color = '#34d399';
      setTimeout(() => {
        btn.textContent = '📋 Copy';
        btn.style.borderColor = '#a855f7';
        btn.style.color = '#e9d5ff';
      }, 2000);
    }

    document.getElementById('dep-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const fd = new FormData();
      fd.append('amount', document.getElementById('amount').value);
      fd.append('receipt', document.getElementById('receipt').files[0]);

      const res = await fetch('/api/consumer/deposit', { method: 'POST', body: fd });
      const data = await res.json();
      if (data.success) {
        alert('Receipt submitted! Admin will verify and credit your balance.');
        document.getElementById('dep-form').reset();
      } else alert(data.message || 'Error submitting deposit');
    });

    loadData();
  </script>
</body>
</html>
"""

# WRITE FILES DIRECTLY
files = {
    "consumer_store.html": store_html,
    "consumer_cart.html": cart_html,
    "consumer_wallet.html": wallet_html,
}

for name, content in files.items():
    with open(name, "w", encoding="utf-8") as f:
        f.write(content.strip())
    print(f"✓ Upgraded {name}")

print("\n🚀 All files successfully upgraded with Feature D & Glassmorphic UI!")
