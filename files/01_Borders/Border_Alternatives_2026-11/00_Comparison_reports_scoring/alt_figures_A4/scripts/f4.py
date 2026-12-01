from base import *
img=rgb(TMP+'ams.tif'); L=rd(P+'Border_alternatives_2_4_historical.gpkg','alt4_historical_thalweg_line'); WB=rd('/mnt/project-files/british-early-maps/Large_wadi_beds_1915_125k.gpkg')
leg=[Line2D([],[],color='#d50000',lw=2.4,label='חלופה 4: התלווג לפי מקורות היסטוריים'),Patch(fc='#00bcd4',ec='#00838f',label='אפיקי ואדיות רחבים במפות הבריטיות 1915'),Patch(fc='#e9e4d0',ec='.6',label='רקע: AMS K502, 1:250,000 (1961)')]
fig,a=page(4,'תלווג לפי מקורות היסטוריים','הגבול עובר באפיק הנמוך של העמק (תלווג), כפי שהאפיק מצויר במפות היסטוריות.',
 'רשת הנחלים (בכחול) במפות AMS K502 של צבא ארה"ב (1961), ואפיקי הוואדיות במפות הבריטיות (1915).',
 'הקו נבנה כמסלול הנמוך ביותר לאורך הנחלים המצוירים במפה, בתוך העמק. 84% מהקו עוברים על אפיק מצויר. מצפון לגב הערבה הקו קרוב מאוד לתלווג לפי SRTM. בין אילת ליהל אין במפות אפיק רציף, ולכן שם הקו עובר עד 3.9 ק"מ ממערב לגבול 1994.',leg,st(4))
def D(a):
    a.imshow(img,extent=EXT,zorder=1); WB.plot(ax=a,color='#00bcd4',alpha=.75,zorder=4,lw=0)
    plotline(a,L,'#d50000',2.4,z=7); 
D(a); zoom(fig,a,D)
places(a); scalebar(a); save(fig,'alt4')
