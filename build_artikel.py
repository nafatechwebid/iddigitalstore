#!/usr/bin/env python3
"""Menerbitkan artikel sesuai jadwal. Dijalankan GitHub Actions setiap hari.
Artikel tayang hanya jika: approved = true DAN tanggal jadwal <= hari ini (WIB).
Artikel yang belum memenuhi syarat dihapus dari situs. Jalankan dari folder utama repo."""
import json, html, os, re, glob
from datetime import datetime
from zoneinfo import ZoneInfo

BASE = "https://nafadigitalstore.web.id"
WA = "https://wa.me/6285290078889?text=Halo%20Nafa%20Digital%2C%20saya%20butuh%20bantuan"
BULAN = ["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]
today = datetime.now(ZoneInfo("Asia/Jakarta")).strftime("%Y-%m-%d")

def esc(s): return html.escape(s, quote=True)
def tgl(d):
    y, m, dd = d.split("-"); return f"{int(dd)} {BULAN[int(m)-1]} {y}"

import urllib.request
REVIEW_URL = "https://sdsxrlgkdmzyltbwkoif.supabase.co/functions/v1/telegram-review?approvals=1"
def remote_review():
    """Persetujuan dari bot Telegram. Jika gagal dihubungi, tidak ada yang dianggap disetujui dari sana."""
    try:
        with urllib.request.urlopen(REVIEW_URL, timeout=20) as r:
            d = json.load(r)
        return set(d.get("approved", [])), set(d.get("revision", []))
    except Exception as e:
        print("peringatan: persetujuan Telegram tidak terbaca:", e)
        return set(), set()

sched = json.load(open("artikel-sumber/jadwal.json"))
ok_remote, revision = remote_review()
pub = []
for slug, s in sched.items():
    approved = (s.get("approved") is True or slug in ok_remote) and slug not in revision
    if approved and s["date"] <= today and os.path.exists(f"artikel-sumber/{slug}.json"):
        a = json.load(open(f"artikel-sumber/{slug}.json")); a["slug"] = slug; a["date"] = s["date"]; pub.append(a)
pub.sort(key=lambda a: a["date"], reverse=True)

HEAD_FONTS = '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=DM+Serif+Display:ital@0;1&display=swap" rel="stylesheet">
<link rel="icon" href="data:,">
<link rel="stylesheet" href="/style.css">
<link rel="stylesheet" href="/artikel.css">'''
FOOT = '<footer class="foot-bar"><p>© Nafa Digital Store · <a href="/syarat">Syarat</a> · <a href="/refund">Refund</a> · <a href="/privasi">Privasi</a></p></footer>'

def page(a):
    url = f"{BASE}/artikel/{a['slug']}"
    ld = {"@context":"https://schema.org","@type":"Article","headline":a["title"],"description":a["desc"],
          "datePublished":a["date"],"dateModified":a["date"],"inLanguage":"id","mainEntityOfPage":url,
          "author":{"@type":"Organization","name":"Nafa Digital Store"},
          "publisher":{"@type":"Organization","name":"Nafa Digital Store","url":BASE}}
    cards = "".join(f'<a class="a-prod" href="/#produk"><span class="a-prod-name">{esc(c[1])}</span><span class="a-prod-desc">{esc(c[2])}</span><span class="a-prod-price">{esc(c[3])}</span></a>' for c in a["cta"])
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(a['title'])} | Nafa Digital Store</title>
<meta name="description" content="{esc(a['desc'])}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#16382f">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(a['title'])}">
<meta property="og:description" content="{esc(a['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="id_ID">
{HEAD_FONTS}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Lewati ke konten</a>
<header class="top">
  <a class="logo" href="/" aria-label="Nafa Digital, beranda">nafa<span>digital</span></a>
  <a class="legal-back" href="/artikel/">Semua artikel</a>
</header>
<main id="main" tabindex="-1">
  <article class="account legal artikel">
    <h1>{esc(a['title'])}</h1>
    <p class="legal-date">Diterbitkan {tgl(a['date'])}</p>
    {a['body']}
    <aside class="a-cta" aria-label="Produk terkait">
      <h2>Produk terkait</h2>
      <div class="a-prods">{cards}</div>
      <p class="a-note">Ada pertanyaan? <a class="wa" href="{WA}" target="_blank" rel="noopener">Hubungi kami lewat WhatsApp</a>.</p>
    </aside>
  </article>
</main>
{FOOT}
</body>
</html>
"""

def index_page():
    items = "".join(f'<li><a href="/artikel/{a["slug"]}"><span class="ai-t">{esc(a["title"])}</span><span class="ai-d">{esc(a["desc"])}</span><span class="ai-date">{tgl(a["date"])}</span></a></li>' for a in pub)
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Artikel Ramadhan dan Idul Fitri | Nafa Digital Store</title>
<meta name="description" content="Panduan praktis menyiapkan konten, desain, dan ucapan untuk Ramadhan dan Idul Fitri bagi pemilik toko online.">
<link rel="canonical" href="{BASE}/artikel/">
<meta name="theme-color" content="#16382f">
{HEAD_FONTS}
</head>
<body>
<a class="skip" href="#main">Lewati ke konten</a>
<header class="top">
  <a class="logo" href="/" aria-label="Nafa Digital, beranda">nafa<span>digital</span></a>
  <a class="legal-back" href="/">Kembali ke toko</a>
</header>
<main id="main" tabindex="-1">
  <section class="account legal artikel">
    <h1>Artikel</h1>
    <p class="legal-date">Panduan untuk Ramadhan dan Idul Fitri</p>
    <ul class="a-list">{items}</ul>
  </section>
</main>
{FOOT}
</body>
</html>
"""

def sitemap():
    urls = [(f"{BASE}/", today)]
    if pub: urls.append((f"{BASE}/artikel/", max(a["date"] for a in pub)))
    urls += [(f"{BASE}/artikel/{a['slug']}", a["date"]) for a in pub]
    urls += [(f"{BASE}/{p}", "2026-11-28") for p in ("syarat", "refund", "privasi")]
    x = "".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{x}</urlset>\n'

def swap(text, name, inner):
    pat = re.compile(rf"(<!--ARTIKEL-{name}-->).*?(<!--/ARTIKEL-{name}-->)", re.S)
    return pat.sub(lambda m: m.group(1) + inner + m.group(2), text)

def home():
    h = open("index.html", encoding="utf-8").read()
    top = pub[:3]
    cards = "".join(f'<li><a href="artikel/{a["slug"]}"><span class="g-t">{esc(a["title"])}</span><span class="g-d">{esc(a["desc"])}</span></a></li>' for a in top)
    sec = ('\n    <section class="guides" id="panduan" aria-labelledby="guides-title">\n'
           '      <div class="sec-head"><div><p class="eyebrow">Artikel</p><h2 id="guides-title">Siapkan Ramadhan dan Idul Fitri</h2></div>'
           '<a class="guides-all" href="artikel/">Lihat semua artikel</a></div>\n'
           f'      <ul class="guide-cards">{cards}</ul>\n    </section>\n    ') if pub else ""
    h = swap(h, "NAV", '\n    <a href="#panduan">Artikel</a>\n    ' if pub else "")
    h = swap(h, "FOOT", '<a href="#panduan">Artikel</a>' if pub else "")
    h = swap(h, "SEC", sec)
    open("index.html", "w", encoding="utf-8").write(h)

os.makedirs("artikel", exist_ok=True)
keep = {"index.html"} | {f"{a['slug']}.html" for a in pub} if pub else set()
for f in glob.glob("artikel/*.html"):
    if os.path.basename(f) not in keep: os.remove(f)
if pub:
    open("artikel/index.html", "w", encoding="utf-8").write(index_page())
    for a in pub: open(f"artikel/{a['slug']}.html", "w", encoding="utf-8").write(page(a))
open("sitemap.xml", "w", encoding="utf-8").write(sitemap())
home()
print(f"{today}: {len(pub)} artikel tayang ->", [a["slug"] for a in pub])
