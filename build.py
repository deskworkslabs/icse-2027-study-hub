#!/usr/bin/env python3
"""Checks the seven PDFs in ./pdfs and stamps their sizes into index.html.
Run after the PDFs are in place: python3 build.py   (exits non-zero if any file is missing or is not a PDF)."""
import os, re, sys
FILES = ['icse_class_10_revision_plan.pdf', 'icse_class_10_pyq_solutions.pdf', 'icse_class_10_daily_timetable.pdf', 'icse_class_10_quick_reference.pdf',
         'icse_class_10_exam_day_guide.pdf', 'icse_class_10_secondary_question_bank.pdf', 'icse_class_10_night_before_capsule.pdf']
def human(n): return f'{n/1048576:.1f} MB' if n >= 1048576 else f'{max(1, round(n/1024))} KB'
html = open('index.html', encoding='utf-8').read(); bad = []
for f in FILES:
    p = os.path.join('pdfs', f)
    if not os.path.isfile(p): bad.append(f + ': missing'); continue
    n = os.path.getsize(p)
    if n == 0 or open(p, 'rb').read(5) != b'%PDF-': bad.append(f + ': empty or not a PDF'); continue
    html, k = re.subn(r'(<span class="size" data-file="' + re.escape(f) + r'">)[^<]*', lambda m: m.group(1) + 'PDF · ' + human(n), html)
    if k != 1: bad.append(f + ': no badge in index.html')
    print(f, n, human(n))
if bad: sys.exit('NOT READY:\n  ' + '\n  '.join(bad))
open('index.html', 'w', encoding='utf-8').write(html); print('index.html stamped: 7 of 7')
