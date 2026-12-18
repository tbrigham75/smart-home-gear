#!/usr/bin/env python3
"""Build the Smart Home Gear affiliate site.

Edit data/products.json and data/posts/*.md, then run:
    python3 build.py
Everything under the repo root (except data/, build.py, assets source) is
generated output. Do not hand-edit generated files.
"""
import json, os, re, html, datetime
import datetime
STAMP = datetime.datetime.now().strftime("%Y%m%d%H%M%S")

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://tbrigham75.github.io/smart-home-gear"
# build.py emits PLACEHOLDER in every Amazon link; inject_tag.py swaps in
# the real Associates tag from data/tag.txt after the build.
PLACEHOLDER = "***"
DATA = json.load(open(os.path.join(ROOT, "data", "products.json")))
PRODUCTS = DATA["products"]
CATS = DATA["categories"]
CAT_BY_ID = {c["id"]: c for c in CATS}
PROD_BY_ID = {p["id"]: p for p in PRODUCTS}
SITE_NAME = "Smart Home Gear"
OWNER = "Tom B"
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
YEAR = datetime.date.today().year

# ---------- validation ----------
assert len(PRODUCTS) == len({p["asin"] for p in PRODUCTS}), "duplicate ASIN"
for p in PRODUCTS:
    assert p["category"] in CAT_BY_ID, f"unknown category {p['category']} for {p['id']}"
    assert re.fullmatch(r"B0[A-Z0-9]{8}", p["asin"]), f"bad ASIN {p['asin']}"

def amazon_url(asin):
    return f"https://www.amazon.com/dp/{asin}?tag={PLACEHOLDER}"

# ---------- markdown (minimal) ----------
def inline(md):
    s = html.escape(md, quote=False)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s

def render_md(body):
    out, para, listbuf, listtype = [], [], [], None
    def flush_para():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
    def flush_list():
        nonlocal listbuf, listtype
        if listbuf:
            out.append(f"<{listtype}>" + "".join(f"<li>{inline(x)}</li>" for x in listbuf) + f"</{listtype}>")
            listbuf, listtype = [], None
    for raw in body.split("\n"):
        line = raw.rstrip()
        if not line.strip():
            flush_para(); flush_list(); continue
        m = re.match(r"^(#{2,4})\s+(.*)$", line)
        if m:
            flush_para(); flush_list()
            level = len(m.group(1))
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            continue
        m = re.match(r"^[-*]\s+(.*)$", line)
        if m:
            flush_para()
            if listtype not in ("ul", None): flush_list()
            listtype = "ul"; listbuf.append(m.group(1)); continue
        m = re.match(r"^\d+[.)]\s+(.*)$", line)
        if m:
            flush_para()
            if listtype not in ("ol", None): flush_list()
            listtype = "ol"; listbuf.append(m.group(1)); continue
        if line.startswith("> "):
            flush_para(); flush_list()
            out.append(f"<blockquote>{inline(line[2:])}</blockquote>"); continue
        if line.strip() in ("---", "***"):
            flush_para(); flush_list(); out.append("<hr>"); continue
        para.append(line.strip())
    flush_para(); flush_list()
    return "\n".join(out)

# ---------- shared components ----------
def stars(rating, reviews=None):
    if not rating:
        return ""
    full = int(round(rating))
    s = "".join("★" if i < full else "☆" for i in range(5))
    rev = f' <span class="rev">({reviews:,})</span>' if reviews else ""
    return f'<div class="stars" aria-label="{rating} out of 5 stars"><span class="star-glyphs">{s}</span>{rev}</div>'

def product_card(p, prefix=""):
    cat = CAT_BY_ID[p["category"]]
    url = amazon_url(p["asin"])
    if p.get("image"):
        # eager loading on purpose: lazy="lazy" never fires in some embedded webviews
        # and headless chromium (intersection never intersects); images are small and cached
        media = (f'<div class="card-media"><img src="{html.escape(p["image"])}" alt="{html.escape(p["name"])}" '
                 f'onerror="this.parentElement.classList.add(\'media-fallback\')"></div>')
    else:
        media = f'<div class="card-media media-fallback" style="--h:{cat["hue"]}"><span class="glyph">{cat["emoji"]}</span></div>'
    price = f'<div class="price">{html.escape(p["price_range"])}</div>' if p.get("price_range") else ""
    rating = stars(p.get("rating"), p.get("reviews"))
    badges = ""
    if p.get("best_seller"): badges += '<span class="badge badge-hot">Top Pick</span>'
    if p.get("budget"): badges += '<span class="badge badge-budget">Budget</span>'
    return f'''<article class="card" id="{p["id"]}">
  {media}
  <div class="card-body">
    <div class="badges">{badges}<span class="badge badge-cat">{cat["name"]}</span></div>
    <h3 class="card-title">{html.escape(p["name"])}</h3>
    {rating}
    <p class="blurb">{html.escape(p["blurb"])}</p>
    {price}
    <a class="cta" href="{url}" rel="nofollow sponsored noopener" target="_blank">View on Amazon&ensp;&rarr;</a>
  </div>
</article>'''

