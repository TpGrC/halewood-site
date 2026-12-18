/* Archstride AI assistant — talks to the Halewood relay (Workers AI) and drives the viewer through window.Archstride */
(() => {
  const API = 'https://windrova-api.thomaslipknot1.workers.dev/archstride/ai';
  const el = (navigator.language || 'en').toLowerCase().startsWith('el');
  const T = el ? {
    btn: 'Βοηθός AI', title: 'Βοηθός AI', ph: 'Γράψε τι θέλεις…',
    hi: 'Γεια! Πες μου τι θέλεις να δεις ή να αλλάξω στο μοντέλο, ή ρώτα με κάτι για το έργο.', send: 'Αποστολή', wait: 'Σκέφτομαι…', err: 'Δεν υπάρχει σύνδεση με τον βοηθό. Δοκίμασε ξανά.',
    chips: ['Δείξε το ηλιοβασίλεμα', 'Κόψε στο ισόγειο', 'Περπάτα μέσα', 'Γράψε κείμενο για τον πελάτη']
  } : {
    btn: 'AI assistant', title: 'AI assistant', ph: 'Type what you want…',
    hi: 'Hi! Tell me what you want to see or change in the model, or ask me anything about the project.', send: 'Send', wait: 'Thinking…', err: 'Could not reach the assistant. Please try again.',
    chips: ['Show the sunset', 'Cut at the ground floor', 'Walk inside', 'Write a text for the client']
  };

  const css = `
  #asai-btn{position:fixed;right:16px;bottom:96px;z-index:60;display:flex;align-items:center;gap:8px;padding:10px 16px;border:1px solid rgba(255,255,255,.14);border-radius:999px;background:linear-gradient(135deg,#1c2a44,#14202f);color:#e9eef7;font:600 14px/1 system-ui,-apple-system,Segoe UI,sans-serif;cursor:pointer;box-shadow:0 6px 24px rgba(0,0,0,.35)}
  #asai-btn:hover{border-color:#7fb2ff}
  #asai-btn b{color:#7fb2ff;font-size:16px}
  #asai{position:fixed;right:16px;bottom:96px;z-index:61;width:min(380px,calc(100vw - 32px));height:min(520px,calc(100vh - 140px));display:none;flex-direction:column;background:#0f141c;border:1px solid rgba(255,255,255,.12);border-radius:14px;box-shadow:0 12px 40px rgba(0,0,0,.5);color:#e9eef7;font:14px/1.45 system-ui,-apple-system,Segoe UI,sans-serif;overflow:hidden}
  #asai.open{display:flex}
  #asai header{display:flex;align-items:center;justify-content:space-between;padding:12px 14px;border-bottom:1px solid rgba(255,255,255,.08);font-weight:600}
  #asai header button{background:none;border:0;color:#9aa7b8;font-size:20px;cursor:pointer;line-height:1}
  #asai .log{flex:1;overflow:auto;padding:12px 14px;display:flex;flex-direction:column;gap:8px}
  #asai .m{max-width:88%;padding:8px 11px;border-radius:12px;white-space:pre-wrap;word-wrap:break-word}
  #asai .u{align-self:flex-end;background:#2a4a7a}
  #asai .a{align-self:flex-start;background:#1a2230}
  #asai .a.w{opacity:.6}
  #asai .chips{display:flex;flex-wrap:wrap;gap:6px;padding:0 14px 8px}
  #asai .chips button{border:1px solid rgba(255,255,255,.14);background:#141b26;color:#cdd6e3;border-radius:999px;padding:5px 10px;font:12px system-ui,sans-serif;cursor:pointer}
  #asai form{display:flex;gap:8px;padding:10px;border-top:1px solid rgba(255,255,255,.08)}
  #asai textarea{flex:1;resize:none;height:42px;border-radius:10px;border:1px solid rgba(255,255,255,.14);background:#0b0f15;color:#e9eef7;padding:10px;font:13px system-ui,sans-serif}
  #asai form button{border:0;border-radius:10px;background:#3d7bff;color:#fff;font-weight:600;padding:0 14px;cursor:pointer}
  #asai form button:disabled{opacity:.5}`;

  function A() { return window.Archstride; }
  const history = [];

  function materials() {
    const a = A(), seen = new Map();
    const root = (a && a.S && a.S.model) || (a && a.scene);
    if (!root) return seen;
    root.traverse(o => {
      if (!o.isMesh) return;
      (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => {
        if (!m || !m.color) return;
        const n = (m.name || '').trim() || ('#' + m.color.getHexString());
        if (!seen.has(n)) seen.set(n, []);
        if (!seen.get(n).includes(m)) seen.get(n).push(m);
      });
    });
    return seen;
  }

  function context() {
    const a = A(), S = (a && a.S) || {};
    let size = '?';
    try { if (S.box && !S.box.isEmpty()) { const v = S.box.getSize(new a.THREE.Vector3()); size = `${v.x.toFixed(1)} x ${v.z.toFixed(1)} x ${v.y.toFixed(1)} (h)`; } } catch (e) {}
    return {
      model: S.file || '', size, mode: S.mode, time: S.time,
      views: (S.views || []).map((v, i) => v.name || ('View ' + (i + 1))),
      materials: [...materials().keys()].slice(0, 60)
    };
  }

  function run(act) {
    const a = A(); if (!a || !act) return;
    try {
      switch (act.do) {
        case 'time': a.setTime(Math.min(20, Math.max(6, Number(act.hour) || 15))); break;
        case 'section': a.setSection(act.on !== false, act.height != null ? Math.min(1, Math.max(0, Number(act.height))) : undefined); break;
        case 'mode': if (act.mode === 'walk') a.enterWalk(); else a.setMode('orbit', true); break;
        case 'view': { const v = (a.S.views || [])[Number(act.index)]; if (v) a.goView(v); break; }
        case 'tour': if (act.on === false) a.exitTour(); else a.startTour(); break;
        case 'measure': a.toggleMeasure(); break;
        case 'fx': if (act.on !== false && a.enableFX && !a.FX) a.enableFX(); break;
        case 'export': a.exportClient(); break;
        case 'color': {
          const list = materials().get(act.material); const hex = /^#[0-9a-f]{6}$/i.test(act.hex || '') ? act.hex : null;
          if (list && hex) list.forEach(m => { if (m.map) m.map = null; m.color.set(hex); m.needsUpdate = true; });
          break;
        }
      }
    } catch (e) { console.warn('Archstride AI action failed', act, e); }
    try { a.renderFrame(); } catch (e) {}
  }

  function build() {
    const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    const btn = document.createElement('button'); btn.id = 'asai-btn'; btn.innerHTML = `<b>✦</b>${T.btn}`;
    const box = document.createElement('div'); box.id = 'asai';
    box.innerHTML = `<header><span>✦ ${T.title}</span><button aria-label="Close">×</button></header><div class="log"></div><div class="chips"></div><form><textarea placeholder="${T.ph.replace(/"/g, '&quot;')}"></textarea><button>${T.send}</button></form>`;
    document.body.append(btn, box);
    const log = box.querySelector('.log'), form = box.querySelector('form'), ta = box.querySelector('textarea'), go = form.querySelector('button'), chips = box.querySelector('.chips');
    const say = (txt, who, cls) => { const d = document.createElement('div'); d.className = 'm ' + who + (cls ? ' ' + cls : ''); d.textContent = txt; log.appendChild(d); log.scrollTop = log.scrollHeight; return d; };
    say(T.hi, 'a');
    T.chips.forEach(c => { const b = document.createElement('button'); b.type = 'button'; b.textContent = c; b.onclick = () => ask(c); chips.appendChild(b); });
    const stop = e => e.stopPropagation();
    ['keydown', 'keyup', 'keypress'].forEach(ev => box.addEventListener(ev, stop));
    btn.onclick = () => { box.classList.add('open'); btn.style.display = 'none'; if (document.pointerLockElement) document.exitPointerLock(); ta.focus(); };
    box.querySelector('header button').onclick = () => { box.classList.remove('open'); btn.style.display = ''; };
    ta.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); } });
    form.onsubmit = e => { e.preventDefault(); const q = ta.value.trim(); if (q) { ta.value = ''; ask(q); } };

    async function ask(q) {
      chips.style.display = 'none';
      say(q, 'u'); const w = say(T.wait, 'a', 'w'); go.disabled = true;
      try {
        const r = await fetch(API, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ q, ctx: context(), history }) });
        const j = await r.json();
        w.remove(); say(j.reply || '…', 'a');
        (j.actions || []).forEach(run);
        history.push({ role: 'user', content: q }, { role: 'assistant', content: j.reply || '' });
        if (history.length > 12) history.splice(0, history.length - 12);
      } catch (e) { w.remove(); say(T.err, 'a'); }
      go.disabled = false;
    }
  }

  const wait = () => (window.Archstride && document.body) ? build() : setTimeout(wait, 300);
  wait();
})();
