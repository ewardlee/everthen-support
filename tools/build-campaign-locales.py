#!/usr/bin/env python3
"""Regenerate standalone translations from the established campaign pages."""

from html import escape, unescape
from pathlib import Path
import re
from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parent.parent
SITE = "https://ewardlee.github.io/everthen-support/"
SEASONAL_CAMPAIGNS = {
    "christmas-memories": "et_xmas_locale",
    "my-2026-story": "et_2026_locale",
    "new-year-new-stories": "et_newyear_2027_locale",
}
EVERGREEN_CAMPAIGNS = {
    "travel-memories": "et_travel_locale",
    "our-love-story": "et_love_locale",
    "my-child-growing-up": "et_growing_up_locale",
}
CAMPAIGNS = {**SEASONAL_CAMPAIGNS, **EVERGREEN_CAMPAIGNS}
STILL_IMAGES = {
    "travel-memories": "05-Film.jpg",
    "our-love-story": "05-Film.jpg",
    "my-child-growing-up": "02-Story.jpg",
}
# Legacy anchors, SEO languages and App Store markets are separate identifiers.
LOCALES = {
    "zh-Hant-TW": ("zh-Hant-TW", "tw", "繁體中文", "無聲示範：先看家庭相片書，再看海邊日落短片。"),
    "zh-Hans-CN": ("zh-Hans", "sg", "简体中文", "无声演示：先看家庭电子相册，再看海边日落短片。"),
    "ja": ("ja", "jp", "日本語", "家族のフォトブックと、海辺の夕暮れを映したショート動画の作例（音声なし）"),
    "ko": ("ko", "kr", "한국어", "가족 포토북에 이어 바닷가 노을을 담은 짧은 영상이 나옵니다. 소리는 없습니다."),
    "vi": ("vi", "vn", "Tiếng Việt", "Xem mẫu sách ảnh gia đình, sau đó là phim ngắn về hoàng hôn bên biển. Video không có tiếng."),
    "fr-FR": ("fr-FR", "fr", "Français", "Un livre photo de famille, puis un court film sur un coucher de soleil au bord de la mer. La vidéo est sans son."),
    "de-DE": ("de-DE", "de", "Deutsch", "Erst ein Familienfotobuch, dann ein kurzer Film vom Sonnenuntergang am Meer. Das Video ist ohne Ton."),
    "es-ES": ("es-ES", "es", "Español", "Primero, un fotolibro familiar. Después, un vídeo corto de una puesta de sol junto al mar. La demostración no tiene sonido."),
    "it": ("it", "it", "Italiano", "Prima un fotolibro di famiglia, poi un breve video di un tramonto sul mare. Il filmato è senza audio."),
    "pt-BR": ("pt-BR", "br", "Português do Brasil", "Primeiro, um álbum de fotos de família. Depois, um vídeo curto do pôr do sol à beira-mar. A demonstração não tem som."),
}
SEARCH_DESCRIPTORS = {
    "zh-Hant-TW": "用 iPhone 製作數位相片書或回憶短片。",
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
CHRISTMAS_SHARE_COPY = {
    "en": ("Christmas in five photos", "Pick five moments from Christmas. Preview the first photo book or short film free on iPhone."),
    "zh-Hant-TW": ("五張相片，留住今年聖誕", "從上菜前到散場後，挑五張想留下的相片，在 iPhone 免費預覽相片書或回憶短片。"),
    "zh-Hans": ("用五张照片记下今年圣诞", "从餐桌到散场，挑五张舍不得忘的照片，在 iPhone 免费预览电子相册或回忆短片。"),
    "ja": ("クリスマスの思い出を写真5枚で", "今年のクリスマスから写真を5枚。iPhoneで最初のフォトブックやショート動画を無料でプレビュー。"),
    "ko": ("크리스마스 추억을 사진 다섯 장으로", "성탄절의 다섯 순간을 골라 iPhone에서 첫 포토북이나 짧은 영상을 무료로 미리 보세요."),
    "vi": ("Kỷ niệm Noel qua năm tấm ảnh", "Chọn năm khoảnh khắc đêm Noel và xem thử miễn phí sách ảnh hoặc phim ngắn đầu tiên trên iPhone."),
    "fr-FR": ("Noël en cinq photos", "Gardez cinq moments de Noël. Prévisualisez gratuitement votre premier livre photo ou film court sur iPhone."),
    "de-DE": ("Weihnachten in fünf Fotos", "Wähle fünf Weihnachtsmomente und sieh dir dein erstes Fotobuch oder deinen kurzen Film gratis auf dem iPhone an."),
    "es-ES": ("Tu Navidad en cinco fotos", "Elige cinco momentos de estas fiestas y previsualiza gratis tu primer fotolibro digital o vídeo corto en iPhone."),
    "it": ("Il tuo Natale in cinque foto", "Scegli cinque scatti delle feste. Guarda gratis l’anteprima del tuo primo fotolibro o breve video su iPhone."),
    "pt-BR": ("Seu Natal em cinco fotos", "Da cozinha antes da ceia à manhã seguinte. Veja de graça a prévia do seu primeiro fotolivro ou filme curto no iPhone."),
}
ANNUAL_SHARE_COPY = {
    "en": ("Your 2026 in five photos", "Pick five photos that feel like your year. Preview your first photo book or short film free on iPhone."),
    "zh-Hant-TW": ("用五張相片回顧你的 2026", "挑五張一看就想起今年的相片，在 iPhone 免費預覽你的第一本相片書或回憶短片。"),
    "zh-Hans": ("五张照片，回顾你的 2026", "从手机里挑五张最像今年的照片，在 iPhone 免费预览第一本电子相册或回忆短片。"),
    "ja": ("写真5枚で振り返る、あなたの2026年", "今年を思い出す写真を5枚。iPhoneで最初のフォトブックや短い動画を無料でプレビュー。"),
    "ko": ("사진 다섯 장으로 돌아보는 2026년", "올해가 떠오르는 사진을 골라 iPhone에서 첫 포토북이나 짧은 영상을 무료로 미리 보세요."),
    "vi": ("Năm 2026 của bạn qua năm tấm ảnh", "Chọn năm tấm ảnh gợi nhớ cả năm và xem thử miễn phí sách ảnh hoặc phim ngắn đầu tiên trên iPhone."),
    "fr-FR": ("Votre année 2026 en cinq photos", "Choisissez cinq images de votre année. Prévisualisez gratuitement votre premier livre photo ou film court sur iPhone."),
    "de-DE": ("Dein Jahr 2026 in fünf Fotos", "Wähle fünf Bilder aus deinem Jahr. Sieh dir dein erstes Fotobuch oder deinen kurzen Film gratis auf dem iPhone an."),
    "es-ES": ("Tu 2026 en cinco fotos", "Elige cinco momentos de tu año y previsualiza gratis tu primer fotolibro digital o vídeo corto en iPhone."),
    "it": ("Il tuo 2026 in cinque scatti", "Scegli cinque foto che raccontano il tuo anno. Guarda gratis l’anteprima del primo fotolibro o breve video su iPhone."),
    "pt-BR": ("Seu 2026 em cinco fotos", "Escolha cinco fotos com a cara do seu ano. Veja de graça a prévia do primeiro fotolivro ou filme curto no iPhone."),
}
NEW_YEAR_SHARE_COPY = {
    "en": ("Start your 2027 story with one photo", "Start with one photo. Choose up to five in total and preview your first photo book or short film free on iPhone."),
    "zh-Hant-TW": ("用一張相片開啟你的 2027", "從第一張相片開始，最多選五張，在 iPhone 免費預覽新年的第一本相片書或回憶短片。"),
    "zh-Hans": ("用第一张照片开始你的 2027", "从一张照片开始，最多选五张，在 iPhone 免费预览新年的第一本电子相册或回忆短片。"),
    "ja": ("お正月の一枚から始める2027年", "初詣や家族の写真を5枚まで。iPhoneで新年のフォトブックや短い動画を無料でプレビュー。"),
    "ko": ("2027년의 첫 사진으로 시작해요", "새해 첫 사진부터 다섯 장까지 골라 iPhone에서 첫 포토북이나 짧은 영상을 무료로 미리 보세요."),
    "vi": ("Bắt đầu năm 2027 bằng một tấm ảnh", "Chọn tối đa năm ảnh đầu năm và xem thử miễn phí sách ảnh hoặc phim ngắn đầu tiên trên iPhone."),
    "fr-FR": ("Votre première photo de 2027", "Commencez avec une photo. Avec cinq photos au plus, prévisualisez votre premier livre photo ou film gratuitement sur iPhone."),
    "de-DE": ("Dein erstes Foto für 2027", "Beginne mit einem Bild. Sieh dir dein erstes Fotobuch oder deinen Film mit bis zu fünf Fotos gratis auf dem iPhone an."),
    "es-ES": ("Tu primera foto de 2027", "De las campanadas a Reyes, elige hasta cinco fotos. Previsualiza gratis tu primer fotolibro o vídeo corto en iPhone."),
    "it": ("Il tuo 2027 inizia con una foto", "Inizia con uno scatto e scegline fino a cinque. Guarda gratis l’anteprima del primo fotolibro o breve video su iPhone."),
    "pt-BR": ("A primeira foto do seu 2027", "Da virada aos primeiros dias, escolha até cinco fotos. Veja de graça a prévia do primeiro fotolivro ou filme no iPhone."),
}
SEASONAL_SHARE_COPY = {
    "christmas-memories": CHRISTMAS_SHARE_COPY,
    "my-2026-story": ANNUAL_SHARE_COPY,
    "new-year-new-stories": NEW_YEAR_SHARE_COPY,
}
STILL_DESCRIPTIONS = {
    "zh-Hant-TW": ("EverThen 內的家庭相片書示例", "EverThen 內的海邊日落回憶短片示例"),
    "zh-Hans": ("EverThen 内的家庭电子相册示例", "EverThen 内的海边日落回忆短片示例"),
    "ja": ("EverThenの家族のフォトブック作例", "EverThenの海辺の夕暮れを映した動画の作例"),
    "ko": ("EverThen의 가족 포토북 예시", "EverThen의 바닷가 노을 영상 예시"),
    "vi": ("Mẫu sách ảnh gia đình trong EverThen", "Mẫu phim hoàng hôn bên bờ biển trong EverThen"),
    "fr-FR": ("Exemple de livre photo de famille dans EverThen", "Exemple de film d’un coucher de soleil au bord de la mer dans EverThen"),
    "de-DE": ("Beispiel für ein Familienfotobuch in EverThen", "Beispiel für einen Film vom Sonnenuntergang am Meer in EverThen"),
    "es-ES": ("Ejemplo de fotolibro familiar en EverThen", "Ejemplo de vídeo de una puesta de sol junto al mar en EverThen"),
    "it": ("Esempio di fotolibro di famiglia in EverThen", "Esempio di video di un tramonto sul mare in EverThen"),
    "pt-BR": ("Exemplo de álbum de fotos de família no EverThen", "Exemplo de vídeo do pôr do sol à beira-mar no EverThen"),
}
SHARE_LABELS = {
    "zh-Hant-TW": ("分享這個頁面", "複製頁面連結", "連結已複製。", "請複製已選取的連結。"),
    "zh-Hans": ("分享此页", "复制页面链接", "链接已复制。", "请复制选中的链接。"),
    "ja": ("このページを共有", "ページのリンクをコピー", "リンクをコピーしました。", "選択したリンクをコピーしてください。"),
    "ko": ("이 페이지 공유", "페이지 링크 복사", "링크를 복사했어요.", "선택된 링크를 복사하세요."),
    "vi": ("Chia sẻ trang này", "Sao chép liên kết", "Đã sao chép liên kết.", "Hãy sao chép liên kết đã chọn."),
    "fr-FR": ("Partager cette page", "Copier le lien", "Lien copié.", "Copiez le lien sélectionné."),
    "de-DE": ("Diese Seite teilen", "Link kopieren", "Link kopiert.", "Kopiere den markierten Link."),
    "es-ES": ("Compartir esta página", "Copiar el enlace", "Enlace copiado.", "Copia el enlace seleccionado."),
    "it": ("Condividi questa pagina", "Copia il link", "Link copiato.", "Copia il link selezionato."),
    "pt-BR": ("Compartilhar esta página", "Copiar o link", "Link copiado.", "Copie o link selecionado."),
}
ANNUAL_FEEDBACK = {
    "zh-Hant-TW": ("哪個版本你會想留下？", "試過後，歡迎來信告訴我們你會留相片書還是短片。用一兩句話就好，照片留在自己的手機上。", "私下回饋"),
    "zh-Hans": ("你更想留下哪一种？", "试过后，欢迎来信告诉我们你会留下电子相册还是短片。写一两句就好，照片可以留在自己的手机上。", "发送私下反馈"),
    "ja": ("残しておきたいのは、どちらですか？", "試したあと、フォトブックと短い動画のどちらを残したいか教えてください。ひと言で十分です。写真は送らなくて大丈夫です。", "メールで感想を送る"),
    "ko": ("어느 쪽을 간직하고 싶으세요?", "써 보신 뒤 포토북과 짧은 영상 중 무엇을 간직하고 싶은지 알려 주세요. 한두 문장이면 충분해요. 사진은 보내지 않으셔도 됩니다.", "이메일로 의견 보내기"),
    "vi": ("Bạn muốn giữ lại bản nào?", "Sau khi thử, hãy cho chúng tôi biết bạn muốn giữ sách ảnh hay phim ngắn. Chỉ cần một hai câu. Bạn có thể giữ ảnh trên điện thoại của mình.", "Gửi góp ý qua email"),
    "fr-FR": ("Quelle version garderiez-vous ?", "Après l’essai, dites-nous en une ou deux phrases si vous garderiez le livre photo ou le film court. Vos photos peuvent rester sur votre iPhone.", "Donner mon avis par e-mail"),
    "de-DE": ("Welche Version würdest du aufheben?", "Sag uns nach dem Ausprobieren in ein oder zwei Sätzen, ob du das Fotobuch oder den Kurzfilm behalten würdest. Deine Fotos können auf deinem iPhone bleiben.", "Feedback per E-Mail senden"),
    "es-ES": ("¿Con qué versión te quedarías?", "Después de probarlo, cuéntanos en una o dos frases si te quedarías con el fotolibro o el vídeo corto. Puedes guardar las fotos en tu iPhone.", "Enviar mi opinión por correo"),
    "it": ("Quale versione conserveresti?", "Dopo aver provato, dicci in una o due frasi se conserveresti il fotolibro o il breve video. Le foto possono restare sul tuo iPhone.", "Invia un commento via email"),
    "pt-BR": ("Qual versão você guardaria?", "Depois de experimentar, conte em uma ou duas frases se você guardaria o álbum de fotos ou o filme curto. Suas fotos podem ficar no seu iPhone.", "Enviar minha opinião por e-mail"),
}
ANNUAL_REVIEW_LABELS = {
    "zh-Hant-TW": "在 App Store 公開分享使用心得",
    "zh-Hans": "在 App Store 公开分享使用体验",
    "ja": "App Storeにレビューを書く",
    "ko": "App Store에 공개 리뷰 남기기",
    "vi": "Viết đánh giá công khai trên App Store",
    "fr-FR": "Publier un avis sur l’App Store",
    "de-DE": "Eine Bewertung im App Store veröffentlichen",
    "es-ES": "Publicar una reseña en el App Store",
    "it": "Pubblica una recensione sull’App Store",
    "pt-BR": "Publicar uma avaliação na App Store",
}
FEEDBACK_SUBJECTS = {
    "christmas-memories": "EverThen Christmas",
    "my-2026-story": "EverThen 2026",
    "new-year-new-stories": "EverThen New Year",
}
SECTION = re.compile(r'(<section lang="([\w-]+)" id="\2">)(.*?)</section>', re.S)
ALTERNATES = re.compile(r'  <!-- Locale alternates -->\n.*?  <!-- End locale alternates -->\n', re.S)
SITEMAP_LOCALES = re.compile(r'  <!-- (?:Seasonal|Campaign) locales -->\n.*?  <!-- End (?:seasonal|campaign) locales -->\n', re.S)


def absolute_url(campaign, locale=""):
    return f"{SITE}{campaign}/" + (f"{locale.lower()}/" if locale else "")


BOOK_PREVIEW_ALT = {
    "en": "A sample EverThen photo book open to its introduction on iPhone",
    "zh": "iPhone 上的 EverThen 相片書範例，翻開至開場頁",
    "zh-Hans": "iPhone 上的 EverThen 电子相册示例，翻开到开场页",
    "ja": "iPhoneで開いたEverThenのフォトブックの見本。はじめのページを表示",
    "ko": "iPhone에서 EverThen 포토북 예시의 첫 페이지를 펼친 모습",
    "vi": "Sách ảnh mẫu EverThen mở ở trang giới thiệu trên iPhone",
    "fr": "Un exemple de livre photo EverThen ouvert à la page d’introduction sur iPhone",
    "de": "Ein EverThen-Beispielfotobuch, auf dem iPhone auf der Einleitungsseite geöffnet",
    "es": "Un fotolibro de ejemplo de EverThen abierto en la página de introducción en un iPhone",
    "it": "Un fotolibro di esempio di EverThen aperto alla pagina introduttiva su iPhone",
    "pt": "Um álbum de fotos de exemplo do EverThen aberto na página de introdução no iPhone",
}


def seasonal_share_image(locale):
    language = locale.split("-", 1)[0]
    alt = BOOK_PREVIEW_ALT["zh-Hans" if locale == "zh-Hans" else language]
    return f'''  <meta property="og:image" content="{SITE}press/06-Book.jpg">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="1320">
  <meta property="og:image:height" content="2868">
  <meta property="og:image:alt" content="{escape(alt)}">'''


def alternate_links(campaign):
    languages = [("en", ""), ("x-default", "")]
    languages.extend((info[0], info[0]) for info in LOCALES.values())
    if campaign == "christmas-memories":
        languages.append(("en-GB", "en-GB"))
    if campaign == "new-year-new-stories":
        languages.append(("fr-DZ", "fr-DZ"))
        languages.append(("en-SG", "en-SG"))
    return "\n".join(
        f'  <link rel="alternate" hreflang="{language}" href="{absolute_url(campaign, path)}">'
        for language, path in languages
    )


def translation_sections(page):
    sections = {
        ("it" if match[2] == "it-IT" else match[2]): re.sub(
            r'<h2><a href="[a-z-]+/">(.*?)</a></h2>', r'<h2>\1</h2>', match[3]
        )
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
        return f'href="{escape(urlunsplit(url._replace(query=urlencode(params))))}" data-localized-store'

    rendered, count = re.subn(r'href="(https://apps\.apple\.com/[^\"]+)"', replace, body)
    if count != 1:
        raise ValueError(f"Expected exactly one App Store link for {campaign}/{expected_market}.")
    return rendered


def render_preview(campaign, locale, label, demo, body):
    image = STILL_IMAGES.get(campaign)
    if image:
        family_book, sunset = STILL_DESCRIPTIONS[locale]
        alt = family_book if campaign == "my-child-growing-up" else sunset
        return f'    <img class="story-preview" src="../../press/{image}" width="1320" height="2868" alt="{alt}">'
    preview_action = ""
    if campaign == "my-2026-story":
        primary = re.search(r'<a href="([^"]+)" data-localized-store>([^<]+)</a>', body)
        preview_action = f'\n      <p><a href="{primary[1]}" data-preview-store>{primary[2]}</a></p>'
    return f'''    <figure class="story-preview">
      <video controls playsinline preload="none" poster="../../my-2026-story/preview-poster.jpg" width="886" height="1920" aria-labelledby="preview-caption">
        <source src="../../my-2026-story/app-store-preview.mp4" type="video/mp4">
        <track kind="subtitles" src="../../my-2026-story/subtitles/{locale.lower()}.vtt" srclang="{locale}" label="{escape(label)}">
        <a href="../../my-2026-story/app-store-preview.mp4">{demo}</a>
      </video>
      <figcaption id="preview-caption">{demo}</figcaption>{preview_action}
    </figure>'''


def render_feedback(campaign, locale, market):
    if campaign not in FEEDBACK_SUBJECTS:
        return ""
    copy_locale = "fr-FR" if locale in {"fr-CA", "fr-DZ"} else locale
    if copy_locale == "en":
        question = "Which version would you keep?"
        prompt = "After trying EverThen, tell us whether you’d keep the photo book or short film. A line or two is enough. Your photos can stay on your iPhone."
        action = "Send private feedback by email"
        review_label = "Leave a public App Store review"
    else:
        question, prompt, action = ANNUAL_FEEDBACK[copy_locale]
        review_label = ANNUAL_REVIEW_LABELS[copy_locale]
    subject = quote(f"{FEEDBACK_SUBJECTS[campaign]} | feedback | {locale}")
    review_locale = {"en": "en-US", "zh-Hant-TW": "zh-TW", "fr-DZ": "fr-FR"}.get(locale, locale)
    review_query = urlencode({"action": "write-review", "l": review_locale})
    review_link = escape(f"https://apps.apple.com/{market}/app/id6846756552?{review_query}")
    adaptive_review = " data-storefront-review" if locale == "en" else ""
    return f'''  <section id="private-feedback">
    <h2>{escape(question)}</h2>
    <p>{escape(prompt)}</p>
    <p><a href="mailto:support@docmate.me?subject={subject}">{escape(action)}</a></p>
    <p><a href="{review_link}"{adaptive_review}>{escape(review_label)}</a></p>
  </section>
'''


def render_translation(campaign, anchor, sources, translations):
    locale, market, label, demo = LOCALES[anchor]
    body = translations[campaign][anchor]
    title = re.search(r"<h2>(.*?)</h2>", body)[1]
    lead = unescape(re.search(r"<p>(.*?)</p>", body)[1])
    description = escape(f"{lead} {SEARCH_DESCRIPTORS[locale]}")
    css = re.search(r"<style>(.*?)</style>", sources[campaign], re.S)[1]
    body = track_store_link(re.sub(r"\s*<h2>.*?</h2>", "", body, count=1).rstrip(), campaign, market)
    share, copy_link, copied, manual = map(escape, SHARE_LABELS[locale])
    nav = ['<a lang="en" href="../">English</a>']
    nav.extend(
        f'<a lang="{lang}" href="../{lang.lower()}/">{name}</a>'
        for lang, _, name, _ in LOCALES.values() if lang != locale
    )
    if campaign == "new-year-new-stories" and locale == "fr-FR":
        nav.append('<a lang="fr-DZ" href="../fr-dz/">Français (Algérie)</a>')
    if campaign == "new-year-new-stories" and locale == "zh-Hans":
        nav.insert(0, '<a lang="en-SG" href="../en-sg/" data-preserve-facebook-source>English (Singapore)</a>')
    group = SEASONAL_CAMPAIGNS if campaign in SEASONAL_CAMPAIGNS else EVERGREEN_CAMPAIGNS
    neighbors = []
    for other in group:
        if other == campaign:
            continue
        other_title = re.search(r"<h2>(.*?)</h2>", translations[other][anchor])[1]
        neighbors.append(f'<a href="../../{other}/{locale.lower()}/">{other_title}</a>')
    feedback = render_feedback(campaign, locale, market)
    script_version = "annual-press-attribution" if campaign == "my-2026-story" else "localized-share"
    share_title = title
    share_description = description
    if campaign in SEASONAL_SHARE_COPY:
        share_title, share_description = map(escape, SEASONAL_SHARE_COPY[campaign][locale])
    if campaign in SEASONAL_CAMPAIGNS:
        share_image = seasonal_share_image(locale)
    else:
        share_image = f'''  <meta property="og:image" content="{SITE}my-2026-story/everthen-app-icon.jpg">
  <meta property="og:image:alt" content="EverThen">'''
    return f'''<!doctype html>
<html lang="{locale}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="apple-itunes-app" content="app-id=6846756552">
  <title>{title} | EverThen</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{absolute_url(campaign, locale)}">
{alternate_links(campaign)}
  <meta property="og:type" content="website">
  <meta property="og:title" content="{share_title} | EverThen">
  <meta property="og:description" content="{share_description}">
  <meta property="og:url" content="{absolute_url(campaign, locale)}">
  <meta property="og:site_name" content="EverThen">
{share_image}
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
      <p data-share-panel data-copy-label="{copy_link}" data-copied="{copied}" data-manual="{manual}" hidden>
        <button type="button">{share}</button>
        <span role="status"></span>
        <input type="url" aria-label="{copy_link}" readonly hidden>
      </p>
      <nav><p>{' · '.join(nav)}</p></nav>
    </div>
{render_preview(campaign, locale, label, demo, body)}
  </div>
{feedback}  <footer>
    <p>{' · '.join(neighbors)}</p>
    <p><small><a href="../../">EverThen</a></small></p>
  </footer>
</main>
<script src="../../campaign-storefront.js?v={script_version}"></script>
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
            legacy_anchor = "it-IT" if anchor == "it" and campaign in EVERGREEN_CAMPAIGNS else anchor
            original = re.search(rf'(<section lang="[\w-]+" id="{legacy_anchor}">)(.*?)</section>', page, re.S)
            page = page[:original.start(2)] + linked_body + page[original.end(2):]
            output = ROOT / campaign / locale.lower() / "index.html"
            output.parent.mkdir(exist_ok=True)
            output.write_text(render_translation(campaign, anchor, sources, translations))
        (ROOT / campaign / "index.html").write_text(page)

    sitemap = ROOT / "sitemap.xml"
    original = SITEMAP_LOCALES.sub("", sitemap.read_text())
    urls = [absolute_url(campaign, info[0]) for campaign in CAMPAIGNS for info in LOCALES.values()]
    urls.append(absolute_url("christmas-memories", "en-GB"))
    urls.append(absolute_url("new-year-new-stories", "fr-DZ"))
    urls.append(absolute_url("new-year-new-stories", "en-SG"))
    block = "\n".join(f"  <url><loc>{url}</loc></url>" for url in urls)
    sitemap_xml = original.replace("</urlset>", f"  <!-- Campaign locales -->\n{block}\n  <!-- End campaign locales -->\n</urlset>")
    sitemap.write_text(sitemap_xml, encoding="utf-8")
    sitemap_urls = ElementTree.fromstring(sitemap_xml).iterfind("{*}url/{*}loc")
    (ROOT / "sitemap.txt").write_text("".join(f"{location.text}\n" for location in sitemap_urls), encoding="utf-8")


if __name__ == "__main__":
    main()
