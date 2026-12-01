from base import *
hs,z=hillshade()
L=rd('/tmp/claude-0/alts/Gvul_Nayad.gpkg','גבול יפית 2012'); VP=rd(V,'valley_polygon_auto_rule')
leg=[Line2D([],[],color='#e53935',lw=2.6,label='חלופה 6: גבול הסכם השלום 1994'),Patch(fc='#fff3c4',ec='#c9a227',alpha=.8,label='עמק הערבה (התיחום הסופי)'),Patch(fc='.75',ec='.6',label='רקע: תבליט לפי מודל גובה')]
fig,a=page(6,'גבול הסכם השלום','הגבול הקיים, שנקבע בהסכם השלום בין ישראל לירדן.',
 'הקו הדיגיטלי של הסכם השלום (26.10.1994), שכבת "גבול יפית 2012".',
 'זה קו הייחוס: כל שאר החלופות מושוות אליו. הגבול עובר ברוב האורך בקרבת האפיק הראשי של הערבה. ליד יטבתה, יהל, עין יהב–חצבה ונאות הכיכר הוא נמתח מזרחה סביב שדות ישראליים. מובלעת צופר נשארה בשטח ירדן, ונקבע לה הסדר מיוחד (עד 2019).',leg)
def D(a):
    a.imshow(hs,extent=EXT,cmap='gray',vmin=0,vmax=1,zorder=1,alpha=.85)
    VP.plot(ax=a,color='#fff3c4',alpha=.55,zorder=2,lw=0)
    plotline(a,L,'#e53935',2.6,z=7); 
D(a); zoom(fig,a,D)
places(a); scalebar(a); save(fig,'alt6')