def cat_tile(c, count, prefix=""):
    return f'''<a class="tile" href="{prefix}categories/{c["id"]}.html" style="--h:{c["hue"]}">
  <span class="tile-glyph">{c["emoji"]}</span>
  <span class="tile-name">{c["name"]}</span>
  <span class="tile-count">{count} pick{"s" if count != 1 else ""}</span>
</a>'''

def count_in(cat_id):
    return sum(1 for p in PRODUCTS if p["category"] == cat_id)

NAV = [("Home", "index.html"), ("Categories", "categories/index.html"),
       ("Best Sellers", "best-sellers.html"), ("Budget Picks", "budget-picks.html"),
       ("Blog", "blog/index.html"), ("About", "about.html")]

def head(page_title, meta_desc, canonical_path, jsonld=None, og_image="", prefix=""):
    canon = f"{BASE}/{canonical_path}" if canonical_path else BASE + "/"
    ld = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>' if jsonld else ""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page_title)}</title>
<meta name="description" content="{html.escape(meta_desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{html.escape(page_title)}">
<meta property="og:description" content="{html.escape(meta_desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">
<meta name="twitter:card" content="summary_large_image">
{ld}
<script>(function(){{try{{var t=localStorage.getItem(String.fromCharCode(115,104,103,45,116,104,101,109,101));if(t){{t=(t==='light'?'light-indigo':(t==='dark'?'dark-indigo':t));}}else{{t='light-indigo';}}document.documentElement.setAttribute('data-theme',t);}}catch(e){{document.documentElement.setAttribute('data-theme','light-indigo');}}}})();</script>
<link rel="stylesheet" href="{prefix}assets/style.css?v={STAMP}">
</head>
<body>'''

def nav_html(prefix=""):
    items = []
    for label, href in NAV:
        if label == "Categories":
            cat_links = "".join(
                f'<li><a href="{prefix}categories/{c["id"]}.html">{c["emoji"]} {c["name"]}</a></li>'
                for c in CATS)
            items.append(
                '<li class="nav-drop-wrap">'
                '<button class="nav-drop-btn" type="button" aria-expanded="false" aria-haspopup="true">'
                f'Categories <span class="nav-caret" aria-hidden="true">▾</span></button>'
                f'<ul class="nav-drop"><li><a class="nav-drop-all" href="{prefix}categories/index.html">All Categories →</a></li>{cat_links}</ul>'
                '</li>')
        else:
            items.append(f'<li><a href="{prefix}{href}">{label}</a></li>')
    return f'''<header class="site-header">
  <div class="wrap nav-wrap">
    <a class="brand" href="{prefix}index.html"><span class="brand-bolt">⚡</span> Smart Home Gear</a>
    <button class="nav-toggle" aria-label="Menu" onclick="document.body.classList.toggle('nav-open')">☰</button>
    <nav aria-label="Main"><ul>{"".join(items)}</ul></nav>
    <div class="theme-picker">
      <button id="theme-picker-btn" type="button" aria-label="Choose theme" aria-expanded="false" title="Themes">🎨</button>
      <div class="theme-panel" id="theme-panel" role="group" aria-label="Theme palettes">
        <h4>Light</h4>
        <button class="swatch" data-theme="light-indigo" aria-pressed="false"><span class="dot" style="background:#4F46E5"></span>Indigo</button>
        <button class="swatch" data-theme="light-sand" aria-pressed="false"><span class="dot" style="background:#A63D2E"></span>Sand</button>
        <button class="swatch" data-theme="light-mint" aria-pressed="false"><span class="dot" style="background:#0E7490"></span>Mint</button>
        <h4>Dark</h4>
        <button class="swatch" data-theme="dark-indigo" aria-pressed="false"><span class="dot" style="background:#818CF8"></span>Indigo</button>
        <button class="swatch" data-theme="dark-ocean" aria-pressed="false"><span class="dot" style="background:#38BDF8"></span>Ocean</button>
        <button class="swatch" data-theme="dark-ember" aria-pressed="false"><span class="dot" style="background:#FB923C"></span>Ember</button>
      </div>
    </div>
  </div>
