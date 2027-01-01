// Halewood Systems: shared header and footer for legal and other plain pages.
(function () {
  var el = /^\/el(\/|$)/.test(location.pathname), P = el ? '/el' : '';
  var N = el ? ['Η δουλειά μας', 'Σχετικά', 'Επικοινωνία'] : ['Our work', 'About', 'Contact'];
  var css = 'body{background:#07090d;color:#e8edf5}.hw-h{position:sticky;top:0;z-index:50;background:rgba(7,9,13,.9);backdrop-filter:blur(12px);border-bottom:1px solid rgba(255,255,255,.06);font-family:Inter,system-ui,sans-serif}'
    + '.hw-h .i,.hw-f .i{max-width:1120px;margin:0 auto;padding:0 24px;display:flex;align-items:center;justify-content:space-between}.hw-h .i{height:68px}'
    + '.hw-h a{color:#aeb8c8;text-decoration:none;font-size:14.5px;margin-left:24px}.hw-h a.b{margin:0;color:#fff;font-weight:800;letter-spacing:.14em;font-size:14px;display:flex;align-items:center;gap:10px}.hw-h a.b img{width:30px;height:30px}'
    + '.hw-f{border-top:1px solid rgba(255,255,255,.06);padding:30px 0;color:#7d8899;font:14px Inter,system-ui,sans-serif;margin-top:60px}.hw-f .i{flex-wrap:wrap;gap:12px}.hw-f a{color:#7d8899;margin-left:18px;text-decoration:none}';
  var s = document.createElement('style'); s.textContent = css; document.head.appendChild(s);
  var h = document.createElement('header'); h.className = 'hw-h';
  h.innerHTML = '<div class="i"><a class="b" href="' + P + '/"><img src="/img/mark.svg" alt="">HALEWOOD SYSTEMS</a><nav><a href="' + P + '/#work">' + N[0] + '</a><a href="' + P + '/about/">' + N[1] + '</a><a href="' + P + '/contact/">' + N[2] + '</a></nav></div>';
  document.body.insertBefore(h, document.body.firstChild);
  var f = document.createElement('footer'); f.className = 'hw-f';
  f.innerHTML = '<div class="i"><span>© 2027 Halewood Systems</span><span><a href="/legal/privacy/">Privacy</a><a href="/legal/terms/">Terms</a><a href="/legal/cookies/">Cookies</a><a href="mailto:halewoodsystems@gmail.com">halewoodsystems@gmail.com</a></span></div>';
  document.body.appendChild(f);
})();
