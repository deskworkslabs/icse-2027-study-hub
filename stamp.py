#!/usr/bin/env python3
"""Adds the site header and the credit footer to every page of the seven PDFs in ./pdfs.
Run: python3 stamp.py   (idempotent: a page already carrying the stamp is skipped), then python3 build.py.

Layout, measured on these files (A4, 595 x 842 pt): page content starts at y >= 51 and each page already has its own
footer line ("<title> | Page N of M") at y 797-806. The header goes in the empty top band (baseline y = 30), the credit
line goes below the existing footer (baseline y = 826): credit at the left margin, "Page X of Y" at the right, in grey 8.5 pt.
Re-stamping: start again from the unstamped originals (git history), since a stamped file is skipped."""
import glob, sys
import pymupdf as fitz

HEAD = 'ICSE Class 10 (2027) Study Hub  |  ethanhakim.in'
FOOT = 'Shoeb Hakim  \u00b7  shoebhakim.com  \u00b7  ethanhakim.in'
GREY = (0.47, 0.49, 0.53)
SIZE = 8.5
LEFT, RIGHT = 51, 51   # the same side margins as the page's own footer
MARK = 'ICSE Class 10 (2027) Study Hub'

def clear(page, rect):
    """True when nothing (text, image or drawing other than the full-page background) touches rect."""
    if any(fitz.Rect(b[:4]).intersects(rect) for b in page.get_text('blocks')):
        return False
    for d in page.get_drawings():
        r = d['rect']
        if r.width >= page.rect.width - 1 and r.height >= page.rect.height - 1:
            continue  # page background
        if r.intersects(rect):
            return False
    return not any(fitz.Rect(i['bbox']).intersects(rect) for i in page.get_image_info())

bad = []
for f in sorted(glob.glob('pdfs/*.pdf')):
    doc = fitz.open(f)
    if MARK in doc[0].get_text():
        print('already stamped:', f); continue
    for page in doc:
        W, H = page.rect.width, page.rect.height
        font = fitz.Font('helv')
        hw, fw = font.text_length(HEAD, SIZE), font.text_length(FOOT, SIZE)
        num = f'Page {page.number + 1} of {doc.page_count}'
        nw = font.text_length(num, SIZE)
        hpt, fpt, npt = fitz.Point((W - hw) / 2, 30), fitz.Point(LEFT, H - 16), fitz.Point(W - RIGHT - nw, H - 16)
        hbox = fitz.Rect(hpt.x - 2, hpt.y - SIZE, hpt.x + hw + 2, hpt.y + 3)
        fbox = fitz.Rect(fpt.x - 2, fpt.y - SIZE, npt.x + nw + 2, fpt.y + 3)
        if not (clear(page, hbox) and clear(page, fbox)) or fpt.x + fw + 12 > npt.x:
            bad.append(f'{f} page {page.number + 1}'); continue
        page.wrap_contents()
        for pt, txt in ((hpt, HEAD), (fpt, FOOT), (npt, num)):
            page.insert_text(pt, txt, fontname='helv', fontsize=SIZE, color=GREY)
    if bad: sys.exit('space not clear, nothing saved for: ' + ', '.join(bad))
    doc.save(f + '.tmp', garbage=3, deflate=True)
    doc.close()
    import os; os.replace(f + '.tmp', f)
    print('stamped:', f)
