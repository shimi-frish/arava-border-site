# Adds the British "South Levant 1:100,000" sheets (P.D.R. 1522, 1943-1946) to MASTER group 3.4.2 > British,
# in a new sub-group. Re-runnable (removes earlier copies first).  usage: python3 add_south_levant_to_master.py <ROOT>
import zipfile, os, sys, copy, shutil, datetime, uuid
from lxml import etree
ROOT=sys.argv[1]; M=os.path.join(ROOT,'Israel_Jordan_Arava_MASTER.qgz')
shutil.copy2(M,os.path.join(ROOT,'99_Archive','qgz_backups',f'Israel_Jordan_Arava_MASTER_BEFORE_south_levant_{datetime.datetime.now():%Y-%m-%d_%H%M}.qgz'))
D='./05_Historical_Maps/B_Topographic_Thematic_Maps/British/South_Levant_100k_1943-1946/georef/'
CR=' PhD research of Shimon Frish, Technion (supervisors Prof. Maxim Shoshany, Prof. Aviad Shapira). All rights reserved.'
SRC=(' Source: National Library of Israel, Eran Laor Cartographic Collection, call no. "Jordan 5" ([Jordan] 1:100,000, South Levant series,'
     ' NLI system no. 990023676730205171). Series: South Levant 1:100,000, P.D.R. 1522 (index map May 1944), Palestine Grid, first edition.')
GEO=(' Georeferenced automatically on {n} intersections of the printed 1-km Palestine Grid (EPSG:28191; northings below 0 are labelled +1000 km on the sheet),'
     ' thin-plate spline, hold-out RMS {h} m; reprojected to ITM (EPSG:2039), 10 m pixels, clipped to the sheet neatline.')
GRP='South Levant 1:100,000 – סדרה בריטית לעבר הירדן (1943–1946)'
L=[ # file, name, abstract, n, holdout
 ('SL100k_NI36-X2_Yarmouk_1944_ITM.tif','South Levant 1:100,000 – גיליון ירמוך N.I.36 X.2 (1944)',
  "Sheet N.I.36 X.2 YARMOUK (P.D.R. 1522/3974), 'Restricted'. Drawn by Survey Branch, H.Q. Ninth Army; reproduced by Survey of Palestine, Jan. 1944; compiled from the 1:50,000 South Levant series dated 1943. Covers the Yarmouk gorge, Golan/Hauran edge (35°41'-36°00'E, 32°40'-33°00'N)."),
 ('SL100k_NH36-L1_Ein_Hasb_1945_ITM.tif','South Levant 1:100,000 – גיליון עין חצב N.H.36 L.1 (1945)',
  "Sheet N.H.36 L.1 'EIN HASB (M.D.R. 1522/3962). Surveyed, drawn and reproduced by 512 Field Survey Coy., R.E., Aug. 1945; photo-topo survey at 1:30,000 from air photos April 1943 and 1:100,000 topographic survey by Mobile Echelon 512 Fd. Survey Coy.; names supplied by Survey of Palestine and Dept. of Lands and Survey, Trans-Jordan, May 1945. Shows the Palestine - Trans-Jordan international boundary along Wadi el Jeib (35°00'-35°30'E, 30°40'-30°57'N)."),
 ('SL100k_NH36-L3_Ein_el_Weiba_1946_ITM.tif',"South Levant 1:100,000 – גיליון עין אל-וייבה N.H.36 L.3 (1946, הדפסה ישראלית 1950)",
  "Sheet N.H.36 L.3 'EIN EL WEIBA. Surveyed, drawn and reproduced by 512 Field Survey Coy., R.E., Oct. 1946; photo-topo survey at 1:30,000 April 1943 and 1:100,000 topographic survey by Mobile Echelon 512 Fd. Survey Coy. 1943. This copy is an Israeli reprint: stamp 'שמור' and note 'הודפס ע\"י מחלקת המדידות - ישראל, אדר תש\"י - מרץ 1950'. Shows the international boundary along Wadi el Jeib / Wadi Araba (35°00'-35°30'E, 30°20'-30°40'N)."),
 ('SL100k_NH36-L5_Gharandal_1944_ITM.tif','South Levant 1:100,000 – גיליון ע\'רנדל N.H.36 L.5 (1944)',
  "Sheet N.H.36 L.5 GHARANDAL (P.D.R. 1522/3964). Compiled and drawn by Mobile Echelon, 512 Field Survey Coy., R.E.; reproduced by Survey of Palestine, Oct. 1944. Reliability: A = surveyed at 1:100,000 from air photos with ground control, 1944; B = plane-table survey at 1:100,000, 1943. The boundary in Wadi Araba is labelled 'UNDEMARCATED' (35°00'-35°30'E, 30°00'-30°20'N)."),
 ('SL100k_NH36-R1_Quweira_1944_ITM.tif','South Levant 1:100,000 – גיליון קווירה N.H.36 R.1 (1944)',
  "Sheet N.H.36 R.1 QUWEIRA (P.D.R. 1522/3965). Surveyed and compiled from air photographs (1943) by Mobile Echelon, 512 Field Survey Coy., R.E., 1943; drawn by 12 Polish Corps Field Survey Coy., 1944; reproduced and printed by Survey of Palestine, 1944. Boundary in Wadi Araba labelled 'UNDEMARCATED' (35°00'-35°30'E, 29°40'-30°00'N)."),
 ('SL100k_NH36-R3_Aqaba_1944_ITM.tif','South Levant 1:100,000 – גיליון עקבה N.H.36 R.3 (1944)',
  "Sheet N.H.36 R.3 'AQABA (P.D.R. 1522/3966). Surveyed and compiled by Mobile Echelon, 512 Field Survey Coy., R.E., 1943; drawn by 12 Polish Corps Field Survey Coy., 1944; reproduced by Survey of Palestine, Nov. 1944. Reliability: a = surveyed from air photographs 1943; b = adjustment of Trans-Jordan - Nejd boundary map. Aqaba, the Gulf head and the Trans-Jordan - Saudi Arabia boundary (35°00'-35°30'E, 29°20'-29°40'N)."),
]
STAT={'SL100k_NH36-R3_Aqaba_1944_ITM.tif':(1171,14),'SL100k_NH36-R1_Quweira_1944_ITM.tif':(1588,13),'SL100k_NH36-L5_Gharandal_1944_ITM.tif':(1579,11),
      'SL100k_NH36-L3_Ein_el_Weiba_1946_ITM.tif':(1503,12),'SL100k_NH36-L1_Ein_Hasb_1945_ITM.tif':(1241,12),'SL100k_NI36-X2_Yarmouk_1944_ITM.tif':(795,15)}
