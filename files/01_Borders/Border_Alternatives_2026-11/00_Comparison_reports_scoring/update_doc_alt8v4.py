# 2026-12-01 v4: alt 8 = in every stretch the LATEST pre-treaty map (Shimi card 20:32)
# 2026-12-01 v3b: alt 8 gap N429-460 filled from 1:50k sheets only (Yahel/Yotvata maps dropped, Shimi)
# 2026-12-01: alt 8 v3 (Survey of Israel maps 1986-1989) + alt 7 rebuilt on it; comparison numbers, tables and figures refreshed.
import docx, sys, pandas as pd, io
from docx.oxml.ns import qn
from PIL import Image
d=docx.Document(sys.argv[1]); P=d.paragraphs
def body(p,start=1): return ''.join(r.text for r in p.runs[start:])
def set_body(p,txt,start=1):
    rs=p.runs; rs[start].text=txt
    for r in rs[start+1:]: r._r.getparent().remove(r._r)
def sub(p,pairs,start=1):
    t=body(p,start)
    for a,b in pairs:
        assert a in t,(a,t[:150]); t=t.replace(a,b)
    set_body(p,t,start)
Q='"'
assert P[1].runs[2].text=='\n30 בנובמבר 2026'; P[1].runs[2].text='\n1 בדצמבר 2026'
# alt 7
sub(P[65],[('(עד הגרסה הזו נלקחו כ-64 ק"מ ממנו מקו שביתת הנשק)','(בכל קטע נלקחה המפה הרשמית המאוחרת ביותר לפני ההסכם)')])
sub(P[66],[('29.7 קמ"ר ממזרח לו (לעומת 15.9 קמ"ר בחלופה 8)','24.4 קמ"ר ממזרח לו (לעומת 11.4 קמ"ר בחלופה 8)')])
# alt 8
assert P[74].runs[0].text=='המקורות.'
set_body(P[74],' מפות רשמיות של ישראל שנדפסו לפני ההסכם (אוקטובר 1994), ובהן הגבול מסומן בפס סגול שכותרתו "קו הפסקת האש". כלל הבחירה: בכל קטע נלקחה המפה המאוחרת ביותר לפני ההסכם שמראה בו את הגבול. לפי הכלל הזה הקו נלקח משבע מפות, מצפון לדרום: מפת סימון השבילים 14, "צפון הערבה ומזרח הר הנגב" (אוקטובר 1993); מפת סימון השבילים 17 (נובמבר 1991); גיליון 1:50,000 פארן 24-I,II (תיקון חלקי 1987, הודפס בספטמבר 1988); גיליון 1:50,000 ערבת יפרוק 24-IV (הדפסה אוגוסט 1972); גיליון 1:50,000 יטבתה 25-II (מאי 1990); מפת הטיולים "אזור אילת" של המרכז למיפוי ישראל (עדכון שטח אש 1989, הודפסה בספטמבר 1989); וגיליון 1:50,000 אילת 26-I,II (עדכון 1992). מפות מוקדמות יותר שמכסות אותם קטעים, ובהן מפות המרכז למיפוי ישראל "הנגב הצפוני – מזרח" (1986–1987) ו"הר הנגב – מזרח" (1989) וגיליונות 1:50,000 באר אורה (1987), עין יהב (1984) ובאר מנוחה (1973), לא שימשו לקו עצמו, אבל הן מאשרות אותו (ראו בהמשך). לגיליון ערבת יפרוק אין בידינו מהדורה מאוחרת מ-1972.')
set_body(P[76],'איור 14. המפות שמהן נבנתה חלופה 8, מצפון לדרום: מפות סימון השבילים 14 (1993) ו-17 (1991), גיליונות 1:50,000 פארן (1988), ערבת יפרוק (1972) ויטבתה (1990), מפת הטיולים "אזור אילת" (1989) וגיליון 1:50,000 אילת (1992).',0)
assert P[77].runs[0].text=='איך נבנתה.'
set_body(P[77],' קליטה בדיגיטציה של הגבול המופיע במפות. כל מפה עוגנה לרשת ITM לפי רשת הקילומטרים של רשת ישראל הישנה המודפסת עליה (סטייה של 6 עד 30 מ\' מול הרשת). מכל מפה נלקחה השפה המערבית של הפס הסגול, כלומר הצד הישראלי שלו. לכל קטע של 10 מ\' לאורך הערבה נבחרה המפה המאוחרת ביותר לפני ההסכם שמכסה אותו, והקטעים חוברו לקו אחד. רק בקצה הצפוני (2.4 ק"מ) אין מפה מלפני ההסכם, ושם הקו הושלם מקו שביתת הנשק.')
assert P[78].runs[0].text=='תוצאה והסתייגויות.'
set_body(P[78],' אורך הקו 174 ק"מ: 34 ק"מ ממפת סימון השבילים 14 (1993), 50 ק"מ ממפת סימון השבילים 17 (1991), 5 ק"מ מגיליון פארן (1988), 21 ק"מ מגיליון ערבת יפרוק (1972), 21 ק"מ מגיליון יטבתה (1990), 22 ק"מ ממפת "אזור אילת" (1989), 17 ק"מ מגיליון אילת (1992) ו-2.4 ק"מ מקו שביתת הנשק. המפות המוקדמות יותר של המרכז למיפוי ישראל (1986–1989) מראות כמעט אותו קו: בכל קטע ההפרש החציוני ביניהן לבין הקו 20 עד 80 מ\', ובמקום אחד, ליד צפון ITM 505 ק"מ, עד כ-250 מ\'. הקו נמצא בחציון 59 מ\' מקו שביתת הנשק, וב-69% מהאורך מזרחה לו, עד כ-400 מ\' (בקצה הצפוני, במפת סימון השבילים 14). באזור יהל הקו צמוד לקו שביתת הנשק (חציון 30 מ\'). בין הקו לקו שביתת הנשק יש 11.4 קמ"ר ממזרח לקו שביתת הנשק ו-2.3 קמ"ר ממערב לו. מגבול 1994 הקו נמצא בחציון 349 מ\'. במעבר בין המקורות יש קפיצות של עד כ-0.85 ק"מ, הגדולה בין גיליון פארן לגיליון ערבת יפרוק, כי כל מפה צוירה ועוגנה בנפרד. הפרש של עד 100 מ\' אינו בהכרח אמיתי, כי הוא בסדר הגודל של עובי הפס ושל דיוק העיגון. במקרא של המפות נכתב שאין לראות בהן אסמכתה לקביעת גבולות מדויקים. לכן הן מייצגות את הקו כפי שהוצג במפות הרשמיות של ישראל, ולא קו גבול שנמדד בשטח.')
set_body(P[80],'איור 15. חלופה 8, הקו הרשמי הישראלי טרם ההסכם, על רקע המפות שמהן נלקח: בכל קטע המפה המאוחרת ביותר לפני ההסכם. לכל מפת מקור צבע משלה: הקטע שנלקח ממנה צבוע בו, והמפה עצמה ממוסגרת בו בקו מקווקו.',0)
# comparison
set_body(P[108]," הקווים 6 עד 9. ממוצע החציונים שלהם 730 עד 850 מ', וממוצע סטיות התקן 1,390 עד 1,440 מ'. בתוך הצביר, לקו שרון (7), לקו הרשמי טרם ההסכם (8) ולקו הירוק (9) כמעט אותה סטיית תקן (1,390 עד 1,410 מ'). הקו הרשמי טרם ההסכם (8) הוא הקרוב ביותר לכל שאר הקווים (ממוצע חציונים 730 מ'), ואחריו הקו הירוק (750 מ') וקו שרון (770 מ').")
pass  # P[109]: 930 unchanged
set_body(P[114]," הקווים 7, 8 ו-9. החציון שלהם 267 עד 365 מ', וסטיית התקן 431 עד 471 מ'. קו שרון הדה-פקטו (7) הוא הקרוב ביותר גם בחציון (267 מ') וגם בסטיית התקן (431 מ'). אחריו הקו הרשמי טרם ההסכם (8, חציון 349 מ', סטיית תקן 471 מ') והקו הירוק (9, חציון 365 מ', סטיית תקן 469 מ'), שכמעט זהים.")
sub(P[122],[("(למשל 623 מ' לעומת 472 מ' בקו שרון)","(למשל 591 מ' לעומת 431 מ' בקו שרון)")],0)
sub(P[123],[("28+, 23+ ו-83− מ'","25+, 21+ ו-83− מ'"),('24+, 10+ ו-4.8− קמ"ר','17+, 4.4+ ו-4.8− קמ"ר'),('עובר כמעט באמצע הצביר שלהם','עובר בתוך הצביר שלהם')])
sub(P[135],[('5− עד 24+ קמ"ר','5− עד 17+ קמ"ר')])
# tables
def cset(c,v):
    p=c.paragraphs[0]; rs=p.runs; rs[0].text=v
    for r in rs[1:]: r._r.getparent().remove(r._r)
