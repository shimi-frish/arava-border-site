import sys; sys.argv=[sys.argv[0],'strip8_v3']
src=open('/mnt/project-files/border-alternatives/full-version/scripts_strip.py').read()
src=src.replace("ONLY=__import__('sys').argv[1:]","""S['strip8_v3']=[('a8_nne1986','"הנגב הצפוני – מזרח"\\nמפת טיולים (1986–1987)'),('a8_hhn1989','"הר הנגב – מזרח"\\nמפת טיולים (1989)'),('a8_paran1987','פארן 1:50,000\\n(תיקון 1987)'),
 ('a8_yahel','הגבול ליד יהל\\nלפני ואחרי ההסכם'),('a8_yotvata','הגבול ליד יטבתה\\nלפני ואחרי ההסכם'),('a8_eilat1989','"אזור אילת"\\nמפת טיולים (1989)'),
 ('a8_s14','סימון שבילים, גיליון 14\\n(אוקטובר 1993)'),('a8_50k_Arvat_Yafruk_24-IV_1972','ערבת יפרוק 1:50,000\\n(1972)'),('a8_50k_Yotvata_25-II_1990','יטבתה 1:50,000\\n(מאי 1990)')]
COLS['strip8_v3']=3
ONLY=__import__('sys').argv[1:]""")
exec(src)
