#!/usr/bin/env python3
"""Regenerate standalone translations from the established seasonal campaign pages."""

from html import escape, unescape
from pathlib import Path
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


ROOT = Path(__file__).resolve().parent.parent
SITE = "https://ewardlee.github.io/everthen-support/"
CAMPAIGNS = {
    "christmas-memories": "et_xmas_locale",
    "my-2026-story": "et_2026_locale",
    "new-year-new-stories": "et_newyear_2027_locale",
}
# Legacy anchors, SEO languages and App Store markets are separate identifiers.
LOCALES = {
    "zh-Hant-TW": ("zh-Hant-TW", "tw", "繁體中文", "相片書與短片示範（無聲）"),
    "zh-Hans-CN": ("zh-Hans", "sg", "简体中文", "电子相册与短片示例（无声）"),
    "ja": ("ja", "jp", "日本語", "フォトブックとショート動画の作例（音声なし）"),
    "ko": ("ko", "kr", "한국어", "포토북과 짧은 영상 예시 (무음)"),
    "vi": ("vi", "vn", "Tiếng Việt", "Mẫu sách ảnh và phim ngắn (không có tiếng)"),
    "fr-FR": ("fr-FR", "fr", "Français", "Exemple de livre photo et de film court (sans son)"),
    "de-DE": ("de-DE", "de", "Deutsch", "Beispiel für ein Fotobuch und einen Kurzfilm (ohne Ton)"),
    "es-ES": ("es-ES", "es", "Español", "Ejemplo de fotolibro y vídeo corto (sin sonido)"),
    "it": ("it", "it", "Italiano", "Esempio di fotolibro e breve video (senza audio)"),
    "pt-BR": ("pt-BR", "br", "Português do Brasil", "Exemplo de álbum de fotos e vídeo curto (sem áudio)"),
}
SEARCH_DESCRIPTORS = {
    "zh-Hant-TW": "在 iPhone 製作數碼相片書或回憶短片。",
    "zh-Hans": "在 iPhone 上制作电子相册或回忆短片。",
    "ja": "iPhoneでデジタルフォトブックや思い出のショート動画に。",
    "ko": "iPhone에서 디지털 포토북이나 짧은 추억 영상으로 만들어 보세요.",
    "vi": "Tạo sách ảnh kỹ thuật số hoặc phim kỷ niệm ngắn trên iPhone.",
    "fr-FR": "Créez un livre photo numérique ou un court film sur iPhone.",
    "de-DE": "Gestalte ein digitales Fotobuch oder einen kurzen Erinnerungsfilm auf dem iPhone.",
    "es-ES": "Crea un fotolibro digital o un vídeo de recuerdos en tu iPhone.",
    "it": "Crea un fotolibro digitale o un breve video di ricordi su iPhone.",
    "pt-BR": "Crie um álbum de fotos digital ou um vídeo de lembranças no iPhone.",
}
SECTION = re.compile(r'(<section lang="([\w-]+)" id="\2">)(.*?)</section>', re.S)
ALTERNATES = re.compile(r'  <!-- Locale alternates -->\n.*?  <!-- End locale alternates -->\n', re.S)
SITEMAP_LOCALES = re.compile(r'  <!-- Seasonal locales -->\n.*?  <!-- End seasonal locales -->\n', re.S)


def absolute_url(campaign, locale=""):
    return f"{SITE}{campaign}/" + (f"{locale.lower()}/" if locale else "")


def alternate_links(campaign):
    languages = [("en", ""), ("x-default", "")]
    languages.extend((info[0], info[0]) for info in LOCALES.values())
    return "\n".join(
        f'  <link rel="alternate" hreflang="{language}" href="{absolute_url(campaign, path)}">'
        for language, path in languages
    )


def translation_sections(page):
    sections = {
        match[2]: re.sub(r'<h2><a href="[a-z-]+/">(.*?)</a></h2>', r'<h2>\1</h2>', match[3])
        for match in SECTION.finditer(page)
    }
    if set(sections) != set(LOCALES):
        raise ValueError("The campaign source must contain exactly the expected locale sections.")
    return sections


def track_store_link(body, campaign, expected_market):
    def replace(match):
        url = urlsplit(unescape(match[1]))
        expected = f"/{expected_market}/app/id6846756552"
        params = dict(parse_qsl(url.query))
        if url.path != expected or params.get("pt") != "129113461" or "ct" not in params:
            raise ValueError(f"Unexpected App Store destination: {url.geturl()}")
        params["ct"] = f"{CAMPAIGNS[campaign]}_{expected_market}"
        return f'href="{escape(urlunsplit(url._replace(query=urlencode(params))))}"'

    rendered, count = re.subn(r'href="(https://apps\.apple\.com/[^\"]+)"', replace, body)
    if count != 1:
        raise ValueError(f"Expected exactly one App Store link for {campaign}/{expected_market}.")
    return rendered


