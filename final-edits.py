"""Final layout and copy edits for the Marky's Moving site."""
from pathlib import Path
import sys

root = Path(sys.argv[1])
nl = chr(10)

# 1. Hero: one "Reach out 24/7" trust item, on its own line, no duplicate.
hero_path = root / "src/components/Hero.tsx"
hero_out = []
reach_done = False
for line in hero_path.read_text().splitlines():
    if line.strip().startswith("<li") and "Reach out 24/7" in line:
        if reach_done:
            continue
        hero_out.append('              <li className="flex w-full items-center gap-2">Reach out 24/7</li>')
        reach_done = True
        continue
    hero_out.append(line)
if not reach_done:
    raise SystemExit("Hero reach-out line not found; refusing a partial patch.")
hero_text = nl.join(hero_out) + nl

# 2. Hero: proof line matches the size and weight of the trust row.
old_proof = '<p className="mt-5 text-xs text-ink-400">{proof} · 10 years in the moving industry</p>'
new_proof = (
    '<p className="mt-5 flex flex-wrap gap-x-6 gap-y-3 text-xs font-semibold uppercase '
    'tracking-[0.12em] text-ink-400"><span>{proof}</span>'
    '<span>10 years in the moving industry</span></p>'
)
if old_proof not in hero_text:
    raise SystemExit("Hero proof line not found; refusing a partial patch.")
hero_path.write_text(hero_text.replace(old_proof, new_proof, 1))

# 3. Contact: remove the extra-charge paragraph.
contact_path = root / "src/components/Contact.tsx"
lines = contact_path.read_text().splitlines()
out = []
index = 0
removed = False
while index < len(lines):
    window = lines[index + 1:index + 4]
    if 'mt-9 border-t border-ink-900/10 pt-6' in lines[index] and any('Packing materials' in item for item in window):
        depth = 0
        while index < len(lines):
            depth += lines[index].count('<div') - lines[index].count('</div>')
            index += 1
            if depth <= 0:
                break
        removed = True
        continue
    out.append(lines[index])
    index += 1
if not removed:
    raise SystemExit("Packing paragraph not found; refusing a partial patch.")
contact_path.write_text(nl.join(out) + nl)

# 4. Contact details: open every day, around the clock.
contact_lib = root / "src/lib/contact.ts"
lib_text = contact_lib.read_text()
old_hours = "const hours = 'Mon-Sun, 7am - 9pm';"
if old_hours not in lib_text:
    raise SystemExit("Service hours line not found; refusing a partial patch.")
contact_lib.write_text(lib_text.replace(old_hours, "const hours = 'Mon-Sun, 24/7';", 1))

# Rebuild: add White Plains and Long Island pages

# Rebuild: add Search Console verification file

# Add the Google Analytics 4 tag to the main page and the area pages.
ga_tag = '<script async src="https://www.googletagmanager.com/gtag/js?id=G-K7NS226WC0"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag("js",new Date());gtag("config","G-K7NS226WC0");</script>'
for rel in ("index.html", "public/white-plains/index.html", "public/long-island/index.html"):
    ga_path = root / rel
    ga_text = ga_path.read_text()
    if "G-K7NS226WC0" not in ga_text:
        ga_path.write_text(ga_text.replace("</head>", "  " + ga_tag + chr(10) + "  </head>", 1))

