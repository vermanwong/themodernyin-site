# themodernyin.com

Static site for The Modern Yin, hosted on GitHub Pages (repo: vermanwong/themodernyin-site).

- `index.html`: homepage. `workshops.html`: workshops page for HR buyers.
- `assets/`: logos, `site.css`, `site.js` (essays list and exit-intent subscribe prompt), `essays.json`.
- `scripts/fetch_essays.py` + `.github/workflows/essays.yml`: daily job that pulls the latest Substack posts into `assets/essays.json`.
- `CNAME`: custom domain `www.themodernyin.com`.