</header>'''

def footer_html(prefix=""):
    return f'''<footer class="site-footer">
  <div class="wrap">
    <p class="disclosure">{DISCLOSURE}</p>
    <p class="foot-links"><a href="{prefix}index.html">Home</a> · <a href="{prefix}categories/index.html">Categories</a> · <a href="{prefix}best-sellers.html">Best Sellers</a> · <a href="{prefix}budget-picks.html">Budget Picks</a> · <a href="{prefix}blog/index.html">Blog</a> · <a href="{prefix}about.html">About</a></p>
    <p class="foot-copy">© {YEAR} {OWNER}. Product names and logos are trademarks of their owners.</p>
  </div>
</footer>
<script src="{prefix}assets/site.js?v={STAMP}"></script>
</body>
</html>'''

def grid(products):
    return '<div class="grid">' + "".join(product_card(p) for p in products) + "</div>"

def page(path, title, desc, body_html, prefix="", jsonld=None):
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write(head(title, desc, path, jsonld, prefix=prefix))
        f.write(nav_html(prefix))
        f.write(body_html)
        f.write(footer_html(prefix))
    print("wrote", path)

# ---------- homepage ----------
def build_home():
    featured = [p for p in PRODUCTS if p.get("featured")]
    top = [p for p in PRODUCTS if p.get("best_seller")]
    tiles = "".join(cat_tile(c, count_in(c["id"])) for c in CATS)
    jsonld = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME,
              "url": BASE + "/", "description": "Tested smart home gear picks for Home Assistant and whole-home automation."}
    body = f'''<main>
<section class="hero">
  <div class="wrap hero-inner">
    <p class="hero-kicker">Tested at home. Picked for real setups.</p>
    <h1 class="hero-title">Smart Home Gear</h1>
    <p class="hero-sub">The gear I actually run at home — sensors, lights, plugs, hubs, and climate — picked for a real Home Assistant setup, not a spec sheet.</p>
    <div class="hero-cta">
      <a class="cta cta-big" href="#featured">Shop the Picks&ensp;&rarr;</a>
      <a class="cta cta-ghost" href="#categories">Browse Categories</a>
    </div>
    <ul class="hero-stats">
      <li><span class="stat-num">{len(PRODUCTS)}</span><span class="stat-label">tested picks</span></li>
      <li><span class="stat-num">{len(CATS)}</span><span class="stat-label">categories</span></li>
      <li><span class="stat-num">{len(top)}</span><span class="stat-label">top picks this month</span></li>
    </ul>
    <p class="hero-disclosure">{DISCLOSURE}</p>
  </div>
</section>
<section class="section" id="featured">
  <div class="wrap">
    <h2 class="section-title"><span class="tick"></span>Featured Products</h2>
    <p class="section-sub">The starter kit from the book: the hub and the radios that make the rest of it talk.</p>
    {grid(featured)}
  </div>
</section>
<section class="section section-alt" id="categories">
  <div class="wrap">
    <h2 class="section-title"><span class="tick"></span>Best Picks By Category</h2>
    <p class="section-sub">Every category has its own page. Pick a lane.</p>
    <div class="tiles">{tiles}</div>
  </div>
</section>
<section class="section" id="top-picks">
  <div class="wrap">
    <h2 class="section-title"><span class="tick tick-hot"></span>Top Picks This Month</h2>
    <p class="section-sub">What earns a spot right now — tested in a real house, not a lab.</p>
    {grid(top)}
  </div>
</section>
</main>'''
    page("index.html", "Smart Home Gear — Tested Amazon Picks for Home Assistant & Whole-Home Automation",
         "Tested smart home gear for Home Assistant: lights, smart plugs, sensors, humidifiers, cameras, and hubs. Every pick verified on Amazon with working links.",
         body, "", jsonld)

# ---------- category pages ----------
def build_categories():
    tiles = "".join(cat_tile(c, count_in(c["id"])) for c in CATS)
    body = f'''<main>
