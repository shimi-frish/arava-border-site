# 2026-12-01 v4: alt 8 = latest pre-treaty map per stretch; refresh alt 8 / areas / alt 7 abstracts. usage: python3 update_master_alt8v4.py <qgz>
import zipfile, sys
from lxml import etree
M=sys.argv[1]
z=zipfile.ZipFile(M); qn=[n for n in z.namelist() if n.endswith('.qgs')][0]
r=etree.fromstring(z.read(qn)); extra={n:z.read(n) for n in z.namelist() if n!=qn}; z.close()
pl=r.find('projectlayers')
def set_ab(m,ab):
    rm=m.find('resourceMetadata'); el=rm.find('abstract')
    if el is None: el=etree.SubElement(rm,'abstract')
    el.text=ab
CREDIT='\n\nמחקר לתואר דוקטור של שמעון פריש, הטכניון (מנחים: פרופ\' מקסים שושני ופרופ\' אביעד שפירא). כל הזכויות שמורות.'
AB8=('קו הגבול כפי שסומן במפות הרשמיות הישראליות לפני הסכם השלום ("קו הפסקת האש"). '
 'גרסה ד (1.12.2026, החלטת החוקר): בכל קטע נלקחה המפה הרשמית המאוחרת ביותר לפני ההסכם (אוקטובר 1994) שמראה בו את הגבול. מפות המרכז למיפוי ישראל 1986–1989 שמכסות קטעים שיש להם מקור מאוחר יותר משמשות לאימות בלבד (הפרש חציוני 20–80 מ\').'
 '\n\nמה רואים: הקו קרוב לקו שביתת הנשק (חציון 59 מ\'), ב-69% מהאורך מזרחה לו, עד כ-400 מ\' (בקצה הצפוני). 11.4 קמ"ר ממזרח לקו שביתת הנשק ו-2.3 ממערב לו. מגבול 1994: חציון 349 מ\', סטיית תקן 471 מ\', מאזן שטח 4.4+ קמ"ר.'
 '\n\nמקור (מצפון לדרום): מפת סימון שבילים 14 (אוקטובר 1993, 34.0 ק"מ); מפת סימון שבילים 17 (נובמבר 1991, 50.0 ק"מ); גיליון 1:50,000 פארן 24-I,II (הדפסה 1988, 5.3 ק"מ); גיליון 1:50,000 ערבת יפרוק 24-IV (1972, 21.3 ק"מ; אין בידינו מהדורה מאוחרת יותר); גיליון 1:50,000 יטבתה 25-II (1990, 21.0 ק"מ); מפת טיולים "אזור אילת" של המרכז למיפוי ישראל (1989, 21.5 ק"מ); גיליון 1:50,000 אילת 26-I,II (1992, 16.9 ק"מ). בקצה הצפוני (2.4 ק"מ) קו שביתת הנשק לפי המפות ההיסטוריות 1:100,000.'
 '\n\nשיטה: בכל מפה נלקחה השפה המערבית (הצד הישראלי) של הפס הסגול "קו הפסקת האש". לכל קטע של 10 מ\' נבחרה המפה המאוחרת ביותר שמכסה אותו.'
 '\n\nהערות: במעבר בין המקורות יש קפיצות של עד כ-0.85 ק"מ (בין פארן לערבת יפרוק). דיוק העיגון 6–30 מ\'. גרסאות קודמות: 01_Borders/Border_Alternatives_2026-11/00_Comparison_reports_scoring/backup_before_alt8_v3_2026-12-01, backup_before_alt8_v3b_2026-12-01 ו-backup_before_alt8_v4_2026-12-01.'
 '\n\nתאריך: 2026-12-01'+CREDIT)
ABA=('השטחים שבין הקו הרשמי טרם ההסכם (חלופה 8, גרסה ד, 1.12.2026) לקו שביתת הנשק.'
 '\n\nמה רואים: 11.4 קמ"ר ממזרח לקו שביתת הנשק, שהיו בפועל בידי ישראל לפי המפות הרשמיות, ו-2.3 קמ"ר ממערב לו.'
 '\n\nמקור: חלופה 8 וקו שביתת הנשק לפי המפות ההיסטוריות 1:100,000.\n\nשיטה: פוליגונים שנוצרים בין שני הקווים (שטחים קטנים מ-0.02 קמ"ר הושמטו).\n\nתאריך: 2026-12-01'+CREDIT)
AB7=('Alternative 7 (revised 2026-11-25; base line updated 2026-12-01): de facto extent of Israeli settlement and agriculture before the 1994 treaty. Median 46 m east of the armistice line, up to 2.0 km; 24.4 km2 east of the armistice line. Versus the 1994 border: median 267 m. Length 193.0 km. '
 'Method: Landsat 5 TM surface reflectance (USGS Collection 2, path 174 row 39), NDVI of 4 winter scenes 1987-04-08, 1990-02-27, 1993-03-23, 1994-02-06; cultivated = NDVI > 0.17 in at least 2 of 4 scenes (30 m pixels, opening/closing). Israeli fields = cultivated patches east of the 1949 armistice line that lie inside Israel after 1994; Zofar enclave fields kept separately; Jordanian fields (east of the 1994 border) excluded. '
 'The line = the official pre-treaty map line of alternative 8 (in every stretch the latest pre-treaty Israeli map: trail sheets 14/1993 and 17/1991, 1:50,000 sheets 1972-1992, Eilat area map 1989) pushed east to the outer edge of the Israeli fields, including the strip between each field and the line. PhD research of Shimon Frish, Technion (supervisors Prof. Maxim Shoshany, Prof. Aviad Shapira). All rights reserved.')
n=0
for m in pl:
    i=m.find('id').text
    if i.endswith('65419eae97bf'): set_ab(m,AB8); n+=1
    elif i.endswith('cb250c478a79'): set_ab(m,ABA); n+=1
    elif i.endswith('ALT7S_3d55789f9899'): set_ab(m,AB7); n+=1
with zipfile.ZipFile(M,'w',zipfile.ZIP_DEFLATED) as zo:
    zo.writestr(qn,etree.tostring(r,encoding='utf-8',xml_declaration=True))
    for k,v in extra.items(): zo.writestr(k,v)
print('updated',n)
