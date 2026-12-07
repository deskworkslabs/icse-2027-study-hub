#!/usr/bin/env python3
"""Adds the site header and the credit footer to every page of the seven PDFs in ./pdfs.
Run: python3 stamp.py   (idempotent: a page already carrying the stamp is skipped), then python3 build.py.

Layout, measured on these files (A4, 595 x 842 pt): page content starts at y >= 51 and each page already has its own
footer line ("<title> | Page N of M") at y 797-806. The header goes in the empty top band (baseline y = 30), the credit
line goes below the existing footer (baseline y = 826): credit at the left margin, in grey 8.5 pt. No page number is added: each page already shows its own "Page N of M".
Re-stamping: start again from the unstamped originals (git history), since a stamped file is skipped.

Since 7 Dec 2026 the script always starts from the unstamped originals kept in git (commit 7c9f524), so it can be re-run
at any time. It also adds a light diagonal watermark ("shoebhakim.com · ethanhakim.in", 40 degrees, grey, 7 % opacity)
underneath the page text, and writes the document properties (title, author, subject, keywords, creator, producer).
To sit under the text, the watermark is drawn first; the page's own plain-white background fill, which would paint over
it, is turned into a no-paint rectangle (the page is white anyway, so nothing else changes)."""
import glob, os, re, subprocess, sys
import pymupdf as fitz

HEAD = 'ICSE Class 10 (2027) Study Hub  |  ethanhakim.in'
FOOT = 'Shoeb Hakim  \u00b7  shoebhakim.com  \u00b7  ethanhakim.in'
GREY = (0.47, 0.49, 0.53)
SIZE = 8.5
LEFT = 51   # the same left margin as the page's own footer
MARK = 'ICSE Class 10 (2027) Study Hub'
ORIGINALS = '7c9f524'
WM = 'shoebhakim.com  \u00b7  ethanhakim.in'
META = {'author': 'Shoeb Hakim', 'creator': 'shoebhakim.com | ethanhakim.in', 'producer': 'DeskWorksLabs (shoebhakim.com)',
        'subject': 'ICSE Class 10 (Feb 2027) Study Hub \u2014 Open Student Resource', 'keywords': 'ICSE 2027, shoebhakim.com, ethanhakim.in, Study Hub'}
WHITE_BG = re.compile(rb'(1 1 1 rg\n(?:/G\d+ gs\n)?[\d.]+ [\d.]+ [\d.]+ [\d.]+ re\n)f\n')

def watermark(page):
    """Draws the diagonal watermark underneath everything on the page."""
    xref = page.get_contents()[0]
    stream = page.parent.xref_stream(xref)
    new, n = WHITE_BG.subn(rb'\1n\n', stream, count=1)
    if n != 1: sys.exit(f'no plain white background found on page {page.number + 1}; watermark would be hidden')
    page.parent.update_stream(xref, new)
    W, H = page.rect.width, page.rect.height
    size = 34; tl = fitz.Font('helv').text_length(WM, size)
    c = fitz.Point(W / 2, H / 2)
    page.insert_text(fitz.Point(c.x - tl / 2, c.y + size * 0.35), WM, fontname='helv', fontsize=size, color=(0.6, 0.62, 0.66),
                     fill_opacity=0.07, morph=(c, fitz.Matrix(40)), overlay=False)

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
    orig = subprocess.run(['git', 'show', f'{ORIGINALS}:{f}'], capture_output=True, check=True).stdout
    doc = fitz.open(stream=orig, filetype='pdf')
    if MARK in doc[0].get_text(): sys.exit('the original is already stamped: ' + f)
    title = doc.metadata.get('title') or ''
    if not title: sys.exit('no title in ' + f)
    for page in doc:
        watermark(page)
        W, H = page.rect.width, page.rect.height
        font = fitz.Font('helv')
        hw, fw = font.text_length(HEAD, SIZE), font.text_length(FOOT, SIZE)
        hpt, fpt = fitz.Point((W - hw) / 2, 30), fitz.Point(LEFT, H - 16)
        hbox = fitz.Rect(hpt.x - 2, hpt.y - SIZE, hpt.x + hw + 2, hpt.y + 3)
        fbox = fitz.Rect(fpt.x - 2, fpt.y - SIZE, fpt.x + fw + 2, fpt.y + 3)
        if not (clear(page, hbox) and clear(page, fbox)):
            bad.append(f'{f} page {page.number + 1}'); continue
        page.wrap_contents()
        for pt, txt in ((hpt, HEAD), (fpt, FOOT)):
            page.insert_text(pt, txt, fontname='helv', fontsize=SIZE, color=GREY)
    if bad: sys.exit('space not clear, nothing saved for: ' + ', '.join(bad))
    doc.set_metadata({**doc.metadata, 'title': title, **META})
    doc.save(f + '.tmp', garbage=3, deflate=True)
    doc.close()
    os.replace(f + '.tmp', f)
    print('stamped:', f)