T0=d.tables[0]; assert T0.rows[8].cells[0].text.startswith('8.')
cset(T0.rows[8].cells[2],'בכל קטע, המפה הרשמית המאוחרת ביותר לפני ההסכם ("קו הפסקת האש"): מפות סימון שבילים 1991 ו-1993, גיליונות 1:50,000 מ-1972 עד 1992 ומפת "אזור אילת" 1989')
T2=d.tables[2]; assert T2.rows[1].cells[0].text.startswith('7.') and T2.rows[2].cells[0].text.startswith('8.')
for j,v in enumerate(['7. קו שרון – מצב דה-פקטו','267','1,122','68%','2.2 / 1.9','41.2','23.9','+17.3']): cset(T2.rows[1].cells[j],v)
for j,v in enumerate(['8. קו רשמי ישראלי טרם ההסכם','349','1,193','61%','2.0 / 2.4','40.2','35.8','+4.4']): cset(T2.rows[2].cells[j],v)
T4=d.tables[4]; assert T4.rows[1].cells[0].text.startswith('7') and T4.rows[2].cells[0].text.startswith('8')
cset(T4.rows[1].cells[1],'267'); cset(T4.rows[1].cells[2],'431'); cset(T4.rows[2].cells[1],'349'); cset(T4.rows[2].cells[2],'471')
T5=d.tables[5]; assert T5.rows[8].cells[0].text.startswith('8.')
cset(T5.rows[8].cells[1],'הקו, השטחים שבינו לבין קו שביתת הנשק, והמפות שמהן נלקח: בכל קטע המפה הרשמית המאוחרת ביותר לפני ההסכם.')
E_='/mnt/project-files/border-alternatives/explainer/'
Pp=pd.read_csv(E_+'alts9_pairwise.csv',dtype={'a':str,'b':str})
K={'1':'1','2':'2','3':'3','4':'4','5':'5','6':'6','7':'7','8':'7a','9':'8'}
med={}
for _,r in Pp.iterrows(): med[(r.a,r.b)]=med[(r.b,r.a)]=r['median']
T3=d.tables[3]; ks=list(K); stats={}
for a in ks:
    s=pd.Series([med[(K[a],K[b])] for b in ks if b!=a]); stats[a]=(s.median(),s.mean(),s.std())
