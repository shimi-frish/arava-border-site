from base import *
img=rgb(TMP+'s100.tif'); L=rd(U+'01_Borders/Armistice_line_hist_maps_grid_ITM.gpkg')
hs,z=hillshade(); m=(img.sum(-1)>0)
leg=[Line2D([],[],color='#2e7d32',lw=2.6,label='חלופה 9: הקו הירוק (קו שביתת הנשק)'),Patch(fc='#efe7d2',ec='.6',label='רקע: גיליונות ישראליים 1:100,000 (1948 עד 1958)'),Patch(fc='.75',ec='.6',label='מחוץ לגיליונות: תבליט לפי מודל גובה')]
fig,a=page(9,'הקו הירוק','קו שביתת הנשק בין ישראל לירדן משנת 1949, שהיה הגבול בפועל עד הסכם השלום.',
 'ארבעה גיליונות ישראליים 1:100,000 (1948 עד 1958), ובדיקה מול מפת רודוס החתומה (1949).',
 'הקו מסומן בגיליונות כגבול המדינה. הוא חולץ מהם לאחר שהגיליונות הותאמו מחדש לרשת הקואורדינטות שלהם (מותאם לרשת ITM), ונבדק מול מפת שביתת הנשק החתומה ברודוס, שעליה חתמו משה דיין ואחמד צדקי אל-ג\'ונדי. הקו עובר ברובו בקרבת האפיק הראשי, וכמעט זהה לקו הרשמי טרם ההסכם (חלופה 8, חציון 42 מ\').',leg,st(9))
def D(a):
    a.imshow(hs,extent=EXT,cmap='gray',vmin=0,vmax=1,zorder=1,alpha=.85)
    a.imshow(np.dstack([img/255,m.astype(float)]),extent=EXT,zorder=2)
    plotline(a,L,'#2e7d32',2.6,z=7); 
D(a); zoom(fig,a,D)
places(a); scalebar(a); save(fig,'alt9')
