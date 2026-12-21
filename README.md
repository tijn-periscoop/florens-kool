# Florens Kool – portfolio website

Static portfolio site for painter Florens Kool, hosted with GitHub Pages.

## Structure
- `data/projects.json` – all projects (title, year, categories, images, texts, works). **Edit this file to change content.**
- `img/` – images.
- `build.py` – generates the pages from `data/projects.json`. A GitHub Action runs it automatically on every push that changes the data, so you don't need to run it yourself.
- Generated pages: `index.html` (home), `work/` (overview with filter + grid/list), `project/<slug>/` (one page per project), `information/`, `contact/`.
- `assets/style.css`, `assets/site.js` – shared styling and behaviour.

## Adding a project
1. Upload the image(s) to `img/`.
2. Add an entry to `data/projects.json` (copy an existing one). Block types: `single`, `pair`, `wide`, `quad`, `full`.
3. Commit – the site rebuilds itself.
