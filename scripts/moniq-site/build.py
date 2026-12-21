"""Generate the static Moniq site from shared templates and localized content."""

import argparse
from html import escape
import json
from pathlib import Path
from string import Template
from textwrap import indent

SOURCE = Path(__file__).resolve().parent
SITE = SOURCE.parents[1] / "moniq"
ORIGIN = "https://moniq.cc"
LANGUAGES = {
    "en": ("English", "en_US", "us", "USD"),
    "de": ("Deutsch", "de_DE", "de", "EUR"),
    "fr": ("Français", "fr_FR", "fr", "EUR"),
}
PAGE = Template((SOURCE / "page.html").read_text(encoding="utf-8"))
LANDING = Template((SOURCE / "landing.html").read_text(encoding="utf-8"))
SUPPORT_ADDRESS = "support@moniq.cc"
APP_STORE = "https://apps.apple.com/app/apple-store/id6762153392?pt=128768584&ct=web-{lang}&mt=8"


def route(lang, name=""):
    prefix = "/" if lang == "en" else f"/{lang}/"
    return prefix + name


def support_link(label=None, css_class=None):
    address = "".join(f"&#{ord(char)};" for char in SUPPORT_ADDRESS)
    text = escape(label) if label else address
    attribute = f' class="{css_class}"' if css_class else ""
    return f'<!--email_off--><a{attribute} href="mailto:{address}">{text}</a><!--/email_off-->'


def anchor(href, label, lang=None, current=False):
    language = f' lang="{lang}" hreflang="{lang}"' if lang else ""
    active = ' aria-current="page"' if current else ""
    return f'    <a href="{href}"{language}{active}>{escape(label)}</a>\n'


def landing(lang, copy, canonical, currency):
    store = APP_STORE.format(lang=lang)
    data = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "Moniq",
        "url": canonical,
        "description": copy["description"],
        "applicationCategory": "FinanceApplication",
        "operatingSystem": "iOS",
        "inLanguage": lang,
        "image": f"{ORIGIN}/assets/moniq-icon.png",
        "installUrl": store,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": currency},
    }
    assets = (
        '  <link rel="stylesheet" href="/assets/landing.css?v=2">\n'
        '  <script defer src="/assets/gallery.js"></script>\n'
        '  <script type="application/ld+json">\n'
        + indent(json.dumps(data, ensure_ascii=False, indent=2), "  ")
        + "\n  </script>\n"
    )
    body = LANDING.substitute(
        {key: escape(value) for key, value in copy.items()},
        store_url=escape(store),
        image_suffix="" if lang == "en" else f"-{lang}",
    )
    return "<main>\n" + body + "</main>", assets


def document(name, heading, support):
    body = Template((SOURCE / f"{name}.html").read_text(encoding="utf-8"))
    return (
        f'<main class="document">\n  <h1>{escape(heading)}</h1>\n'
        + indent(body.substitute(support_link=support), "  ")
        + "</main>"
    )


def render(lang, name, copy):
    _, locale, _, currency = LANGUAGES[lang]
    path = "/impressum" if name == "impressum" else route(lang, name)
    canonical = ORIGIN + path
    support = support_link()
    assets = ""
    if not name:
        title = copy["title"]
        description = copy["description"]
        social = copy["social_description"]
        content, assets = landing(lang, copy, canonical, currency)
    elif name == "impressum":
        title = "Impressum / Legal Notice / Mentions légales — Moniq"
        description = social = "Impressum, legal notice and mentions légales for moniq.cc. Contact the operator of the Moniq website."
        content = document(name, "Impressum", support)
    else:
        heading = copy[f"{name}_title_doc"]
        title = heading + " — Moniq"
        description = social = copy[f"{name}_description"]
        content = document(f"{name}-{lang}", heading, support)

    language_page = "" if name == "impressum" else name
    languages = "".join(
        anchor(route(code, language_page), label, lang=code, current=lang == code and name != "impressum")
        for code, (label, _, _, _) in LANGUAGES.items()
    )
    alternates = ""
    if name != "impressum":
        alternate_routes = {code: route(code, name) for code in LANGUAGES}
        alternate_routes["x-default"] = route("en", name)
        alternates = "".join(
            f'  <link rel="alternate" hreflang="{code}" href="{ORIGIN}{url}">\n'
            for code, url in alternate_routes.items()
        )
    footer = "".join(
        anchor(route(lang, page), copy[f"{page}_title_doc"], current=name == page)
        for page in ("privacy", "terms")
    ) + anchor("/impressum", copy["impressum_label"], current=name == "impressum")

    stats_path = "/moniq" + path
    if lang == "en" and name in ("privacy", "terms"):
        stats_path += ".html"
    return PAGE.substitute(
        lang=lang, canonical=canonical, title=escape(title), description=escape(description),
        social_description=escape(social), og_locale=locale, page_assets=assets,
        alternates=alternates, stats_settings=json.dumps({"path": stats_path}, separators=(",", ":")),
        home=route(lang), language_label=escape(copy["language_label"]), language_links=languages,
        main=content, made_in_eu=escape(copy["made_in_eu"]), footer_links=footer, contact_link=support_link(copy["contact"], "contact-button"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if checked-in HTML is out of date")
    check = parser.parse_args().check
    outputs = {}
    locations = []
    for lang in LANGUAGES:
        copy = json.loads((SOURCE / f"{lang}.json").read_text(encoding="utf-8"))
        for name in ("", "privacy", "terms"):
            url = route(lang, name)
            relative = url.lstrip("/") + ("index.html" if not name else ".html")
            outputs[relative] = render(lang, name, copy)
            locations.append(url)
        if lang == "de":
            outputs["impressum.html"] = render(lang, "impressum", copy)
    locations.append("/impressum")
    outputs["sitemap.xml"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{ORIGIN}{url}</loc></url>\n" for url in locations)
        + "</urlset>\n"
    )
    for relative, content in outputs.items():
        path = SITE / relative
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                parser.exit(1, f"Out of date: {path}\n")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
