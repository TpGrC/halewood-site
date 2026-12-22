{
  const LANGS = {en:'English',el:'Ελληνικά',de:'Deutsch',es:'Español',fr:'Français',it:'Italiano',pl:'Polski',pt:'Português',ru:'Русский'};
  const m0 = location.pathname.match(/^\/(el|de|es|fr|it|pl|pt|ru)(\/|$)/);
  const L = m0 ? m0[1] : 'en', P = L === 'en' ? '' : '/' + L;
  const bare = m0 ? location.pathname.slice(3) || '/' : location.pathname;
  const SVC = /^\/(services|ypiresies)\/?$/, to = c => SVC.test(bare) ? (c === 'el' ? '/el/ypiresies/' : '/services/') : (c === 'en' ? '' : '/' + c) + bare;
  try { // first visit: open the site in the visitor's language
    const saved = localStorage.getItem('hw-lang'), nav0 = (navigator.language || 'en').slice(0, 2);
    if (!saved && L === 'en' && LANGS[nav0] && nav0 !== 'en') { localStorage.setItem('hw-lang', nav0); location.replace(to(nav0) + location.search + location.hash); }
    else if (!saved) localStorage.setItem('hw-lang', L);
  } catch (e) {}
  const W = {
    en:['Products','Pricing','Support','About','Try Windrova','Open menu','Weather intelligence and business software. Built in the EU.','Company','Support &amp; contact','Legal','Terms of use','Privacy policy','Refunds &amp; withdrawal','Cookies','Legal notice','All rights reserved.','Made in the EU','Language','PC Software','Games'],
    el:['Προϊόντα','Τιμές','Υποστήριξη','Σχετικά','Δοκίμασε το Windrova','Άνοιγμα μενού','Μετεωρολογική πληροφορία και λογισμικό για επιχειρήσεις. Φτιαγμένα στην ΕΕ.','Εταιρεία','Υποστήριξη &amp; επικοινωνία','Νομικά','Όροι χρήσης','Πολιτική απορρήτου','Επιστροφές &amp; υπαναχώρηση','Cookies','Νομική σημείωση','Με επιφύλαξη παντός δικαιώματος.','Φτιαγμένο στην ΕΕ','Γλώσσα','Λογισμικό','Παιχνίδια'],
    de:['Produkte','Preise','Support','Über uns','Windrova testen','Menü öffnen','Wetterdaten und Unternehmenssoftware. Entwickelt in der EU.','Unternehmen','Support &amp; Kontakt','Rechtliches','Nutzungsbedingungen','Datenschutz','Erstattung &amp; Widerruf','Cookies','Impressum','Alle Rechte vorbehalten.','Made in the EU','Sprache','PC-Software','Spiele'],
    es:['Productos','Precios','Soporte','Nosotros','Prueba Windrova','Abrir menú','Inteligencia meteorológica y software para empresas. Hecho en la UE.','Empresa','Soporte y contacto','Legal','Condiciones de uso','Política de privacidad','Reembolsos y desistimiento','Cookies','Aviso legal','Todos los derechos reservados.','Hecho en la UE','Idioma','Software','Juegos'],
    fr:['Produits','Tarifs','Support','À propos','Essayer Windrova','Ouvrir le menu','Météo en temps réel et logiciels pour entreprises. Conçus dans l’UE.','Entreprise','Support &amp; contact','Mentions','Conditions d’utilisation','Politique de confidentialité','Remboursements &amp; rétractation','Cookies','Mentions légales','Tous droits réservés.','Fabriqué dans l’UE','Langue','Logiciels','Jeux'],
    it:['Prodotti','Prezzi','Supporto','Chi siamo','Prova Windrova','Apri il menu','Meteo in tempo reale e software per le aziende. Fatto nell’UE.','Azienda','Supporto e contatti','Note legali','Termini d’uso','Informativa privacy','Rimborsi e recesso','Cookie','Note legali','Tutti i diritti riservati.','Fatto nell’UE','Lingua','Software','Giochi'],
    pl:['Produkty','Cennik','Pomoc','O nas','Wypróbuj Windrova','Otwórz menu','Dane pogodowe i oprogramowanie dla firm. Stworzone w UE.','Firma','Pomoc i kontakt','Informacje prawne','Warunki korzystania','Polityka prywatności','Zwroty i odstąpienie','Cookies','Nota prawna','Wszelkie prawa zastrzeżone.','Stworzone w UE','Język','Oprogramowanie','Gry'],
    pt:['Produtos','Preços','Suporte','Sobre','Experimente o Windrova','Abrir menu','Inteligência meteorológica e software para empresas. Feito na UE.','Empresa','Suporte e contacto','Legal','Termos de utilização','Política de privacidade','Reembolsos e livre resolução','Cookies','Aviso legal','Todos os direitos reservados.','Feito na UE','Idioma','Software','Jogos'],
    ru:['Продукты','Цены','Поддержка','О нас','Попробовать Windrova','Открыть меню','Погодная аналитика и программы для бизнеса. Сделано в ЕС.','Компания','Поддержка и контакты','Правовая информация','Условия использования','Политика конфиденциальности','Возврат и отказ','Cookies','Правовая информация','Все права защищены.','Сделано в ЕС','Язык','Программы','Игры'],
    tr:['Ürünler','Fiyatlar','Destek','Hakkımızda','Windrova’yı dene','Menüyü aç','Hızlı, basit yazılım. Başlamak ücretsiz, gereksiz hiçbir şey yok.','Şirket','Destek ve iletişim','Yasal','Kullanım koşulları','Gizlilik politikası','İade ve cayma','Çerezler','Yasal bildirim','Tüm hakları saklıdır.','AB’de yapıldı','Dil','Yazılım','Oyunlar']
  }[L];
  const FT = {en:['Store','Business','Contact','Account'],el:['Κατάστημα','Επιχειρήσεις','Επικοινωνία','Λογαριασμός'],de:['Store','Unternehmen','Kontakt','Konto'],es:['Tienda','Empresas','Contacto','Cuenta'],fr:['Boutique','Entreprises','Contact','Compte'],it:['Store','Aziende','Contatti','Account'],pl:['Sklep','Firmy','Kontakt','Konto'],pt:['Loja','Empresas','Contacto','Conta'],ru:['Магазин','Бизнес','Контакты','Аккаунт']}[L];
  const W2 = {en:['News','Help','Downloads'],el:['Νέα','Βοήθεια','Λήψεις'],de:['News','Hilfe','Downloads'],es:['Noticias','Ayuda','Descargas'],fr:['Actualités','Aide','Téléchargements'],it:['Novità','Aiuto','Download'],pl:['Aktualności','Pomoc','Pobieranie'],pt:['Notícias','Ajuda','Transferências'],ru:['Новости','Помощь','Загрузки'],tr:['Haberler','Yardım','İndirmeler']}[L];
  const pick = `<select class="langpick" aria-label="${W[17]}">${Object.entries(LANGS).map(([c, n]) => `<option value="${c}"${c === L ? ' selected' : ''}>${n}</option>`).join('')}</select>`;
  const here0 = bare.replace(/index\.html$/, ''), here = /^\/products\/(starfuse|potion-sort|triple-bloom|skystack|slipgate)/.test(here0) ? '/games/' : /^\/(tectorra|wildfirelive|planetwatchlive)\//.test(here0) ? '/products/windrova/' : here0;
  const GM = [['/products/starfuse/', 'Starfuse'], ['/products/potion-sort/', 'Potion Sort'], ['/products/triple-bloom/', 'Triple Bloom'], ['/products/skystack/', 'Skystack'], ['/products/slipgate/', 'Slipgate']];
  const LV = {en:'Live Services',el:'Live υπηρεσίες',de:'Live-Dienste',es:'Servicios en vivo',fr:'Services en direct',it:'Servizi live',pl:'Usługi na żywo',pt:'Serviços ao vivo',ru:'Онлайн-сервисы',tr:'Canlı hizmetler'};
  const LIVE = [['/products/windrova/', 'Windrova', '/img/windrova-icon.png', 'Live weather map'], ['https://windrova.com/?show=quakes', 'Windrova · Earthquakes', '/img/windrova-icon.png', 'Live earthquakes worldwide'], ['https://windrova.com/?show=fires', 'Windrova · Wildfires', '/img/windrova-icon.png', 'Live wildfires worldwide']];
  const SVL = {en:'Services',el:'Υπηρεσίες',de:'Dienste',es:'Servicios',fr:'Services',it:'Servizi',pl:'Usługi',pt:'Serviços',ru:'Услуги',tr:'Hizmetler'};
  const WEB = L === 'el' ? ['/ypiresies/', 'Ιστοσελίδες & SEO'] : L === 'en' ? ['/services/', 'Websites & SEO'] : null;
  const SV = [['/agents/', 'Halewood Agents', '/img/logo-mark-96.png', 'Make businesses bookable by AI'], ['/drone/', 'Halewood Flight', '/img/logo-mark-96.png', 'Drone mission planning & go/no-go'], ['/watch/', 'Halewood Watch', '/img/logo-mark-96.png', 'AI security cameras from any phone'], ['https://windrova.com/business/', 'Windrova Business', '/img/windrova-icon.png', 'Weather API, solar & risk alerts']];
  const ARL = {en:'Archive',el:'Αρχείο',de:'Archiv',es:'Archivo',fr:'Archives',it:'Archivio',pl:'Archiwum',pt:'Arquivo',ru:'Архив',tr:'Arşiv'};
  const AR = [['/security/', 'Halewood Security'], ['/products/archstride/', 'Archstride'], ['/juno/', 'Juno · AI booking'], ['https://olive.halewoodsystems.com/', 'Olive · AI QR menu'], ['https://nod.halewoodsystems.com/', 'Nod · AI review replies'], ...(WEB ? [WEB] : [])].map(x => [x[0], x[1] + ' <em style="opacity:.6;font-style:normal;font-size:.8em">· legacy</em>']);
  const links = [['/agents/', SVL[L] || SVL.en, SV], ['/products/windrova/', LV[L] || LV.en, LIVE], [AR[0][0], ARL[L] || ARL.en, AR], ['/support/', W[2]]];
  const nav = document.getElementById('nav');
  if (nav) {
    nav.className = 'nav';
    nav.innerHTML = `<div class="wrap">
      <a class="brand" href="${P}/" aria-label="Halewood Systems home"><img src="/img/logo-mark-96.png" alt="" width="52" height="32" style="width:auto;height:32px"><span><b>HALEWOOD</b><small>SYSTEMS</small></span></a>
      <ul class="menu" id="menu">${links.map(([h, t, sub]) => `<li${sub ? ' class="dd"' : ''}><a href="${h.startsWith('/e-rechnung') || h.startsWith('http') ? '' : P}${h}"${here.startsWith(h) ? ' class="on" aria-current="page"' : ''}>${t}${sub ? ' <i aria-hidden="true">▾</i>' : ''}</a>${sub ? `<ul class="sub">${sub.map(([sh, st, ic, ds]) => `<li><a href="${sh.startsWith('/products/') || sh.startsWith('/games/') || sh === '/ypiresies/' ? P : ''}${sh}"${here0 === sh ? ' class="on"' : ''}${ic ? ' class="lvi"' : ''}>${ic ? `<img src="${ic}" alt="" width="30" height="30"><span><b>${st}</b><small>${ds}</small></span>` : st}</a></li>`).join('')}</ul>` : ''}</li>`).join('')}</ul>
      ${pick}
      <button class="burger" aria-label="${W[5]}" aria-expanded="false" aria-controls="menu">☰</button>
    </div>`;
    nav.querySelector('.langpick').addEventListener('change', e => { const c = e.target.value; try { localStorage.setItem('hw-lang', c); } catch (x) {} location.href = to(c); });
    const b = nav.querySelector('.burger'), m = nav.querySelector('.menu');
    b.addEventListener('click', () => { const o = m.classList.toggle('open'); b.setAttribute('aria-expanded', o); b.textContent = o ? '✕' : '☰'; });
  }
  const foot = document.getElementById('foot');
  if (foot) {
    foot.className = 'foot';
    foot.innerHTML = `<div class="wrap">
      <div class="cols">
        <div><a class="brand" href="${P}/"><img src="/img/logo-mark-96.png" alt="" width="45" height="28" style="width:auto;height:28px"><span><b style="font-size:16px">HALEWOOD</b><small>SYSTEMS</small></span></a>
          <p style="margin-top:14px;max-width:260px">${W[6]}</p><p style="margin-top:10px"><a class="mail" href="mailto:contact@halewoodsystems.com">contact@halewoodsystems.com</a></p></div>
        <div><h4>${W[0]}</h4><ul><li><a href="${P}/products/archstride/">Archstride</a></li><li><a href="${P}/products/windrova/">Windrova</a></li><li><a href="${P}/security/">Halewood Security</a></li><li><a href="${P}/juno/">Juno</a></li><li><a href="https://olive.halewoodsystems.com/">Olive</a></li><li><a href="https://nod.halewoodsystems.com/">Nod</a></li></ul></div>
        <div><h4>${W[7]}</h4><ul><li><a href="${P}/about/">${W[3]}</a></li><li><a href="${P}/news/">${W2[0]}</a></li><li><a href="${P}/help/">${W2[1]}</a></li><li><a href="${P}/support/">${W[2]}</a></li><li><a href="${P}/contact/">${FT[2]}</a></li><li><a href="${P}/business/">${FT[1]}</a></li><li><a href="${P}/store/">${FT[0]}</a></li><li><a href="${P}/account/">${FT[3]}</a></li><li><a href="https://www.youtube.com/@HalewoodSystems" target="_blank" rel="noopener">YouTube</a></li><li><a href="https://www.instagram.com/halewoodsystems/" target="_blank" rel="noopener">Instagram</a></li><li><a href="https://www.facebook.com/profile.php?id=61597208602727" target="_blank" rel="noopener">Facebook</a></li><li><a href="https://x.com/halewoodsystems" target="_blank" rel="noopener">X</a></li><li><a href="https://www.fiverr.com/thomaspolitis" target="_blank" rel="noopener">Fiverr</a></li></ul></div>
        <div><h4>${W[9]}</h4><ul><li><a href="${P}/legal/terms/">${W[10]}</a></li><li><a href="${P}/legal/privacy/">${W[11]}</a></li><li><a href="${P}/legal/refunds/">${W[12]}</a></li><li><a href="${P}/legal/cookies/">${W[13]}</a></li><li><a href="#" id="hwConsent">${({el:'Ρυθμίσεις απορρήτου και cookies',de:'Datenschutz- und Cookie-Einstellungen',es:'Ajustes de privacidad y cookies',fr:'Paramètres de confidentialité et cookies',it:'Impostazioni privacy e cookie',pl:'Ustawienia prywatności i plików cookie',pt:'Definições de privacidade e cookies',ru:'Настройки конфиденциальности и cookies'})[L]||'Privacy and cookie settings'}</a></li><li><a href="${P}/legal/notice/">${W[14]}</a></li></ul></div>
      </div>
      <div class="base"><span>© ${new Date().getFullYear()} Halewood Systems. ${W[15]}</span><span>${W[16]}</span></div>
    </div>`;
  }
}
(function(){if(document.body&&document.body.classList.contains('sp-page'))return;var a=document.createElement('script');a.src='/assets/ads.js?v=1';a.async=true;document.head.appendChild(a)})();
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('#hwConsent');if(!a)return;e.preventDefault();window.googlefc=window.googlefc||{};googlefc.callbackQueue=googlefc.callbackQueue||[];googlefc.callbackQueue.push({'CONSENT_DATA_READY':function(){googlefc.showRevocationMessage()}});});
(function(){if(!document.querySelector('link[href^="/assets/shop.css"]')){var c=document.createElement('link');c.rel='stylesheet';c.href='/assets/shop.css?v=1';document.head.appendChild(c)}var j=document.createElement('script');j.src='/assets/shop.js?v=1';document.body.appendChild(j)})();

/* in-page dropdowns (native select popups closed right after opening on some devices) */
(function(){var s=document.createElement("script");s.src="/assets/dd.js?v=1";s.defer=true;document.head.appendChild(s);})();
