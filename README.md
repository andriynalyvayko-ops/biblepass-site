# BiblePass website

Source of https://biblepass.app: home page, Bible in a Year reading plan, Privacy Policy, Terms of Use, Support.

- `build.py` builds the pages into `_site/` (plain HTML, no dependencies).
- `settings.json`: domain, contact email, publisher, App Store link.
- Every push to `main` builds and publishes the site through GitHub Pages.
- `plan.py`: the Bible in a Year plan (1,189 chapters over 365 days), used by the page and the PDF.
- `scripts/make_plan_pdf.py 2027`: rebuilds the printable PDF in `static/` (needs reportlab). Change the year in `build.py` (PLAN_YEAR) and rerun it each December.
