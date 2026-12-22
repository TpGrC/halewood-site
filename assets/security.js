(function(){
var API='https://sec.halewoodsystems.com';
var LANG=document.documentElement.lang==='el'?'el':'en';
var T={
en:{scan:'Scan',scanning:'Scanning…',grade:'Grade',score:'Score',passed:'Passed',failed:'To fix',fix:'How to fix',why:'Why it matters',copy:'Copy',copied:'Copied',limit:'Daily free limit reached. Create a free account for a 14-day Pro trial.',badHost:'Please enter a valid domain, e.g. example.com',err:'Something went wrong. Please try again.',
 spoofYes:'Someone can send emails pretending to be you.',spoofNo:'Your domain is protected against email spoofing.',records:'Ready-made DNS records',recSpf:'SPF (TXT record on your domain)',recDmarc1:'DMARC — start here (TXT on _dmarc.',recDmarc2:'DMARC — final goal after 2–4 weeks',recTls:'TLS reports (TXT on _smtp._tls.',provider:'Email provider',
 lkChecked:'variations checked',lkFound:'registered lookalike domains',lkNone:'No registered lookalikes found among the variations we checked.',lkCt:'New certificates containing your name',lkMx:'can receive email',lkPreview:'Free scan checks the most common variations. Pro checks 400+ and watches them every week.',
 kinds:{omission:'missing letter',repetition:'double letter',transposition:'swapped letters',homoglyph:'look-alike characters',typo:'keyboard typo',hyphen:'hyphen',tld:'other ending',keyword:'phishing keyword'},
 sendDone:'Your secure link is ready. It works only',views1:'once',viewsN:'times',expires:'and expires',sendErr:'File too large for your plan.',openBtn:'Reveal',gone:'This link has expired or was already opened.',wrongPw:'Wrong password.',
 acctOk:'Account ready. Your 14-day Pro trial has started.',plan:{guest:'Guest',trial:'Pro trial',pro:'Pro',free:'Free'},daysLeft:'days left',verify:'Verify',verified:'Verified',notVerified:'Not verified',remove:'Remove',lastGrade:'Last check',never:'not yet',
 vhow:'To verify ownership, add this TXT record to your domain DNS (or put it in /.well-known/halewood-verify.txt):',verr:'Record not found yet. DNS changes can take a few minutes.',
 errs:{email:'Please enter a valid email.',password:'Password must be at least 8 characters.',exists:'This email already has an account. Log in instead.',wrong:'Wrong email or password.',locked:'Too many attempts. Try again in 15 minutes.',license:'This licence key is not valid.',max:'Domain limit reached for your plan.',dup:'You already added this domain.',host:'Please enter a valid domain.',limit:'Too many requests today.'},
 F:{https:['HTTPS works','Without HTTPS, passwords and data travel unencrypted.','Install a free certificate (Let\'s Encrypt or Cloudflare) and serve the site over https://.'],
 redirect:['HTTP redirects to HTTPS','Visitors typing your address without https:// should be moved to the secure version.','Enable "Always use HTTPS" in your host or add a 301 redirect from http:// to https://.'],
 hsts:['HSTS enabled (6+ months)','HSTS tells browsers to never open your site over insecure HTTP, blocking downgrade attacks.','Add the header: Strict-Transport-Security: max-age=31536000; includeSubDomains'],
 csp:['Content Security Policy','A CSP limits which scripts can run, the main defence against XSS attacks.','Start with: Content-Security-Policy: default-src \'self\'; frame-ancestors \'self\'; and widen it for the services you use. Avoid \'unsafe-inline\' for scripts.'],
 clickjack:['Clickjacking protection','Stops other sites from loading yours in a hidden frame to trick clicks.','Add X-Frame-Options: SAMEORIGIN or CSP frame-ancestors \'self\'.'],
 nosniff:['MIME sniffing blocked','Prevents browsers from executing files as the wrong type.','Add X-Content-Type-Options: nosniff'],
 referrer:['Referrer policy','Controls how much of your URLs leak to other sites.','Add Referrer-Policy: strict-origin-when-cross-origin'],
 permissions:['Permissions policy','Turns off browser features (camera, mic, location) you don\'t use.','Add Permissions-Policy: camera=(), microphone=(), geolocation=()'],
 versionLeak:['No software versions exposed','Showing exact server/PHP versions helps attackers find known vulnerabilities.','Hide version numbers in Server and X-Powered-By headers.'],
 cors:['Safe CORS settings','Wildcard CORS with credentials lets any site read private data.','Never combine Access-Control-Allow-Origin: * with Allow-Credentials.'],
 cookies:['Secure cookies','Cookies without Secure/HttpOnly/SameSite can be stolen or abused.','Set cookies with ; Secure; HttpOnly; SameSite=Lax'],
 mixed:['No mixed content','Loading scripts or images over http:// on an https page breaks security.','Change all http:// links of scripts, styles and images to https://.'],
 sri:['External scripts are pinned (SRI)','If a third-party script host is hacked, your site serves the malware too.','Add integrity="sha384-…" crossorigin="anonymous" to external <script> tags.'],
 securitytxt:['security.txt published','Lets researchers report problems to you instead of exploiting them.','Create /.well-known/security.txt with Contact: mailto:security@yourdomain and Expires:.'],
 caa:['CAA record','Limits which companies may issue SSL certificates for your domain.','Add a CAA DNS record, e.g. 0 issue "letsencrypt.org".'],
 dnssec:['DNSSEC','Protects your domain\'s DNS answers from being forged.','Enable DNSSEC at your registrar/DNS provider (one click on Cloudflare).'],
 certExpiry:['SSL certificate valid 14+ days','An expired certificate shows a big warning and visitors leave.','Renew the certificate or enable automatic renewal.'],
 exposed:['No sensitive files exposed','Files like .env or .git can reveal passwords and source code.','Delete these files from the public folder and change any passwords they contain.'],
 generator:['Platform detected','Shown for information.',''],
 mx:['Mail server (MX)','Shows which provider receives your email.',''],
 spf:['SPF record','SPF lists the servers allowed to send email for your domain.','Publish exactly one TXT record starting with v=spf1 (see ready-made record below).'],
 spfAll:['SPF ends with -all or ~all','Ending with +all or nothing lets anyone send as you.','End your SPF record with ~all (or -all once you are sure).'],
 spfLookups:['SPF within 10 DNS lookups','More than 10 lookups makes SPF fail completely.','Remove unused include: entries or flatten the record.'],
 dmarc:['DMARC record','Without DMARC, receivers have no instruction to reject fake emails from your domain.','Add a TXT record at _dmarc.yourdomain (see ready-made record below).'],
 dmarcPolicy:['DMARC enforces quarantine/reject','p=none only monitors — fake emails still get delivered.','After 2–4 weeks of reports, change p=none to p=quarantine, then p=reject.'],
 dmarcReports:['DMARC reports enabled','Reports show who sends email using your name.','Add rua=mailto:dmarc@yourdomain to the DMARC record.'],
 dkim:['DKIM signing','DKIM digitally signs your emails so they can\'t be altered or faked.','Enable DKIM in your email provider\'s admin panel and publish the key it gives you. (We check common selectors; yours may use a custom one.)'],
 dkimWeak:['DKIM key length','Keys shorter than 1024 bits can be cracked.','Rotate to a 2048-bit DKIM key.'],
 mtasts:['MTA-STS','Forces encrypted delivery of incoming email.','Publish an MTA-STS policy and _mta-sts TXT record.'],
 tlsrpt:['TLS reporting','Get reports when encrypted delivery to you fails.','Add a TXT record at _smtp._tls (see below).'],
 bimi:['BIMI logo','Shows your logo next to emails in Gmail/Yahoo.','Optional: requires DMARC p=quarantine/reject.']}},
el:{scan:'Έλεγχος',scanning:'Γίνεται έλεγχος…',grade:'Βαθμός',score:'Σκορ',passed:'Εντάξει',failed:'Για διόρθωση',fix:'Πώς διορθώνεται',why:'Γιατί έχει σημασία',copy:'Αντιγραφή',copied:'Αντιγράφηκε',limit:'Τελείωσαν οι δωρεάν έλεγχοι για σήμερα. Φτιάξτε δωρεάν λογαριασμό για 14 μέρες Pro.',badHost:'Βάλτε σωστό domain, π.χ. example.com',err:'Κάτι πήγε στραβά. Δοκιμάστε ξανά.',
 spoofYes:'Οποιοσδήποτε μπορεί να στείλει email σαν να είστε εσείς.',spoofNo:'Το domain σας είναι προστατευμένο από πλαστά email.',records:'Έτοιμες εγγραφές DNS',recSpf:'SPF (εγγραφή TXT στο domain σας)',recDmarc1:'DMARC — ξεκινήστε με αυτό (TXT στο _dmarc.',recDmarc2:'DMARC — τελικός στόχος μετά από 2–4 εβδομάδες',recTls:'Αναφορές TLS (TXT στο _smtp._tls.',provider:'Πάροχος email',
 lkChecked:'παραλλαγές ελέγχθηκαν',lkFound:'καταχωρημένα domain που μοιάζουν με το δικό σας',lkNone:'Δεν βρέθηκαν καταχωρημένα domain που να μοιάζουν, στις παραλλαγές που ελέγξαμε.',lkCt:'Νέα πιστοποιητικά που περιέχουν το όνομά σας',lkMx:'μπορεί να στέλνει/λαμβάνει email',lkPreview:'Ο δωρεάν έλεγχος κοιτάει τις πιο συνηθισμένες παραλλαγές. Το Pro ελέγχει 400+ και τις παρακολουθεί κάθε εβδομάδα.',
 kinds:{omission:'λείπει γράμμα',repetition:'διπλό γράμμα',transposition:'αντιμετάθεση',homoglyph:'χαρακτήρες που μοιάζουν',typo:'λάθος πληκτρολόγησης',hyphen:'παύλα',tld:'άλλη κατάληξη',keyword:'λέξη phishing'},
 sendDone:'Ο ασφαλής σύνδεσμος είναι έτοιμος. Ανοίγει μόνο',views1:'μία φορά',viewsN:'φορές',expires:'και λήγει',sendErr:'Το αρχείο είναι πολύ μεγάλο για το πακέτο σας.',openBtn:'Εμφάνιση',gone:'Ο σύνδεσμος έληξε ή έχει ήδη ανοιχτεί.',wrongPw:'Λάθος κωδικός.',
 acctOk:'Ο λογαριασμός είναι έτοιμος. Ξεκίνησαν οι 14 μέρες Pro δωρεάν.',plan:{guest:'Επισκέπτης',trial:'Δοκιμή Pro',pro:'Pro',free:'Δωρεάν'},daysLeft:'μέρες απομένουν',verify:'Επιβεβαίωση',verified:'Επιβεβαιωμένο',notVerified:'Μη επιβεβαιωμένο',remove:'Αφαίρεση',lastGrade:'Τελευταίος έλεγχος',never:'όχι ακόμα',
 vhow:'Για να επιβεβαιώσετε ότι το domain είναι δικό σας, προσθέστε αυτή την εγγραφή TXT στο DNS (ή βάλτε τη στο /.well-known/halewood-verify.txt):',verr:'Δεν βρέθηκε ακόμα. Οι αλλαγές DNS θέλουν λίγα λεπτά.',
 errs:{email:'Βάλτε σωστό email.',password:'Ο κωδικός θέλει τουλάχιστον 8 χαρακτήρες.',exists:'Υπάρχει ήδη λογαριασμός με αυτό το email. Κάντε σύνδεση.',wrong:'Λάθος email ή κωδικός.',locked:'Πολλές προσπάθειες. Δοκιμάστε σε 15 λεπτά.',license:'Ο κωδικός άδειας δεν είναι έγκυρος.',max:'Φτάσατε το όριο domain του πακέτου σας.',dup:'Έχετε ήδη προσθέσει αυτό το domain.',host:'Βάλτε σωστό domain.',limit:'Πάρα πολλά αιτήματα σήμερα.'},
 F:{https:['Λειτουργεί HTTPS','Χωρίς HTTPS, κωδικοί και δεδομένα ταξιδεύουν χωρίς κρυπτογράφηση.','Βάλτε δωρεάν πιστοποιητικό (Let\'s Encrypt ή Cloudflare) και σερβίρετε το site με https://.'],
 redirect:['Ανακατεύθυνση HTTP → HTTPS','Όποιος γράφει τη διεύθυνση χωρίς https:// πρέπει να πηγαίνει στην ασφαλή έκδοση.','Ενεργοποιήστε «Always use HTTPS» στον πάροχο ή βάλτε ανακατεύθυνση 301 από http:// σε https://.'],
 hsts:['HSTS ενεργό (6+ μήνες)','Το HSTS λέει στους browsers να μην ανοίγουν ποτέ το site χωρίς κρυπτογράφηση.','Προσθέστε το header: Strict-Transport-Security: max-age=31536000; includeSubDomains'],
 csp:['Content Security Policy','Το CSP ορίζει ποια scripts επιτρέπεται να τρέξουν — η κύρια άμυνα απέναντι σε επιθέσεις XSS.','Ξεκινήστε με: Content-Security-Policy: default-src \'self\'; frame-ancestors \'self\'; και προσθέστε τις υπηρεσίες που χρησιμοποιείτε. Αποφύγετε το \'unsafe-inline\' στα scripts.'],
 clickjack:['Προστασία από clickjacking','Εμποδίζει άλλα sites να φορτώνουν το δικό σας κρυφά για να ξεγελάσουν κλικ.','Προσθέστε X-Frame-Options: SAMEORIGIN ή CSP frame-ancestors \'self\'.'],
 nosniff:['Αποκλεισμός MIME sniffing','Εμποδίζει τους browsers να εκτελούν αρχεία ως λάθος τύπο.','Προσθέστε X-Content-Type-Options: nosniff'],
 referrer:['Πολιτική Referrer','Ελέγχει πόσο από τα URL σας διαρρέει σε άλλα sites.','Προσθέστε Referrer-Policy: strict-origin-when-cross-origin'],
 permissions:['Πολιτική δικαιωμάτων','Κλείνει λειτουργίες (κάμερα, μικρόφωνο, τοποθεσία) που δεν χρησιμοποιείτε.','Προσθέστε Permissions-Policy: camera=(), microphone=(), geolocation=()'],
 versionLeak:['Δεν φαίνονται εκδόσεις λογισμικού','Οι ακριβείς εκδόσεις server/PHP βοηθούν τους επιτιθέμενους να βρουν γνωστά κενά.','Κρύψτε τις εκδόσεις στα headers Server και X-Powered-By.'],
 cors:['Ασφαλές CORS','CORS με * μαζί με credentials επιτρέπει σε οποιοδήποτε site να διαβάσει ιδιωτικά δεδομένα.','Μην συνδυάζετε Access-Control-Allow-Origin: * με Allow-Credentials.'],
 cookies:['Ασφαλή cookies','Cookies χωρίς Secure/HttpOnly/SameSite μπορούν να κλαπούν.','Ορίστε τα cookies με ; Secure; HttpOnly; SameSite=Lax'],
 mixed:['Χωρίς μικτό περιεχόμενο','Scripts ή εικόνες από http:// σε σελίδα https χαλάνε την ασφάλεια.','Αλλάξτε όλα τα http:// σε scripts, styles και εικόνες σε https://.'],
 sri:['Κλειδωμένα εξωτερικά scripts (SRI)','Αν παραβιαστεί ο server ενός εξωτερικού script, το site σας σερβίρει κι αυτό το κακόβουλο κώδικα.','Προσθέστε integrity="sha384-…" crossorigin="anonymous" στα εξωτερικά <script>.'],
 securitytxt:['Αρχείο security.txt','Επιτρέπει σε ερευνητές να σας αναφέρουν προβλήματα αντί να τα εκμεταλλευτούν.','Φτιάξτε /.well-known/security.txt με Contact: mailto:security@yourdomain και Expires:.'],
 caa:['Εγγραφή CAA','Ορίζει ποιες εταιρείες μπορούν να εκδώσουν SSL για το domain σας.','Προσθέστε εγγραφή CAA, π.χ. 0 issue "letsencrypt.org".'],
 dnssec:['DNSSEC','Προστατεύει τις απαντήσεις DNS του domain από πλαστογράφηση.','Ενεργοποιήστε DNSSEC στον πάροχο DNS (ένα κλικ στο Cloudflare).'],
 certExpiry:['Πιστοποιητικό SSL ισχύει 14+ μέρες','Αν λήξει, ο browser δείχνει μεγάλη προειδοποίηση και οι επισκέπτες φεύγουν.','Ανανεώστε το πιστοποιητικό ή ενεργοποιήστε αυτόματη ανανέωση.'],
 exposed:['Δεν εκτίθενται ευαίσθητα αρχεία','Αρχεία όπως .env ή .git μπορεί να αποκαλύπτουν κωδικούς και πηγαίο κώδικα.','Σβήστε τα από τον δημόσιο φάκελο και αλλάξτε όποιους κωδικούς περιέχουν.'],
 generator:['Πλατφόρμα','Για πληροφόρηση.',''],
 mx:['Server email (MX)','Δείχνει ποιος πάροχος παραλαμβάνει τα email σας.',''],
 spf:['Εγγραφή SPF','Το SPF ορίζει ποιοι servers επιτρέπεται να στέλνουν email για το domain σας.','Βάλτε ακριβώς μία εγγραφή TXT που ξεκινά με v=spf1 (δείτε την έτοιμη εγγραφή πιο κάτω).'],
 spfAll:['Το SPF τελειώνει σε -all ή ~all','Αν τελειώνει σε +all ή σε τίποτα, οποιοσδήποτε στέλνει ως εσείς.','Τελειώστε την εγγραφή SPF με ~all (ή -all όταν είστε σίγουροι).'],
 spfLookups:['SPF έως 10 αναζητήσεις DNS','Πάνω από 10 και το SPF αποτυγχάνει εντελώς.','Αφαιρέστε include: που δεν χρησιμοποιείτε.'],
 dmarc:['Εγγραφή DMARC','Χωρίς DMARC, οι παραλήπτες δεν έχουν οδηγία να απορρίπτουν πλαστά email από το domain σας.','Προσθέστε εγγραφή TXT στο _dmarc.yourdomain (δείτε την έτοιμη πιο κάτω).'],
 dmarcPolicy:['Το DMARC απορρίπτει (quarantine/reject)','Το p=none μόνο παρακολουθεί — τα πλαστά email παραδίδονται κανονικά.','Μετά από 2–4 εβδομάδες αναφορών, αλλάξτε σε p=quarantine και μετά σε p=reject.'],
 dmarcReports:['Αναφορές DMARC','Οι αναφορές δείχνουν ποιος στέλνει email με το όνομά σας.','Προσθέστε rua=mailto:dmarc@yourdomain στην εγγραφή DMARC.'],
 dkim:['Υπογραφή DKIM','Το DKIM υπογράφει ψηφιακά τα email σας ώστε να μην αλλοιώνονται ή πλαστογραφούνται.','Ενεργοποιήστε το DKIM στο panel του παρόχου email και δημοσιεύστε το κλειδί. (Ελέγχουμε τους συνηθισμένους selectors· ο δικός σας μπορεί να διαφέρει.)'],
 dkimWeak:['Μήκος κλειδιού DKIM','Κλειδιά κάτω από 1024 bits μπορούν να σπάσουν.','Αλλάξτε σε κλειδί DKIM 2048 bits.'],
 mtasts:['MTA-STS','Επιβάλλει κρυπτογραφημένη παράδοση των εισερχόμενων email.','Δημοσιεύστε πολιτική MTA-STS και εγγραφή _mta-sts.'],
 tlsrpt:['Αναφορές TLS','Λαμβάνετε αναφορά όταν αποτυγχάνει η κρυπτογραφημένη παράδοση.','Προσθέστε TXT στο _smtp._tls (δείτε πιο κάτω).'],
 bimi:['Λογότυπο BIMI','Δείχνει το λογότυπό σας δίπλα στα email σε Gmail/Yahoo.','Προαιρετικό· απαιτεί DMARC quarantine/reject.']}}}[LANG];
window.HWS_T=T;
function $(id){return document.getElementById(id)}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
var TOKEN='';try{TOKEN=localStorage.getItem('hws-token')||''}catch(e){}
function api(path,body,method){var h={'Content-Type':'application/json'};if(TOKEN)h.Authorization='Bearer '+TOKEN;return fetch(API+path,{method:method||(body?'POST':'GET'),headers:h,body:body?JSON.stringify(body):undefined}).then(function(r){return r.json().then(function(j){j._s=r.status;return j})})}
window.HWS_api=api;
// tabs
var tabs=document.querySelectorAll('[data-tab]');
function show(name){tabs.forEach(function(b){b.classList.toggle('on',b.dataset.tab===name)});document.querySelectorAll('.hs-panel').forEach(function(p){p.hidden=p.id!=='p-'+name});try{history.replaceState(null,'','#'+name)}catch(e){}}
tabs.forEach(function(b){b.onclick=function(){show(b.dataset.tab)}});
var start=(location.hash||'').slice(1);if(['website','email','lookalikes','send','account'].indexOf(start)<0)start='website';show(start);
document.querySelectorAll('[data-go]').forEach(function(a){a.onclick=function(e){e.preventDefault();show(a.dataset.go);$('tools').scrollIntoView({behavior:'smooth'})}});
// result rendering
function gradeBox(g,score,label){var c={A:'#12b76a',B:'#66c61c',C:'#f2c94c',D:'#f79009',E:'#f04438',F:'#b42318'}[g]||'#667085';return '<div class="hs-grade"><div class="hs-g" style="background:'+c+'">'+esc(g)+'</div><div><b>'+esc(label)+'</b><div class="hs-sc">'+T.score+': '+score+'/100</div></div></div>'}
function list(findings){var fail=findings.filter(function(f){return !f.ok&&f.sev!=='info'}),pass=findings.filter(function(f){return f.ok||f.sev==='info'});
 function row(f){var d=T.F[f.id]||[f.id,'',''];var extra='';
  if(f.value&&typeof f.value==='string')extra='<code>'+esc(f.value)+'</code>';
  else if(Array.isArray(f.value)&&f.value.length)extra='<code>'+esc(f.value.map(function(v){return typeof v==='string'?v:(v.name+': '+v.missing.join(', '))}).join(' · '))+'</code>';
  if(f.days!==undefined)extra+=' <code>'+f.days+' days · '+esc(f.issuer||'')+'</code>';
  if(f.count)extra+=' <code>'+f.count+'</code>';
  if(f.provider)extra+=' <code>'+esc(f.provider)+'</code>';
  var icon=f.sev==='info'?'<span class="hs-ok" style="background:#98a2b3">i</span>':f.ok?'<span class="hs-ok">✓</span>':(f.sev==='high'?'<span class="hs-hi">!</span>':'<span class="hs-x">✕</span>');
  return '<details class="hs-row'+(f.ok?'':' bad')+'"><summary>'+icon+'<span>'+esc(d[0])+'</span><em class="sev-'+f.sev+'">'+(f.ok?'':f.sev)+'</em></summary><div class="hs-det"><p><b>'+T.why+':</b> '+esc(d[1])+'</p>'+(!f.ok&&d[2]?'<p><b>'+T.fix+':</b> '+esc(d[2])+'</p>':'')+(extra?'<p>'+extra+'</p>':'')+'</div></details>'}
 return (fail.length?'<h3>'+T.failed+' ('+fail.length+')</h3>'+fail.map(row).join(''):'')+'<h3>'+T.passed+' ('+pass.length+')</h3>'+pass.map(row).join('')}
function errMsg(r){if(r._s===429)return T.limit;if(r.error==='host')return T.badHost;return T.err}
function runScan(btn,out,path,body,render){var old=btn.textContent;btn.disabled=true;btn.textContent=T.scanning;out.innerHTML='<div class="hs-load"><span></span></div>';
 api(path,body).then(function(r){btn.disabled=false;btn.textContent=old;if(r.error||r._s>=400){out.innerHTML='<p class="hs-err">'+esc(errMsg(r))+'</p>';return}out.innerHTML=render(r)}).catch(function(){btn.disabled=false;btn.textContent=old;out.innerHTML='<p class="hs-err">'+T.err+'</p>'})}
$('fWeb').onsubmit=function(e){e.preventDefault();runScan($('fWeb').querySelector('button'),$('oWeb'),'/scan/site',{url:$('iWeb').value},function(r){return gradeBox(r.grade,r.score,r.host)+list(r.findings)})};
$('fMail').onsubmit=function(e){e.preventDefault();runScan($('fMail').querySelector('button'),$('oMail'),'/scan/email',{domain:$('iMail').value,selector:$('iSel').value},function(r){
 var h=gradeBox(r.grade,r.score,r.domain)+'<p class="hs-banner '+(r.spoofable?'bad':'good')+'">'+(r.spoofable?T.spoofYes:T.spoofNo)+'</p>'+list(r.findings);
 var recs=[];if(r.fixes.spf)recs.push([T.recSpf,r.fixes.spf]);recs.push([T.recDmarc1+r.domain+')',r.fixes.dmarcNow]);recs.push([T.recDmarc2,r.fixes.dmarcTarget]);recs.push([T.recTls+r.domain+')',r.fixes.tlsrpt]);
 h+='<h3>'+T.records+'</h3>'+recs.map(function(x){return '<div class="hs-rec"><small>'+esc(x[0])+'</small><code>'+esc(x[1])+'</code><button type="button" class="hs-copy" data-c="'+esc(x[1])+'">'+T.copy+'</button></div>'}).join('');return h})};
document.addEventListener('click',function(e){var b=e.target.closest('.hs-copy');if(!b)return;navigator.clipboard.writeText(b.dataset.c).then(function(){b.textContent=T.copied;setTimeout(function(){b.textContent=T.copy},1500)})});
$('fLook').onsubmit=function(e){e.preventDefault();runScan($('fLook').querySelector('button'),$('oLook'),'/scan/lookalikes',{domain:$('iLook').value},function(r){
 var h='<div class="hs-grade"><div class="hs-g" style="background:'+(r.registered.length?'#f79009':'#12b76a')+'">'+r.registered.length+'</div><div><b>'+esc(r.domain)+'</b><div class="hs-sc">'+r.registered.length+' '+T.lkFound+' · '+r.checked+' '+T.lkChecked+'</div></div></div>';
 if(!r.registered.length)h+='<p class="hs-banner good">'+T.lkNone+'</p>';
 else h+='<table class="hs-tab"><tbody>'+r.registered.map(function(x){return '<tr><td><b>'+esc(x.d)+'</b></td><td>'+esc(T.kinds[x.kind]||x.kind)+'</td><td>'+(x.mx?'<span class="hs-hi">✉</span> '+T.lkMx:'')+'</td></tr>'}).join('')+'</tbody></table>';
 if(r.certificates&&r.certificates.length)h+='<h3>'+T.lkCt+'</h3><table class="hs-tab"><tbody>'+r.certificates.slice(0,20).map(function(c){return '<tr><td><b>'+esc(c.d)+'</b></td><td>'+esc(c.since.slice(0,10))+'</td><td>'+esc(c.issuer)+'</td></tr>'}).join('')+'</tbody></table>';
 if(r.preview)h+='<p class="hs-note">'+T.lkPreview+'</p>';return h})};
// ---------- secure send ----------
function b64(buf){var s='',b=new Uint8Array(buf);for(var i=0;i<b.length;i+=32768)s+=String.fromCharCode.apply(null,b.subarray(i,i+32768));return btoa(s)}
function unb64(s){var bin=atob(s),b=new Uint8Array(bin.length);for(var i=0;i<bin.length;i++)b[i]=bin.charCodeAt(i);return b}
function b64u(buf){return b64(buf).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')}
function unb64u(s){s=s.replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';return unb64(s)}
async function pwKey(pw,salt){var k=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);return crypto.subtle.deriveKey({name:'PBKDF2',salt:salt,iterations:200000,hash:'SHA-256'},k,{name:'AES-GCM',length:256},false,['encrypt','decrypt'])}
window.HWS_crypto={b64:b64,unb64:unb64,b64u:b64u,unb64u:unb64u,pwKey:pwKey};
if($('fSend'))$('fSend').onsubmit=async function(e){e.preventDefault();var btn=$('fSend').querySelector('button'),out=$('oSend');out.innerHTML='';
 var file=$('iFile').files[0],text=$('iText').value;if(!file&&!text.trim())return;btn.disabled=true;
 try{var payload={t:text};if(file){payload.n=file.name;payload.y=file.type;payload.f=b64(await file.arrayBuffer())}
  var data=new TextEncoder().encode(JSON.stringify(payload));var pw=$('iPw').value,salt='';
  if(pw){var s=crypto.getRandomValues(new Uint8Array(16));salt=b64(s);var iv2=crypto.getRandomValues(new Uint8Array(12));var inner=await crypto.subtle.encrypt({name:'AES-GCM',iv:iv2},await pwKey(pw,s),data);var c=new Uint8Array(12+inner.byteLength);c.set(iv2);c.set(new Uint8Array(inner),12);data=c}
  var key=await crypto.subtle.generateKey({name:'AES-GCM',length:256},true,['encrypt','decrypt']);var iv=crypto.getRandomValues(new Uint8Array(12));
  var ct=await crypto.subtle.encrypt({name:'AES-GCM',iv:iv},key,data);var raw=await crypto.subtle.exportKey('raw',key);
  var r=await api('/secret',{ct:b64(ct),iv:b64(iv),pw:!!pw,salt:salt,views:+$('iViews').value,ttlHours:+$('iTtl').value});
  btn.disabled=false;if(!r.ok){out.innerHTML='<p class="hs-err">'+(r.error==='size'?T.sendErr:errMsg(r))+'</p>';return}
  var link=location.origin+(LANG==='el'?'/el':'')+'/security/s/#'+r.id+'.'+b64u(raw);var v=+$('iViews').value;
  out.innerHTML='<p class="hs-banner good">'+T.sendDone+' '+(v===1?T.views1:v+' '+T.viewsN)+' '+T.expires+' '+new Date(r.expires).toLocaleString(LANG==='el'?'el-GR':'en-GB')+'.</p><div class="hs-rec"><code>'+esc(link)+'</code><button type="button" class="hs-copy" data-c="'+esc(link)+'">'+T.copy+'</button></div>';
  $('fSend').reset()}catch(err){btn.disabled=false;out.innerHTML='<p class="hs-err">'+T.err+'</p>'}};
// ---------- account ----------
function setToken(t){TOKEN=t||'';try{t?localStorage.setItem('hws-token',t):localStorage.removeItem('hws-token')}catch(e){}}
function renderAcc(a){if(!a||a._s===401){$('accOut').hidden=true;$('accIn').hidden=false;$('navAcc')&&($('navAcc').textContent=$('navAcc').dataset.l);return}
 $('accIn').hidden=true;$('accOut').hidden=false;
 var pl=T.plan[a.plan]||a.plan;$('accPlan').innerHTML='<b>'+esc(a.email)+'</b> · <span class="hs-pill">'+pl+(a.daysLeft?' · '+a.daysLeft+' '+T.daysLeft:'')+'</span>';
 $('accBuy').hidden=a.plan==='pro';$('accBuy').querySelector('a').href=(a.buyUrl||'#')+'?wanted=true&email='+encodeURIComponent(a.email);
 $('accNtfy').textContent=a.ntfy;loadTeam(a);
 $('accSites').innerHTML=(a.sites||[]).map(function(s){var l=s.last;return '<div class="hs-site"><div><b>'+esc(s.host)+'</b> <span class="hs-pill '+(s.verified?'ok':'')+'">'+(s.verified?T.verified:T.notVerified)+'</span><div class="hs-sc">'+T.lastGrade+': '+(l?('Web '+l.grade+' · Email '+l.mailGrade+' · '+new Date(l.at).toLocaleDateString()):T.never)+'</div>'+(s.verified?'':'<p class="hs-note">'+T.vhow+'</p><div class="hs-rec"><code>'+esc(s.token)+'</code><button type="button" class="hs-copy" data-c="'+esc(s.token)+'">'+T.copy+'</button></div><p class="hs-err" id="ve-'+esc(s.host)+'"></p>')+'</div><div class="hs-sbtn">'+(s.verified?'':'<button type="button" class="c-btn c-btn-p" data-verify="'+esc(s.host)+'">'+T.verify+'</button>')+'<button type="button" class="c-btn" data-del="'+esc(s.host)+'">'+T.remove+'</button></div></div>'}).join('')}
function loadTeam(a){var box=$('accTeam');if(!box||!a.team)return;api('/me/team').then(function(r){if(!r.team)return;var url=location.origin+box.dataset.pre+'/security/training/?team='+r.team;var cols=box.dataset.cols.split('|');
 box.innerHTML='<p>'+esc(box.dataset.link)+'</p><div class="hs-rec"><code>'+esc(url)+'</code><button type="button" class="hs-copy" data-c="'+esc(url)+'">'+T.copy+'</button></div>'+(r.results&&r.results.length?'<table class="hs-tab"><tbody><tr>'+cols.map(function(c){return '<td><b>'+esc(c)+'</b></td>'}).join('')+'</tr>'+r.results.slice().reverse().slice(0,200).map(function(x){return '<tr><td>'+esc(x.name)+'</td><td>'+esc(x.module)+'</td><td>'+x.score+'%</td><td>'+new Date(x.at).toLocaleDateString()+'</td></tr>'}).join('')+'</tbody></table>':'')})}
document.addEventListener('click',function(e){if(e.target&&e.target.id==='teamGo'){api('/me/team',{}).then(function(r){if(r.ok)loadAcc();else alert(r.error||'Error')})}});
function loadAcc(){if(!TOKEN){renderAcc(null);return}api('/me').then(renderAcc).catch(function(){})}
window.HWS_loadAcc=loadAcc;
function formJson(f){var o={};new FormData(f).forEach(function(v,k){o[k]=v});return o}
$('fSignup').onsubmit=function(e){e.preventDefault();var m=$('mSignup');m.textContent='';api('/account/signup',formJson($('fSignup'))).then(function(r){if(!r.ok){m.textContent=T.errs[r.error]||T.err;return}setToken(r.token);renderAcc(r.account);$('accMsg').textContent=T.acctOk;$('accMsg').style.display=''})};
$('fLogin').onsubmit=function(e){e.preventDefault();var m=$('mLogin');m.textContent='';api('/account/login',formJson($('fLogin'))).then(function(r){if(!r.ok){m.textContent=T.errs[r.error]||T.err;return}setToken(r.token);renderAcc(r.account)})};
$('logout').onclick=function(){api('/me/logout',{}).finally(function(){setToken('');renderAcc(null)})};
$('fSite').onsubmit=function(e){e.preventDefault();var m=$('mSite');m.textContent='';api('/me/sites',{host:$('iSite').value}).then(function(r){if(!r.ok){m.textContent=T.errs[r.error]||T.err;return}$('iSite').value='';loadAcc()})};
$('fLic').onsubmit=function(e){e.preventDefault();var m=$('mLic');m.textContent='';api('/me/license',{key:$('iLic').value}).then(function(r){if(!r.ok){m.textContent=T.errs.license;return}loadAcc()})};
document.addEventListener('click',function(e){var v=e.target.closest('[data-verify]'),d=e.target.closest('[data-del]');
 if(v){v.disabled=true;api('/me/sites/'+v.dataset.verify+'/verify',{}).then(function(r){v.disabled=false;if(r.ok)loadAcc();else{var el=$('ve-'+v.dataset.verify);if(el)el.textContent=T.verr}})}
 if(d){api('/me/sites/'+d.dataset.del,null,'DELETE').then(loadAcc)}});
loadAcc();
})();