# AREA_PAGES - free local search pages for every target area.
AREA_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>__TITLE__</title>
<meta name="description" content="__DESC__" />
<link rel="canonical" href="https://markysmoving.github.io/__SLUG__/" />
<meta name="robots" content="index, follow, max-image-preview:large" />
<meta property="og:type" content="website" />
<meta property="og:site_name" content="Markys Moving NYC" />
<meta property="og:title" content="__TITLE__" />
<meta property="og:description" content="__DESC__" />
<meta property="og:url" content="https://markysmoving.github.io/__SLUG__/" />
<meta property="og:image" content="https://markysmoving.github.io/og.jpg" />
<meta name="theme-color" content="#08090C" />
<link rel="icon" href="/favicon.svg" type="image/svg+xml" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/area.css" />
<script async src="https://www.googletagmanager.com/gtag/js?id=G-K7NS226WC0"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag("js",new Date());gtag("config","G-K7NS226WC0");</script>
<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[
{"@type":"MovingCompany","@id":"https://markysmoving.github.io/#business","name":"Markys Moving NYC","url":"https://markysmoving.github.io/","telephone":"+1-917-944-0184","email":"markysmoving@gmail.com","priceRange":"$$","areaServed":[{"@type":"Place","name":"__NAME__"},{"@type":"City","name":"New York"},{"@type":"AdministrativeArea","name":"Long Island"}],"openingHoursSpecification":{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],"opens":"00:00","closes":"23:59"}},
{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":"How much do movers cost in __NAME__?","acceptedAnswer":{"@type":"Answer","text":"Most local moves use a truck by size and mileage. Markys Moving NYC publishes planning ranges: a 10ft cargo van from $450 to $650 and a 26ft truck from $1,200 to $1,750 for 0 to 15 miles. Longer routes cost more. A licensed carrier confirms the final price."}},{"@type":"Question","name":"Are the movers licensed?","acceptedAnswer":{"@type":"Answer","text":"Yes. Markys Moving NYC works only with licensed carriers. You get your quote from a licensed carrier and talk to the mover directly."}},{"@type":"Question","name":"How fast do I get a reply?","acceptedAnswer":{"@type":"Answer","text":"Replies usually come in under 15 minutes, 24 hours a day, 7 days a week. Send your pickup and drop-off addresses and your move date by WhatsApp, Telegram, text or email."}}]}
]}
</script>
</head>
<body>
<header><div class="wrap" style="display:flex;justify-content:space-between;align-items:center;width:100%"><div class="brand">MARKYS <span>MOVING NYC</span></div><nav><a href="/">Home</a><a href="/#rates">Rates</a><a href="/#contact">Get a quote</a></nav></div></header>
<main>
<section class="hero"><div class="wrap">
<span class="tag">Moving services · __NAME__</span>
<h1>Movers in __NAME__,<br /><em>for a fair rate.</em></h1>
<p>__INTRO__</p>
<div class="btns"><a class="btn btn-main" href="https://markysmoving.github.io/#contact">Get my moving quote</a><a class="btn btn-ghost" href="https://markysmoving.github.io/#rates">View rate card</a></div>
<div class="trust"><span><b>✓</b> Licensed carriers only</span><span><b>✓</b> Replies in under 15 minutes</span><span><b>✓</b> Competitive rates</span><span><b>✓</b> Reach out 24/7</span></div>
</div></section>
<section class="light"><div class="wrap">
<h2>How it works</h2>
<div class="grid">
<div class="card"><h3>1. Send your move</h3><p>Pickup address, drop-off address, move date and a photo of your items.</p></div>
<div class="card"><h3>2. We compare</h3><p>We check the move with 100+ licensed carriers and find the lowest fair quote.</p></div>
<div class="card"><h3>3. You pick</h3><p>You get the price and talk to the mover directly. No call centre in between.</p></div>
</div>
<h2 style="margin-top:44px">Planning rates by truck</h2>
<table>
<thead><tr><th>Truck size</th><th>0-15 miles</th><th>Capacity</th></tr></thead>
<tbody>
<tr><td><b>10ft Cargo Van</b></td><td>$450-$650</td><td>around 245 cu ft</td></tr>
<tr><td><b>14ft Truck</b></td><td>$600-$850</td><td>around 650-760 cu ft</td></tr>
<tr><td><b>16ft Truck</b></td><td>$750-$1,050</td><td>around 760-900 cu ft</td></tr>
<tr><td><b>20ft Truck</b></td><td>$950-$1,350</td><td>around 1,016 cu ft</td></tr>
<tr><td><b>26ft Truck</b></td><td>$1,200-$1,750</td><td>around 1,682 cu ft</td></tr>
</tbody></table>
<p class="note">Longer routes cost more. A licensed carrier confirms the final price after reviewing your move details.</p>
<h2 style="margin-top:44px">Places we cover in __NAME__</h2>
<p>__TOWNS__</p>
</div></section>
<section class="light" style="padding-top:0"><div class="wrap">
<h2>Questions</h2>
<div class="faq"><h3>How much do movers cost in __NAME__?</h3><p>Most local moves use a truck by size and mileage. Markys Moving NYC publishes planning ranges: a 10ft cargo van from $450 to $650 and a 26ft truck from $1,200 to $1,750 for 0 to 15 miles. Longer routes cost more. A licensed carrier confirms the final price.</p></div>
<div class="faq"><h3>Are the movers licensed?</h3><p>Yes. Markys Moving NYC works only with licensed carriers. You get your quote from a licensed carrier and talk to the mover directly.</p></div>
<div class="faq"><h3>How fast do I get a reply?</h3><p>Replies usually come in under 15 minutes, 24 hours a day, 7 days a week. Send your pickup and drop-off addresses and your move date by WhatsApp, Telegram, text or email.</p></div>
</div></section>
<section class="contact"><div class="wrap">
<h2 style="color:#fbfaf7">Talk to Markys Moving NYC</h2>
<p>Call or text <a class="phone" href="tel:+19179440184">(917) 944-0184</a> · WhatsApp · Telegram<br />Email: <a href="mailto:markysmoving@gmail.com">markysmoving@gmail.com</a><br />Open Mon-Sun, 24/7 · New York, NY</p>
<div class="btns"><a class="btn btn-main" href="https://wa.me/19179440184?text=Hi%20Markys%20Moving%20NYC%20-%20I%27d%20like%20a%20moving%20quote.">WhatsApp us now</a><a class="btn btn-ghost" href="https://t.me/+19179440184">Telegram</a></div>
</div></section>
</main>
<footer><div class="wrap">© 2026 Markys Moving NYC. Not a motor carrier - we connect you with licensed movers. · <a href="/">markysmoving.github.io</a></div></footer>
</body>
</html>
"""

AREA_PAGES = [
    ("brooklyn", "Brooklyn", "Moving from or to Brooklyn? We compare your move with a network of 100+ licensed carriers across all five boroughs, Long Island and Westchester, so you get a fair rate with no guesswork.", "Williamsburg, Bushwick, Park Slope, Bed-Stuy, Crown Heights, Flatbush, Bay Ridge, Greenpoint, Prospect Heights, Sunset Park, Downtown Brooklyn, DUMBO and all of Brooklyn."),
    ("manhattan", "Manhattan", "Moving in or out of Manhattan? We compare your move with a network of 100+ licensed carriers across all five boroughs, Long Island and Westchester, so you get a fair rate with no guesswork.", "Upper East Side, Upper West Side, Harlem, Midtown, Chelsea, East Village, SoHo, Tribeca, Washington Heights, Hell's Kitchen, Financial District and all of Manhattan."),
    ("queens", "Queens", "Moving from or to Queens? We compare your move with a network of 100+ licensed carriers across all five boroughs, Long Island and Westchester, so you get a fair rate with no guesswork.", "Astoria, Long Island City, Flushing, Forest Hills, Jackson Heights, Jamaica, Ridgewood, Bayside, Sunnyside, Woodside, Elmhurst, Whitestone and all of Queens."),
    ("bronx", "the Bronx", "Moving from or to the Bronx? We compare your move with a network of 100+ licensed carriers across all five boroughs, Long Island and Westchester, so you get a fair rate with no guesswork.", "Riverdale, Fordham, Concourse, Mott Haven, Pelham Bay, Throggs Neck, Wakefield, Co-op City, Morris Park, Kingsbridge, Parkchester, Castle Hill and all of the Bronx."),
    ("staten-island", "Staten Island", "Moving from or to Staten Island? We compare your move with a network of 100+ licensed carriers across all five boroughs, Long Island and Westchester, so you get a fair rate with no guesswork.", "St. George, Tottenville, Great Kills, New Dorp, Dongan Hills, Port Richmond, Castleton Corners, Eltingville, Westerleigh, Bulls Head, New Springville, Grasmere and all of Staten Island."),
    ("white-plains", "White Plains", "Moving from or to White Plains? We compare your move with a network of 100+ licensed carriers across Westchester, New York City and Long Island, so you get a fair rate with no guesswork.", "White Plains, Yonkers, New Rochelle, Scarsdale, Harrison, Greenburgh, Tarrytown, Mount Vernon, Bronxville, Rye, Hartsdale, Purchase and all of Westchester County."),
    ("long-island", "Long Island", "Moving on Long Island or from the city out to the island? We compare your move with a network of 100+ licensed carriers across Nassau, Suffolk and New York City, so you get a fair rate.", "Hempstead, Freeport, Garden City, Mineola, Levittown, Long Beach, Oyster Bay, Huntington, Babylon, Islip, Smithtown, Commack and all of Nassau and Suffolk County."),
]

for slug, name, intro, towns in AREA_PAGES:
    title = "Movers in " + name + ", NY | Markys Moving NYC"
    desc = "Compare moving quotes in " + name + " from a network of 100+ licensed carriers. Reach out 24/7 - replies in under 15 minutes."
    page_html = (AREA_TEMPLATE
        .replace("__TITLE__", title)
        .replace("__DESC__", desc)
        .replace("__SLUG__", slug)
        .replace("__NAME__", name)
        .replace("__INTRO__", intro)
        .replace("__TOWNS__", towns))
    target = root / "public" / slug / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page_html)

sitemap_urls = ['<url><loc>https://markysmoving.github.io/</loc><lastmod>2026-12-14</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>']
for slug, name, intro, towns in AREA_PAGES:
    sitemap_urls.append('<url><loc>https://markysmoving.github.io/' + slug + '/</loc><lastmod>2026-12-14</lastmod><changefreq>monthly</changefreq><priority>0.9</priority></url>')
sitemap_text = '<?xml version="1.0" encoding="UTF-8"?>' + chr(10) + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + chr(10) + chr(10).join(sitemap_urls) + chr(10) + '</urlset>' + chr(10)
(root / "public" / "sitemap.xml").write_text(sitemap_text)

# SPEED - preload the hero image and give the browser load hints.
speed_hero = root / "src/components/Hero.tsx"
speed_text = speed_hero.read_text()
if 'fetchpriority="high"' not in speed_text:
    speed_text = speed_text.replace('alt="Moving truck on a New York City street" className="h-full w-full object-cover opacity-25"', 'alt="Moving truck on a New York City street" width="940" height="627" decoding="async" fetchpriority="high" className="h-full w-full object-cover opacity-25"', 1)
    speed_hero.write_text(speed_text)
speed_index = root / "index.html"
speed_html = speed_index.read_text()
if 'rel="preload" as="image"' not in speed_html:
    speed_html = speed_html.replace("</head>", '    <link rel="preload" as="image" href="/images/hero-nyc-move.jpg" fetchpriority="high" />' + chr(10) + "  </head>", 1)
    speed_index.write_text(speed_html)

# SPEED FIX - React needs camelCase fetchPriority.
fix_hero = root / "src/components/Hero.tsx"
fix_text = fix_hero.read_text()
if 'fetchpriority="high"' in fix_text:
    fix_hero.write_text(fix_text.replace('fetchpriority="high"', 'fetchPriority="high"'))

# ONE SITE - link every area page from the home page and from each other.
AREA_LINKS = [("brooklyn", "Brooklyn"), ("manhattan", "Manhattan"), ("queens", "Queens"), ("bronx", "the Bronx"), ("staten-island", "Staten Island"), ("white-plains", "White Plains"), ("long-island", "Long Island")]

foot_file = root / "src/components/Footer.tsx"
foot_text = foot_file.read_text()
if 'href="/brooklyn/"' not in foot_text:
    foot_anchor = """<span className="text-signal">{brand.split(' ').slice(1).join(' ')}</span>
              </span>
            </div>
          </div>"""
    area_nav = """<span className="text-signal">{brand.split(' ').slice(1).join(' ')}</span>
              </span>
            </div>
            <p className="mt-6 text-[11px] font-bold uppercase tracking-[0.22em] text-signal">Service areas</p>
            <div className="mt-3 flex flex-wrap gap-x-5 gap-y-2 text-sm text-ink-400">
              <a href="/brooklyn/" className="transition hover:text-bone-50">Brooklyn</a>
              <a href="/manhattan/" className="transition hover:text-bone-50">Manhattan</a>
              <a href="/queens/" className="transition hover:text-bone-50">Queens</a>
              <a href="/bronx/" className="transition hover:text-bone-50">The Bronx</a>
              <a href="/staten-island/" className="transition hover:text-bone-50">Staten Island</a>
              <a href="/white-plains/" className="transition hover:text-bone-50">White Plains</a>
              <a href="/long-island/" className="transition hover:text-bone-50">Long Island</a>
            </div>
          </div>"""
    if foot_anchor in foot_text:
        foot_file.write_text(foot_text.replace(foot_anchor, area_nav, 1))

area_bar = '<section class="light" style="padding:28px 0;border-top:1px solid #e6e2d8"><div class="wrap"><p style="margin:0;font-size:14px"><b>Service areas:</b> ' + ' · '.join('<a href="/' + s + '/">' + n + '</a>' for s, n in AREA_LINKS) + ' · <a href="/">New York City</a></p></div></section>'
for s, n in AREA_LINKS:
    ap = root / "public" / s / "index.html"
    ah = ap.read_text()
    if 'Service areas:' not in ah and "<footer>" in ah:
        ap.write_text(ah.replace("<footer>", area_bar + chr(10) + "<footer>", 1))

# INDEXNOW - tell Bing and other search engines about all pages at once.
index_key = "7f3a9c2e4b6d8f10a5c7e9b1d3f5a7c9"
(root / "public" / (index_key + ".txt")).write_text(index_key)

# deploy: publish promo video
