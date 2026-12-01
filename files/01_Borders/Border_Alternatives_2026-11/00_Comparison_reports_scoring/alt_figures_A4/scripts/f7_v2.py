from base import *
from rasterio.transform import Affine
mx=np.load('/tmp/claude-0/ls/premax.npy')
with rasterio.open('/tmp/claude-0/ls/ndvi_19940206.tif') as s: tr,crs=s.transform,s.crs
nd=np.zeros((H,W),np.float32); reproject(mx.astype(np.float32),nd,src_transform=tr,src_crs=crs,dst_transform=T,dst_crs='EPSG:2039',resampling=Resampling.average,dst_nodata=np.nan)
# SLOPEMASK: background rebuilt 2026-11-30 from the false-colour Landsat files; rough terrain set to desert baseline
_d=np.load('/tmp/claude-0/sc/dem.npy'); _z=np.zeros((H,W),np.float32)
reproject(_d,_z,src_transform=from_origin(170000,550000,30,30),src_crs='EPSG:2039',dst_transform=T,dst_crs='EPSG:2039',resampling=Resampling.bilinear,dst_nodata=np.nan)
_gy,_gx=np.gradient(_z,RES); _sl=np.degrees(np.arctan(np.hypot(_gx,_gy)))
from scipy.ndimage import maximum_filter
_rough=maximum_filter(_sl,5)>4
nd=np.where(_rough&(nd>0.07),0.07,nd)
G=P+'alt7_settlement/Border_alternative_7_Sharon_line_settlement.gpkg'
L=rd(G,'alt7_settlement_line'); F=rd(G,'fields_east_of_armistice_1987_1994'); Z=rd(G,'israeli_zone_east_of_armistice')
ARM=rd(U+'01_Borders/Armistice_line_hist_maps_grid_ITM.gpkg')
print(F.columns.tolist()); 
k=F['kind_after_road_test'] if 'kind_after_road_test' in F else F['kind']
print(k.value_counts())
col={'israeli':'#ff9800','zofar_enclave':'#e91e63','jordanian':'#1e88e5'}
leg=[Line2D([],[],color='#7b1fa2',lw=2.6,label='חלופה 7: קו שרון – מצב דה-פקטו'),Patch(fc='#ce93d8',alpha=.7,label='תחום ישראלי בפועל ממזרח לקו שביתת הנשק'),Patch(fc=col['israeli'],label='שדות ישראליים ממזרח לקו שביתת הנשק'),Patch(fc=col['zofar_enclave'],label='שדות מובלעת צופר'),Patch(fc=col['jordanian'],label='שדות ירדניים'),Line2D([],[],color='k',lw=1,ls='--',label='קו שביתת הנשק 1949'),Patch(fc='#2e7d32',label='רקע: מדד צמחייה NDVI מרבי, Landsat 1987 עד 1994')]
fig,a=page(7,'קו שרון – מצב דה-פקטו בשטח','תחום ההתיישבות והחקלאות הישראלית בפועל לפני הסכם השלום.',
 'שדות מעובדים שזוהו בצילומי Landsat 5 בשנים 1987 עד 1994, ובדיקת דרכי הגישה אליהם.',
 'הרקע מראה את הצמחייה (בירוק כהה) בצילומי החורף 1987 עד 1994: השדות בולטים על רקע המדבר. בכל מקום שבו שדות ישראליים חצו את קו שביתת הנשק מזרחה, הקו הוזז אל שוליהם. כך נוספו 24.4 קמ"ר ממזרח לקו 1949, עד 2 ק"מ מזרחה, ביטבתה, ביהל, בעין יהב–חצבה ובנאות הכיכר. מובלעת צופר אינה בתוך הקו.',leg,st(7)+' זה הקו הקרוב ביותר לגבול 1994.')
def D(a):
    a.set_facecolor('#f3efe2')
    a.imshow(np.ma.masked_invalid(nd),extent=EXT,cmap='YlGn',vmin=.04,vmax=.32,zorder=1)
    Z.plot(ax=a,color='#ce93d8',alpha=.7,zorder=3,lw=0)
    for kk,c in col.items():
        s=F[k==kk]
        if len(s): s.plot(ax=a,color=c,zorder=4,lw=0); s.boundary.plot(ax=a,color=c,lw=2.4,zorder=4)
    plotline(a,ARM,'k',.9,ls='--',halo=False,z=5)
    plotline(a,L,'#7b1fa2',2.2,z=7); 
D(a); zoom(fig,a,D)
places(a); scalebar(a); save(fig,'alt7')
