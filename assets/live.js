/* Shared helpers for Halewood live sites */
(function(){
const $=s=>document.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const R=Math.PI/180;
function km(a,b,c,d){const x=Math.sin((c-a)*R/2)**2+Math.cos(a*R)*Math.cos(c*R)*Math.sin((d-b)*R/2)**2;return 12742*Math.asin(Math.sqrt(x))}
const fmtKm=k=>k<10?k.toFixed(1)+' km':Math.round(k).toLocaleString('en')+' km';
function ago(ms){const s=(Date.now()-ms)/1e3,f=s<0;const a=Math.abs(s);let v;
  if(a<90)v=f?'in a moment':'just now';else{const u=a<3600?Math.round(a/60)+' min':a<86400?Math.round(a/3600)+' h':Math.round(a/86400)+' d';v=f?'in '+u:u+' ago'}return v}
function toast(t,ms){const box=$('#toasts');if(!box)return;const d=document.createElement('div');d.className='toast';d.textContent=t;box.prepend(d);while(box.children.length>3)box.lastChild.remove();setTimeout(()=>d.remove(),ms||7000)}
function store(p){return{get(k,d){try{const v=localStorage.getItem(p+k);return v==null?d:JSON.parse(v)}catch{return d}},set(k,v){try{localStorage.setItem(p+k,JSON.stringify(v))}catch{}}}}
function mapInit(o){
  const map=new maplibregl.Map({container:'map',style:'https://tiles.openfreemap.org/styles/dark',center:o.center||[10,25],zoom:o.zoom||1.6,attributionControl:{compact:true}});
  map.addControl(new maplibregl.NavigationControl(),'bottom-right');
  const pad=()=>map.setPadding(innerWidth>760?{left:372,top:60,right:0,bottom:0}:{left:0,top:60,right:0,bottom:innerHeight*.42});pad();addEventListener('resize',pad);
  map.on('style.load',()=>{if(o.globe!==false){try{map.setProjection({type:'globe'})}catch{}}o.onLoad&&o.onLoad(map)});
  return map;
}
let meMk=null;
function locate(map,cb){
  if(!navigator.geolocation){toast('Location is not available on this device');return}
  navigator.geolocation.getCurrentPosition(p=>{const me=[p.coords.longitude,p.coords.latitude];
    if(map){const el=document.createElement('div');el.style.cssText='width:16px;height:16px;border-radius:50%;background:#3d9bff;border:3px solid #fff;box-shadow:0 0 0 6px #3d9bff44';
      meMk?.remove();meMk=new maplibregl.Marker({element:el}).setLngLat(me).addTo(map)}cb(me)},
  ()=>toast('Allow location access to use this'),{timeout:1e4,maximumAge:6e5})}
function unlocate(){meMk?.remove();meMk=null}
function sheet(){const b=$('#sheetBtn');if(b)b.onclick=()=>$('#side').classList.toggle('min')}
function minOnMobile(){if(innerWidth<=760)$('#side')?.classList.add('min')}
window.HW={$,esc,km,fmtKm,ago,toast,store,mapInit,locate,unlocate,sheet,minOnMobile};
const a=document.createElement('script');a.src='/assets/ads.js?v=1';a.async=true;document.head.appendChild(a);
})();
