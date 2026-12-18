# sebastianvogel.at

Static website, published with GitHub Pages from the `main` branch.

## Moniq website

Cloudflare Pages publishes the static files in `moniq/` at [moniq.cc](https://moniq.cc).
Edit the shared templates, translated landing-page copy, and legal text in `scripts/moniq-site/`.
Shared colors, navigation, footer, and document styles are in `moniq/assets/moniq.css`.
Gallery and landing-page styles are in `moniq/assets/landing.css`.

Run `python3 scripts/moniq-site/build.py` from the repository root and commit the regenerated
HTML and sitemap alongside the sources. Run the same command with `--check` to check for stale
generated files. Cloudflare serves the checked-in pages directly.
