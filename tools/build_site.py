#!/usr/bin/env python3
from collections import OrderedDict
from html import escape
from pathlib import Path
from urllib.parse import quote
import json


ROOT = Path(__file__).resolve().parents[1]
PRODUCTS = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))

SITE = {
    "brand": "Senur Grill",
    "legal_name": "Senur Elektrikli ve Bütangazlı Cihazlar San. Tic. A.Ş.",
    "phone": "+90 212 253 55 27",
    "phone_alt": "+90 212 253 55 71",
    "phone_more": "+90 212 250 98 51 / +90 212 250 17 04",
    "fax": "+90 212 253 75 05",
    "email": "info@senur-grill.com",
    "address": "Bahriye Cad. No.72 Kasımpaşa 34435 İstanbul - TÜRKİYE",
}

NAV = [
    ("index.htm", "Anasayfa"),
    ("hakkimizda.htm", "Hakkımızda"),
    ("urun01.htm", "Ürünler"),
    ("referans.htm", "Referanslar"),
    ("iletisim.htm", "İletişim"),
]


def group_products():
    grouped = OrderedDict()
    for product in PRODUCTS:
        grouped.setdefault(product["category"], []).append(product)
    return grouped


def asset(product):
    return f"assets/img/products/{product['image']}"


def spec_items(product):
    return "\n".join(
        f"<div class=\"spec-item\"><dt>{escape(key)}</dt><dd>{escape(value)}</dd></div>"
        for key, value in product["specs"].items()
    )


def product_card(product):
    highlights = list(product["specs"].items())[:3]
    highlight_html = "".join(
        f"<li><span>{escape(key)}</span><strong>{escape(value)}</strong></li>"
        for key, value in highlights
    )
    return f"""
<article class="product-card reveal" data-category="{escape(product['category'])}">
  <a class="product-card__media" href="{product['slug']}" aria-label="{escape(product['name'])} detay sayfası">
    <img src="{asset(product)}" alt="{escape(product['name'])}" loading="lazy">
  </a>
  <div class="product-card__body">
    <p class="eyebrow">{escape(product['category'])}</p>
    <h3><a href="{product['slug']}">{escape(product['name'])}</a></h3>
    <p>{escape(product['summary'])}</p>
    <ul class="mini-specs">{highlight_html}</ul>
    <a class="text-link" href="{product['slug']}">Detayları Gör</a>
  </div>
</article>"""


def layout(page, title, description, htm, body_class=""):
    active_page = "urun01.htm" if page.startswith("urun") else page
    nav_links = "\n".join(
        f'<a class="nav-link{" is-active" if href == active_page else ""}" href="{href}">{label}</a>'
        for href, label in NAV
    )
    schema = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": SITE["legal_name"],
        "url": "http://www.senur-grill.com/",
        "email": SITE["email"],
        "telephone": SITE["phone"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Bahriye Cad. No.72",
            "addressLocality": "Kasımpaşa",
            "postalCode": "34435",
            "addressRegion": "İstanbul",
            "addressCountry": "TR",
        },
    }
    return f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description, quote=True)}">
  <link rel="stylesheet" href="assets/css/style.css?v=20260523d">
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <script src="assets/js/main.js?v=20260523d" defer></script>
</head>
<body{f' class="{escape(body_class)}"' if body_class else ''}>
  <a class="skip-link" href="#content">İçeriğe geç</a>
  <header class="site-header" data-site-header>
    <div class="container nav-shell">
      <a class="brand" href="index.htm" aria-label="Senur Grill anasayfa">
        <span class="brand-mark">SG</span>
        <span class="brand-copy"><strong>Senur Grill</strong><small>Endüstriyel Mutfak Ekipmanları</small></span>
      </a>
      <button class="menu-toggle" type="button" aria-label="Menüyü aç" aria-expanded="false" aria-controls="primary-nav" data-menu-toggle>
        <span></span><span></span><span></span>
      </button>
      <nav id="primary-nav" class="primary-nav" data-primary-nav aria-label="Ana menü">
        {nav_links}
        <a class="nav-cta" href="iletisim.htm">Teklif Al</a>
      </nav>
    </div>
  </header>
  <main id="content">
{htm}
  </main>
  <footer class="site-footer">
    <div class="container footer-grid">
      <div>
        <a class="brand brand--footer" href="index.htm">
          <span class="brand-mark">SG</span>
          <span class="brand-copy"><strong>Senur Grill</strong><small>1950'den beri profesyonel mutfak çözümleri</small></span>
        </a>
        <p>Kontakt grill, pizza fırını, kornet, waffle ve fast-food ekipmanlarında dayanıklı üretim yaklaşımı.</p>
      </div>
      <div>
        <h2>Sayfalar</h2>
        <div class="footer-links">{''.join(f'<a href="{href}">{label}</a>' for href, label in NAV)}</div>
      </div>
      <div>
        <h2>İletişim</h2>
        <address>
          {SITE['address']}<br>
          <a href="tel:+902122535527">{SITE['phone']}</a><br>
          <a href="mailto:{SITE['email']}">{SITE['email']}</a>
        </address>
      </div>
    </div>
    <div class="container footer-bottom">
      <span>© Senur Grill</span>
      <span>Temiz, statik ve UTF-8 uyumlu modern site yapısı.</span>
    </div>
  </footer>
