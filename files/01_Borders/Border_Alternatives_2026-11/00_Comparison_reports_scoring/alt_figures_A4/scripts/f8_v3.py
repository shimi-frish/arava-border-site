# A4 figure for alt 8 v3 (2026-12-01): Survey of Israel maps 1986-1989 + remaining earlier/later pre-treaty sources
from base import *
T8='/mnt/user-data/uploads/Israel-Jordan-Arava/99_Archive/_tmp_trail/'
G50='/tmp/claude-0/fix/'      # clean copies of israeli-50k-sheets/georef/*_ITM.tif
G89='/tmp/claude-0/geo/'      # clean copies of israeli-maps-1987-1989/georef/*_ITM.tif
STATS[8]=(352,508)
hs,z=hillshade()
def rgba(f,white_transparent=False):
    a=warp(f,nod=None); m=(a.sum(0)>0)
    if white_transparent: m&=~((a[0]>=250)&(a[1]>=250)&(a[2]>=250))
    return np.dstack([np.moveaxis(a,0,-1)/255,m.astype(float)])
S=rd(P+'Border_alternative_7_Sharon_line.gpkg','alt7_sharon_line_by_source')
grp={'trail_Eilat_area_1989':'t89','trail_Har_HaNegev_East_1989':'t89','Paran_24-I-II_50k_1987-88':'p87','trail_Negev_North_East_1986-87':'n86',
     'trail_sheet14_1993':'t14','trail_sheet17_1991':'t14','yahel_before_treaty':'yah','yotvata_before_treaty':'yah',
     'sheet50k_Yotvata_25-II_1990':'s90','sheet50k_Eilat_26-I-II_1992':'s90','sheet50k_Beer_Ora_25-IV_1987':'s90',
     'sheet50k_Arvat_Yafruk_24-IV_1972':'s70','sheet50k_Beer_Menuha_24-II_1973':'s70','armistice_line_gap':'arm'}
col={'t89':'#c2185b','p87':'#6a1b9a','n86':'#1565c0','t14':'#00838f','yah':'#2e7d32','s90':'#c62828','s70':'#ef6c00','arm':'#757575'}
lab={'t89':'מפות טיולים "אזור אילת" ו"הר הנגב – מזרח" (עדכון שטח אש 1989)','p87':'גיליון 1:50,000 פארן (תיקון 1987)',
     'n86':'מפת טיולים "הנגב הצפוני – מזרח" (1986–1987)','t14':'מפת סימון שבילים 14 (1993)','yah':'מפות יהל ויטבתה "לפני ההסכם"',
     's90':'גיליון 1:50,000 יטבתה (1990)','s70':'גיליונות 1:50,000 ערבת יפרוק ובאר מנוחה (1972–1973)','arm':'השלמה מקו שביתת הנשק (קצה צפוני)'}
used=set(S.source.map(grp))
leg=[Line2D([],[],color=col[k],lw=2.6,label=lab[k]) for k in col if k in used]+[Patch(fc='#efe7d2',ec='.6',label='רקע: מפות המרכז למיפוי ישראל 1986–1989, ובקטעים החסרים מפות 1972–1993'),Patch(fc='.75',ec='.6',label='מחוץ למפות: תבליט לפי מודל גובה')]
fig,a=page(8,'קו רשמי ישראלי טרם ההסכם','הגבול כפי שסומן במפות הרשמיות של ישראל לפני הסכם השלום.',
 'מפות טיולים וסימון שבילים ומפה טופוגרפית 1:50,000 של המרכז למיפוי ישראל מ-1986–1989, שבהן הגבול מסומן כ"קו הפסקת האש 1967". בקטעים שאינם מכוסים: מפות "לפני ההסכם" של יהל ויטבתה, גיליונות 1:50,000 מ-1972–1990 ומפת סימון שבילים 14 (1993).',
 'בכל המפות הגבול מסומן בפס סגול, ונלקחה השפה המערבית שלו. 130 מתוך 176 ק"מ נלקחו ממפות 1986–1989. צבע הקו מראה מאיזה מקור נלקח כל קטע. הקו צמוד לקו שביתת הנשק (חציון 36 מ\'), ובכשני שלישים מהאורך מזרחה לו, עד 400 מ\'. במעבר בין המקורות יש קפיצות של עד 0.8 ק"מ.',leg,st(8))
def D(a):
    a.imshow(hs,extent=EXT,cmap='gray',vmin=0,vmax=1,zorder=1,alpha=.85)
    for f in ('Yotvata_25-II_1990','Arvat_Yafruk_24-IV_1972','Beer_Menuha_24-II_1973'):
        a.imshow(rgba(G50+f+'_ITM.tif',True),extent=EXT,zorder=2)
    a.imshow(rgba(T8+'sheet14_10m.tif'),extent=EXT,zorder=2.5)
    for f in ('trail_Negev_North_East_1986-87','Paran_24-I-II_50k_1987-88','trail_Har_HaNegev_East_1989','trail_Eilat_area_1989'):
        a.imshow(rgba(G89+f+'_ITM.tif',True),extent=EXT,zorder=3)
    S['g']=S.source.map(grp)
    for k,c in col.items(): plotline(a,S[S.g==k],c,2.6,z=7)
D(a); zoom(fig,a,D)
places(a); scalebar(a); save(fig,'alt8')
