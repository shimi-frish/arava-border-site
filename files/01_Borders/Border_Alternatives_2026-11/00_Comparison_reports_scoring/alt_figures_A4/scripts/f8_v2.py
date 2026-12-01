# A4 figure for alt 8 v2 (2026-11-30): trail sheets 14/17 + Israeli 1:50k sheets 1972-1992 as background
from base import *
T8='/mnt/user-data/uploads/Israel-Jordan-Arava/99_Archive/_tmp_trail/'
G50='/tmp/claude-0/fix/'   # clean copies of /mnt/project-files/israeli-50k-sheets/georef/*_ITM.tif
STATS[8]=(349,507)
hs,z=hillshade()
def rgba(f,white_transparent=False):
    a=warp(f,nod=None); m=(a.sum(0)>0)
    if white_transparent: m&=~((a[0]>=254)&(a[1]>=254)&(a[2]>=254))
    return np.dstack([np.moveaxis(a,0,-1)/255,m.astype(float)])
S=rd(P+'Border_alternative_7_Sharon_line.gpkg','alt7_sharon_line_by_source')
grp={'trail_sheet14_1993':'t14','trail_sheet17_1991':'t17','yahel_before_treaty':'yah','yotvata_before_treaty':'yot',
     'sheet50k_Eilat_26-I-II_1992':'s90','sheet50k_Beer_Ora_25-IV_1987':'s90','sheet50k_Yotvata_25-II_1990':'s90',
     'sheet50k_Arvat_Yafruk_24-IV_1972':'s70','sheet50k_Beer_Menuha_24-II_1973':'s70','armistice_line_gap':'arm'}
col={'t14':'#6a1b9a','t17':'#ab47bc','yah':'#1565c0','yot':'#00acc1','s90':'#c62828','s70':'#ef6c00','arm':'#9e9e9e'}
lab={'t14':'מפת סימון שבילים, גיליון 14 (אוקטובר 1993)','t17':'מפת סימון שבילים, גיליון 17 (נובמבר 1991)','yah':'מפת יהל "לפני ההסכם"','yot':'מפת יטבתה "לפני ההסכם"',
     's90':'גיליונות 1:50,000 אילת, באר אורה ויטבתה (1987–1992)','s70':'גיליונות 1:50,000 ערבת יפרוק ובאר מנוחה (1972–1973)','arm':'השלמה מקו שביתת הנשק (קצה צפוני)'}
leg=[Line2D([],[],color=col[k],lw=2.6,label=lab[k]) for k in col]+[Patch(fc='#efe7d2',ec='.6',label='רקע: מפות סימון שבילים 14 ו-17, וגיליונות 1:50,000 מ-1972–1992'),Patch(fc='.75',ec='.6',label='מחוץ לגיליונות: תבליט לפי מודל גובה')]
fig,a=page(8,'קו רשמי ישראלי טרם ההסכם','הגבול כפי שסומן במפות הרשמיות של ישראל לפני הסכם השלום.',
 'מפות סימון שבילים 1:50,000 של המרכז למיפוי ישראל והחברה להגנת הטבע (1991 ו-1993), מפות "לפני ההסכם" של יהל ויטבתה, וגיליונות 1:50,000 של אגף המדידות מ-1972–1992, שבהם הגבול מסומן כ"קו הפסקת האש".',
 'בכל המפות הגבול מסומן בפס סגול. הקו חולץ מהמפות, וצבע הקו מראה מאיזה מקור נלקח כל קטע. כל הקו נלקח ממפות שנדפסו לפני ההסכם, חוץ מ-2.4 ק"מ בקצה הצפוני. הקו צמוד לקו שביתת הנשק (חציון 73 מ\') וברוב האורך מזרחה לו, עד 400 מ\'. במעבר בין המקורות יש קפיצות של עד 0.8 ק"מ.',leg,st(8))
def D(a):
    a.imshow(hs,extent=EXT,cmap='gray',vmin=0,vmax=1,zorder=1,alpha=.85)
    for f in ('Eilat_26-I-II_1992','Beer_Ora_25-IV_1987','Yotvata_25-II_1990','Arvat_Yafruk_24-IV_1972','Beer_Menuha_24-II_1973','Ramat_Zofar_22-IV_1972','Ein_Yahav_22-II_1984'):
        a.imshow(rgba(G50+f+'_ITM.tif',True),extent=EXT,zorder=2)
    for f in (T8+'sheet17_10m.tif',T8+'sheet14_10m.tif'): a.imshow(rgba(f),extent=EXT,zorder=3)
    S['g']=S.source.map(grp)
    for k,c in col.items(): plotline(a,S[S.g==k],c,2.6,z=7)
D(a); zoom(fig,a,D)
places(a); scalebar(a); save(fig,'alt8')