</body>
</html>
"""


def section_header(kicker, title, text):
    return f"""
<div class="section-header reveal">
  <p class="eyebrow">{escape(kicker)}</p>
  <h2>{escape(title)}</h2>
  <p>{escape(text)}</p>
</div>"""


def index_page():
    featured = [p for p in PRODUCTS if p.get("featured")][:6]
    categories = group_products()
    category_cards = "\n".join(
        f"""
<a class="category-tile reveal" href="urun01.htm#{slugify(category)}">
  <span>{len(items):02d}</span>
  <h3>{escape(category)}</h3>
  <p>{escape(category_summary(category))}</p>
</a>"""
        for category, items in categories.items()
    )
    featured_cards = "\n".join(product_card(product) for product in featured)
    body = f"""
<section class="hero hero--home">
  <div class="hero-bg" aria-hidden="true"></div>
  <div class="container hero-content">
    <p class="eyebrow animate-rise">Senur Grill</p>
    <h1 class="animate-rise delay-1">Profesyonel mutfaklar için dayanıklı grill ve fırın çözümleri</h1>
    <p class="animate-rise delay-2">1950'den beri endüstriyel mutfak ekipmanlarında paslanmaz çelik dayanımı, yüksek ısı performansı ve uzun ömürlü üretim yaklaşımı.</p>
    <div class="hero-actions animate-rise delay-3">
      <a class="btn btn-primary" href="urun01.htm">Ürünleri İncele</a>
      <a class="btn btn-secondary" href="iletisim.htm">Teklif Al</a>
    </div>
  </div>
  <img class="hero-product" src="assets/img/products/_3031282.jpg" alt="Senur Grill profesyonel kontakt grill" fetchpriority="high">
</section>

<section class="section section--surface">
  <div class="container">
    {section_header("Ürün Grupları", "Profesyonel pişirme hattı", "Pizza fırınlarından kontakt grill ve waffle makinelerine kadar B2B mutfak operasyonları için ürün aileleri.")}
    <div class="category-grid">{category_cards}</div>
  </div>
</section>

<section class="section">
  <div class="container">
    {section_header("Öne Çıkanlar", "Yoğun servis temposuna uygun ürünler", "Sahada kullanılan, teknik değerleri açık ve teklif sürecine hazır ürünlerden seçkiler.")}
    <div class="product-grid">{featured_cards}</div>
  </div>
</section>

<section class="section section--dark">
  <div class="container trust-grid">
    <div class="trust-copy reveal">
      <p class="eyebrow">Üretim Kalitesi</p>
      <h2>Paslanmaz yüzey, yüksek ısı, uzun servis ömrü.</h2>
      <p>Senur ürün dili restoran dekorundan çok profesyonel mutfak üretimine odaklanır: dayanıklı gövde, net teknik değerler ve işletmeler için sürdürülebilir kullanım.</p>
    </div>
    <div class="trust-list">
      <div class="trust-item reveal"><strong>1950</strong><span>Kuruluş yılı</span></div>
      <div class="trust-item reveal"><strong>54+</strong><span>Ürün çeşidi üretim deneyimi</span></div>
      <div class="trust-item reveal"><strong>100K+</strong><span>Grill referansı</span></div>
    </div>
  </div>
</section>

<section class="cta-band">
  <div class="container cta-content reveal">
    <h2>Teknik bilgi ve teklif için Senur Grill ile iletişime geçin.</h2>
    <p>Ürün ölçüsü, güç ihtiyacı ve kapasite bilgileriyle işletmenize uygun modeli birlikte netleştirelim.</p>
    <a class="btn btn-primary" href="iletisim.htm">İletişime Geç</a>
  </div>
