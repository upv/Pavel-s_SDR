# Publication website

The public site is served from `main:/docs` by GitHub Pages at https://upv.github.io/Pavel-s_SDR/.

The reviewed report in `publications/5g-testbed-part-1/article.md` is the content source. The existing PDF remains the version of record and must retain its published SHA-256. Do not copy private experiment results, journals, credentials or workspace directories into the site.

To rebuild after a reviewed content or presentation change:

```sh
python3 -m pip install -r scripts/publications-requirements.txt
python3 scripts/build_publications.py
```

The builder copies an explicit public-file allowlist, converts the article to static HTML, renders the four existing diagrams as SVG, and writes citation metadata and a sitemap. The SVG renderer supports the four reviewed diagram structures; changes to their topology require updating and checking its layout. No client-side library or analytics service is required. Commit the generated `docs/` output together with source changes.

Check all relative links and section anchors, compare the PDF hash with `publications/5g-testbed-part-1/SHA256SUMS`, and preview the home page and article on desktop and mobile before publishing. The root repository license is separate from the publication license. Preserve the third-party OpenAirInterface illustration credit and exception.

Pages uses **Deploy from a branch**, branch **main**, folder **/docs**. Search inclusion and ranking remain the responsibility of external search engines; a successful deployment does not establish indexing.
