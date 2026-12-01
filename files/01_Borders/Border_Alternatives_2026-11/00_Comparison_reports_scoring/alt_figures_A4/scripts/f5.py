from base import *
STATS[5]=(435,2489)
hs,z=hillshade()
# 2026-12-01: current alt 5 (deep eastern channels in Gav HaArava)
L=rd(P+'alt5_thalweg/alt5_thalweg_SRTM.gpkg','alt5_thalweg_line'); S=rd(V,'main_streams_20km2'); VP=rd(V,'valley_polygon_auto_rule')
leg=[Line2D([],[],color='#0277bd',lw=2.4,label='חלופה 5: התלווג לפי SRTM'),Line2D([],[],color='#4fc3f7',lw=.9,label='נחלים מרכזיים (אגן מעל 20 קמ"ר)'),Patch(fc='none',ec='#8d6e63',label='גבול העמק (התיחום הסופי)'),Patch(fc='.75',ec='.6',label='רקע: תבליט לפי מודל גובה')]
fig,a=page(5,'תלווג לפי SRTM','הגבול עובר באפיק הנמוך של העמק (תלווג), כפי שהוא נמדד במודל הגובה.',
 'הנקודה הנמוכה בכל חתך לרוחב העמק, לפי מודל הגובה SRTM.',
 'בכל חתך, כל 250 מ\', נמצאה הנקודה הנמוכה ביותר בתוך העמק, והנקודות חוברו לקו. בדרום הקו יורד מגב הערבה אל מפרץ אילת, ובצפון אל ים המלח. בגב הערבה הקו עובר ברצף הערוצים העמוקים שבמזרח העמק, ומחבר את הערוצים שזורמים דרומה ואת אלה שזורמים צפונה (ראו ההגדלה). שם הוא מתרחק עד 10 ק"מ מזרחה מגבול 1994. ב-55% מהאורך הקו נמצא פחות מ-500 מ\' מגבול 1994.',leg,st(5))
def D(a):
    a.imshow(hs,extent=EXT,cmap='gray',vmin=0,vmax=1,zorder=1,alpha=.85)
    plotline(a,VP,'#8d6e63',.9,halo=False,z=2); plotline(a,S,'#4fc3f7',.9,halo=False,z=3)
    plotline(a,L,'#0277bd',2.4,z=7); 
D(a); zoom(fig,a,D)
places(a); scalebar(a); save(fig,'alt5')