</section>
"""
    return layout(
        "index.htm",
        "Senur Grill | Endüstriyel Mutfak Ekipmanları",
        "Senur Grill kontakt grill, pizza fırını, kornet, waffle ve profesyonel mutfak ekipmanları için modern kurumsal ürün sitesi.",
        body,
        "home-page",
    )


def about_page():
    body = f"""
<section class="page-hero">
  <div class="container page-hero__inner reveal">
    <p class="eyebrow">Kurumsal</p>
    <h1>1950'den beri endüstriyel mutfak ekipmanları üretimi</h1>
    <p>Senur, kaliteden ödün vermeyen üretim anlayışı ve uzun yıllar sorunsuz çalışan cihazlarıyla yurt içi ve yurt dışında aranan bir endüstriyel mutfak markasıdır.</p>
  </div>
</section>

<section class="section">
  <div class="container split-layout">
    <div class="reveal">
      <p class="eyebrow">Hakkımızda</p>
      <h2>Dayanıklılık ve güven merkezli üretim</h2>
      <p>1950 yılında kurulan Senur, endüstriyel mutfak sektörünün en eski firmalarından biridir. Elektrikli fırınlar, kontakt griller, fritözler, ızgaralar, fast-food ekipmanları ve benzeri ürünlerle faaliyetini sürdürmektedir.</p>
      <p>Yıllardan beri kaliteden ödün vermeyen anlayışı, uzun ömürlü cihazları ve ihracat deneyimiyle profesyonel mutfaklarda güvenilir bir tedarikçi olarak konumlanır.</p>
    </div>
    <div class="steel-panel reveal">
      <h3>Kurumsal odak</h3>
      <ul class="check-list">
        <li>Profesyonel mutfak kullanımına uygun dayanıklı gövde</li>
        <li>Yüksek ısı performansı ve net teknik özellikler</li>
        <li>Yurt içi ve yurt dışı işletmeler için ürün çeşitliliği</li>
        <li>Pizza, grill, waffle, kornet ve fast-food ekipmanları</li>
      </ul>
    </div>
  </div>
</section>

<section class="section section--surface">
  <div class="container value-grid">
    <article class="value-item reveal"><span>01</span><h2>Üretim</h2><p>Paslanmaz çelik hissi veren, teknik gereksinimleri açık ve servis temposuna uygun ekipmanlar.</p></article>
    <article class="value-item reveal"><span>02</span><h2>Kalite</h2><p>Uzun yıllar sorunsuz çalışma hedefiyle ürün ailelerinde sade, sağlam ve ölçülebilir tasarım.</p></article>
    <article class="value-item reveal"><span>03</span><h2>Güven</h2><p>Referans yoğunluğu ve ihracat deneyimiyle B2B satın alma süreçlerinde net iletişim.</p></article>
  </div>
</section>
"""
    return layout(
        "hakkimizda.htm",
        "Hakkımızda | Senur Grill",
        "1950 yılında kurulan Senur Grill endüstriyel mutfak ekipmanları üretimi, kalite anlayışı ve profesyonel ürün grupları hakkında bilgi.",
        body,
    )


def products_page():
    categories = group_products()
    nav = "\n".join(
        f'<a href="#{slugify(category)}">{escape(category)} <span>{len(items)}</span></a>'
        for category, items in categories.items()
    )
    category_sections = []
    for category, items in categories.items():
        cards = "\n".join(product_card(product) for product in items)
        category_sections.append(
            f"""
<section class="product-category" id="{slugify(category)}">
  <div class="category-heading reveal">
    <p class="eyebrow">{escape(category)}</p>
    <h2>{escape(category)}</h2>
    <p>{escape(category_summary(category))}</p>
  </div>
  <div class="product-grid">{cards}</div>
</section>"""
        )
    body = f"""
<section class="page-hero">
  <div class="container page-hero__inner reveal">
    <p class="eyebrow">Ürünler</p>
    <h1>Endüstriyel mutfak ekipmanları ürün gamı</h1>
    <p>Eski ürün bağlantıları korunarak modern ürün kartları, teknik özetler ve detay sayfalarıyla düzenlenen Senur Grill katalog yapısı.</p>
  </div>
</section>
<section class="section section--surface">
  <div class="container">
    <nav class="category-nav reveal" aria-label="Ürün kategorileri">{nav}</nav>
    {''.join(category_sections)}
  </div>
