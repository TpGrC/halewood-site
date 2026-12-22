(function(){
var API='https://sec.halewoodsystems.com';var EL=document.documentElement.lang==='el';
var M=EL?{gone:'Ο σύνδεσμος έληξε ή έχει ήδη ανοιχτεί.',bad:'Ο σύνδεσμος δεν είναι σωστός.',pw:'Λάθος κωδικός.',left:'Μπορεί να ανοιχτεί ακόμα',none:'Αυτό ήταν το τελευταίο άνοιγμα — το μήνυμα διαγράφηκε από τους servers μας.'}:{gone:'This link has expired or was already opened.',bad:'This link is not valid.',pw:'Wrong password.',left:'Views left:',none:'This was the last view — the message has been deleted from our servers.'};
function $(i){return document.getElementById(i)}
function unb64(s){var b=atob(s),u=new Uint8Array(b.length);for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u}
function unb64u(s){s=s.replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';return unb64(s)}
var h=(location.hash||'').slice(1).split('.');var id=h[0],k=h[1];
try{history.replaceState(null,'',location.pathname)}catch(e){}
if(!/^[A-Za-z0-9]{22}$/.test(id||'')||!k){$('rBox').hidden=true;$('rErr').textContent=M.bad;return}
fetch(API+'/secret/'+id).then(function(r){return r.json()}).then(function(r){if(!r.exists){$('rBox').hidden=true;$('rErr').textContent=M.gone;return}if(r.pw)$('rPwRow').hidden=false});
$('rGo').onclick=async function(){$('rErr').textContent='';var btn=this;btn.disabled=true;
 try{var r=await fetch(API+'/secret/'+id,{method:'POST'}).then(function(x){return x.json()});
  if(!r.ct){$('rBox').hidden=true;$('rErr').textContent=M.gone;return}
  var key=await crypto.subtle.importKey('raw',unb64u(k),'AES-GCM',false,['decrypt']);
  var data=new Uint8Array(await crypto.subtle.decrypt({name:'AES-GCM',iv:unb64(r.iv)},key,unb64(r.ct)));
  if(r.pw){var pw=$('rPw').value;var bk=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
   var pk=await crypto.subtle.deriveKey({name:'PBKDF2',salt:unb64(r.salt),iterations:200000,hash:'SHA-256'},bk,{name:'AES-GCM',length:256},false,['decrypt']);
   try{data=new Uint8Array(await crypto.subtle.decrypt({name:'AES-GCM',iv:data.slice(0,12)},pk,data.slice(12)))}catch(e){$('rErr').textContent=M.pw+' '+(r.viewsLeft>0?M.left+' '+r.viewsLeft:M.none);btn.disabled=false;return}}
  var p=JSON.parse(new TextDecoder().decode(data));$('rBox').hidden=true;$('rOut').hidden=false;$('rText').textContent=p.t||'';if(!p.t)$('rText').hidden=true;
  if(p.f){var blob=new Blob([unb64(p.f)],{type:p.y||'application/octet-stream'});var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=p.n||'file';a.className='c-btn c-btn-p';a.textContent='⬇ '+(EL?'Λήψη':'Download')+' '+(p.n||'');$('rFile').appendChild(a)}
  var n=document.createElement('p');n.className='hs-note';n.textContent=r.viewsLeft>0?M.left+' '+r.viewsLeft:M.none;$('rOut').appendChild(n);
 }catch(e){$('rErr').textContent=M.gone;btn.disabled=false}};
})();
