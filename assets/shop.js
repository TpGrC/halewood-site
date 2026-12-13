/* Halewood Store: cart, nav icons, checkout hand-off. Loaded on every page by site.js.
   Payments run on Gumroad (merchant of record: card/PayPal, EU VAT, receipts, licence keys, buyer account). */
(function () {
  const m0 = location.pathname.match(/^\/(el|de|es|fr|it|pl|pt|ru)(\/|$)/);
  const L = m0 ? m0[1] : 'en', P = L === 'en' ? '' : '/' + L;
  const GR = 'https://halewoodsystems.gumroad.com/l/';
  const CAT = {
    archstride: { name: 'Archstride Pro', price: 79, per: 'once', slug: 'archstride-pro', qty: true, img: '/img/archstride/hero.jpg', page: P + '/products/archstride/' },
    windrova: { name: 'Windrova Premium', price: 2.49, per: 'month', slug: 'windrova-premium', qty: false, img: '/img/windrova/hero.jpg', page: P + '/products/windrova/' },
    erechnung: { name: 'Halewood E-Rechnung', price: 7, per: 'month', slug: 'e-rechnung', qty: false, img: '/img/brand/erechnung.svg', page: GR + 'e-rechnung' }
  };
  const T = {
    en: ['Cart', 'Account', 'Your cart is empty.', 'Browse the store', 'Subtotal', 'VAT for your country is added at checkout.', 'Checkout', 'Remove', 'Added to your cart', 'per month', 'one-time', 'Seats', 'Close', 'Buying 10 or more seats? Get a volume quote and pay by invoice.', 'Request a quote', 'Secure checkout · Card or PayPal', 'Store'],
    el: ['Καλάθι', 'Λογαριασμός', 'Το καλάθι σας είναι άδειο.', 'Δείτε το κατάστημα', 'Υποσύνολο', 'Ο ΦΠΑ της χώρας σας προστίθεται στην πληρωμή.', 'Ολοκλήρωση αγοράς', 'Αφαίρεση', 'Προστέθηκε στο καλάθι', 'τον μήνα', 'εφάπαξ', 'Άδειες', 'Κλείσιμο', 'Αγοράζετε 10 ή περισσότερες άδειες; Ζητήστε προσφορά και πληρώστε με τιμολόγιο.', 'Ζητήστε προσφορά', 'Ασφαλής πληρωμή · Κάρτα ή PayPal', 'Κατάστημα'],
    de: ['Warenkorb', 'Konto', 'Ihr Warenkorb ist leer.', 'Zum Store', 'Zwischensumme', 'Die Mehrwertsteuer Ihres Landes wird an der Kasse berechnet.', 'Zur Kasse', 'Entfernen', 'Zum Warenkorb hinzugefügt', 'pro Monat', 'einmalig', 'Lizenzen', 'Schließen', 'Ab 10 Lizenzen? Fordern Sie ein Mengenangebot an und zahlen Sie per Rechnung.', 'Angebot anfordern', 'Sichere Zahlung · Karte oder PayPal', 'Store'],
    es: ['Carrito', 'Cuenta', 'Tu carrito está vacío.', 'Ver la tienda', 'Subtotal', 'El IVA de tu país se añade al pagar.', 'Finalizar compra', 'Quitar', 'Añadido al carrito', 'al mes', 'pago único', 'Licencias', 'Cerrar', '¿Compras 10 licencias o más? Pide un presupuesto por volumen y paga con factura.', 'Pedir presupuesto', 'Pago seguro · Tarjeta o PayPal', 'Tienda'],
    fr: ['Panier', 'Compte', 'Votre panier est vide.', 'Voir la boutique', 'Sous-total', 'La TVA de votre pays est ajoutée au paiement.', 'Commander', 'Retirer', 'Ajouté au panier', 'par mois', 'paiement unique', 'Licences', 'Fermer', '10 licences ou plus ? Demandez un devis volume et payez sur facture.', 'Demander un devis', 'Paiement sécurisé · Carte ou PayPal', 'Boutique'],
    it: ['Carrello', 'Account', 'Il carrello è vuoto.', 'Vai allo store', 'Subtotale', 'L’IVA del tuo paese viene aggiunta al pagamento.', 'Vai alla cassa', 'Rimuovi', 'Aggiunto al carrello', 'al mese', 'una tantum', 'Licenze', 'Chiudi', 'Acquisti 10 licenze o più? Chiedi un preventivo e paga con fattura.', 'Richiedi un preventivo', 'Pagamento sicuro · Carta o PayPal', 'Store'],
    pl: ['Koszyk', 'Konto', 'Twój koszyk jest pusty.', 'Przejdź do sklepu', 'Suma częściowa', 'VAT Twojego kraju zostanie doliczony przy płatności.', 'Do kasy', 'Usuń', 'Dodano do koszyka', 'miesięcznie', 'jednorazowo', 'Licencje', 'Zamknij', 'Kupujesz 10 lub więcej licencji? Poproś o ofertę hurtową i zapłać na fakturę.', 'Poproś o ofertę', 'Bezpieczna płatność · Karta lub PayPal', 'Sklep'],
    pt: ['Carrinho', 'Conta', 'O seu carrinho está vazio.', 'Ver a loja', 'Subtotal', 'O IVA do seu país é adicionado no pagamento.', 'Finalizar compra', 'Remover', 'Adicionado ao carrinho', 'por mês', 'pagamento único', 'Licenças', 'Fechar', 'Vai comprar 10 ou mais licenças? Peça um orçamento e pague por fatura.', 'Pedir orçamento', 'Pagamento seguro · Cartão ou PayPal', 'Loja'],
    ru: ['Корзина', 'Аккаунт', 'Ваша корзина пуста.', 'Перейти в магазин', 'Промежуточный итог', 'НДС вашей страны добавляется при оплате.', 'Оформить заказ', 'Удалить', 'Добавлено в корзину', 'в месяц', 'единоразово', 'Лицензии', 'Закрыть', 'Покупаете 10 и более лицензий? Запросите предложение и оплатите по счёту.', 'Запросить предложение', 'Безопасная оплата · Карта или PayPal', 'Магазин']
  }[L];
  const fmt = n => new Intl.NumberFormat(L === 'en' ? 'en-IE' : L, { style: 'currency', currency: 'EUR' }).format(n);
  const get = () => { try { return (JSON.parse(localStorage.getItem('hw-cart')) || []).filter(i => CAT[i.id]); } catch (e) { return []; } };
  const set = c => { try { localStorage.setItem('hw-cart', JSON.stringify(c)); } catch (e) {} render(); };
  const add = (id, q) => { const c = get(), it = c.find(i => i.id === id); if (it) { if (CAT[id].qty) it.q = Math.min(999, it.q + (q || 1)); } else c.push({ id, q: CAT[id].qty ? (q || 1) : 1 }); set(c); };
  const total = c => c.reduce((s, i) => s + CAT[i.id].price * i.q, 0);
  const checkoutUrl = i => GR + CAT[i.id].slug + '?wanted=true' + (i.q > 1 ? '&quantity=' + i.q : '');
  window.HWShop = { CAT, T, get, set, add, fmt, total, checkoutUrl, P, L };

  const ic = {
    cart: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 4h2.2l2.1 10.2a1.5 1.5 0 0 0 1.5 1.2h8.6a1.5 1.5 0 0 0 1.4-1.1L21 8H6.1" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="9.5" cy="19.5" r="1.4" fill="currentColor"/><circle cx="17" cy="19.5" r="1.4" fill="currentColor"/></svg>',
    user: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8.5" r="3.8" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M4.5 20c1.2-3.6 4.1-5.5 7.5-5.5s6.3 1.9 7.5 5.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>'
  };
  // nav: Store link, account and cart icons
  const nav = document.querySelector('#nav .wrap');
  if (nav && !nav.querySelector('.shopnav')) {
    const menu = nav.querySelector('.menu');
    if (menu && !menu.querySelector('.storelink')) menu.insertAdjacentHTML('beforeend', `<li class="storelink"><a href="${P}/store/"${/\/store\//.test(location.pathname) ? ' class="on"' : ''}>${T[16]}</a></li><li class="acclink"><a href="${P}/account/">${T[1]}</a></li>`);
    const box = document.createElement('div'); box.className = 'shopnav';
    box.innerHTML = `<a class="sn-i" href="${P}/account/" aria-label="${T[1]}" title="${T[1]}">${ic.user}</a><button class="sn-i" type="button" aria-label="${T[0]}" title="${T[0]}">${ic.cart}<b class="sn-n" hidden>0</b></button>`;
    const pick = nav.querySelector('.langpick'); nav.insertBefore(box, pick || nav.querySelector('.burger'));
    box.querySelector('button').addEventListener('click', () => open(true));
  }
  // drawer
  const d = document.createElement('div'); d.className = 'cartd'; d.setAttribute('aria-hidden', 'true');
  d.innerHTML = `<div class="cd-bg"></div><aside class="cd-p" role="dialog" aria-label="${T[0]}"><header><h2>${T[0]}</h2><button class="cd-x" type="button" aria-label="${T[12]}">✕</button></header><div class="cd-b"></div><footer class="cd-f"></footer></aside>`;
  document.body.appendChild(d);
  const open = o => { d.classList.toggle('open', o); d.setAttribute('aria-hidden', !o); document.documentElement.classList.toggle('cd-lock', o); };
  d.querySelector('.cd-bg').onclick = d.querySelector('.cd-x').onclick = () => open(false);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') open(false); });
  const line = i => { const p = CAT[i.id]; return `<div class="cd-l" data-id="${i.id}"><img src="${p.img}" alt="" width="72" height="54"><div class="cd-m"><b>${p.name}</b><small>${fmt(p.price)} ${p.per === 'month' ? T[9] : T[10]}</small>
    ${p.qty ? `<div class="qty" aria-label="${T[11]}"><button type="button" data-d="-1" aria-label="−">−</button><input type="number" min="1" max="999" value="${i.q}" aria-label="${T[11]}"><button type="button" data-d="1" aria-label="+">+</button></div>` : ''}
    <button class="cd-rm" type="button">${T[7]}</button></div><b class="cd-t">${fmt(p.price * i.q)}</b></div>`; };
  function render() {
    const c = get(), n = c.reduce((s, i) => s + i.q, 0);
    document.querySelectorAll('.sn-n').forEach(b => { b.hidden = !n; b.textContent = n > 99 ? '99+' : n; });
    const b = d.querySelector('.cd-b'), f = d.querySelector('.cd-f');
    if (!c.length) { b.innerHTML = `<p class="cd-e">${T[2]}</p><a class="c-btn c-btn-p" href="${P}/store/">${T[3]}</a>`; f.innerHTML = ''; }
    else {
      b.innerHTML = c.map(line).join('') + (c.some(i => i.id === 'archstride' && i.q >= 10) ? `<p class="cd-v">${T[13]} <a href="${P}/business/#quote">${T[14]}</a></p>` : '');
      f.innerHTML = `<div class="cd-s"><span>${T[4]}</span><b>${fmt(total(c))}</b></div><p class="cd-n">${T[5]}</p><a class="c-btn c-btn-p cd-go" href="${P}/checkout/">${T[6]}</a><p class="cd-sec">${T[15]}</p>`;
    }
    document.dispatchEvent(new CustomEvent('hwcart'));
  }
  d.addEventListener('click', e => {
    const l = e.target.closest('.cd-l'); if (!l) return; const c = get(), it = c.find(i => i.id === l.dataset.id); if (!it) return;
    if (e.target.closest('.cd-rm')) set(c.filter(i => i !== it));
    else if (e.target.dataset.d) { it.q = Math.max(1, Math.min(999, it.q + +e.target.dataset.d)); set(c); }
  });
  d.addEventListener('change', e => { const l = e.target.closest('.cd-l'); if (!l || e.target.type !== 'number') return; const c = get(), it = c.find(i => i.id === l.dataset.id); it.q = Math.max(1, Math.min(999, parseInt(e.target.value) || 1)); set(c); });
  // any [data-add="id"] button on the page
  document.addEventListener('click', e => {
    const a = e.target.closest('[data-add]'); if (!a || !CAT[a.dataset.add]) return; e.preventDefault();
    const q = a.dataset.qtyFrom ? parseInt(document.querySelector(a.dataset.qtyFrom).value) || 1 : 1;
    add(a.dataset.add, q); open(true);
  });
  window.addEventListener('storage', e => { if (e.key === 'hw-cart') render(); });
  // share links: any page ?add=archstride:12,windrova adds to the cart
  const qa = new URLSearchParams(location.search).get('add');
  if (qa) { qa.split(',').forEach(x => { const [id, q] = x.split(':'); if (CAT[id]) add(id, Math.max(1, Math.min(999, parseInt(q) || 1))); }); history.replaceState(null, '', location.pathname + location.hash); }
  render();
  if (location.hash === '#cart') open(true);
})();