</section>
"""
    return layout(
        "urun01.htm",
        "Ürünler | Senur Grill",
        "Senur Grill pizza fırınları, kontakt griller, kornet makineleri, waffle makineleri, fritöz, ızgara ve ocak ürünleri.",
        body,
    )


def references_page():
    body = """
<section class="page-hero">
  <div class="container page-hero__inner reveal">
    <p class="eyebrow">Referanslar</p>
    <h1>Profesyonel mutfaklarda yaygın kullanım</h1>
    <p>Senur ürünleri fırın, grill, büfe, restoran ve okul kantini gibi yoğun servis noktalarında uzun yıllardır tercih edilmektedir.</p>
  </div>
</section>
<section class="section">
  <div class="container reference-grid">
    <article class="reference-card reveal">
      <p class="eyebrow">Fırınlar</p>
      <h2>Türkiye ve yurt dışında 15.000 referans</h2>
      <ul>
        <li>Gelik Restaurantları</li>
        <li>Saray Muhallebileri</li>
        <li>Güllüoğlu Baklavaları</li>
        <li>Boşnak Börekçileri</li>
        <li>Kosova Et Lokantası</li>
        <li>Küçük Ev Restaurantları</li>
        <li>Ria Bravo İtalyan Restaurantları</li>
        <li>Cafe İtalyano</li>
      </ul>
    </article>
    <article class="reference-card reveal">
      <p class="eyebrow">Griller</p>
      <h2>Büfe ve kantinlerde 100.000'in üzerinde referans</h2>
      <ul>
        <li>Marmaris Büfeleri</li>
        <li>Kristal Büfeleri</li>
        <li>Bambi Büfeleri</li>
        <li>Kızılkayalar Büfeleri</li>
        <li>Morgül Büfe</li>
        <li>İsmi bilinmeyen çok sayıda büfe ve okul kantini</li>
      </ul>
    </article>
  </div>
</section>
"""
    return layout(
        "referans.htm",
        "Referanslar | Senur Grill",
        "Senur Grill fırın ve grill ürünlerinin restoran, büfe, kantin ve profesyonel mutfak referansları.",
        body,
    )


def contact_page():
    body = f"""
<section class="page-hero">
  <div class="container page-hero__inner reveal">
    <p class="eyebrow">İletişim</p>
    <h1>Teknik bilgi ve teklif için iletişime geçin</h1>
    <p>Ürün seçimi, ölçü, güç ve kapasite gereksinimleri için Senur Grill ile doğrudan bağlantı kurabilirsiniz.</p>
  </div>
</section>
<section class="section">
  <div class="container contact-grid">
    <article class="contact-card reveal">
      <span>Adres</span>
      <h2>Senur</h2>
      <p>{SITE['legal_name']}</p>
      <address>{SITE['address']}</address>
    </article>
    <article class="contact-card reveal">
      <span>Telefon</span>
      <h2>Satış ve bilgi</h2>
      <p><a href="tel:+902122535527">{SITE['phone']}</a> / <a href="tel:+902122535571">{SITE['phone_alt']}</a></p>
      <p>{SITE['phone_more']}</p>
      <p>Fax: {SITE['fax']}</p>
    </article>
    <article class="contact-card reveal">
      <span>E-posta</span>
      <h2>Teklif talebi</h2>
      <p><a href="mailto:{SITE['email']}">{SITE['email']}</a></p>
      <p>Ürün kodu, adet ve teslimat ihtiyacınızı paylaşarak daha hızlı dönüş alabilirsiniz.</p>
    </article>
  </div>
</section>
<section class="section section--surface">
  <div class="container split-layout">
    <form class="contact-form reveal" action="mailto:{SITE['email']}" method="post" enctype="text/plain">
      <h2>Teklif formu</h2>
      <label>Şirket İsmi<input name="sirket" type="text" autocomplete="organization"></label>
      <label>Ad Soyad<input name="ad-soyad" type="text" autocomplete="name"></label>
      <label>E-posta<input name="email" type="email" autocomplete="email"></label>
      <label>Açıklama<textarea name="aciklama" rows="5"></textarea></label>
      <button class="btn btn-primary" type="submit">Gönder</button>
    </form>
    <div class="map-placeholder reveal" role="img" aria-label="Bahriye Caddesi Kasımpaşa İstanbul konum alanı">
      <strong>Kasımpaşa / İstanbul</strong>
      <span>Harita alanı canlı entegrasyon için hazırdır.</span>
    </div>
  </div>
