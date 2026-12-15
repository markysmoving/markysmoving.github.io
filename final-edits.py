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
