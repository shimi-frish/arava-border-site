from base import *
hs,z=hillshade()
VP=rd(V,'valley_polygon_auto_rule'); C=rd('/mnt/project-files/border-alternatives/alt3_buffer_in/alt3_buffer_in.gpkg','alt3_valley_centre_buffer_in'); MF=rd(V,'mountain_foot_lines')
leg=[Line2D([],[],color='#0d47a1',lw=2.6,label='חלופה 3: קו מרכז העמק'),Patch(fc='#ffe082',ec='#c79a00',alpha=.8,label='העמק לפי התיחום הסופי (2,753 קמ"ר)'),Line2D([],[],color='#5d4037',lw=1,ls='--',label='רגל ההר (שולי העמק)'),Patch(fc='.75',ec='.6',label='רקע: תבליט לפי מודל גובה')]
fig,a=page(3,'מרכז העמק לפי SRTM','הגבול עובר באמצע עמק הערבה, כפי שהעמק תוחם במחקר זה לפי מודל הגובה.',
 'התיחום הסופי של המחקר לפי רגל ההר, על בסיס מודל הגובה SRTM (רזולוציה 30 מ\').',
 'העמק (בצהוב) נמשך מרגל ההר במערב ועד רגל ההר במזרח, כולל מניפות הסחף. קו המרכז נבנה בכיווץ פנימי חוזר (Buffer שלילי) של פוליגון העמק עד שהוא נסגר לקו, כלומר הקו שמרחקו משתי שפות העמק שווה. כמו בחלופה 2, הקו נמצא ממזרח לגבול 1994 ברוב האורך, והוא הרחוק ביותר ממנו מכל החלופות.',leg,st(3))
def D(a):
    a.imshow(hs,extent=EXT,cmap='gray',vmin=0,vmax=1,zorder=1,alpha=.85)
    VP.plot(ax=a,color='#ffe082',alpha=.6,zorder=2,lw=0); plotline(a,MF,'#5d4037',1.0,ls='--',halo=False,z=3)
    plotline(a,C,'#0d47a1',2.6,z=7); 
D(a); zoom(fig,a,D)
places(a); scalebar(a); save(fig,'alt3')