<section class="page-hero"><div class="wrap">
  <h1>Smart Home Gear Categories</h1>
  <p class="page-sub">Lights, smart plugs, sensors, humidifiers, cameras, climate, switches, and hubs — each with its own page of tested picks.</p>
</div></section>
<section class="section"><div class="wrap"><div class="tiles">{tiles}</div></div></section>
</main>'''
    page("categories/index.html", "Smart Home Gear Categories — Lights, Plugs, Sensors & More",
         "Browse tested smart home gear by category: lights, smart plugs, sensors, humidifiers, cameras, climate control, switches, and Home Assistant hubs.",
         body, "../")
    for c in CATS:
        prods = [p for p in PRODUCTS if p["category"] == c["id"]]
        body = f'''<main>
<section class="page-hero cat-hero" style="--h:{c["hue"]}"><div class="wrap">
  <p class="cat-hero-glyph">{c["emoji"]}</p>
  <h1>{c["name"]}</h1>
  <p class="page-sub">{len(prods)} tested pick{"s" if len(prods) != 1 else ""} for your smart home. Every link goes straight to Amazon.</p>
</div></section>
<section class="section"><div class="wrap">{grid(prods)}</div></section>
</main>'''
        page(f"categories/{c['id']}.html", f"Best {c['name']} — Tested Smart Home Gear Picks",
             f"Tested {c['name'].lower()} picks for your smart home, verified on Amazon. Part of the Smart Home Gear gear list.",
             body, "../")

# ---------- curated pages ----------
def build_curated():
    bs = [p for p in PRODUCTS if p.get("best_seller")]
    body = f'''<main>
<section class="page-hero"><div class="wrap">
  <h1>Top Picks This Month</h1>
  <p class="page-sub">The gear that earns a spot right now. Tested in a real house, linked straight to Amazon.</p>
</div></section>
<section class="section"><div class="wrap">{grid(bs)}</div></section>
</main>'''
    page("best-sellers.html", "Top Smart Home Gear Picks This Month — Tested & Trusted",
         "This month's top smart home gear picks: sensors, lights, plugs, and climate gear tested at home and verified on Amazon.",
         body, "")
    bg = [p for p in PRODUCTS if p.get("budget")]
    body = f'''<main>
<section class="page-hero"><div class="wrap">
  <h1>Budget Picks</h1>
  <p class="page-sub">Smart home gear that does the job without the price tag. Still tested, still linked straight to Amazon.</p>
</div></section>
<section class="section"><div class="wrap">{grid(bg)}</div></section>
</main>'''
    page("budget-picks.html", "Budget Smart Home Gear Picks — Cheap Gear That Works",
         "Budget smart home gear picks under the big-box markup: sensors, plugs, and bulbs that work with Home Assistant. Verified on Amazon.",
         body, "")

# ---------- about ----------
def build_about():
    body = f'''<main>
<section class="page-hero"><div class="wrap">
  <h1>About</h1>
</div></section>
<section class="section prose"><div class="wrap">
  <h2 class="section-title">About me</h2>
  <p>I spent more than twenty years in IT infrastructure. I love to tinker, I'm always learning something new, and I have the patience to teach anyone. Most of what I know came from breaking something and then fixing it. Woodworking helps too — a joint that doesn't fit has a reason, and forcing it only makes it worse. You slow down, check one thing at a time, and find the real cause. That's how I troubleshoot systems too.</p>
  <p>I post what I'm building on LinkedIn, mostly tech. Follow along: <a href="https://www.linkedin.com/in/thomasbrigham" rel="noopener">linkedin.com/in/thomasbrigham</a></p>
  <h2 class="section-title">About this site</h2>
  <p>This house is where it all comes together: Home Assistant running the entire house, including the lights, locks, sensors, and thermostat.</p>
  <p>Every product here is something I run or have tested at home. Each one links to Amazon.</p>
