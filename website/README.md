# Documentation website

The root `README.md` and all `docs/**/*.md` files are authoritative.
HTML, navigation and the search index are generated; do not edit them.

## Local preview

From the repository root:

```bash
uv run --no-project --script website/test_build.py
uv run --no-project --script website/build.py --output build/website
python -m http.server 8000 --directory build/website
```

Open <http://localhost:8000>. The output directory must be empty before
building. Remove the previous generated `build/website` directory or
choose a different output directory to rebuild. The root `.gitignore`
already excludes `build/`.

The scripts declare isolated dependencies using PEP 723. They do not
install ApplyPilot or modify the root `uv.lock`.

## Deployment

Select **GitHub Actions** in Settings → Pages → Build and deployment.
The Documentation workflow builds on pushes and pull requests to `main`
and publishes only from `main`, including manual runs. Repository source
links point at the checked-out commit in deployed pages.

## Rendering

Use ordinary relative Markdown links, including heading fragments.
Links to published Markdown are rewritten to relative HTML URLs; links
outside the documentation are directed to GitHub at the build revision.
Unresolved links emit warnings without changing the source files.
Heading IDs approximate GitHub's slug convention and disambiguate repeats.

The website uses static HTML and CSS with JavaScript enhancements for
section tracking, document search, theme selection, Mermaid, KaTeX and
syntax highlighting. The latter three use version-pinned CDN assets;
without them, the document text and original code remain readable.

Only publish trusted repository Markdown: the builder preserves raw HTML.
The generated search index contains the same public documentation text.