def render_translation(campaign, anchor, sources, translations):
    locale, market, _, demo = LOCALES[anchor]
    body = translations[campaign][anchor]
    title = re.search(r"<h2>(.*?)</h2>", body)[1]
    lead = unescape(re.search(r"<p>(.*?)</p>", body)[1])
    description = escape(f"{lead} {SEARCH_DESCRIPTORS[locale]}")
    css = re.search(r"<style>(.*?)</style>", sources[campaign], re.S)[1]
    body = track_store_link(re.sub(r"\s*<h2>.*?</h2>", "", body, count=1).rstrip(), campaign, market)
    nav = ['<a lang="en" href="../">English</a>']
    nav.extend(
        f'<a lang="{lang}" href="../{lang.lower()}/">{name}</a>'
        for lang, _, name, _ in LOCALES.values() if lang != locale
    )
    neighbors = [
        f'<a href="../../{other}/{locale.lower()}/">{re.search(r"<h2>(.*?)</h2>", sections[anchor])[1]}</a>'
        for other, sections in translations.items() if other != campaign
    ]
    return f'''<!doctype html>
<html lang="{locale}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | EverThen</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{absolute_url(campaign, locale)}">
{alternate_links(campaign)}
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title} | EverThen">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{absolute_url(campaign, locale)}">
  <meta property="og:site_name" content="EverThen">
  <meta property="og:image" content="{SITE}my-2026-story/everthen-app-icon.jpg">
  <meta property="og:image:alt" content="EverThen">
  <meta name="twitter:card" content="summary">
  <style>{css}</style>
</head>
<body>
<main>
  <div class="intro">
    <div>
      <header>
        <p>EverThen</p>
        <h1>{title}</h1>
      </header>{body}
      <nav><p>{' · '.join(nav)}</p></nav>
    </div>
    <figure class="story-preview">
      <video controls playsinline preload="none" poster="../../my-2026-story/preview-poster.jpg" width="886" height="1920" aria-labelledby="preview-caption">
        <source src="../../my-2026-story/app-store-preview.mp4" type="video/mp4">
        <a href="../../my-2026-story/app-store-preview.mp4">{demo}</a>
      </video>
      <figcaption id="preview-caption">{demo}</figcaption>
    </figure>
  </div>
  <footer>
    <p>{' · '.join(neighbors)}</p>
    <p><small><a href="../../">EverThen</a></small></p>
  </footer>
</main>
</body>
</html>
'''


def main():
    sources = {campaign: (ROOT / campaign / "index.html").read_text() for campaign in CAMPAIGNS}
    translations = {campaign: translation_sections(page) for campaign, page in sources.items()}
    for campaign, page in sources.items():
        page = ALTERNATES.sub("", page)
        alternate_block = f"  <!-- Locale alternates -->\n{alternate_links(campaign)}\n  <!-- End locale alternates -->\n"
        page = page.replace('  <meta property="og:type"', alternate_block + '  <meta property="og:type"', 1)
        for anchor, (locale, _, _, _) in LOCALES.items():
            body = translations[campaign][anchor]
            title = re.search(r"<h2>(.*?)</h2>", body)[1]
            linked_body = body.replace(f"<h2>{title}</h2>", f'<h2><a href="{locale.lower()}/">{title}</a></h2>', 1)
            # Keep every original section ID and storefront link for prior inbound URLs.
            original = re.search(rf'(<section lang="[\w-]+" id="{anchor}">)(.*?)</section>', page, re.S)
            page = page[:original.start(2)] + linked_body + page[original.end(2):]
            output = ROOT / campaign / locale.lower() / "index.html"
            output.parent.mkdir(exist_ok=True)
            output.write_text(render_translation(campaign, anchor, sources, translations))
        (ROOT / campaign / "index.html").write_text(page)

    sitemap = ROOT / "sitemap.xml"
    original = SITEMAP_LOCALES.sub("", sitemap.read_text())
    urls = [absolute_url(campaign, info[0]) for campaign in CAMPAIGNS for info in LOCALES.values()]
    block = "\n".join(f"  <url><loc>{url}</loc></url>" for url in urls)
    sitemap.write_text(original.replace("</urlset>", f"  <!-- Seasonal locales -->\n{block}\n  <!-- End seasonal locales -->\n</urlset>"))


if __name__ == "__main__":
    main()
