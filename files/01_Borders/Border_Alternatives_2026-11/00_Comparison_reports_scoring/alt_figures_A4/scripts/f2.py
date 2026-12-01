from base import *
hs,z=hillshade()
NI='/mnt/project-files/non-israeli-maps/'; ND=NI+'Non_Israeli_maps_valley_delineations.gpkg'
src=[('Bender 1968, מפה גאולוגית (גרמניה)',rd('/mnt/project-files/valley-from-bender1968/Arava_valley_from_Bender1968.gpkg','valley_polygon_bender1968'),'#1565c0'),
     ('USGS 1970 / Kempf 2023, מפה גאולוגית',rd('/mnt/project-files/valley-from-jordan-geology/Arava_valley_from_Jordan_geology.gpkg','valley_polygon_geology'),'#00897b'),
     ('אטלס ירדן 2013',rd(NI+'Atlas_of_Jordan_2013_depression_unit.gpkg'),'#ef6c00'),
     ('K737 1:50,000 עקבה, 1960',rd(ND,'K737_3049III_valley_floor_mapped'),'#c62828'),
     ('AMS K502, 1961 (רגל ההר המזרחית)',rd(ND,'AMS_K502_east_mountain_front'),'#6d4c41'),
     ('מפת התיירות הירדנית 1962',rd(ND,'Tourist1962_first_contour_south'),'#ad1457'),
     ('Powell 2015 (רגל ההר)',rd(ND,'Powell2015_fig2a_mountain_foot'),'#5e35b1')]
HV=rd(P+'Border_alternatives_2_4_historical.gpkg','historical_valley_polygon'); C=rd(P+'Border_alternatives_2_4_historical.gpkg','alt2_historical_centre_line')
leg=[Line2D([],[],color='#1b5e20',lw=2.6,label='חלופה 2: קו מרכז העמק'),Patch(fc='#f6e7a8',ec='#b59a2d',alpha=.8,label='העמק לפי המקורות הזרים (חציון)')]+[Line2D([],[],color=c,lw=1.1,label=n) for n,g,c in src]+[Patch(fc='.75',ec='.6',label='רקע: תבליט לפי מודל גובה (Copernicus)')]
fig,a=page(2,'מרכז העמק לפי מקורות זרים','הגבול עובר באמצע עמק הערבה, כפי שהעמק מוגדר במקורות שאינם ישראליים.',
 'שבעה מקורות ירדניים, גרמניים, צרפתיים ואמריקאיים (1960 עד 2015). אף אחד מהם אינו ישראלי.',
 'כל מקור תוחם את קרקעית העמק או את רגל ההר בדרך שלו (קווים דקים). בכל חתך נלקח החציון של שולי העמק מכל המקורות (השטח הצהוב), והקו הירוק עובר באמצע בין שני השוליים. קו המרכז נמצא ברוב האורך ממזרח לגבול 1994, ובאזור עין יהב–פידאן הוא מתרחק עד 9.6 ק"מ מזרחה, כי העמק רחב מאוד בצד הירדני.',leg,st(2))
def D(a):
    a.imshow(hs,extent=EXT,cmap='gray',vmin=0,vmax=1,zorder=1,alpha=.85)
    HV.plot(ax=a,color='#f6e7a8',alpha=.65,zorder=2,lw=0); plotline(a,HV,'#b59a2d',.8,halo=False,z=3)
    for n,g,c in src: plotline(a,g,c,1.0,halo=False,z=4,alpha=.9)
    plotline(a,C,'#1b5e20',2.6,z=7); 
D(a); zoom(fig,a,D)
places(a); scalebar(a); save(fig,'alt2')
