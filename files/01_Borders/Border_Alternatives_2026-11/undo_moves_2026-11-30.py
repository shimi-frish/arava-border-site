# Undo the 2026-11-30 reorganization (reverse order of moves_2026-11-30.tsv). Restore MASTER from
# 99_Archive/qgz_backups/Israel_Jordan_Arava_MASTER_BEFORE_alt_folders_2026-11-30.qgz afterwards.
import os
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.abspath(os.path.join(here,'..','..'))
rows=[l.rstrip('\n').split('\t') for l in open(os.path.join(here,'moves_2026-11-30.tsv'),encoding='utf-8') if l.strip()]
for s,d in reversed(rows):
    os.makedirs(os.path.dirname(os.path.join(root,s)),exist_ok=True); os.rename(os.path.join(root,d),os.path.join(root,s))
print('restored',len(rows))