</div></section>
</main>'''
    page("about.html", "About Smart Home Gear — Tested & Trusted Picks",
         "About the Smart Home Gear gear list: who tests the picks and why every product is verified on Amazon.",
         body, "")

# ---------- blog ----------
def parse_post(path):
    text = open(path).read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    assert m, f"bad front matter in {path}"
    fm = {}
    for line in m.group(1).split("\n"):
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    for req in ("title", "description", "date"):
        assert req in fm, f"{path} missing front matter: {req}"
    return fm, m.group(2)

def build_blog():
    posts = []
    pdir = os.path.join(ROOT, "data", "posts")
    if os.path.isdir(pdir):
        for fn in sorted(os.listdir(pdir)):
            if fn.endswith(".md"):
                fm, body = parse_post(os.path.join(pdir, fn))
                fm["slug"] = fn[:-3]
                posts.append(fm)
    posts.sort(key=lambda p: p["date"], reverse=True)
    # blog index
    items = "".join(f'''<article class="post-teaser">
  <a class="teaser-link" href="{p["slug"]}.html">
    <span class="teaser-date">{p["date"]}</span>
    <h2>{html.escape(p["title"])}</h2>
    <p>{html.escape(p["description"])}</p>
    <span class="teaser-more">Read the post&ensp;&rarr;</span>
  </a>
</article>''' for p in posts)
    body = f'''<main>
<section class="page-hero"><div class="wrap">
  <h1>Smart Home Gear Blog</h1>
  <p class="page-sub">Roundups and deep dives on the gear. Long-form, no filler, product cards inline.</p>
</div></section>
<section class="section"><div class="wrap"><div class="post-list">{items}</div></div></section>
</main>'''
    page("blog/index.html", "Smart Home Gear Blog — Roundups & Deep Dives",
         "Smart home gear roundups and deep dives: sensors, lights, plugs, and Home Assistant starter kits, tested at home.",
         body, "../")
    # individual posts
    for p in posts:
        fm, body_md = parse_post(os.path.join(ROOT, "data", "posts", p["slug"] + ".md"))
        rendered = render_md(body_md)
        rendered = re.sub(r"\{\{product:([a-z0-9-]+)\}\}",
                          lambda m: product_card(PROD_BY_ID[m.group(1)]) if m.group(1) in PROD_BY_ID else "",
                          rendered)
        jsonld = {"@context": "https://schema.org", "@type": "BlogPosting",
                  "headline": fm["title"], "description": fm["description"],
                  "datePublished": fm["date"], "author": {"@type": "Person", "name": OWNER},
                  "mainEntityOfPage": f"{BASE}/blog/{p['slug']}.html"}
        body = f'''<main>
<section class="page-hero post-hero" style="--h:{fm.get("hero_hue", 245)}"><div class="wrap">
  <p class="post-date">{fm["date"]}</p>
  <h1>{html.escape(fm["title"])}</h1>
  <p class="page-sub">{html.escape(fm["description"])}</p>
</div></section>
<section class="section"><div class="wrap prose longform">{rendered}</div></section>
</main>'''
        page(f"blog/{p['slug']}.html", f"{fm['title']} — Smart Home Gear", fm["description"], body, "../", jsonld)
    return posts

# ---------- 404, sitemap, robots ----------
def build_static():
    body = '''<main>
<section class="page-hero"><div class="wrap">
  <h1>404 — Page Not Found</h1>
  <p class="page-sub">That page does not exist. Try the home page or the categories.</p>
  <p><a class="cta" href="../index.html">Back to Smart Home Gear&ensp;&rarr;</a></p>
</div></section>
</main>'''
    page("404.html", "Page Not Found — Smart Home Gear", "The page you asked for does not exist on Smart Home Gear.", body, "")
    # sitemap (404 excluded)
    urls = ["index.html", "categories/index.html", "best-sellers.html", "budget-picks.html",
            "about.html", "blog/index.html"]
    urls += [f"categories/{c['id']}.html" for c in CATS]
    pdir = os.path.join(ROOT, "data", "posts")
    if os.path.isdir(pdir):
        urls += [f"blog/{fn[:-3]}.html" for fn in sorted(os.listdir(pdir)) if fn.endswith(".md")]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        loc = f"{BASE}/{u}" if u != "index.html" else BASE + "/"
        sm.append(f"<url><loc>{loc}</loc></url>")
    sm.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w").write("\n".join(sm))
    print("wrote sitemap.xml")
    open(os.path.join(ROOT, "robots.txt"), "w").write(
        f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print("wrote robots.txt")

def main():
    build_home()
    build_categories()
    build_curated()
    build_about()
    posts = build_blog()
    build_static()
    print(f"\nDONE: {len(PRODUCTS)} products, {len(CATS)} categories, {len(posts)} blog posts")

if __name__ == "__main__":
    main()