for i,a in enumerate(ks):
    row=T3.rows[i+1]
    for j,b in enumerate(ks): cset(row.cells[j+1],'–' if a==b else f'{med[(K[a],K[b])]/1000:.2f}')
    for j in range(3):
        c=row.cells[10+j]; b0=c.paragraphs[0].runs[0].bold; cset(c,f'{stats[a][j]/1000:.2f}'); c.paragraphs[0].runs[0].bold=b0
FIG={'image13.jpg':'/tmp/claude-0/z7/alt7_zooms_he.png','image14.png':'/mnt/project-files/border-alternatives/full-version/figures/strip8_v4.png',
     'image18.png':'/tmp/claude-0/fig3/fig1_alternatives_map.png','image19.png':'/tmp/claude-0/fig3/fig2_offsets_vs_1994.png',
     'image20.png':'/tmp/claude-0/fig3/g.png','image21.png':'/tmp/claude-0/fig3/sc7.png','image22.jpg':'/tmp/claude-0/fig3/s.png','image23.jpg':'/tmp/claude-0/fig3/ar.png'}
for p in P:
    for blip in p._p.iter(qn('a:blip')):
        rid=blip.get(qn('r:embed')); part=d.part.related_parts[rid]; name=part.partname.split('/')[-1]
        if name not in FIG: continue
        im=Image.open(FIG[name]).convert('RGB'); b=io.BytesIO()
        im.save(b,'PNG' if name.endswith('png') else 'JPEG',quality=90); part._blob=b.getvalue()
        inl=blip
        while inl.tag not in (qn('wp:inline'),qn('wp:anchor')): inl=inl.getparent()
        for ext in list(inl.iter(qn('wp:extent')))+list(inl.iter(qn('a:ext'))):
            if ext.get('cx') is None: continue
            cx=int(ext.get('cx')); ext.set('cy',str(int(cx*im.size[1]/im.size[0])))
        print('replaced',name,im.size)
d.save(sys.argv[2]); print('saved')