</section>
"""
    return layout(
        "iletisim.htm",
        "İletişim | Senur Grill",
        "Senur Grill adres, telefon, fax, e-posta ve teklif iletişim bilgileri. Endüstriyel mutfak ekipmanları için ulaşın.",
        body,
    )


def product_page(product):
    related = [
        item
        for item in PRODUCTS
        if item["category"] == product["category"] and item["slug"] != product["slug"]
    ][:3]
    related_cards = "\n".join(product_card(item) for item in related)
    specs = spec_items(product)
    body = f"""
<section class="page-hero page-hero--compact">
  <div class="container page-hero__inner reveal">
    <p class="eyebrow">{escape(product['category'])}</p>
    <h1>{escape(product['name'])}</h1>
    <p>{escape(product['summary'])}</p>
  </div>
</section>
<section class="section">
  <div class="container product-detail">
    <div class="product-detail__media reveal">
      <img src="{asset(product)}" alt="{escape(product['name'])}" loading="lazy">
    </div>
    <div class="product-detail__content reveal">
      <p class="eyebrow">{escape(product['code'])}</p>
      <h2>Teknik Özellikler</h2>
      <dl class="spec-grid">{specs}</dl>
      <div class="detail-actions">
        <a class="btn btn-primary" href="iletisim.htm">Teklif Al</a>
        <a class="btn btn-secondary" href="mailto:{SITE['email']}?subject={quote(product['name'])}">E-posta Gönder</a>
      </div>
    </div>
  </div>
</section>
<section class="section section--surface">
  <div class="container">
    {section_header("Aynı Kategori", "Benzer ürünler", "Aynı ürün ailesindeki diğer Senur Grill ekipmanlarını karşılaştırın.")}
    <div class="product-grid">{related_cards}</div>
  </div>
</section>
"""
    return layout(
        product["slug"],
        f"{product['name']} | Senur Grill",
        f"{product['name']} teknik özellikleri, ölçüleri ve teklif iletişimi. {product['summary']} Senur Grill endüstriyel mutfak ekipmanı.",
        body,
        "product-page",
    )


def category_summary(category):
    summaries = {
        "Fırınlar": "Taban tuğlalı, yüksek ısı aralıklı ve farklı tepsi kapasitelerine sahip pizza fırınları.",
        "Pişirici Griller": "Kontakt grill ve hamburger yüzeyleriyle yoğun servis hatlarına uygun döküm plakalı griller.",
        "Kornet Makineleri": "Dondurma ve pastane üretimi için kompakt, termostat kontrollü kornet makineleri.",
        "Waffle Makineleri": "Kare, çiçek, çiftli ve mini waffle üretimi için profesyonel döküm yüzeyler.",
        "Izgaralar": "Gazlı ve elektrikli set üstü ızgara çözümleri.",
        "Ocaklar": "LPG ve elektrikli set üstü ocak seçenekleri.",
        "Fritözler": "Tekli ve çiftli profesyonel yağ kapasiteli fritözler.",
        "Muhafazalar": "Sıcak servis ürünleri için set üstü hamburger ve patates muhafazaları.",
        "Bainmarieler": "Sıcak ürün servis hattı için farklı ölçülerde bainmarie çözümleri.",
        "Komple Set": "Snack ve fast-food operasyonları için komple mutfak seti.",
    }
    return summaries.get(category, "Profesyonel mutfak kullanımına yönelik Senur Grill ürün grubu.")


def slugify(text):
    replacements = {
        "ı": "i",
        "İ": "i",
        "ğ": "g",
        "Ğ": "g",
        "ü": "u",
        "Ü": "u",
        "ş": "s",
        "Ş": "s",
        "ö": "o",
        "Ö": "o",
        "ç": "c",
        "Ç": "c",
    }
    value = "".join(replacements.get(char, char) for char in text).lower()
    return "".join(char if char.isalnum() else "-" for char in value).strip("-")


def write_page(name, content):
    (ROOT / name).write_text(content, encoding="utf-8")


def main():
    write_page("index.html", index_page())
    write_page("index.htm", index_page())
    write_page("hakkimizda.htm", about_page())
    write_page("urun01.htm", products_page())
    write_page("referans.htm", references_page())
    write_page("iletisim.htm", contact_page())
    for product in PRODUCTS:
        write_page(product["slug"], product_page(product))
    print(f"Generated {6 + len(PRODUCTS)} HTML pages")


if __name__ == "__main__":
    main()
