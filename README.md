# ICSE Class 10 Study Hub (February 2027)

A static page that lists seven study PDFs for the ICSE Class 10 board exams, with View Online and Download buttons.
Live at https://ethanhakim.com (GitHub Pages, `main` branch, root folder).

- `index.html`, `style.css`: the page; no external libraries, fonts or scripts.
- `pdfs/`: the seven PDFs under fixed file names.
- `build.py`: checks that all seven PDFs are present and real PDFs, and writes their sizes into the card badges. Run it after replacing any PDF.
- `CNAME`: the custom domain (`ethanhakim.com`). `.nojekyll`: serve files as they are.