/* checkout page + forms */
(function () {
  const S = window.HWShop; if (!S) return;
  const { CAT, T, get, fmt, total, checkoutUrl } = S;
  const AR = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h9M8.5 4.5 12 8l-3.5 3.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';
  const LOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 10V7a6 6 0 0 1 12 0v3M5 10h14v11H5z" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';
  const co = document.getElementById('co'), X = window.HWCO;
  function drawCo() {
    if (!co || !X) return;
    const c = get();
    if (!c.length) { co.innerHTML = `<div class="co-box co-empty"><h2>${X.co_empty}</h2><p style="margin-top:24px"><a class="c-btn c-btn-p" href="${X.store}">${X.co_back}${AR}</a></p></div>`; return; }
    const lines = c.map(i => { const p = CAT[i.id]; return `<div class="co-l"><img src="${p.img}" alt=""><div><b>${p.name}</b><small>${i.q} × ${fmt(p.price)} ${p.per === 'month' ? T[9] : T[10]}</small></div><b>${fmt(p.price * i.q)}</b></div>`; }).join('');
    const pay = c.length === 1
      ? `<a class="c-btn c-btn-p" href="${checkoutUrl(c[0])}">${X.co_btn}${AR}</a>`
      : `<p>${X.co_multi}</p><ol>${c.map(i => `<li><span>${CAT[i.id].name}${i.q > 1 ? ' × ' + i.q : ''}</span><a class="c-btn c-btn-p" href="${checkoutUrl(i)}" target="_blank" rel="noopener">${X.co_step}</a></li>`).join('')}</ol>`;
    co.innerHTML = `<div class="co">
      <div class="co-box"><div class="co-hd"><h2>${X.co_sum}</h2><button type="button" class="co-ed">${X.co_edit}</button></div>${lines}
        <div class="co-r" style="margin-top:12px"><span>${X.co_sub}</span><span>${fmt(total(c))}</span></div>
        <div class="co-r"><span>${X.co_vat}</span><span class="m">${X.co_vatv}</span></div></div>
      <div class="co-box co-pay"><h2>${X.co_pay}</h2><p>${X.co_payt}</p><div class="pm"><span>VISA</span><span>MASTERCARD</span><span>AMEX</span><span>PAYPAL</span></div>${pay}
        <p class="co-lock">${LOCK}${X.co_after}</p><p class="co-q">${X.co_inv} <a href="${X.quote}">${X.co_invb} →</a></p></div></div>`;
    co.querySelector('.co-ed').onclick = () => document.querySelector('.shopnav button').click();
  }
  document.addEventListener('hwcart', drawCo); drawCo();

  // forms -> Halewood Mail
  const qs = new URLSearchParams(location.search);
  document.querySelectorAll('.hw-form').forEach(f => {
    const tsel = f.querySelector('select[name=topic]'); if (tsel && qs.get('t')) tsel.value = qs.get('t');
    const fp = f.querySelector('select[name=product]'), pp = qs.get('p'); if (fp && pp) [...fp.options].forEach(o => { if (o.text.toLowerCase().startsWith(pp)) fp.value = o.value; });
    f.addEventListener('submit', async e => {
      e.preventDefault();
      f.querySelectorAll('.msg').forEach(m => m.remove());
      const need = [...f.querySelectorAll('[required]')].find(i => !i.value.trim() || (i.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(i.value)));
      if (need) { need.focus(); need.reportValidity && need.reportValidity(); return; }
      const b = f.querySelector('button[type=submit]'); b.disabled = true;
      const data = Object.fromEntries(new FormData(f)); data.lang = f.dataset.lang; data.page = location.pathname;
      const topic = data.topic || 'contact';
      let ok = false;
      try { const r = await fetch(f.dataset.url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) }); ok = r.ok && (await r.json()).ok; } catch (x) {}
      b.disabled = false;
      const m = document.createElement('p'); m.className = 'msg ' + (ok ? 'ok' : 'err');
      m.innerHTML = ok ? f.dataset.ok : `${f.dataset.err} <a href="mailto:${topic}@halewoodsystems.com">${topic}@halewoodsystems.com</a>`;
      f.appendChild(m); if (ok) f.reset();
    });
  });
})();