BOUNDS={"SL100k_NH36-R3_Aqaba_1944_ITM.tif": [[199720.0, 360710.0, 248310.0, 397700.0], [35.00057, 29.33329, 35.50249, 29.66733]], "SL100k_NH36-R1_Quweira_1944_ITM.tif": [[199720.0, 397710.0, 248110.0, 434700.0], [34.99989, 29.66709, 35.50141, 30.00111]], "SL100k_NH36-L5_Gharandal_1944_ITM.tif": [[199710.0, 434710.0, 248100.0, 471700.0], [34.9991, 30.00087, 35.50231, 30.33488]], "SL100k_NH36-L3_Ein_el_Weiba_1946_ITM.tif": [[199910.0, 471510.0, 247900.0, 508500.0], [35.00048, 30.33283, 35.50123, 30.66682]], "SL100k_NH36-L1_Ein_Hasb_1945_ITM.tif": [[199910.0, 508510.0, 247900.0, 540100.0], [34.99988, 30.66657, 35.50211, 30.95185]], "SL100k_NI36-X2_Yarmouk_1944_ITM.tif": [[266090.0, 730310.0, 294080.0, 767500.0], [35.70157, 32.66471, 36.00293, 33.00157]]}
z=zipfile.ZipFile(M); qn=[n for n in z.namelist() if n.endswith('.qgs')][0]
r=etree.fromstring(z.read(qn)); extra={n:z.read(n) for n in z.namelist() if n!=qn}; z.close()
top=r.find('layer-tree-group'); pl=r.find('projectlayers')
old={l.get('id') for l in r.iter('layer-tree-layer') if 'South_Levant_100k' in l.get('source','')}
for g in list(top.iter('layer-tree-group')):
    if g.get('name')==GRP: g.getparent().remove(g)
for m in list(pl):
    if m.find('id').text in old: pl.remove(m)
for e in list(r.iter('item'))+list(r.iter('layer')):
    if (e.text in old) or (e.get('id') in old): e.getparent().remove(e)
g342=[g for g in top.iter('layer-tree-group') if g.get('name','').startswith('3.4.2')][0]
brit=[g for g in g342 if g.tag=='layer-tree-group' and g.get('name','').startswith('בריטיות')][0]
ng=copy.deepcopy(brit)
for ch in list(ng):
    if ch.tag in('layer-tree-layer','layer-tree-group'): ng.remove(ch)
ng.set('name',GRP); ng.set('checked','Qt::Unchecked'); ng.set('expanded','0')
first=[c for c in brit if c.tag in('layer-tree-layer','layer-tree-group')][0]
first.addprevious(ng)
tl_tpl=[l for l in top.iter('layer-tree-layer') if 'Armistice_Map_1949_Palestine_250k_ITM.tif' in l.get('source','')][0]
ml_tpl=[m for m in pl if m.find('id').text==tl_tpl.get('id')][0]
def setmeta(m,name,ab):
    rm=m.find('resourceMetadata')
    if rm is None: return
    for t,v in (('title',name),('abstract',ab)):
        el=rm.find(t)
        if el is None: el=etree.SubElement(rm,t)
        el.text=v
for f,name,ab in L:
    src=D+f; ext,wgs=BOUNDS[f]; n,h=STAT[f]
    lid='SL100K_'+uuid.uuid4().hex[:12]
    m=copy.deepcopy(ml_tpl); m.find('id').text=lid; m.find('datasource').text=src; m.find('layername').text=name
    for tag,v in (('extent',ext),('wgs84extent',wgs)):
        e=m.find(tag)
        if e is not None:
            for k,x in zip(('xmin','ymin','xmax','ymax'),v): e.find(k).text=repr(float(x))
    setmeta(m,name,'British military map, Survey of Palestine / Royal Engineers. '+ab+SRC+GEO.format(n=n,h=h)+CR)
    pl.append(m)
    tl=copy.deepcopy(tl_tpl)
    for c in list(tl): tl.remove(c)
    tl.set('id',lid); tl.set('source',src); tl.set('name',name); tl.set('checked','Qt::Unchecked')
    ng.append(tl)
    co=top.find('custom-order')
    if co is not None: etree.SubElement(co,'item').text=lid
    for lo in r.iter('layerorder'): etree.SubElement(lo,'layer',id=lid)
with zipfile.ZipFile(M,'w',zipfile.ZIP_DEFLATED) as zo:
    zo.writestr(qn,etree.tostring(r,encoding='utf-8',xml_declaration=True))
    for k,v in extra.items(): zo.writestr(k,v)
print('ok added',len(L),'layers total',len(list(pl)))
