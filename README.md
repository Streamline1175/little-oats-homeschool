# littleoatlearners.com

The website for Little Oat Learners: plain HTML, CSS and JavaScript, no build step.
GitHub Pages serves the `main` branch, so **everything in this repository is public** and a push is live in about a minute.

- Menu and footer: change them in `scripts/site_shell.py`, then run `python3 scripts/site_shell.py`. It rewrites every page.
- Prices: typed by hand in `index.html`, `oatsmart.html`, `pricing.html` and each app's own page.
- Home links: always `/`, never `index.html`. On Android, the Co-op Connect app opens addresses that start with `/i`.
- Styles: `css/layout.css` loads last. Raise its `?v=` number in `scripts/site_shell.py` after a change.
- `404.html` also opens co-op invites (`/i/CODE`). `premium.html`, `shop.html`, `daily-planner.html` and `resources.html` forward to newer pages.
- See it locally: `python3 -m http.server 8000`

Server code, setup guides and keys don't belong here.
