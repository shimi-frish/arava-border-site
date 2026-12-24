/* Israel–Jordan Arava project viewer. Plain JS + Leaflet, works from file:// and from any static host. */
(function(){
'use strict';
var HASH0 = location.hash || '';
var CFG = window.__CFG || {tree:[],raster:{},vector:{}};
var FILES = window.__FILES || {name:'root',dirs:[],files:[]};
/* PDF/Word files are kept out of the public repository (.gitignore): on the public site hide their links so they are not broken.
   On the local copy (file:// or localhost) they stay viewable. */
var IS_PUBLIC = /^https?:$/.test(location.protocol) && !/^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
(function strip(n){ (n.files||[]).forEach(function(f){ if(IS_PUBLIC && f.url && /\.(pdf|docx)$/i.test(f.url)){ delete f.url; delete f.view; f.nopub=1; } }); (n.dirs||[]).forEach(strip); })(FILES);
var META = window.__META || {layers:{},folders:{},images:{}};
function nk(s){return String(s==null?'':s).replace(/'/g,'\u05F3').replace(/"/g,'\u05F4').trim();}
var MF=[['what','מה זה'],['shows','מה רואים ואיך לקרוא'],['source','מקור'],['method','איך הוכן'],['notes','דיוק והערות'],['date','תאריך']];
function hl(s){ return esc(s).replace(/[≥≤~+\u2212]?\d[\d.,:\/°×]*°?/g,function(t){ return /[°\/:×]/.test(t)?'<bdi dir="ltr">'+t+'</bdi>':t; }).replace(/(לא מתועד[^.;]*|להשלמה)/g,'<span class="todo">$1</span>'); }
var $ = function(s,el){return (el||document).querySelector(s);};
var $$ = function(s,el){return Array.prototype.slice.call((el||document).querySelectorAll(s));};
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
function fmtSize(b){if(b==null)return '';if(b<1024)return b+' B';if(b<1048576)return (b/1024).toFixed(0)+' KB';if(b<1073741824)return (b/1048576).toFixed(1)+' MB';return (b/1073741824).toFixed(2)+' GB';}
function fmtDate(t){if(!t)return '';var d=new Date(t*1000);return d.toLocaleDateString('he-IL');}
function enc(p){return p.split('/').map(encodeURIComponent).join('/');}

/* ---------------- tabs ---------------- */
var tabInit={};
function showTab(name){
  $$('.tabs button').forEach(function(b){b.classList.toggle('on',b.dataset.tab===name);});
  $$('.tab').forEach(function(t){t.classList.toggle('on',t.id==='tab-'+name);});
  if(name==='map' && map) setTimeout(function(){map.invalidateSize();},50);
  if(!tabInit[name]){tabInit[name]=1; if(name==='docs')initDocs(); if(name==='files')initFiles(); if(name==='catalog')initCatalog(); if(name==='lit')initLit();}
  try{ if(!(name==='map' && /^#alt/.test(location.hash))) history.replaceState(null,'','#'+name);}catch(e){}
}
$$('.tabs button').forEach(function(b){b.onclick=function(){showTab(b.dataset.tab);};});

/* ---------------- map ---------------- */
var map = L.map('map',{zoomControl:true,preferCanvas:true,minZoom:6,maxZoom:18});
map.fitBounds([[29.45,34.8],[31.35,35.7]]);
L.control.scale({imperial:false,position:'bottomleft'}).addTo(map);
var bases={
  osm:L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap'}),
  sat:L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:18,attribution:'Esri World Imagery'}),
  topo:L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png',{maxZoom:17,attribution:'© OpenTopoMap, © OpenStreetMap'}),
  light:L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',{maxZoom:19,attribution:'© OpenStreetMap, © CARTO'})
};
var curBase=null;
function setBase(k){ if(curBase){map.removeLayer(curBase);curBase=null;} if(bases[k]){curBase=bases[k].addTo(map);} }
$('#basemap').onchange=function(){setBase(this.value);};

/* ITM coordinates */
var itm=null;
if(window.proj4){ proj4.defs('EPSG:2039','+proj=tmerc +lat_0=31.7343936111111 +lon_0=35.2045169444444 +k=1.0000067 +x_0=219529.584 +y_0=626907.39 +ellps=GRS80 +towgs84=-24.0024,-17.1032,-17.8444,-0.33077,-1.85269,1.66969,5.4248 +units=m +no_defs'); itm=proj4('EPSG:4326','EPSG:2039'); }
map.on('mousemove',function(e){
  var s='WGS84 '+e.latlng.lat.toFixed(5)+', '+e.latlng.lng.toFixed(5);
  if(itm){var p=itm.forward([e.latlng.lng,e.latlng.lat]); s+='  |  ITM '+Math.round(p[0])+' / '+Math.round(p[1]);}
  $('#coords').textContent=s;
});

/* flatten tree */
var LAYERS={}, ORDER=[], GROUPS=[];
(function walk(items,parent){
  items.forEach(function(it){
    if(it.g!==undefined){ it.parent=parent; it.isGroup=true; it.def=it.on; GROUPS.push(it); walk(it.c,it); }
    else { it.parent=parent; it.def=it.on; LAYERS[it.id]=it; ORDER.push(it); }
  });
})(CFG.tree,null);
// base map layer from QGIS: drive the basemap select instead of an overlay
ORDER.forEach(function(l){ if(l.type==='xyz'){ l.isBase=true; } });

/* panes: top of the QGIS tree drawn on top */
var N=ORDER.length;
ORDER.forEach(function(l,i){ var p=map.createPane('p_'+l.id); p.style.zIndex=String(300+(N-i)); });
/* 1994 treaty line (alt 5) = reference for all comparisons: always on top of other lines */
(function(){ var p=map.getPane('p_L05'); if(p) p.style.zIndex=String(300+N+2); })();
/* boundary-pillar labels (L07) only when zoomed in */
(function(){ function zc(){ map.getContainer().classList.toggle('z-lt12', map.getZoom()<12); } map.on('zoomend',zc); zc(); })();

/* QA "highlighter" mode: lines traced from a source map drawn as a wide semi-transparent yellow marker (multiply blend), so the map symbol below stays visible */
var QA=false, QA_W={'1':400,'2':200,'3':150,'7':300};  // marker width in metres on the ground, per alternative
ORDER.forEach(function(l){ var m=/^חלופה ([1237]):/.exec(l.name||''); if(m && l.type==='vector' && l.geom==='Line') l.qaW=QA_W[m[1]]; });
function mPerPx(){ var c=map.getSize().divideBy(2); return map.distance(map.containerPointToLatLng(c), map.containerPointToLatLng(c.add([100,0])))/100; }
function qaStyle(l){ return {color:'#ffe600',opacity:0.65,weight:Math.max(6,Math.min(60,l.qaW/mPerPx())),lineCap:'round',lineJoin:'round',dashArray:null,fill:false}; }
function qaApply(l){ var p=map.getPane('p_'+l.id); if(p) p.style.mixBlendMode=(QA&&l.qaW)?'multiply':''; }
function wpx(w){ if(w==null) return 1.5; return Math.max(0.6,Math.min(6,w*0.6)); }
function dashOf(d){ return d==='dash'?'6 4':d==='dot'?'1 4':d==='dash dot'?'6 3 1 3':d==='markerline'?'2 6':null; }
var _HP={};
function hatchOf(c){ if(_HP[c]) return _HP[c]; var n=9,cv=document.createElement('canvas'); cv.width=cv.height=n; var x=cv.getContext('2d');
  x.strokeStyle=c; x.lineWidth=0.8; x.beginPath(); x.moveTo(0,n); x.lineTo(n,0); x.moveTo(-1,1); x.lineTo(1,-1); x.moveTo(n-1,n+1); x.lineTo(n+1,n-1); x.stroke();
  return (_HP[c]=x.createPattern(cv,'repeat')); }
function styleOf(s){
  if(!s) return {color:'#3388ff',weight:1.5};
  var o={};
  if(s.k==='fill'){ o.fillColor=s.fill||'#000'; o.fillOpacity=s.fill?(s.fo==null?1:s.fo):0; o.fill=!!s.fill && o.fillOpacity>0;
    if(s.w>0&&s.stroke){o.stroke=true;o.color=s.stroke;o.opacity=s.so==null?1:s.so;o.weight=wpx(s.w);} else {o.stroke=false;} }
  else if(s.k==='line'){ o.color=s.stroke||'#333'; o.opacity=s.so==null?1:s.so; o.weight=wpx(s.w); o.fill=false; if(s.dash==='markerline'){o.weight=4;o.lineCap='butt';} }
  else { o.radius=Math.max(2.5,Math.min(9,(s.size||6)*0.45)); o.fillColor=s.fill||'#888'; o.fillOpacity=s.fo==null?1:s.fo; o.color=s.stroke||'#222'; o.weight=1; o.opacity=s.so==null?1:s.so;
    if(o.fillOpacity===0 && o.opacity===0){o.fillOpacity=0;o.opacity=0;} }
  if(s.hatch){ o.fill=true; o.fillColor=hatchOf(s.hatch); o.fillOpacity=1; }
  var d=dashOf(s.dash); if(d) o.dashArray=d;
  return o;
}
function catIndex(l){ if(l._ci) return l._ci; var m={}; (l.cats||[]).forEach(function(c){ m[String(c.v)]=c; }); l._ci=m; return m; }
function featStyle(l,f){
  if(l.cats){ var v=f.properties?f.properties[l.attr]:undefined; var c=catIndex(l)[String(v==null?'':v)] || catIndex(l)['']; if(!c||!c.on) return null; return styleOf(c.s); }
  return styleOf(l.sym);
}
function popupHtml(l,f){
  var p=f.properties||{}, rows='';
  Object.keys(p).forEach(function(k){ var v=p[k]; if(v===null||v===''||k==='fid')return; rows+='<tr><td>'+esc(k)+'</td><td>'+esc(v)+'</td></tr>'; });
  return '<div class="pop"><h4>'+esc(l.name)+'</h4>'+(rows?'<table>'+rows+'</table>':'<span class="muted">אין מאפיינים</span>')+'</div>';
}
var pending={};
window.__V=function(id,gj){ var l=LAYERS[id]; if(!l) return; l.data=gj; var cb=pending[id]; delete pending[id]; if(cb) cb(); };
function loadScript(src,onerr){ var s=document.createElement('script'); s.src=src; s.onerror=onerr; document.body.appendChild(s); }
function buildVector(l,data,rend){
  var pane='p_'+l.id; rend=rend||L.canvas({pane:pane,padding:0.3,tolerance:4});
  var opac=l.op==null?1:l.op;
  var g=L.geoJSON(data||l.data,{
    pane:pane,
    filter:function(f){ return !l.cats || featStyle(l,f)!==null; },
    style:function(f){ var s=(QA&&l.qaW)?qaStyle(l):(featStyle(l,f)||{}); s.renderer=rend; s.pane=pane; if(l.id==='L07'){ s.radius=3; } if(l.sizeBy&&f&&f.properties&&s.radius!=null){ var _w=+f.properties[l.sizeBy]; s.radius=Math.min(22,3.5+Math.sqrt(_w>0?_w:0)/12); } if(opac<1){ if(s.opacity!=null)s.opacity*=opac; if(s.fillOpacity!=null)s.fillOpacity*=opac;} return s; },
    pointToLayer:function(f,ll){ var s=featStyle(l,f)||{}; s.renderer=rend; s.pane=pane; if(l.id==='L07'){ s.radius=3; } if(l.sizeBy&&f.properties){ var _v=+f.properties[l.sizeBy]; s.radius=Math.min(22,3.5+Math.sqrt(_v>0?_v:0)/12); } return L.circleMarker(ll,s); },
    onEachFeature:function(f,lay){
      lay.on('click',function(e){ L.popup({maxWidth:380}).setLatLng(e.latlng).setContent(popupHtml(l,f)).openOn(map); });
      if(l.label && f.properties){ var t=f.properties[l.label.field]; if(t!=null&&t!==''){ lay.bindTooltip(esc(t),{permanent:true,direction:'top',className:'lbl lbl_'+l.id,pane:'tooltipPane',offset:[0,-4]}); } }
    }
  });
  g._rend=rend;
  return g;
}
/* ---- Heavy vectors: level-of-detail packages (data/vlod/Lnn, built by _build/vlod_u.py) ----
   Level 0 (whole layer, simplified below 1 screen pixel, with attributes) loads when the layer is switched on;
   finer levels load only the cells in view, when zoomed in. Look is the same, download is a fraction. */
function decRing(a,q){ var o=new Array(a.length/2),x=0,y=0; for(var i=0,j=0;i<a.length;i+=2,j++){ x+=a[i]; y+=a[i+1]; o[j]=[x/q,y/q]; } return o; }
function decGeom(e,q){
  if(!e) return null; var t=e[0], c=e[1];
  if(t==='L') return {type:'LineString',coordinates:decRing(c,q)};
  if(t==='ML') return {type:'MultiLineString',coordinates:c.map(function(r){return decRing(r,q);})};
  if(t==='P') return {type:'Polygon',coordinates:c.map(function(r){return decRing(r,q);})};
  return {type:'MultiPolygon',coordinates:c.map(function(p){return p.map(function(r){return decRing(r,q);});})};
}
window.__VLL=function(id,d){ var l=LAYERS[id]; if(!l) return; l.lodQ=d.q;
  var fs=d.g.map(function(e,i){ var p={}, v=d.p[i]; d.f.forEach(function(k,j){ p[k]=v[j]; }); return {type:'Feature',properties:p,geometry:decGeom(e,d.q)}; });
  l.data={type:'FeatureCollection',features:fs}; var cb=pending[id]; delete pending[id]; if(cb) cb(); };
window.__VLH=function(id,lv,k,d){ var l=LAYERS[id]; if(!l||!l.lodGot) return; var q=l.lodQ||1e5;
  l.lodGot[lv+'/'+k]=d.i.map(function(fi,j){ var f=l.data.features[fi]; return {type:'Feature',properties:f.properties,geometry:decGeom(d.g[j],q)}; });
  var cbs=l.lodWait[lv+'/'+k]||[]; delete l.lodWait[lv+'/'+k]; cbs.forEach(function(f){ f(); }); };
function lodCell(l,lv,k,cb){
  var key=lv+'/'+k; if(l.lodGot[key]){ cb(); return; }
  if(l.lodWait[key]){ l.lodWait[key].push(cb); return; }
  l.lodWait[key]=[cb]; var v=CFG.vector[l.id].lod.v;
  loadScript('data/vlod/'+l.id+'/'+lv+'/'+k+'.js?v='+v,function(){ delete l.lodWait[key]; });
}
function buildLod(l){
  var lod=CFG.vector[l.id].lod, base=buildVector(l), rend=base._rend, grp=L.featureGroup([base]);
  l.lodGot=l.lodGot||{}; l.lodWait=l.lodWait||{};
  var lvl=[base], has=[{}], cur=0, seq=0;
  function want(){ var z=map.getZoom(), i=0; lod.lv.forEach(function(x,j){ if(z>=x.z) i=j; }); return i; }
  function show(i){ if(cur===i) return; grp.removeLayer(lvl[cur]); grp.addLayer(lvl[i]); cur=i; }
  function upd(){
    if(!grp._map) return; var i=want(), my=++seq;
    if(i===0){ show(0); return; }
    var vb=map.getBounds().pad(0.3), c=lod.lv[i].c, need=Object.keys(c).filter(function(k){ var b=c[k]; return vb.intersects(L.latLngBounds([[b[1],b[0]],[b[3],b[2]]])); });
    var miss=need.filter(function(k){ return !l.lodGot[i+'/'+k]; });
    if(miss.length){ var left=miss.length; miss.forEach(function(k){ lodCell(l,i,k,function(){ if(--left===0 && my===seq) upd(); }); }); return; }
    if(!lvl[i]){ lvl[i]=buildVector(l,{type:'FeatureCollection',features:[]},rend); has[i]={}; }
    need.forEach(function(k){ if(!has[i][k]){ has[i][k]=1; lvl[i].addData(l.lodGot[i+'/'+k]); } });
    show(i);
  }
  grp.on('add',function(){ map.on('moveend',upd); upd(); });
  grp.on('remove',function(){ map.off('moveend',upd); });
  return grp;
}
function buildRaster(l){
  var m=CFG.raster[l.id]; if(!m||!m.file) return null;
  var o={pane:'p_'+l.id,opacity:l.op==null?1:l.op,interactive:false};
  /* tiled pyramid (data/tiles/Lnn/z/x/y.webp): only the tiles in view are loaded, at the current zoom's resolution */
  if(m.tz){ o.bounds=L.latLngBounds(m.bounds).pad(0.002); o.minNativeZoom=m.tz[0]; o.maxNativeZoom=m.tz[1]; o.maxZoom=18; o.noWrap=true; o.keepBuffer=1; o.updateWhenZooming=false;
    return L.tileLayer('data/tiles/'+l.id+'/{z}/{x}/{y}.webp',o); }
  return L.imageOverlay('data/raster/'+m.file,m.bounds,o);
}
function effOn(it){ if(!it.on) return false; var p=it.parent; while(p){ if(!p.on) return false; p=p.parent; } return true; }
function ensureLayer(l,cb){
  if(l.leaf){cb();return;}
  if(l.type==='raster'){ l.leaf=buildRaster(l); cb(); return; }
  if(l.type==='vector'){
    var vm=CFG.vector[l.id]; if(!vm||vm.error){ l.leaf=null; cb(); return; }
    var mk=function(){ return vm.lod?buildLod(l):buildVector(l); };
    if(l.data){ l.leaf=mk(); cb(); return; }
    if(pending[l.id]){ var old=pending[l.id]; pending[l.id]=function(){ old(); cb(); }; return; }
    $('#loading').hidden=false;
    pending[l.id]=function(){ $('#loading').hidden=true; if(!l.leaf) l.leaf=mk(); cb(); };
    loadScript(vm.lod?('data/vlod/'+l.id+'/0.js?v='+vm.lod.v):('data/vector/'+l.id+'.js'),function(){ $('#loading').hidden=true; delete pending[l.id]; alert('לא ניתן לטעון את השכבה'); });
    return;
  }
  cb();
}
function refresh(){
  ORDER.forEach(function(l){
    if(l.isBase) return;
    var want=effOn(l);
    if(want){ ensureLayer(l,function(){ if(effOn(l) && l.leaf && !map.hasLayer(l.leaf)) l.leaf.addTo(map); }); }
    else if(l.leaf && map.hasLayer(l.leaf)) map.removeLayer(l.leaf);
  });
  $$('#tree [data-id]').forEach(function(row){ var it=row._it; row.classList.toggle('dim',!effOn(it)&&it.on); });
  syncProxies();
}
function zoomTo(l){
  var b=null;
  if(l.type==='raster' && CFG.raster[l.id] && CFG.raster[l.id].bounds) b=L.latLngBounds(CFG.raster[l.id].bounds);
  else if(l.type==='vector' && CFG.vector[l.id] && CFG.vector[l.id].bounds){ var x=CFG.vector[l.id].bounds; b=L.latLngBounds([[x[1],x[0]],[x[3],x[2]]]); }
  if(b && b.isValid()) map.fitBounds(b,{maxZoom:15,padding:[20,20]});
}

/* ---------------- layer tree UI ---------------- */
function swatch(l){
  if(l.type==='raster') {
    if(l.ramp){ return '<span class="sw" style="background:linear-gradient(90deg,'+l.ramp.map(function(r){return r[1];}).join(',')+')"></span>'; }
    return '<span class="sw ras"></span>';
  }
  var s=l.sym || (l.cats&&l.cats[0]&&l.cats[0].s);
  if(l.cats) return '<span class="sw" style="background:conic-gradient('+l.cats.slice(0,6).map(function(c){var s=c.s||{};return (s.k==='line'?s.stroke:s.fill)||'#999';}).join(',')+')"></span>';
  if(!s) return '<span class="sw"></span>';
  if(s.k==='line') return '<span class="sw line" style="background:'+s.stroke+'"></span>';
  if(s.k==='marker') return '<span class="sw pt" style="background:'+s.fill+';border:1px solid '+s.stroke+'"></span>';
  var fill=s.fill&&s.fo>0?s.fill:'transparent';
  return '<span class="sw" style="background:'+fill+';opacity:'+(s.fo>0?Math.max(.4,s.fo):1)+';border:2px solid '+(s.stroke||'transparent')+'"></span>';
}
function legendHtml(l){
  var h='';
  if(l.cats){ h+='<div class="leg">'; l.cats.forEach(function(c){ if(!c.on) return; var s=c.s||{}; var col=(s.k==='line'?s.stroke:s.fill)||'#999';
      var cls=s.k==='line'?'sw line':s.k==='marker'?'sw pt':'sw'; h+='<div><span class="'+cls+'" style="background:'+col+'"></span>'+esc(c.l||c.v||'(ללא ערך)')+'</div>'; }); h+='</div>'; }
  if(l.ramp){ h+='<div class="ramp" style="background:linear-gradient(90deg,'+l.ramp.map(function(r){return r[1];}).join(',')+')"></div><div class="ramp-l" style="direction:ltr"><span>'+esc(l.ramp[0][0])+'</span><span>'+esc(l.ramp[l.ramp.length-1][0])+'</span></div>'; }
  if(l.gray){ h+='<div class="ramp" style="background:linear-gradient(90deg,#000,#fff)"></div><div class="ramp-l" style="direction:ltr"><span>'+l.gray.min+'</span><span>'+l.gray.max+'</span></div>'; }
  return h;
}
function layerInfo(l){
  if(l.type==='raster'){ var m=CFG.raster[l.id]; if(!m) return ''; if(m.error) return 'לא הומר'; return 'רסטר · ~'+m.res_m+' מ\' לפיקסל'; }
  if(l.type==='vector'){ var v=CFG.vector[l.id]; if(!v) return ''; if(v.error) return 'לא הומר'; return v.n+' ישויות'+(v.tol?' · הוחלק':''); }
  return '';
}
function metaOf(l){ return META.layers[nk(l.name)]||null; }
function grpPath(l){ var a=[],p=l.parent; while(p){a.unshift(p.g);p=p.parent;} return a.join(' › '); }
function kindText(l){
  if(l.type==='raster') return 'רסטר (תמונה/גריד)';
  if(l.type==='xyz') return 'מפת רקע (אריחים)';
  var g={Point:'נקודות',Line:'קווים',Polygon:'פוליגונים'}[l.geom]||''; return 'וקטור'+(g?' – '+g:'');
}
function techHtml(l){
  var t='<div>סוג: '+esc(kindText(l))+(layerInfo(l)?' · '+esc(layerInfo(l)):'')+'</div>';
  t+='<div>קבוצה במפה: '+esc(grpPath(l))+'</div>';
  if(l.type!=='xyz') t+='<div>קובץ בתיקיית הפרויקט: <bdi class="fp">'+esc(l.src||'')+(l.lyr?' › '+esc(l.lyr):'')+'</bdi></div>';
  if(l.type==='vector'&&CFG.vector[l.id]&&CFG.vector[l.id].tol) t+='<div>באתר: גאומטריה מוחלקת מעט לצורך טעינה מהירה. הקובץ המקורי לא שונה.</div>';
  if(l.type==='raster'&&CFG.raster[l.id]&&CFG.raster[l.id].res_m) t+='<div>באתר: גרסה מוקטנת ברזולוציה של כ-'+esc(CFG.raster[l.id].res_m)+' מ׳ לפיקסל. הקובץ המקורי בתיקיית הפרויקט.</div>';
  return t;
}
function metaHtml(l){
  var m=metaOf(l)||{}, h='<dl class="mdl">';
  MF.forEach(function(f){ if(m[f[0]]) h+='<dt>'+f[1]+'</dt><dd>'+hl(m[f[0]])+'</dd>'; });
  if(!metaOf(l)) h+='<dt>תיאור</dt><dd><span class="todo">אין עדיין תיאור לשכבה זו.</span></dd>';
  h+='<dt>פרטים טכניים</dt><dd class="tech">'+techHtml(l)+'</dd></dl>';
  return h;
}
function openInfo(l){
  $('#vtitle').textContent=l.name; $('#vdl').style.display='none'; $('#vnew').style.display='none';
  var body=$('#vbody'); body.innerHTML='<div class="md info">'+metaHtml(l)+(l.type==='xyz'?'':'<p><button class="btn sm">הצגה במפה</button></p>')+'</div>';
  var b=$('.sm',body); if(b) b.onclick=function(){ $('#vclose').onclick(); showOnMap([l.id]); };
  $('#viewer').hidden=false; $('#viewer').classList.add('narrow');
}
function renderTree(){
  var root=$('#tree'); root.innerHTML='';
  function node(it,parentEl){
    if(it.isGroup){
      var g=document.createElement('div'); g.className='grp'+(it.open?'':' closed');
      var cnt=0; (function c(x){x.c.forEach(function(y){ if(y.isGroup)c(y); else cnt++; });})(it);
      g.innerHTML='<div class="ghead"><span class="caret">▼</span><input type="checkbox"'+(it.on?' checked':'')+'><span class="gname">'+esc(it.g)+'</span> <small class="muted">('+cnt+')</small></div><div class="gbody"></div>';
      var head=$('.ghead',g), cb=$('input',g);
      head.onclick=function(e){ if(e.target===cb) return; g.classList.toggle('closed'); };
      cb.onchange=function(){ it.on=cb.checked; refresh(); };
      it.el=g; it.cb=cb; parentEl.appendChild(g);
      it.c.forEach(function(ch){ node(ch,$('.gbody',g)); });
      return;
    }
    var l=it;
    var row=document.createElement('div'); row.className='lyr'; row.dataset.id=l.id; row._it=l;
    var isBase=l.isBase;
    var dl=(l.type==='vector'&&CFG.vector[l.id]&&!CFG.vector[l.id].error)?'<a href="data/vector/'+l.id+'.geojson" download="'+esc(l.name.replace(/[\\/:*?"<>|]/g,'_'))+'.geojson" title="הורדה כ-GeoJSON">⤓</a>':'';
    row.innerHTML='<input type="checkbox"'+(l.on?' checked':'')+'>'+swatch(l)+'<span class="nm">'+esc(l.name)+(isBase?'':' <small>'+esc(layerInfo(l))+'</small>')+'</span><button class="info-b" title="מידע על השכבה: מה זה, מקור ושיטה">ⓘ</button><span class="acts">'+(isBase?'':'<button class="z" title="התמקדות בשכבה">⌖</button>')+dl+'<button class="x" title="פרטים, שקיפות ומקרא">⋯</button></span>';
    var extra=document.createElement('div'); extra.className='lyr-extra';
    extra.innerHTML=(isBase?'מפת הרקע נבחרת בתפריט "רקע" למעלה.':'שקיפות: <input type="range" min="0" max="100" value="'+Math.round((l.op==null?1:l.op)*100)+'">')+legendHtml(l)+'<div class="path">מקור: '+esc(l.src||'')+(l.lyr?' › '+esc(l.lyr):'')+'</div>';
    var cb=$('input',row);
    cb.onchange=function(){ l.on=cb.checked; if(isBase){ $('#basemap').value=l.on?'osm':'none'; setBase($('#basemap').value); } refresh(); };
    $('.nm',row).onclick=function(){ cb.checked=!cb.checked; cb.onchange(); };
    if(!isBase) $('.z',row).onclick=function(){ if(!l.on){cb.checked=true;cb.onchange();} zoomTo(l); };
    $('.x',row).onclick=function(){ row.classList.toggle('exp'); };
    $('.info-b',row).onclick=function(e){ e.stopPropagation(); openInfo(l); };
    var rng=$('input[type=range]',extra);
    if(rng) rng.oninput=function(){ l.op=rng.value/100; if(l.leaf){ if(l.type==='raster') l.leaf.setOpacity(l.op); else { map.removeLayer(l.leaf); l.leaf=null; refresh(); } } };
    l.el=row; l.cb=cb; parentEl.appendChild(row); parentEl.appendChild(extra);
  }
  CFG.tree.forEach(function(it){ node(it,root); });
}
renderTree();
// basemap default from QGIS
(function(){ var b=ORDER.filter(function(l){return l.isBase;})[0]; var on=b?effOn(b):true; $('#basemap').value=on?'osm':'none'; setBase($('#basemap').value); })();
refresh();

$('#btnAllOff').onclick=function(){ ORDER.forEach(function(l){ if(!l.isBase){ l.on=false; l.cb.checked=false; } }); refresh(); };
$('#btnDefault').onclick=function(){ ORDER.forEach(function(l){ l.on=l.def; l.cb.checked=l.def; }); GROUPS.forEach(function(g){ g.on=g.def; g.cb.checked=g.def; }); refresh(); };
$('#lsearch').oninput=function(){
  var q=this.value.trim().toLowerCase();
  ORDER.forEach(function(l){ var hit=!q || l.name.toLowerCase().indexOf(q)>=0 || (l.src||'').toLowerCase().indexOf(q)>=0; l.el.classList.toggle('hidden',!hit); l.el.nextSibling.classList.toggle('hidden',!hit); });
  PROXIES.forEach(function(x){ var hit=!q || x.l.name.toLowerCase().indexOf(q)>=0 || (x.l.src||'').toLowerCase().indexOf(q)>=0; x.row.classList.toggle('hidden',!hit); });
  $$('.proxygrp').forEach(function(e){ var any=$$('.lyr:not(.hidden)',e).length>0; e.classList.toggle('hidden',!any); if(q&&any) e.classList.remove('closed'); });
  GROUPS.slice().reverse().forEach(function(g){ var any=$$('.lyr:not(.hidden)',g.el).length>0; g.el.classList.toggle('hidden',!any); if(q&&any) g.el.classList.remove('closed'); });
};
/* ---------------- ready-made views per border alternative ---------------- */
var PRESETS = window.__PRESETS || [];
var BYNAME={}; ORDER.forEach(function(l){ BYNAME[nk(l.name)]=l; });
var ARAVA=[[29.45,34.85],[31.6,35.62]];
/* each alternative's group in the layer menu also lists its source maps ("מקורות ושכבות רקע") and the
   other alternatives it is compared with, as shortcuts to the same layers (like the MASTER project) */
var ALTG={}, PROXIES=[];
GROUPS.forEach(function(g){ var m=/^חלופה (\d+) /.exec(g.g); if(m && g.parent && !g.parent.parent) ALTG[m[1]]=g; });
function inside(l,g){ var q=l.parent; while(q){ if(q===g) return true; q=q.parent; } return false; }
function inAnyAlt(l){ for(var k in ALTG){ if(inside(l,ALTG[k])) return true; } return false; }
function setOn(l,on){ l.on=on; l.cb.checked=on; if(on){ var p=l.parent; while(p){ if(!p.on){ p.on=true; p.cb.checked=true; } p=p.parent; } } refresh(); }
function syncProxies(){ (PROXIES||[]).forEach(function(x){ x.cb.checked=!!x.l.on; }); }
function proxyRow(l){
  var row=document.createElement('div'); row.className='lyr proxy'; row.dataset.id=l.id; row._it=l;
  row.title='השכבה נמצאת גם בקבוצה: '+grpPath(l);
  row.innerHTML='<input type="checkbox"'+(l.on?' checked':'')+'>'+swatch(l)+'<span class="nm">'+esc(l.name)+'</span><button class="info-b" title="מידע על השכבה">ⓘ</button><span class="acts"><button class="z" title="התמקדות בשכבה">⌖</button></span>';
  var c=$('input',row);
  c.onchange=function(){ setOn(l,c.checked); };
  $('.nm',row).onclick=function(){ c.checked=!c.checked; c.onchange(); };
  $('.z',row).onclick=function(){ if(!l.on){ c.checked=true; c.onchange(); } zoomTo(l); };
  $('.info-b',row).onclick=function(e){ e.stopPropagation(); openInfo(l); };
  PROXIES.push({l:l,cb:c,row:row}); return row;
}
function proxyGroup(ag,title,layers){
  if(!layers.length) return null;
  var g=document.createElement('div'); g.className='grp proxygrp closed';
  g.innerHTML='<div class="ghead"><span class="caret">▼</span><span class="gname">'+esc(title)+'</span> <small class="muted">('+layers.length+')</small></div><div class="gbody"></div>';
  $('.ghead',g).onclick=function(){ g.classList.toggle('closed'); };
  var gb=$('.gbody',g); layers.forEach(function(l){ gb.appendChild(proxyRow(l)); });
  $('.gbody',ag.el).appendChild(g); return g;
}
PRESETS.forEach(function(p){
  var ag=ALTG[p.k]; if(!ag) return; var src=[], cmp=[];
  p.layers.forEach(function(n){ var l=BYNAME[nk(n.charAt(0)==='-'?n.slice(1):n)]; if(!l || inside(l,ag)) return; (inAnyAlt(l)?cmp:src).push(l); });
  ag.srcEl=proxyGroup(ag,'מקורות ושכבות רקע',src); ag.cmpEl=proxyGroup(ag,'חלופות אחרות להשוואה',cmp);
});
function scrollTreeTo(el){
  var c=el.parentElement; while(c && c!==document.body && !(c.scrollHeight>c.clientHeight && /(auto|scroll)/.test(getComputedStyle(c).overflowY))) c=c.parentElement;
  if(c && c!==document.body) c.scrollTop+=el.getBoundingClientRect().top-c.getBoundingClientRect().top-6;
}
function applyPreset(p){
  // a name starting with '-' is listed in the card but starts switched off
  var want={}, all=[]; p.layers.forEach(function(n){ var off=n.charAt(0)==='-'; var l=BYNAME[nk(off?n.slice(1):n)]; if(l){ all.push(l); if(!off) want[l.id]=l; } });
  ORDER.forEach(function(l){ if(l.isBase) return; l.on=!!want[l.id]; l.cb.checked=l.on; });
  // menu: collapse everything, then open only this alternative's group (with its sources)
  GROUPS.forEach(function(g){ g.on=true; g.cb.checked=true; g.el.classList.add('closed'); });
  $$('.proxygrp').forEach(function(e){ e.classList.add('closed'); });
  var ag=ALTG[p.k], top=ag||(ALTG['1']&&ALTG['1'].parent);
  for(var q=ag||top; q; q=q.parent) q.el.classList.remove('closed');
  if(ag){
    if(ag.srcEl) ag.srcEl.classList.remove('closed');
    all.forEach(function(l){ if(inside(l,ag)){ for(var q=l.parent; q && q!==ag; q=q.parent) q.el.classList.remove('closed'); } });
  }
  if(top) setTimeout(function(){ scrollTreeTo((ag||top).el); },0);
  var bk=p.base||'osm'; if($('#basemap').value!==bk){ $('#basemap').value=bk; setBase(bk); }
  refresh(); map.fitBounds(ARAVA);
  $$('#altbar button').forEach(function(b){ b.classList.toggle('on',b.dataset.k===p.k); });
  var card=$('#altcard');
  card.innerHTML='<button class="close" title="סגירה">✕</button><div class="ct">'+(p.k==='all'?'':'חלופה '+esc(p.k)+': ')+esc(p.t)+'</div><div class="cd">'+esc(p.d)+'</div><div class="cl">'+
    all.map(function(l){ return '<div class="ci" data-id="'+l.id+'"><input type="checkbox" title="הצגה/הסתרה"'+(l.on?' checked':'')+'>'+swatch(l)+'<span class="cn">'+esc(l.name)+'</span><button class="info-b" title="מידע על השכבה">ⓘ</button></div>'; }).join('')+'</div>';
  card.hidden=false;
  $('.close',card).onclick=function(){ card.hidden=true; };
  $$('.ci',card).forEach(function(r){ var l=LAYERS[r.dataset.id], c=$('input',r); $('.info-b',r).onclick=function(){ openInfo(l); }; c.onchange=function(){ l.on=c.checked; l.cb.checked=c.checked; refresh(); }; $('.cn',r).onclick=function(){ c.checked=!c.checked; c.onchange(); }; });
  $('.cl',card).insertAdjacentHTML('afterend','<div class="muted ch">אפשר לסמן או לבטל כל שכבה ברשימה.</div>');
  try{ history.replaceState(null,'','#alt'+p.k); }catch(e){}
}
(function(){
  if(!PRESETS.length) return;
  var bar=document.createElement('div'); bar.id='altbar'; bar.className='altbar';
  bar.innerHTML='<span class="al">הצגת חלופה:</span>'+PRESETS.map(function(p){ return '<button data-k="'+esc(p.k)+'" title="'+esc(p.t)+'">'+(p.k==='all'?'כל החלופות':esc(p.k))+'</button>'; }).join('');
  bar.insertAdjacentHTML('beforeend','<button id="qaBtn" class="qa" title="קווים שנקלטו ממפה (חלופות 1, 2, 3, 7) יוצגו כמרקר צהוב חצי שקוף, כך שהסימבול במפת המקור נשאר גלוי מתחתיו – לבקרת הקליטה">🖍 מרקר לבקרת קליטה</button>');
  var card=document.createElement('div'); card.id='altcard'; card.className='altcard'; card.hidden=true;
  var host=$('#tab-map'); host.appendChild(bar); host.appendChild(card);
  L.DomEvent.disableClickPropagation(bar); L.DomEvent.disableClickPropagation(card); L.DomEvent.disableScrollPropagation(card);
  $$('button[data-k]',bar).forEach(function(b){ b.onclick=function(){ var p=PRESETS.filter(function(x){return x.k===b.dataset.k;})[0]; if(p) applyPreset(p); }; });
  $('#qaBtn').onclick=function(){ setQA(!QA); };
  var m=/^#alt(\w+)$/.exec(location.hash||''); var p0=m && PRESETS.filter(function(x){return x.k===m[1];})[0];
  applyPreset(p0 || PRESETS.filter(function(x){return x.k==='all';})[0] || PRESETS[0]);
})();
function sideLabel(){ $('#sideToggle').textContent=$('#side').classList.contains('hide')?'☰ שכבות':'✕ סגירת שכבות'; }
$('#sideToggle').onclick=function(){ $('#side').classList.toggle('hide'); sideLabel(); setTimeout(function(){map.invalidateSize();},50); };
if(window.innerWidth<800) $('#side').classList.add('hide');
sideLabel();

function showOnMap(ids){
  showTab('map');
  ids.forEach(function(id){ var l=LAYERS[id]; if(!l) return; l.on=true; l.cb.checked=true; var p=l.parent; while(p){ p.on=true; p.cb.checked=true; p.el.classList.remove('closed'); p=p.parent; } });
  refresh(); var l=LAYERS[ids[0]]; if(l){ zoomTo(l); l.el.scrollIntoView({block:'center'}); l.el.style.background='#fff3c4'; setTimeout(function(){l.el.style.background='';},2000); }
}

/* ---------------- viewer ---------------- */
function openViewer(f,url,kind){
  $('#vtitle').textContent=f.name; var body=$('#vbody'); body.innerHTML=''; $('#vdl').style.display=''; $('#vnew').style.display=''; $('#viewer').classList.remove('narrow');
  $('#vdl').href=url; $('#vdl').setAttribute('download',f.name); $('#vnew').href=url;
  var ext=(f.name.split('.').pop()||'').toLowerCase();
  if(kind==='pdf'){ body.innerHTML='<iframe src="'+url+'"></iframe>'; }
  else if(kind==='image'){ var d=imgDesc(f); body.innerHTML=(d?'<div class="imgdesc">'+esc(d)+'</div>':'')+'<img src="'+url+'" alt="">'; }
  else if(kind==='text'){
    body.innerHTML='<pre>טוען…</pre>';
    fetch(url).then(function(r){return r.text();}).then(function(t){
      if(ext==='csv'){ var rows=t.split(/\r?\n/).filter(Boolean).slice(0,1500).map(function(r){return r.split(',');});
        var h='<table class="csv"><thead><tr>'+rows[0].map(function(c){return '<th>'+esc(c)+'</th>';}).join('')+'</tr></thead><tbody>';
        rows.slice(1).forEach(function(r){ h+='<tr>'+r.map(function(c){return '<td>'+esc(c)+'</td>';}).join('')+'</tr>'; }); body.innerHTML=h+'</tbody></table>'; }
      else if(ext==='md'){ body.innerHTML='<div class="md">'+mdToHtml(t)+'</div>'; }
      else body.innerHTML='<pre>'+esc(t)+'</pre>';
    }).catch(function(){ body.innerHTML='<iframe src="'+url+'"></iframe>'; });
  }
  $('#viewer').hidden=false;
}
$('#vclose').onclick=function(){ $('#viewer').hidden=true; $('#vbody').innerHTML=''; };
$('#viewer').onclick=function(e){ if(e.target.id==='viewer') $('#vclose').onclick(); };
document.addEventListener('keydown',function(e){ if(e.key==='Escape' && !$('#viewer').hidden) $('#vclose').onclick(); });
function mdToHtml(t){
  var lines=t.split(/\r?\n/), out='', inT=false, inL=false;
  function inl(s){ return esc(s).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/`(.+?)`/g,'<code>$1</code>'); }
  lines.forEach(function(ln){
    if(/^\|/.test(ln)){ if(/^\|[\s\-:|]+\|$/.test(ln)) return; if(!inT){out+='<table class="csv" style="direction:rtl">';inT=true;} out+='<tr>'+ln.replace(/^\||\|$/g,'').split('|').map(function(c){return '<td>'+inl(c.trim())+'</td>';}).join('')+'</tr>'; return; }
    if(inT){out+='</table>';inT=false;}
    if(/^\s*[-*] /.test(ln)){ if(!inL){out+='<ul>';inL=true;} out+='<li>'+inl(ln.replace(/^\s*[-*] /,''))+'</li>'; return; }
    if(inL){out+='</ul>';inL=false;}
    var m=ln.match(/^(#{1,4}) (.*)/); if(m){ out+='<h'+(m[1].length+1)+'>'+inl(m[2])+'</h'+(m[1].length+1)+'>'; return; }
    if(ln.trim()) out+='<p>'+inl(ln)+'</p>';
  });
  if(inT)out+='</table>'; if(inL)out+='</ul>'; return out;
}

function imgDesc(f){ if(!f||f.dir==null) return ''; return META.images[(f.dir?f.dir+'/':'')+f.name]||''; }
/* ---------------- files ---------------- */
var ALLF=[];
(function walk(n,path){ n.path=path; n.files.forEach(function(f){ f.dir=path; ALLF.push(f); }); n.dirs.forEach(function(d){ d.parentNode=n; walk(d,path?path+'/'+d.name:d.name); }); })(FILES,'');
function icon(f){ var e=(f.name.split('.').pop()||'').toLowerCase();
  if(f.kind==='gdb')return '🗄️'; if(e==='pdf')return '📕'; if(['png','jpg','jpeg','gif','webp'].indexOf(e)>=0)return '🖼️'; if(['tif','tiff','img','hgt','vrt'].indexOf(e)>=0)return '🗺️';
  if(['shp','gpkg','geojson','zip','kml','kmz'].indexOf(e)>=0)return '📐'; if(['qgz','qgs'].indexOf(e)>=0)return '🧭'; if(['docx','doc'].indexOf(e)>=0)return '📘'; if(['csv','xlsx'].indexOf(e)>=0)return '📊'; return '📄'; }
function fileActions(f){
  var a='';
  if(f.view && f.view!=='download') a+='<button class="btn v">צפייה</button>';
  if(f.url) a+='<a class="btn" href="'+enc(f.url)+'" download>הורדה</a>';
  if(f.nopub) a+='<span class="muted" title="קובץ זה נמצא בעותק המקומי של הפרויקט בלבד">לא מפורסם באתר</span>';
  if(f.layers){
    a+='<button class="btn m">הצגה במפה</button><button class="btn i" title="מידע על השכבה">ⓘ מידע</button>';
    f.layers.forEach(function(id){ var l=LAYERS[id]; if(l&&l.type==='raster'&&CFG.raster[id]&&CFG.raster[id].file&&!f._pv){ f._pv=id; a+='<button class="btn p">תצוגה מקדימה</button>'; } });
    var vec=f.layers.filter(function(id){return LAYERS[id]&&LAYERS[id].type==='vector'&&CFG.vector[id]&&!CFG.vector[id].error;});
    if(vec.length===1) a+='<a class="btn" href="data/vector/'+vec[0]+'.geojson" download="'+esc(f.name)+'.geojson">GeoJSON</a>';
  }
  return a;
}
var curDir=FILES, fq='';
function renderFTree(){
  var el=$('#ftree'); el.innerHTML='';
  function add(n,parent,depth){
    var d=document.createElement('div'); d.className='fd'+(n===curDir?' sel':''); d.innerHTML=(depth? '📁 ':'🏠 ')+'<bdi>'+esc(depth?n.name:'תיקיית הפרויקט')+'</bdi>';
    d.onclick=function(){ curDir=n; fq=''; $('#fsearch').value=''; renderFiles(); };
    parent.appendChild(d);
    if(n.dirs.length && (depth<1 || isAnc(n,curDir))){ var s=document.createElement('div'); s.className='sub'; parent.appendChild(s); n.dirs.forEach(function(c){ add(c,s,depth+1); }); }
  }
  add(FILES,el,0);
}
function isAnc(a,b){ while(b){ if(a===b) return true; b=b.parentNode; } return false; }
function dirSize(n){ if(n._sz!=null) return n._sz; var s=0; n.files.forEach(function(f){s+=f.size||0;}); n.dirs.forEach(function(d){s+=dirSize(d);}); n._sz=s; return s; }
function dirCount(n){ var c=n.files.filter(function(f){return !f.aux;}).length; n.dirs.forEach(function(d){c+=dirCount(d);}); return c; }
function renderFiles(){
  renderFTree();
  var aux=$('#showAux').checked, tb=$('#flist'); tb.innerHTML='';
  var fd=META.folders[curDir.path]; $('#fdesc').innerHTML=(!fq&&fd)?'<b>על התיקייה:</b> '+esc(fd):''; $('#fdesc').hidden=!(!fq&&fd);
  var cr=$('#crumbs'); cr.innerHTML='';
  var chain=[]; var x=curDir; while(x){chain.unshift(x); x=x.parentNode;}
  chain.forEach(function(n,i){ var s=document.createElement('span'); s.innerHTML='<bdi>'+esc(i?n.name:'תיקיית הפרויקט')+'</bdi>'; s.onclick=function(){curDir=n;fq='';$('#fsearch').value='';renderFiles();}; cr.appendChild(s); if(i<chain.length-1) cr.appendChild(document.createTextNode(' › ')); });
  var list;
  if(fq){ cr.innerHTML='תוצאות חיפוש: "'+esc(fq)+'"'; list=ALLF.filter(function(f){ return (aux||!f.aux) && (f.name.toLowerCase().indexOf(fq)>=0 || f.dir.toLowerCase().indexOf(fq)>=0); }).slice(0,500); }
  else {
    curDir.dirs.forEach(function(d){
      var tr=document.createElement('tr'); var dd=META.folders[d.path]; tr.innerHTML='<td class="nm dir"><span class="ico">📁</span>'+esc(d.name)+(dd?'<div class="path ddesc">'+esc(dd)+'</div>':'')+'</td><td class="sz">'+fmtSize(dirSize(d))+'</td><td class="dt">'+dirCount(d)+' קבצים</td><td></td>';
      tr.onclick=function(){curDir=d;renderFiles();}; tb.appendChild(tr);
    });
    list=curDir.files.filter(function(f){return aux||!f.aux;});
  }
  list.forEach(function(f){
    var tr=document.createElement('tr'); if(f.aux) tr.className='aux';
    tr.innerHTML='<td class="nm"><span class="ico">'+icon(f)+'</span>'+esc(f.name)+(fq?'<div class="path">'+esc(f.dir||'/')+'</div>':'')+'</td><td class="sz">'+fmtSize(f.size)+'</td><td class="dt">'+fmtDate(f.mtime)+'</td><td class="acts2">'+fileActions(f)+'</td>';
    var v=$('.v',tr); if(v) v.onclick=function(){ openViewer(f,enc(f.url),f.view); };
    var m=$('.m',tr); if(m) m.onclick=function(){ showOnMap(f.layers); };
    var ib=$('.i',tr); if(ib) ib.onclick=function(){ var L0=LAYERS[f.layers[0]]; if(L0) openInfo(L0); };
    var p=$('.p',tr); if(p) p.onclick=function(){ var m=CFG.raster[f._pv]; openViewer(f,m.pv?'data/preview/'+m.pv:'data/raster/'+m.file,'image'); };
    tb.appendChild(tr);
  });
  var hiddenAux=(fq?0:curDir.files.filter(function(f){return f.aux;}).length);
  $('#fnote').textContent=(hiddenAux&&!aux?hiddenAux+' קבצי עזר מוסתרים (כמו ‎.aux.xml, ‎.shx, ‎.dbf). ':'')+'קבצים בלי כפתור "צפייה" זמינים בתיקיית הפרויקט המקורית; שכבות GIS ניתנות לצפייה דרך "הצגה במפה". תיקיית הארכיון (99_Archive) לא נכללת.';
}
function initFiles(){
  renderFiles();
  $('#showAux').onchange=renderFiles;
  var tmr; $('#fsearch').oninput=function(){ var v=this.value; clearTimeout(tmr); tmr=setTimeout(function(){ fq=v.trim().toLowerCase(); renderFiles(); },200); };
}

/* ---------------- docs & gallery ---------------- */
var STORY=window.__STORY||null, HIDE=((STORY&&STORY.hide)||[]).map(function(r){ return new RegExp(r); });
function storyFig(it){
  var fig=document.createElement('figure'); fig.className='sfig';
  fig.innerHTML='<img loading="lazy" src="'+enc(it.img)+'" alt="'+esc(it.cap)+'"><figcaption>'+esc(it.cap)+'</figcaption>';
  fig.onclick=function(){ var nm=it.img.split('/').pop(); openViewer({name:nm},enc(it.img),'image'); $('#vtitle').textContent=it.cap.length>90?it.cap.slice(0,88)+'…':it.cap; $('#vbody').insertAdjacentHTML('afterbegin','<div class="imgdesc">'+esc(it.cap)+'</div>'); };
  return fig;
}
function storyFigs(items){ var g=document.createElement('div'); g.className='sfigs'; items.forEach(function(it){ g.appendChild(storyFig(it)); }); return g; }
function initStory(){
  var host=$('#story'); if(!host||!STORY) return; host.innerHTML='';
  var f=STORY.findings, box=document.createElement('section'); box.className='sfind';
  box.innerHTML='<h2>'+esc(f.t)+'</h2>'+f.p.map(function(t){return '<p>'+esc(t)+'</p>';}).join('')+'<ul>'+f.b.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul><p class="muted">'+esc(f.note)+'</p>';
  var toc=document.createElement('nav'); toc.className='stoc'; toc.innerHTML=STORY.chapters.map(function(c){ return '<a href="#" data-c="'+c.id+'">'+esc(c.t)+'</a>'; }).join('');
  box.appendChild(toc); host.appendChild(box);
  STORY.chapters.forEach(function(c){
    var sec=document.createElement('section'); sec.className='schap'; sec.id='ch_'+c.id;
    sec.innerHTML='<h2>'+esc(c.t)+'</h2>'+c.p.map(function(t){return '<p>'+esc(t)+'</p>';}).join('');
    if(c.secs){ sec.insertAdjacentHTML('beforeend','<div class="stabw"><table class="stab"><thead><tr><th>קטע</th><th>שם</th><th>מקומות</th><th>ק"מ מים המלח</th><th>מה מאפיין אותו</th></tr></thead><tbody>'+c.secs.map(function(r){ return '<tr><td class="sk">'+esc(r[0])+'</td><td>'+esc(r[1])+'</td><td>'+esc(r[2])+'</td><td><bdi>'+esc(r[3])+'</bdi></td><td>'+esc(r[4])+'</td></tr>'; }).join('')+'</tbody></table></div>'); }
    if(c.items) sec.appendChild(storyFigs(c.items));
    if(c.alts) c.alts.forEach(function(a){
      var d=document.createElement('div'); d.className='salt';
      d.innerHTML='<div class="sah"><span class="san">'+esc(a.k)+'</span><span class="sat">'+esc(a.t)+'</span><button class="btn sm">הצגה במפה</button></div><div class="sad"><b>העיקרון:</b> '+esc(a.principle)+' <b>המקור:</b> '+esc(a.source)+'</div>';
      $('.btn',d).onclick=function(){ var p=PRESETS.filter(function(x){return x.k===a.k;})[0]; showTab('map'); if(p) applyPreset(p); };
      d.appendChild(storyFigs(a.items)); sec.appendChild(d);
    });
    if(c.b) sec.insertAdjacentHTML('beforeend','<h3>תובנות</h3><ul class="sins">'+c.b.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>');
    host.appendChild(sec);
  });
  $$('a',toc).forEach(function(a){ a.onclick=function(e){ e.preventDefault(); var t=$('#ch_'+a.dataset.c); if(t) t.scrollIntoView({behavior:'smooth',block:'start'}); }; });
}
function initDocs(){
  initStory();
  var docs=ALLF.filter(function(f){ return (f.view==='pdf') || (f.view==='download' && /\.docx$/i.test(f.name)); });
  // group pdf+docx with same base name
  var by={}; docs.forEach(function(f){ var k=f.dir+'/'+f.name.replace(/\.(pdf|docx)$/i,''); (by[k]=by[k]||[]).push(f); });
  var keys=Object.keys(by).sort(function(a,b){ var A=/before_David/.test(a), B=/before_David/.test(b); if(A!==B) return A?1:-1; var ma=Math.max.apply(null,by[a].map(function(f){return f.mtime||0;})), mb=Math.max.apply(null,by[b].map(function(f){return f.mtime||0;})); return mb-ma; });
  var el=$('#docList'); el.innerHTML=''; $('#docWrap').hidden=!docs.length;
  keys.forEach(function(k){
    var fs=by[k], pdf=fs.filter(function(f){return f.view==='pdf';})[0], doc=fs.filter(function(f){return /\.docx$/i.test(f.name);})[0], f0=pdf||doc;
    var old=/before_David/.test(k);
    var c=document.createElement('div'); c.className='card';
    c.innerHTML='<div class="ttl">'+esc(f0.name.replace(/\.(pdf|docx)$/i,'').replace(/_/g,' '))+'</div><div class="meta">'+esc(f0.dir)+' · '+fmtDate(f0.mtime)+(old?' · גרסה קודמת (לפני עדכון הגופן)':'')+'</div><div class="row">'+
      (pdf?'<button class="btn v">קריאה (PDF)</button><a class="btn" href="'+enc(pdf.url)+'" download>הורדת PDF</a>':'')+(doc?'<a class="btn" href="'+enc(doc.url)+'" download>הורדת Word</a>':'')+'</div>';
    if(pdf) $('.v',c).onclick=function(){ openViewer(pdf,enc(pdf.url),'pdf'); };
    el.appendChild(c);
  });
  var seen={}, imgs=ALLF.filter(function(f){ if(f.view!=='image') return false; var k=f.name.replace(/['_]/g,'')+'|'+f.size; if(seen[k]) return false; seen[k]=1; if(HIDE.some(function(r){ return r.test(f.url||''); })) return false; return !/_grid_check|_work/.test(f.dir); });
  var groups={}; imgs.forEach(function(f){ var g=f.dir.split('/').slice(0,2).join(' / ')||'ראשי'; (groups[g]=groups[g]||[]).push(f); });
  var gal=$('#gallery'); gal.innerHTML='';
  Object.keys(groups).sort(function(a,b){ var A=a.indexOf('06_')===0, B=b.indexOf('06_')===0; if(A!==B) return A?-1:1; return a<b?-1:1; }).forEach(function(g){
    var h=document.createElement('h3'); h.textContent=g+' ('+groups[g].length+')'; h.style.gridColumn='1/-1'; h.style.margin='14px 0 0'; gal.appendChild(h);
    groups[g].forEach(function(f){ var fig=document.createElement('figure'); var d=imgDesc(f); fig.innerHTML='<img loading="lazy" src="'+enc(f.url)+'" alt=""><figcaption>'+esc(f.name)+(d?'<span class="cap">'+esc(d)+'</span>':'')+'<small>'+esc(f.dir)+'</small></figcaption>'; fig.onclick=function(){ openViewer(f,enc(f.url),'image'); }; gal.appendChild(fig); });
  });
}

/* ---------------- catalog ---------------- */
function initCatalog(){
  var el=$('#catList'); el.innerHTML='';
  var n=0, todo=0;
  function grp(g,depth,parent){
    var sec=document.createElement('section'); sec.className='cgrp d'+depth;
    sec.innerHTML='<h'+(depth+2)+'>'+esc(g.g)+'</h'+(depth+2)+'>'; parent.appendChild(sec);
    g.c.forEach(function(it){
      if(it.isGroup) return grp(it,depth+1,sec);
      var l=it, m=metaOf(l); n++; if(!m||/להשלמה|לא מתועד/.test(m.source||'')) todo++;
      var c=document.createElement('article'); c.className='ccard'; c.dataset.q=(l.name+' '+JSON.stringify(m||{})+' '+(l.src||'')).toLowerCase();
      c.innerHTML='<div class="chead"><span class="ctitle">'+swatch(l)+esc(l.name)+'</span>'+(l.type==='xyz'?'':'<button class="btn sm">הצגה במפה</button>')+'</div>'+metaHtml(l);
      var b=$('.sm',c); if(b) b.onclick=function(){ showOnMap([l.id]); };
      sec.appendChild(c);
    });
  }
  CFG.tree.forEach(function(g){ if(g.isGroup) grp(g,0,el); });
  var fs=document.createElement('section'); fs.className='cgrp d0 folders'; fs.innerHTML='<h2>תיקיות הפרויקט</h2>';
  var t='<table class="ftab"><tbody>'; Object.keys(META.folders).sort().forEach(function(p){ t+='<tr><td><bdi>'+esc(p||'(תיקייה ראשית)')+'</bdi></td><td>'+esc(META.folders[p])+'</td></tr>'; }); fs.innerHTML+=t+'</tbody></table>'; el.appendChild(fs);
  $('#catCount').textContent=n+' שכבות. ב-'+todo+' מהן המקור עדיין מסומן "להשלמה".';
  $('#csearch').oninput=function(){ var q=this.value.trim().toLowerCase();
    $$('.ccard',el).forEach(function(c){ c.classList.toggle('hidden', !!q && c.dataset.q.indexOf(q)<0); });
    $$('.cgrp',el).forEach(function(s){ if(s.classList.contains('folders')) return; s.classList.toggle('hidden', !!q && !s.querySelector('.ccard:not(.hidden)')); }); };
  $('#cprint').onclick=function(){ window.print(); };
}

/* ---------------- literature ---------------- */
function initLit(){
  var L=window.__LIT||{intro:'',items:[]};
  $('#litIntro').textContent=L.intro||'';
  var items=(L.items||[]).slice().sort(function(a,b){return (a.authors||'').localeCompare(b.authors||'')||(a.year-b.year);});
  function draw(q){
    q=(q||'').trim().toLowerCase();
    var sh=items.filter(function(it){ return !q || [it.authors,it.title,it.container,it.summary,(it.tags||[]).join(' ')].join(' ').toLowerCase().indexOf(q)>=0; });
    $('#litCount').textContent=sh.length+' מתוך '+items.length;
    $('#litList').innerHTML=sh.map(function(it){
      return '<div class="card lit" id="lit-'+esc(it.id)+'">'+
        '<div class="cite" dir="ltr">'+esc(it.authors)+' ('+esc(String(it.year))+'). <b>'+esc(it.title)+'</b>. '+esc(it.container||'')+'.</div>'+
        (it.tags&&it.tags.length?'<div class="tags">'+it.tags.map(function(t){return '<span class="tag">'+esc(t)+'</span>';}).join('')+'</div>':'')+
        '<p class="prose">'+esc(it.summary||'')+'</p>'+
        '<div class="row">'+(it.url?'<a class="btn" href="'+esc(it.url)+'" target="_blank" rel="noopener">למקור (גישה חופשית)</a>':'')+
        (it.license?'<span class="meta">רישיון: '+esc(it.license)+'</span>':'')+'</div></div>';
    }).join('');
  }
  $('#litSearch').oninput=function(){draw(this.value);}; draw('');
}

/* about info */
(function(){ var nV=ORDER.filter(function(l){return l.type==='vector';}).length, nR=ORDER.filter(function(l){return l.type==='raster';}).length;
  $('#buildInfo').textContent='בנוי מתוך Israel_Jordan_Arava_MASTER.qgz: '+nV+' שכבות וקטוריות, '+nR+' שכבות רסטר, '+ALLF.length+' קבצים בעץ התיקיות. עודכן: '+(CFG.built||'')+'.'; })();

var h=HASH0.replace('#',''); if(/^alt/.test(h)) h='map'; showTab(['map','docs','files','catalog','lit','about'].indexOf(h)>=0?h:'map');
function setQA(on){
  QA=on; var b=$('#qaBtn'); if(b) b.classList.toggle('on',QA);
  ORDER.forEach(function(l){ if(!l.qaW) return; qaApply(l); if(l.leaf){ if(map.hasLayer(l.leaf)) map.removeLayer(l.leaf); l.leaf=null; } });
  refresh();
}
map.on('zoomend',function(){ if(!QA) return; ORDER.forEach(function(l){ if(l.qaW && l.leaf && l.leaf.setStyle) l.leaf.setStyle(function(){ return qaStyle(l); }); }); });
})();
