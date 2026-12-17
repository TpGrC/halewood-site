/* Halewood Systems: in-page dropdowns.
   Native <select> popups were closing right after opening on some devices,
   so every single-choice <select> is shown as a button + list instead.
   The real <select> stays in the page (hidden), keeps its value and still fires "change". */
(function () {
  if (window.__hwDD) return; window.__hwDD = 1;
  var css = '.hwdd{position:relative;display:inline-block;vertical-align:middle;max-width:100%}' +
    '.hwddb{display:inline-flex;align-items:center;justify-content:space-between;gap:8px;cursor:pointer;text-align:left;max-width:100%;box-sizing:border-box}' +
    '.hwddb span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
    '.hwddb svg{flex:none;opacity:.75}' +
    '.hwddl{display:none;position:fixed;z-index:2147483000;overflow:auto;background:#161b22;border:1px solid rgba(255,255,255,.14);border-radius:8px;box-shadow:0 10px 28px rgba(0,0,0,.45);padding:4px;box-sizing:border-box}' +
    '.hwddl.show{display:block}' +
    '.hwddi{display:block;width:100%;text-align:left;background:none;border:0;color:#e9eef3;font:14px/1.3 Inter,system-ui,sans-serif;padding:9px 12px;border-radius:6px;cursor:pointer;white-space:nowrap}' +
    '.hwddi:hover,.hwddi:focus{background:#26303b;outline:none}.hwddi.on{background:#2b5d8f;color:#fff}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  function closeAll() {
    document.querySelectorAll('.hwddl.show').forEach(function (l) { l.classList.remove('show'); if (l._btn) l._btn.setAttribute('aria-expanded', 'false'); });
  }
  var COPY = ['fontFamily', 'fontSize', 'fontWeight', 'color', 'backgroundColor', 'borderTopWidth', 'borderTopStyle', 'borderTopColor',
    'borderRightWidth', 'borderRightStyle', 'borderRightColor', 'borderBottomWidth', 'borderBottomStyle', 'borderBottomColor',
    'borderLeftWidth', 'borderLeftStyle', 'borderLeftColor', 'borderRadius', 'paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft',
    'marginTop', 'marginRight', 'marginBottom', 'marginLeft', 'height', 'minHeight', 'lineHeight'];

  function enhance(sel) {
    if (sel._hwdd || sel.multiple || sel.size > 1 || sel.closest('[data-native-select]')) return;
    sel._hwdd = 1;
    var cs = getComputedStyle(sel), w = sel.offsetWidth;
    var wrap = document.createElement('div'); wrap.className = 'hwdd';
    var btn = document.createElement('button'); btn.type = 'button'; btn.className = 'hwddb ' + sel.className;
    btn.setAttribute('aria-haspopup', 'listbox'); btn.setAttribute('aria-expanded', 'false');
    if (sel.getAttribute('aria-label')) btn.setAttribute('aria-label', sel.getAttribute('aria-label'));
    COPY.forEach(function (k) { btn.style[k] = cs[k]; });
    if (cs.width && /%/.test(sel.style.width || '')) wrap.style.width = sel.style.width;
    if (w) btn.style.minWidth = w + 'px';
    if (cs.display === 'block' || cs.width === '100%' || (sel.parentElement && w >= sel.parentElement.clientWidth - 2)) { wrap.style.display = 'block'; btn.style.width = '100%'; }
    btn.innerHTML = '<span></span><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M6 9l6 6 6-6"/></svg>';
    var list = document.createElement('div'); list.className = 'hwddl'; list.setAttribute('role', 'listbox'); list._btn = btn;
    list.addEventListener('click', function (e) { e.stopPropagation(); });

    function label() { var o = sel.options[sel.selectedIndex]; btn.firstChild.textContent = o ? o.textContent : ''; }
    function build() {
      list.innerHTML = '';
      Array.prototype.forEach.call(sel.options, function (o, i) {
        var it = document.createElement('button'); it.type = 'button'; it.setAttribute('role', 'option');
        it.className = 'hwddi' + (i === sel.selectedIndex ? ' on' : ''); it.textContent = o.textContent; it.disabled = o.disabled;
        it.addEventListener('click', function (e) {
          e.stopPropagation(); closeAll();
          if (sel.selectedIndex !== i) { sel.selectedIndex = i; label(); sel.dispatchEvent(new Event('input', { bubbles: true })); sel.dispatchEvent(new Event('change', { bubbles: true })); }
        });
        list.appendChild(it);
      });
    }
    btn.addEventListener('click', function (e) {
      e.preventDefault(); e.stopPropagation();
      var open = !list.classList.contains('show'); closeAll(); if (!open) return;
      build(); list.classList.add('show'); btn.setAttribute('aria-expanded', 'true');
      var r = btn.getBoundingClientRect(), below = innerHeight - r.bottom - 8, above = r.top - 8,
        up = below < 220 && above > below, h = Math.min(300, Math.max(120, up ? above : below));
      list.style.maxHeight = h + 'px'; list.style.minWidth = r.width + 'px';
      var left = Math.min(r.left, innerWidth - list.offsetWidth - 8); list.style.left = Math.max(8, left) + 'px';
      if (up) { list.style.top = 'auto'; list.style.bottom = (innerHeight - r.top + 4) + 'px'; } else { list.style.bottom = 'auto'; list.style.top = (r.bottom + 4) + 'px'; }
      var on = list.querySelector('.on'); if (on) list.scrollTop = on.offsetTop - h / 2;
    });
    sel.addEventListener('change', label);
    // keep the label right when code changes sel.value directly
    new MutationObserver(label).observe(sel, { childList: true, subtree: true, attributes: true });
    label();
    sel.style.display = 'none'; sel.setAttribute('tabindex', '-1');
    sel.parentNode.insertBefore(wrap, sel.nextSibling); wrap.appendChild(btn); document.body.appendChild(list);
    // remove the floating list if the select leaves the page
    var chk = setInterval(function () { if (!document.contains(sel)) { list.remove(); clearInterval(chk); } }, 3000);
  }
  function scan(root) { (root.querySelectorAll ? root : document).querySelectorAll('select').forEach(enhance); if (root.tagName === 'SELECT') enhance(root); }
  document.addEventListener('click', function (e) { if (!e.target.closest || !e.target.closest('.hwdd')) closeAll(); });
  addEventListener('resize', closeAll);
  addEventListener('scroll', function (e) { if (!(e.target.classList && e.target.classList.contains('hwddl'))) closeAll(); }, true);
  addEventListener('keydown', function (e) { if (e.key === 'Escape') closeAll(); });
  function start() {
    scan(document);
    new MutationObserver(function (ms) { ms.forEach(function (m) { m.addedNodes.forEach(function (n) { if (n.nodeType === 1) scan(n); }); }); })
      .observe(document.body, { childList: true, subtree: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
