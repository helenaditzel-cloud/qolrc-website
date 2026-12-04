# QoLRC website

Informational website for the Quality of Life Research Center (QoLRC), Department of Hematology, Odense University Hospital.

- English pages are in the repository root, Danish pages in `/da/`.
- All text lives in `src/content.py`. Edit it, then rebuild:

```
python3 src/build.py
```

- Collaboration map (Partners page and homepage): set `'countries'` on each study in `STUDIES`, and add countries in `MAP_COUNTRIES` or other joint work in `MAP_EXTRA` (all in `src/content.py`). The map code is `assets/js/collab-map.js`; its libraries are self-hosted in `assets/js/vendor/` and the map shapes in `assets/data/world.json`.
- Styles are in `assets/style.css`. Photos go in `assets/img/`.
- Text marked `TODO(...)` shows on the site as a yellow "To do" note until it is filled in.
- News & events: add a photo to `assets/img/news/` and a post at the top of `NEWS` in `src/content.py`. The three newest posts also appear on the homepage.
- Publications are fetched from PubMed every Monday by `.github/workflows/update-publications.yml` (edit the people in `src/fetch_publications.py`).
- Hosted with GitHub Pages (Settings, Pages, deploy from branch `main`, folder `/ (root)`).
- The site uses no cookies, no tracking and no external fonts or scripts.
