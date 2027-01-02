#!/usr/bin/env python3
"""Static generator for Mysteries & Unexplained Events. No build dependencies.
Reads data-src/pack*.json, writes the full site into the project root.
SITE_BASE env sets canonical domain (updated after first Vercel deploy if needed).
"""
import json, os, html, hashlib, math, shutil, glob, re
from urllib.parse import quote_plus
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = os.environ.get("SITE_BASE", "https://mysteries-unexplained-events.vercel.app").rstrip("/")
SITE = "Mysteries &amp; Unexplained Events"
SITE_PLAIN = "Mysteries and Unexplained Events"
PUB = "2026-12-26"
PUB_H = "26 December 2026"

CATEGORIES = [
 ("historical-mysteries","Historical Mysteries","Lost colonies, vanished expeditions and events the record never fully closed.","scroll",["Lost colonies","Vanished expeditions","Medieval puzzles","Ancient legends"]),
 ("unsolved-disappearances","Unsolved Disappearances","People, ships and aircraft that vanished, examined through records and evidence.","compass",["Aviation cases","Maritime cases","Cold trails","Search efforts"]),
 ("paranormal-ghost-mysteries","Paranormal & Ghost Mysteries","Hauntings and poltergeist claims, with personal accounts separated from verified evidence.","moon",["Haunted places","Poltergeist reports","Investigation methods","Psychology of belief"]),
 ("ufo-alien-mysteries","UFO & Alien Mysteries","Sightings, signals and official reports, checked against sensors, records and science.","signal",["Military reports","Famous sightings","Signals from space","UAP data"]),
 ("strange-places","Strange Places Around the World","Locations with unusual histories, from secret bases to houses built like puzzles.","building",["Secret sites","Puzzle houses","Forbidden zones","Local legends"]),
 ("scientific-phenomena","Unexplained Scientific Phenomena","Natural events science is still measuring, from ball lightning to glowing valleys.","star",["Atmospheric events","Geological puzzles","Light phenomena","Open questions"]),
 ("ancient-technology","Ancient Technology Mysteries","Devices and materials from the ancient world that still surprise engineers.","key",["Ancient devices","Lost materials","Early engineering","Replica experiments"]),
 ("ocean-mysteries","Ocean Mysteries","Ghost ships, deep sounds and disappearances in the world's oceans.","waves",["Ghost ships","Deep ocean sounds","Sea legends","Maritime records"]),
 ("archaeological-mysteries","Archaeological Mysteries","Sites and artefacts that changed what we thought ancient people could do.","stone",["Ancient sites","Contested artefacts","Dating evidence","Excavations"]),
 ("codes-secret-messages","Unsolved Codes & Secret Messages","Ciphers, manuscripts and messages that resisted codebreakers for decades.","code",["Manuscripts","Ciphers","Solved codes","Codebreaking"]),
 ("mysterious-deaths","Mysterious Deaths & Unsolved Cases","Deaths that remain contested, covered respectfully and without gore.","eye",["Cold cases","Inquests","Forensic reviews","Contested records"]),
 ("time-anomalies","Time Travel & Time Anomalies","Time slip reports, calendar puzzles and what physics actually allows.","compass",["Time slip reports","Calendar history","Memory and time","Physics limits"]),
 ("mysterious-creatures","Mysterious Creatures","Legendary animals beside real species once thought extinct or imaginary.","creature",["Lake legends","Deep sea species","Rediscoveries","DNA evidence"]),
 ("secret-societies","Secret Societies & Hidden History","Real societies, their documented history, and the myths built around them.","key",["Fraternal orders","Suppressed groups","Symbols","Conspiracy claims"]),
 ("mysterious-structures","Mysterious Buildings & Structures","Pyramids, stone circles and megaliths, and how builders really raised them.","pyramid",["Megaliths","Stone circles","Ancient engineering","Surveying"]),
 ("human-phenomena","Strange Human Phenomena","Memory, perception and behaviour that feel impossible until studied.","eye",["Memory science","Perception","Mass behaviour","Brain research"]),
 ("lost-treasures","Lost Treasures & Hidden Discoveries","Stolen rooms, buried hoards and searches that continue today.","treasure",["Stolen artefacts","Buried hoards","Treasure hunts","Restitution"]),
 ("nature-mysteries","Mysterious Events in Nature","Red waterfalls, desert patterns and natural events with surprising causes.","flame",["Desert patterns","Unusual water","Animal behaviour","Ecosystems"]),
 ("historical-documents","Mysterious Historical Documents","Maps, scrolls and manuscripts whose meaning is still argued over.","scroll",["Ancient texts","Old maps","Authentication","Translation"]),
 ("modern-unexplained-events","Modern-Day Unexplained Events","Recent cases with sensors, records and unanswered questions.","signal",["Aviation","Airspace reports","Official reviews","Sensor data"]),
]
CAT = {c[0]: {"slug":c[0],"name":c[1],"desc":c[2],"motif":c[3],"subtopics":c[4]} for c in CATEGORIES}

def esc(s): return html.escape(str(s), quote=True)
def heading_id(text):
    return re.sub(r"[^a-z0-9]+","-",str(text).lower()).strip("-") or "section"
def words(a):
    txt = " ".join([a.get(k,"") for k in ("intro","background","what_happened","remains","conclusion")])
    txt += " " + " ".join(e["text"] for e in a["evidence"]) + " " + " ".join(e["text"] for e in a["explanations"])
    return len(txt.split())
def reading(a): return max(3, math.ceil(words(a)/200))
def pub_of(a): return a.get("published", PUB)
def pub_h(a):
    import datetime
    try: return datetime.date.fromisoformat(pub_of(a)).strftime("%d %B %Y").lstrip("0")
    except Exception: return PUB_H
def upd_of(a): return a.get("updated", pub_of(a))
def upd_h(a):
    import datetime
    try: return datetime.date.fromisoformat(upd_of(a)).strftime("%d %B %Y").lstrip("0")
    except Exception: return pub_h(a)
def paras(text):
    return "".join(f"<p>{esc(x.strip())}</p>" for x in str(text).split("\n\n") if x.strip())
def latest_sort(arts): return sorted(arts, key=lambda a:(pub_of(a), a["slug"]), reverse=True)

# ---------- SVG cover art (original illustrations, no stock photos) ----------
PALETTES = [("#0E1420","#1D2A3D","#C6A15B"),("#141118","#2A2133","#C6A15B"),("#0F1A1C","#1E3438","#D8B878"),
 ("#1A130E","#33241A","#C6A15B"),("#101114","#23242B","#C6A15B"),("#121A14","#22352A","#D8B878"),
 ("#181021","#2C1E3D","#C6A15B"),("#0E1B26","#17384D","#E3C98F")]
def stars(seed,n=30,w=1200,h=750):
    out=[]
    x=int(hashlib.md5(seed.encode()).hexdigest()[:8],16)
    for i in range(n):
        x=(x*1103515245+12345)%(2**31)
        cx=x%w; cy=(x//7)%int(h*0.62); r=1+(x%3)*0.7; o=0.25+(x%70)/100
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="#F5F1E8" opacity="{o:.2f}"/>')
    return "".join(out)
def motif_svg(motif,accent):
    g=accent; d="#0B0C0F"
    m={
 "waves":f'<path d="M0 560 Q150 500 300 560 T600 560 T900 560 T1200 560 V750 H0 Z" fill="{d}" opacity=".85"/><path d="M0 610 Q150 555 300 610 T600 610 T900 610 T1200 610 V750 H0 Z" fill="{d}"/><path d="M0 560 Q150 500 300 560 T600 560 T900 560 T1200 560" fill="none" stroke="{g}" stroke-width="3" opacity=".7"/>',
 "ship":f'<path d="M0 600 Q200 555 400 600 T800 600 T1200 600 V750 H0 Z" fill="{d}"/><path d="M430 600 L770 600 L715 665 L485 665 Z" fill="{d}" stroke="{g}" stroke-width="3"/><rect x="592" y="330" width="10" height="275" fill="{d}"/><path d="M602 345 L745 560 L602 560 Z" fill="#F5F1E8" opacity=".88"/><path d="M592 370 L470 560 L592 560 Z" fill="#F5F1E8" opacity=".6"/>',
 "signal":f'<g fill="none" stroke="{g}"><circle cx="600" cy="420" r="70" stroke-width="4"/><circle cx="600" cy="420" r="140" stroke-width="3" opacity=".65"/><circle cx="600" cy="420" r="215" stroke-width="2" opacity=".4"/><circle cx="600" cy="420" r="295" stroke-width="2" opacity=".22"/></g><circle cx="600" cy="420" r="16" fill="{g}"/><path d="M0 750 L340 560 L600 650 L880 540 L1200 750 Z" fill="{d}"/>',
 "pyramid":f'<path d="M600 210 L980 680 L220 680 Z" fill="{d}" stroke="{g}" stroke-width="3"/><path d="M600 210 L980 680 L600 680 Z" fill="#000" opacity=".35"/><path d="M600 210 L665 300 L535 300 Z" fill="{g}" opacity=".85"/><path d="M0 680 H1200 V750 H0 Z" fill="{d}"/>',
 "forest":f'<path d="M0 750 L0 640 Q300 580 600 640 T1200 640 V750 Z" fill="{d}"/>'+ "".join(f'<path d="M{x} 660 L{x+55} {430+ (x%90)} L{x+110} 660 Z" fill="{d}" stroke="{g}" stroke-width="1.5" opacity=".95"/>' for x in range(60,1150,150)),
 "scroll":f'<rect x="360" y="230" width="480" height="360" rx="18" fill="#EFE6D2"/><rect x="360" y="230" width="480" height="360" rx="18" fill="none" stroke="{g}" stroke-width="4"/>'+ "".join(f'<rect x="420" y="{300+i*52}" width="{300-(i%3)*70}" height="14" rx="7" fill="#8C7549" opacity=".75"/>' for i in range(5))+f'<circle cx="745" cy="520" r="34" fill="none" stroke="{g}" stroke-width="5"/><path d="M745 500 L758 520 L745 540 L732 520 Z" fill="{g}"/>',
 "eye":f'<path d="M260 430 Q600 190 940 430 Q600 670 260 430 Z" fill="none" stroke="{g}" stroke-width="5"/><circle cx="600" cy="430" r="105" fill="none" stroke="{g}" stroke-width="4"/><circle cx="600" cy="430" r="44" fill="{g}"/><path d="M0 750 L300 620 L620 690 L920 610 L1200 750 Z" fill="{d}"/>',
 "moon":f'<path d="M760 150 A190 190 0 1 0 760 530 A150 150 0 1 1 760 150 Z" fill="#F5F1E8" opacity=".92"/><path d="M0 750 L0 630 L240 540 L430 640 L650 520 L880 650 L1200 560 L1200 750 Z" fill="{d}"/>'+ "".join(f'<rect x="{x}" y="{600-(x%70)}" width="16" height="22" fill="{g}" opacity=".85"/>' for x in range(140,1120,130)),
 "mountain":f'<path d="M0 750 L300 330 L470 540 L640 260 L900 560 L1040 420 L1200 750 Z" fill="{d}" stroke="{g}" stroke-width="2"/><path d="M640 260 L705 360 L640 400 L580 355 Z" fill="#F5F1E8" opacity=".9"/><path d="M300 330 L350 410 L300 440 L255 405 Z" fill="#F5F1E8" opacity=".75"/>',
 "stone":f'<path d="M0 750 V660 H1200 V750 Z" fill="{d}"/>'+ "".join(f'<rect x="{x}" y="{y}" width="86" height="{660-y}" rx="10" fill="{d}" stroke="{g}" stroke-width="2.5" transform="rotate({r} {x+43} 660)"/>' for x,y,r in [(300,360,-3),(460,300,2),(620,340,-2),(780,390,3)])+f'<rect x="430" y="268" width="340" height="52" rx="10" fill="{d}" stroke="{g}" stroke-width="2.5"/>',
 "code": "".join(f'<rect x="{330+c*92}" y="{240+r*78}" width="58" height="42" rx="8" fill="none" stroke="{g}" stroke-width="2.5" opacity="{0.35+((r+c)%3)*0.3}"/>' for r in range(5) for c in range(6))+f'<path d="M0 750 L360 640 L760 700 L1200 630 V750 Z" fill="{d}"/>',
 "treasure":f'<path d="M0 750 V650 Q600 590 1200 650 V750 Z" fill="{d}"/><rect x="430" y="470" width="340" height="180" rx="16" fill="{d}" stroke="{g}" stroke-width="4"/><path d="M430 500 Q600 400 770 500" fill="none" stroke="{g}" stroke-width="5"/><rect x="575" y="520" width="50" height="70" rx="10" fill="{g}"/><circle cx="600" cy="420" r="90" fill="{g}" opacity=".14"/>',
 "creature":f'<path d="M0 580 Q200 525 400 580 T800 580 T1200 580 V750 H0 Z" fill="{d}"/><path d="M520 575 Q540 430 650 405 Q720 390 715 450 Q712 500 640 505" fill="none" stroke="{d}" stroke-width="34" stroke-linecap="round"/><circle cx="718" cy="445" r="26" fill="{d}"/><circle cx="726" cy="438" r="5" fill="{g}"/><path d="M300 590 Q360 520 430 590 Z" fill="{d}"/>',
 "building":f'<path d="M0 750 V680 H1200 V750 Z" fill="{d}"/><path d="M330 680 V420 L600 300 L870 420 V680 Z" fill="{d}" stroke="{g}" stroke-width="3"/><rect x="560" y="540" width="80" height="140" fill="{g}" opacity=".8"/><rect x="420" y="470" width="56" height="76" fill="{g}" opacity=".55"/><rect x="724" y="470" width="56" height="76" fill="{g}" opacity=".55"/><circle cx="600" cy="440" r="34" fill="none" stroke="{g}" stroke-width="4"/>',
 "flame":f'<path d="M600 200 Q720 380 690 520 Q665 640 600 650 Q535 640 510 520 Q480 380 600 200 Z" fill="{g}" opacity=".9"/><path d="M600 360 Q665 470 645 560 Q630 625 600 630 Q570 625 555 560 Q535 470 600 360 Z" fill="#F5F1E8" opacity=".9"/><path d="M0 750 L320 660 L620 710 L920 650 L1200 750 Z" fill="{d}"/>',
 "ice":f'<path d="M0 750 V640 H1200 V750 Z" fill="{d}"/>'+ "".join(f'<path d="M{x} 660 L{x+60} {y} L{x+125} 660 Z" fill="#DCE9EC" opacity="{o}" stroke="{g}" stroke-width="1.5"/>' for x,y,o in [(180,420,.75),(400,330,.9),(640,450,.7),(860,360,.85)]),
 "desert":f'<circle cx="880" cy="240" r="86" fill="{g}" opacity=".9"/><path d="M0 560 Q300 470 620 560 T1200 540 V750 H0 Z" fill="{d}" opacity=".8"/><path d="M0 650 Q360 570 720 650 T1200 640 V750 H0 Z" fill="{d}"/><path d="M0 560 Q300 470 620 560 T1200 540" fill="none" stroke="{g}" stroke-width="3" opacity=".6"/>',
 "star":f'<path d="M600 190 L645 390 L845 395 L685 515 L740 715 L600 600 L460 715 L515 515 L355 395 L555 390 Z" fill="none" stroke="{g}" stroke-width="5"/><circle cx="600" cy="455" r="150" fill="none" stroke="{g}" stroke-width="2" opacity=".45"/><circle cx="752" cy="455" r="13" fill="{g}"/><path d="M0 750 L340 650 L700 705 L1200 640 V750 Z" fill="{d}"/>',
 "compass":f'<circle cx="600" cy="440" r="205" fill="none" stroke="{g}" stroke-width="5"/><circle cx="600" cy="440" r="160" fill="none" stroke="{g}" stroke-width="2" opacity=".5"/><path d="M600 285 L650 440 L600 595 L550 440 Z" fill="{g}"/><path d="M445 440 L600 400 L755 440 L600 480 Z" fill="#F5F1E8" opacity=".75"/><circle cx="600" cy="440" r="20" fill="{d}" stroke="{g}" stroke-width="4"/>',
 "key":f'<circle cx="470" cy="430" r="130" fill="none" stroke="{g}" stroke-width="26"/><rect x="575" y="415" width="330" height="30" rx="15" fill="{g}"/><rect x="790" y="445" width="30" height="95" fill="{g}"/><rect x="875" y="445" width="30" height="70" fill="{g}"/><path d="M0 750 L360 660 L760 710 L1200 650 V750 Z" fill="{d}"/>',
    }
    return m.get(motif, m["moon"])
def art_svg(seed, motif, title):
    h=int(hashlib.md5(seed.encode()).hexdigest()[:6],16)
    a,b,accent=PALETTES[h%len(PALETTES)]
    clean=title.replace("Illustrated cover art for ","")
    words=clean.split()
    lines=[]; cur=""
    for w in words:
        if len(cur)+len(w)+1>34 and cur:
            lines.append(cur); cur=w
        else:
            cur=(cur+" "+w).strip()
    if cur: lines.append(cur)
    lines=lines[:3]
    if len(lines)==3 and len(" ".join(words))>sum(len(x) for x in lines)+2:
        lines[2]=lines[2].rstrip(".")+"..."
    title_svg="".join(f'<text x="72" y="{596+i*44}" font-family="Georgia, serif" font-size="38" font-weight="bold" fill="#F5F1E8">{esc(line)}</text>' for i,line in enumerate(lines))
    hills="".join(f'<path d="M0 {700-i*46} Q {240+h%160} {640-i*52} 600 {692-i*44} T 1200 {676-i*48} V750 H0 Z" fill="#0B0C0F" opacity="{0.16+i*0.14}"/>' for i in range(3))
    rings="".join(f'<circle cx="{930-(h%180)}" cy="215" r="{86+i*54}" fill="none" stroke="{accent}" stroke-width="1.6" opacity="{0.34-i*0.08}"/>' for i in range(3))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 750" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{b}"/><stop offset="1" stop-color="{a}"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".42" r=".55"><stop offset="0" stop-color="{accent}" stop-opacity=".28"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
<radialGradient id="v" cx=".5" cy=".42" r=".85"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient>
<linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".78"/></linearGradient></defs>
<rect width="1200" height="750" fill="url(#g)"/>{stars(seed,46)}
<circle cx="{180+h%840}" cy="150" r="52" fill="#F5F1E8" opacity=".9"/><circle cx="{205+h%840}" cy="138" r="46" fill="{b}" opacity=".55"/>
{rings}<rect width="1200" height="750" fill="url(#glow)"/>
{motif_svg(motif,accent)}{hills}<rect width="1200" height="750" fill="url(#v)"/>
<rect x="0" y="500" width="1200" height="250" fill="url(#band)"/>
<rect x="72" y="540" width="64" height="4" fill="{accent}"/>
<text x="72" y="532" font-family="Verdana, sans-serif" font-size="17" letter-spacing="4" fill="{accent}">EVIDENCE FIRST INVESTIGATION</text>
{title_svg}
<rect x="26" y="26" width="1148" height="698" fill="none" stroke="{accent}" stroke-width="2" opacity=".35"/></svg>'''
def hero_svg():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" role="img" aria-label="Moonlit mountains, sea and signal rings illustration">
<title>Mysteries and Unexplained Events cover illustration</title>
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1D2A3D"/><stop offset=".6" stop-color="#14161D"/><stop offset="1" stop-color="#0B0C0F"/></linearGradient></defs>
<rect width="1600" height="900" fill="url(#g)"/>{stars("hero",70,1600,900)}
<circle cx="1240" cy="215" r="105" fill="#F5F1E8"/><circle cx="1295" cy="190" r="95" fill="#1D2A3D" opacity=".5"/>
<g fill="none" stroke="#C6A15B"><circle cx="1240" cy="215" r="165" stroke-width="3" opacity=".55"/><circle cx="1240" cy="215" r="240" stroke-width="2" opacity=".3"/><circle cx="1240" cy="215" r="325" stroke-width="2" opacity=".16"/></g>
<path d="M0 900 L260 520 L470 720 L700 430 L980 730 L1180 560 L1600 900 Z" fill="#0B0C0F"/>
<path d="M700 430 L775 545 L700 590 L632 540 Z" fill="#F5F1E8" opacity=".85"/>
<path d="M0 900 V800 Q260 745 520 800 T1040 800 T1600 790 V900 Z" fill="#07080A"/>
<path d="M0 800 Q260 745 520 800 T1040 800 T1600 790" fill="none" stroke="#C6A15B" stroke-width="3" opacity=".65"/>
</svg>'''

# ---------- Layout ----------
def mega_menu(counts):
    items=""
    for slug,name,desc,motif,subs in CATEGORIES:
        items+=f'<a href="/mysteries/{slug}/"><img src="/assets/img/category-{slug}.svg" alt="Illustrated cover art for {esc(name)}" width="104" height="80" loading="lazy"><span><b>{esc(name)}</b><span>{esc(desc)} ({counts[slug]} investigations)</span></span></a>'
    return items
def header(counts):
    mobile_cats="".join(f'<a href="/mysteries/{s}/">{esc(n)}</a>' for s,n,d,m,sub in CATEGORIES)
    return f'''<a class="skip" href="#main">Skip to content</a><div class="progress" data-progress></div>
<header class="site"><div class="wrap nav">
<a class="logo" href="/"><img src="/assets/img/logo.svg" alt="Mysteries and Unexplained Events logo" width="42" height="42"><span>Mysteries &amp; Unexplained<small>Evidence first magazine</small></span></a>
<nav class="main" aria-label="Primary">
<a href="/">Home</a>
<div class="drop"><button type="button" aria-haspopup="true" aria-expanded="false">Mysteries</button>
<div class="mega" role="menu">{mega_menu(counts)}</div></div>
<a href="/mysteries/historical-mysteries/">History</a>
<a href="/mysteries/paranormal-ghost-mysteries/">Paranormal</a>
<a href="/mysteries/ufo-alien-mysteries/">UFO &amp; Space</a>
<a href="/articles/">Unexplained</a>
<a href="/discover/">Discover</a>
</nav>
<a class="icon-btn" href="/search/" aria-label="Search investigations" title="Search">&#128269;</a>
<button class="icon-btn" type="button" data-theme-toggle aria-label="Switch reading mode" title="Dark or light reading">&#9684;</button>
<button class="icon-btn burger" type="button" data-burger aria-label="Open menu" aria-expanded="false">&#9776;</button>
</div></header>
<div class="scrim" data-scrim></div>
<aside class="mobile-menu" data-mobile-menu aria-label="Mobile menu">
<div style="display:flex;justify-content:space-between;align-items:center"><strong class="logo">Menu</strong>
<button class="icon-btn" type="button" data-menu-close aria-label="Close menu">&#10005;</button></div>
<a href="/">Home</a>
<details><summary>Mysteries: all 20 categories</summary>{mobile_cats}</details>
<a href="/mysteries/historical-mysteries/">History</a>
<a href="/mysteries/paranormal-ghost-mysteries/">Paranormal</a>
<a href="/mysteries/ufo-alien-mysteries/">UFO &amp; Space</a>
<a href="/articles/">Unexplained: all investigations</a>
<a href="/discover/">Discover tools</a>
<a href="/search/">Search</a>
<a href="/saved/">My bookmarks</a>
<a href="/about-us/">About us</a>
</aside>'''
def footer():
    return f'''<footer class="site"><div class="wrap">
<div class="foot-grid">
<div><a class="logo" href="/"><img src="/assets/img/logo.svg" alt="Mysteries and Unexplained Events logo" width="42" height="42"><span>Mysteries &amp; Unexplained<small>Evidence first magazine</small></span></a>
<p style="color:var(--muted);margin-top:16px">An investigative magazine separating documented fact from popular theory, across history, science, the oceans and the night sky.</p></div>
<div><h3>Explore</h3><ul>
<li><a href="/mysteries/">All 20 categories</a></li><li><a href="/articles/">All investigations</a></li>
<li><a href="/mysteries/historical-mysteries/">Historical Mysteries</a></li>
<li><a href="/mysteries/ufo-alien-mysteries/">UFO &amp; Alien Mysteries</a></li>
<li><a href="/mysteries/ocean-mysteries/">Ocean Mysteries</a></li></ul></div>
<div><h3>Discover</h3><ul>
<li><a href="/discover/">Timeline and explorers</a></li><li><a href="/search/">Search</a></li>
<li><a href="/saved/">My bookmarks</a></li><li><a href="/authors/">Authors and editorial desk</a></li>
<li><a href="/editorial-policy/">Editorial policy</a></li></ul></div>
<div><h3>Information</h3><ul>
<li><a href="/about-us/">About us</a></li><li><a href="/contact-us/">Contact us</a></li>
<li><a href="/fact-checking-policy/">Fact-checking policy</a></li>
<li><a href="/sources-policy/">Sources policy</a></li>
<li><a href="/privacy-policy/">Privacy policy</a></li></ul></div>
</div>
<div class="foot-bottom"><span>&copy; 2026 {SITE}. Cover artwork is original illustration, not photography.</span>
<span><a href="/terms/">Terms</a> &middot; <a href="/disclaimer/">Disclaimer</a> &middot; <a href="/cookie-policy/">Cookie policy</a></span></div>
</div></footer>
<div class="cookie" data-cookie role="dialog" aria-label="Cookie consent">
<strong>Your privacy choices</strong>
<p style="color:var(--muted);margin:8px 0 0">We store bookmarks, theme and newsletter sign-up locally on your device. Analytics runs only after consent and only when a real analytics ID is connected. No analytics ID is connected yet.</p>
<div class="row"><button class="btn small" type="button" data-cookie-choice="accepted">Accept</button>
<button class="btn small ghost" type="button" data-cookie-choice="declined">Decline</button>
<a class="btn small ghost" href="/cookie-policy/">Cookie policy</a></div></div>
<button class="to-top" type="button" data-to-top aria-label="Back to top">&#8593;</button>
<script src="/assets/app.js" defer></script>'''
def page(title, desc, path, body, counts, schema=None, noindex=False, og_image="/assets/img/hero.svg", og_type="website"):
    robots='<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow">'
    ld=""
    if schema:
        ld='<script type="application/ld+json">'+json.dumps(schema, ensure_ascii=False)+"</script>"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc[:300])}">
{robots}
<link rel="canonical" href="{BASE}{path}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{SITE_PLAIN}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc[:300])}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{BASE}{og_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#101114">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&amp;family=Inter:wght@400;600;700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/styles.css">
{ld}
</head>
<body>
{header(counts)}
<main id="main">
{body}
</main>
{footer()}
</body>
</html>'''
def crumbs(items):
    parts=['<a href="/">Home</a>']
    for label,url in items:
        parts.append(f'<a href="{url}">{esc(label)}</a>' if url else f'<span aria-current="page">{esc(label)}</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">'+" <span aria-hidden=\"true\">/</span> ".join(parts)+"</nav>"
def breadcrumb_schema(items):
    els=[{"@type":"ListItem","position":1,"name":"Home","item":BASE+"/"}]
    for i,(label,url) in enumerate(items,2):
        els.append({"@type":"ListItem","position":i,"name":label,"item":BASE+(url or "")})
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":els}
def card(a, more=False):
    cat=CAT[a["category"]]
    return f'''<article class="card reveal" {'data-more-item' if more else ''}>
<a class="thumb" href="/articles/{a["slug"]}/" aria-label="Read: {esc(a["title"])}"><img src="/assets/img/{a["slug"]}.svg" alt="Illustrated cover art for {esc(a["title"])}" loading="lazy" width="640" height="400"></a>
<div class="pad"><div><span class="chip">{esc(cat["name"])}</span> <span class="chip trust">{esc(a["trust_label"])}</span></div>
<h3><a href="/articles/{a["slug"]}/">{esc(a["title"])}</a></h3><p>{esc(a["dek"])}</p>
<div class="foot"><span class="meta">{pub_h(a)} &middot; {reading(a)} min read &middot; {esc(a["era_label"])}</span>
<a class="read-link" href="/articles/{a["slug"]}/">Read investigation</a></div></div></article>'''
def list_row(a, rank=None):
    num=f'<div class="rank-num" aria-hidden="true">{rank}</div>' if rank else ""
    return f'''<div class="list-row reveal">{num}
<a href="/articles/{a["slug"]}/" aria-label="Read: {esc(a["title"])}"><img src="/assets/img/{a["slug"]}.svg" alt="Illustrated cover art for {esc(a["title"])}" loading="lazy" width="220" height="156"></a>
<div><span class="chip">{esc(CAT[a["category"]]["name"])}</span> <span class="chip trust">{esc(a["trust_label"])}</span>
<h3><a href="/articles/{a["slug"]}/">{esc(a["title"])}</a></h3><p>{esc(a["dek"])}</p>
<p class="meta" style="margin-top:6px">{esc(a["country"])} &middot; {esc(a["era_label"])} &middot; {reading(a)} min read</p></div></div>'''
def newsletter_block():
    return '''<section><div class="wrap"><div class="newsletter reveal">
<div class="kicker">The unexplained, weekly</div>
<h2>Discover What Remains Unexplained.</h2>
<p>One careful investigation at a time: documented facts first, popular theories labelled, and no claim stronger than its evidence.</p>
<form class="news-form" data-newsletter novalidate>
<label class="sr-only" for="news-email">Email address</label>
<input id="news-email" type="email" name="email" placeholder="Your email address" autocomplete="email" required>
<button class="btn" type="submit">Subscribe</button>
</form>
<p class="form-msg" data-news-msg role="status" aria-live="polite"></p>
<p class="privacy-note">Privacy: sign-up is stored locally on this device only until a real email provider is connected. No messages are sent yet, and your address is never sold. See our <a href="/privacy-policy/" style="color:var(--gold)">privacy policy</a>.</p>
</div></div></section>'''
def ad_slot(label="Advertisement space reserved"):
    return f'<div class="ad-slot" role="complementary" aria-label="Advertisement">{label}. No advertisement is shown here yet.</div>'

# ---------- Homepage ----------
def by_slug(arts, slugs):
    m={a["slug"]:a for a in arts}
    return [m[s] for s in slugs if s in m]
def in_cat(arts, slug):
    return [a for a in arts if a["category"]==slug or slug in a.get("secondary",[])]
def homepage(arts, counts):
    featured=by_slug(arts,["dyatlov-pass","voynich-manuscript","antikythera-mechanism","wow-signal"])
    hero_feat=by_slug(arts,["bermuda-triangle"])[0]
    latest=latest_sort(arts)[:12]
    popular=by_slug(arts,["bermuda-triangle","roanoke-colony","area-51","loch-ness-monster","db-cooper"])
    history=in_cat(arts,"historical-mysteries")[:4]
    paranormal=in_cat(arts,"paranormal-ghost-mysteries")[:3]
    ufo=in_cat(arts,"ufo-alien-mysteries")[:3]
    research=latest_sort(arts)[:5]
    picks=by_slug(arts,["sailing-stones-death-valley","gobekli-tepe","taman-shud-case","blood-falls-antarctica"])
    countries=sorted(set(a["country"] for a in arts))
    total_words=sum(words(a) for a in arts)
    ticker="".join(f'<span><b>{esc(CAT[s]["name"])}</b> {counts[s]} investigations</span>' for s,_,_,_,_ in CATEGORIES)
    cat_cards=""
    for slug,name,desc,motif,subs in CATEGORIES:
        cat_cards+=f'''<a class="cat-card reveal" href="/mysteries/{slug}/" aria-label="Explore {esc(name)}">
<img src="/assets/img/category-{slug}.svg" alt="Illustrated cover art for {esc(name)}" loading="lazy" width="640" height="400">
<span class="pad"><h3>{esc(name)}</h3><p>{esc(desc)}</p><span class="count">{counts[slug]} investigations &middot; Explore</span></span></a>'''
    body=f'''
<section class="hero">
<img class="hero-img" src="/assets/img/hero.svg" alt="Illustration of moonlit mountains, sea and signal rings" width="1600" height="900" fetchpriority="high">
<div class="wrap hero-inner">
<div>
<div class="kicker">Premium investigative magazine</div>
<h1>Some Mysteries Have No Easy Answers.</h1>
<p class="lede">We investigate unsolved history, disappearances, strange phenomena, ancient technology and the deep ocean, separating documented fact from popular theory in every story.</p>
<div class="hero-ctas"><a class="btn" href="/mysteries/">Explore Mysteries</a>
<a class="btn ghost" href="/articles/">Discover Latest Stories</a></div>
<div class="stats">
<div class="stat"><b data-count="{len(arts)}">0</b><span>Investigations</span></div>
<div class="stat"><b data-count="20">0</b><span>Category hubs</span></div>
<div class="stat"><b data-count="{len(countries)}">0</b><span>Countries covered</span></div>
<div class="stat"><b data-count="{total_words//1000}">0</b><span>Thousand words</span></div>
</div></div>
<article class="hero-card reveal">
<a href="/articles/{hero_feat["slug"]}/"><img src="/assets/img/{hero_feat["slug"]}.svg" alt="Illustrated cover art for {esc(hero_feat["title"])}" width="640" height="400"></a>
<div class="pad"><span class="chip">Featured investigation</span>
<h3 style="margin-top:12px"><a href="/articles/{hero_feat["slug"]}/">{esc(hero_feat["title"])}</a></h3>
<p>{esc(hero_feat["dek"])}</p>
<p class="meta">{reading(hero_feat)} min read &middot; {esc(hero_feat["trust_label"])}</p></div></article>
</div></section>
<div class="ticker" aria-hidden="true"><div class="ticker-track">{ticker}{ticker}</div></div>

<section><div class="wrap">
<div class="sec-head"><div><div class="kicker">Start here</div><h2>Featured Investigations</h2></div>
<p>Four cases that show our method: records first, explanations weighed, speculation labelled.</p></div>
<div class="feat-grid">{"".join(card(a) for a in featured)}</div>
</div></section>

<section class="spotlight"><div class="wrap">
<div class="sec-head"><div><div class="kicker">20 hubs, no empty shelves</div><h2>Explore the Categories</h2></div>
<p>Every hub contains original investigations with real counts, from ancient technology to modern airspace reports.</p></div>
<div class="cat-grid">{cat_cards}</div>
</div></section>

<section><div class="wrap">
<div class="sec-head"><div><div class="kicker">Fresh from the desk</div><h2>Latest Mysteries</h2></div>
<p>Newest published investigations first, with evidence labels on every card.</p></div>
<div class="grid g3" id="latest-grid">{"".join(card(a,more=True) for a in latest)}</div>
<p style="text-align:center;margin-top:28px"><button class="btn ghost" type="button" data-load-more="latest-grid" data-step="6">Load more stories</button></p>
<div style="margin-top:36px">{ad_slot()}</div>
</div></section>

<section class="spotlight"><div class="wrap">
<div class="grid g2" style="align-items:start">
<div><div class="kicker">Editorial selection</div><h2>Most Popular</h2>
<p class="lede" style="font-size:1rem">Chosen by our editors for enduring reader interest. We publish no invented view counts.</p>
{"".join(list_row(a,rank=i+1) for i,a in enumerate(popular))}</div>
<div><div class="kicker">From the archives</div><h2>Historical Mysteries Spotlight</h2>
<p class="lede" style="font-size:1rem">Cases where the surviving record is the real puzzle.</p>
{"".join(list_row(a) for a in history)}</div>
</div></div></section>

<section><div class="wrap" data-country-explorer>
<div class="sec-head"><div><div class="kicker">Location explorer</div><h2>Unexplained Events Around the World</h2></div>
<p>Browse investigations by documented location. Counts are real, from the published library.</p></div>
<div class="country-chips" data-country-chips></div>
<div data-country-results style="margin-top:14px"></div>
</div></section>

<section class="spotlight"><div class="wrap">
<div class="sec-head"><div><div class="kicker">Claims, checked</div><h2>Paranormal &amp; Unusual Phenomena</h2></div>
<p>Personal accounts are reported as accounts. Verified evidence is labelled separately, always.</p></div>
<div class="grid g3">{"".join(card(a) for a in paranormal)}</div>
<p style="margin-top:22px"><a class="btn ghost small" href="/mysteries/paranormal-ghost-mysteries/">All paranormal investigations</a></p>
</div></section>

<section><div class="wrap">
<div class="sec-head"><div><div class="kicker">Sensors and signals</div><h2>UFO &amp; Space Discoveries</h2></div>
<p>What pilots, telescopes and official reviews actually recorded.</p></div>
<div class="grid g3">{"".join(card(a) for a in ufo)}</div>
<p style="margin-top:22px"><a class="btn ghost small" href="/mysteries/ufo-alien-mysteries/">All UFO and space investigations</a></p>
</div></section>

<section class="spotlight"><div class="wrap">
<div class="grid g2" style="align-items:start">
<div><div class="kicker">Updated research</div><h2>Latest Research &amp; Discoveries</h2>
<p class="meta">Newest investigations, published {pub_h(research[0]) if research else PUB_H}</p>
{"".join(list_row(a) for a in research)}</div>
<div><div class="kicker">Hand picked</div><h2>Editorial Picks</h2>
<p class="lede" style="font-size:1rem">Stories where a good explanation turned out stranger than the legend.</p>
<div class="grid g2">{"".join(card(a) for a in picks)}</div></div>
</div></div></section>
{newsletter_block()}'''
    schema={"@context":"https://schema.org","@graph":[
      {"@type":"Organization","name":SITE_PLAIN,"url":BASE+"/","logo":BASE+"/assets/img/logo.svg"},
      {"@type":"WebSite","name":SITE_PLAIN,"url":BASE+"/",
       "potentialAction":{"@type":"SearchAction","target":BASE+"/search/?q={query}","query-input":"required name=query"}}]}
    return page("Mysteries & Unexplained Events | Evidence-First Investigative Magazine",
      "Investigations into unsolved history, disappearances, paranormal claims, UFO reports, ancient technology, ocean mysteries and unexplained science. Documented fact separated from popular theory.",
      "/", body, counts, schema=schema)

# ---------- Hubs ----------
def hub_page(slug, arts, counts):
    cat=CAT[slug]; mine=in_cat(arts,slug)
    primary=[a for a in arts if a["category"]==slug]
    featured=latest_sort(mine)[:1]; latest=latest_sort(mine)[:6]
    popular=mine[1:4] if len(mine)>1 else mine
    related=[c for c in CATEGORIES if c[0]!=slug][:4]
    faqs=[(f"What does the {cat['name']} hub cover?", cat["desc"]+" Every investigation labels documented fact, historical record, scientific explanation, unverified report, popular theory and what is still unexplained."),
          (f"How many investigations are in {cat['name']}?", f"There are {counts[slug]} published investigations linked to this hub, including cross-listed stories whose primary home is a related category."),
          ("How are claims checked here?", "We compare records, investigations and leading explanations, state established explanations honestly, and never present speculation as fact. See our fact-checking policy.")]
    body=f'''<div class="wrap">{crumbs([("Mysteries","/mysteries/"),(cat["name"],None)])}
<div class="hub-hero"><div>
<div class="kicker">Category hub &middot; {counts[slug]} investigations</div>
<h1>{esc(cat["name"])}</h1><p class="lede">{esc(cat["desc"])}</p>
<p>Each investigation in this hub follows the same discipline: background, what happened, the evidence, how it was investigated, leading explanations weighed fairly, and an honest account of what remains unexplained. Trust labels on every card tell you how strong the record is before you read a word.</p>
<div class="subtopics">{"".join(f"<span>{esc(s)}</span>" for s in cat["subtopics"])}</div>
<p><a class="btn small" href="/articles/">Browse all investigations</a> <a class="btn small ghost" href="/search/?category={slug}">Search this hub</a></p>
</div>
<img src="/assets/img/category-{slug}.svg" alt="Illustrated cover art for {esc(cat["name"])}" width="900" height="560">
</div>
<section style="padding-top:26px"><div class="sec-head"><div><div class="kicker">Featured</div><h2>Start With This Investigation</h2></div></div>
<div class="grid g2">{"".join(card(a) for a in featured)}{"".join(card(a) for a in popular[:1])}</div></section>
<section style="padding-top:6px"><div class="sec-head"><div><div class="kicker">In this hub</div><h2>Latest in {esc(cat["name"])}</h2></div>
<p>{len(primary)} primary investigations, {counts[slug]} including cross-listed stories.</p></div>
<div class="grid g3" id="hub-grid">{"".join(card(a,more=True) for a in mine)}</div>
<p style="text-align:center;margin-top:26px"><button class="btn ghost" type="button" data-load-more="hub-grid" data-step="6">Load more</button></p>
<div style="margin-top:32px">{ad_slot()}</div></section>
<section style="padding-top:6px"><div class="grid g2" style="align-items:start">
<div><div class="kicker">Editorial selection</div><h2>Popular in This Hub</h2>
{"".join(list_row(a) for a in popular)}</div>
<div class="faq"><div class="kicker">Questions</div><h2>Hub FAQ</h2>
{"".join(f'<details><summary><span>{esc(q)}</span><span class="faq-icon" aria-hidden="true"></span></summary><p>{esc(a)}</p></details>' for q,a in faqs)}
<h3 style="margin-top:26px">Related hubs</h3>
<p>{" &middot; ".join(f'<a href="/mysteries/{s}/" style="color:var(--gold)">{esc(n)}</a>' for s,n,d,m,sub in related)}</p>
</div></div></section></div>
{newsletter_block()}'''
    schema={"@context":"https://schema.org","@graph":[breadcrumb_schema([("Mysteries","/mysteries/"),(cat["name"],f"/mysteries/{slug}/")]),
      {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]}]}
    return page(f"{cat['name']} | {SITE_PLAIN}", cat["desc"]+f" {counts[slug]} evidence-first investigations with trust labels, timelines and FAQs.",
      f"/mysteries/{slug}/", body, counts, schema=schema, og_image=f"/assets/img/category-{slug}.svg")
def mysteries_index(arts, counts):
    cards=""
    for slug,name,desc,motif,subs in CATEGORIES:
        cards+=f'''<a class="cat-card reveal" href="/mysteries/{slug}/" aria-label="Explore {esc(name)}">
<img src="/assets/img/category-{slug}.svg" alt="Illustrated cover art for {esc(name)}" loading="lazy" width="640" height="400">
<span class="pad"><h3>{esc(name)}</h3><p>{esc(desc)}</p><span class="count">{counts[slug]} investigations &middot; Explore</span></span></a>'''
    body=f'''<div class="wrap page-head">{crumbs([("Mysteries",None)])}
<div class="kicker">All categories</div><h1>Explore 20 Mystery Hubs</h1>
<p class="lede">From lost colonies to modern airspace reports, every hub holds original, evidence-first investigations. No empty shelves, no invented statistics.</p></div>
<section><div class="wrap"><div class="cat-grid">{cards}</div></div></section>
{newsletter_block()}'''
    return page(f"All Mystery Categories | {SITE_PLAIN}",
      "Browse 20 evidence-first mystery hubs: historical mysteries, disappearances, paranormal claims, UFO reports, ancient technology, ocean mysteries and more.",
      "/mysteries/", body, counts, schema=breadcrumb_schema([("Mysteries","/mysteries/")]))

# ---------- Article ----------
def article_page(a, arts, counts):
    cat=CAT[a["category"]]
    idx=arts.index(a)
    prev_a=arts[idx-1] if idx>0 else None
    next_a=arts[idx+1] if idx<len(arts)-1 else None
    related=[x for x in arts if x["slug"]!=a["slug"] and (x["category"]==a["category"] or a["category"] in x.get("secondary",[]) or x["category"] in a.get("secondary",[]))][:3]
    if len(related)<3:
        related+= [x for x in arts if x not in related and x["slug"]!=a["slug"]][:3-len(related)]
    _h=int(hashlib.md5(a["slug"].encode()).hexdigest()[:6],16)
    _short=a["title"].split(":")[0].strip()
    _place=a.get("country","")
    _era=a.get("era_label","")
    _bg=[f"Setting the scene: {_place}, {_era}",f"The world behind {_short}","Background: place, period and people",f"Before the mystery: {_place} in context"][_h%4]
    _wh=[f"What the record says happened","The events, in order",f"{_short}: what happened",f"Reconstructing the {_era} events"][(_h//4)%4]
    _ev=["Evidence, labelled by strength","What is documented, and how firmly","The evidence file","Facts first: the documented record"][(_h//16)%4]
    _ex=["Leading explanations, weighed","Theories against the evidence","How investigators explain it","Explanations and their weak points"][(_h//64)%4]
    _tl=[f"Timeline: {_short}","Key dates in the record","Chronology of the case","From first report to today"][(_h//256)%4]
    _rm=["What remains unexplained","The open questions","What nobody has settled yet","Still unanswered"][(_h//1024)%4]
    _cc=["Our conclusion","The bottom line","Verdict on the evidence","Where the record leaves us"][(_h//4096)%4]
    _heads={"background":_bg,"what-happened":_wh,"evidence":_ev,"explanations":_ex,"timeline":_tl,"remains":_rm,"conclusion":_cc,"faqs":"Frequently Asked Questions","references":"References and Further Reading"}
    _order=["background","what-happened","evidence","explanations","timeline","remains","conclusion","faqs","references"]
    if _h%3==0:
        _order=["background","what-happened","timeline","evidence","explanations","remains","conclusion","faqs","references"]
    elif _h%3==1:
        _order=["what-happened","background","evidence","timeline","explanations","remains","conclusion","faqs","references"]
    toc=[(i,_heads[i]) for i in _order]
    evidence="".join(f'<li><span class="chip trust">{esc(e["label"])}</span> {esc(e["text"])}</li>' for e in a["evidence"])
    tbl=a.get("table")
    table_html=""
    if tbl:
        head="".join(f'<th scope="col">{esc(h)}</th>' for h in tbl["headers"])
        rows="".join("<tr>"+"".join((f'<th scope="row">{esc(c)}</th>' if j==0 else f"<td>{esc(c)}</td>") for j,c in enumerate(r))+"</tr>" for r in tbl["rows"])
        table_html=f'<div class="table-wrap"><table><caption>{esc(tbl["caption"])}</caption><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
    _labels={}
    for e in a["evidence"]:
        _labels[e["label"]]=_labels.get(e["label"],0)+1
    _glance=[("Category",cat["name"]),("Locality",a.get("country","")),("Era",a.get("era_label","")),("Trust label",a.get("trust_label","")),("Published",pub_h(a))]
    _grow="".join(f'<tr><th scope="row">{esc(k)}</th><td>{esc(v)}</td></tr>' for k,v in _glance if v)
    _erow="".join(f'<tr><th scope="row">{esc(k)}</th><td>{v} point{"s" if v!=1 else ""}</td></tr>' for k,v in sorted(_labels.items()))
    table_html+=f'<div class="table-wrap"><table><caption>{esc(_short)} at a glance</caption><thead><tr><th scope="col">Detail</th><th scope="col">Record</th></tr></thead><tbody>{_grow}</tbody></table></div>'
    table_html+=f'<div class="table-wrap"><table><caption>Evidence in this investigation, by trust label</caption><thead><tr><th scope="col">Trust label</th><th scope="col">Count</th></tr></thead><tbody>{_erow}</tbody></table></div><p>Trust labels show how firm each point is. Documented facts and historical records carry more weight than unverified reports or popular theories.</p>'
    explains="".join(f'<div class="explain" id="{heading_id(e["title"])}"><h3>{esc(e["title"])}</h3><p>{esc(e["text"])}</p><p class="verdict">Our assessment: {esc(e["assessment"])}</p></div>' for e in a["explanations"])
    timeline="".join(f'<div><b>{esc(t["when"])}</b><p>{esc(t["what"])}</p></div>' for t in a["timeline"])
    faqs="".join(f'<details><summary><span>{esc(f["q"])}</span><span class="faq-icon" aria-hidden="true"></span></summary><p>{esc(f["a"])}</p></details>' for f in a["faqs"])
    refs="".join((f'<li><a href="{esc(r["url"])}" rel="noopener" target="_blank" style="color:var(--gold)">{esc(r["name"])}</a></li>' if isinstance(r,dict) else f"<li>{esc(r)}</li>") for r in a["references"])
    tags=" ".join(f'<a class="chip trust" href="/search/?q={quote_plus(t)}">{esc(t)}</a>' for t in a["tags"])
    toc_items=""
    for i,t in toc:
        toc_items+=f'<li><a href="#{i}">{esc(t)}</a>'
        if i=="explanations" and a["explanations"]:
            toc_items+="<ul>"+"".join(f'<li><a href="#{heading_id(e["title"])}">{esc(e["title"])}</a></li>' for e in a["explanations"])+"</ul>"
        toc_items+="</li>"
    _sec={
      "background":f'<h2 id="background">{esc(_heads["background"])}</h2>{paras(a["background"])}',
      "what-happened":f'<h2 id="what-happened">{esc(_heads["what-happened"])}</h2>{paras(a["what_happened"])}',
      "evidence":f'<h2 id="evidence">{esc(_heads["evidence"])}</h2><p>Each point below carries a trust label, so you can see exactly how strong the record is.</p><div class="evidence-box"><ul>{evidence}</ul></div>{table_html}',
      "explanations":f'<h2 id="explanations">{esc(_heads["explanations"])}</h2><p>Explanations are weighed fairly, including established scientific and historical accounts where they exist.</p><div class="explain-grid">{explains}</div>',
      "timeline":f'<h2 id="timeline">{esc(_heads["timeline"])}</h2><div class="timeline">{timeline}</div>',
      "remains":f'<h2 id="remains">{esc(_heads["remains"])}</h2>{paras(a["remains"])}',
      "conclusion":f'<h2 id="conclusion">{esc(_heads["conclusion"])}</h2>{paras(a["conclusion"])}',
    }
    _sections_html="".join(_sec[i] for i in _order if i in _sec)
    pn=""
    if prev_a: pn+=f'<a href="/articles/{prev_a["slug"]}/"><small>Previous investigation</small><h3>{esc(prev_a["title"])}</h3></a>'
    if next_a: pn+=f'<a href="/articles/{next_a["slug"]}/"><small>Next investigation</small><h3>{esc(next_a["title"])}</h3></a>'
    body=f'''<div class="wrap">{crumbs([("Mysteries","/mysteries/"),(cat["name"],f"/mysteries/{cat['slug']}/"),(a["title"],None)])}
<div class="article-head">
<div><span class="chip">{esc(cat["name"])}</span> <span class="chip trust">{esc(a["trust_label"])}</span></div>
<h1 style="margin-top:16px">{esc(a["title"])}</h1>
<p class="lede">{esc(a["dek"])}</p>
<p class="meta"><span>By <a href="/authors/" style="color:var(--gold)">Mysteries Editorial Desk</a></span>
<span>Published {pub_h(a)}</span><span>Updated {upd_h(a)}</span><span>{reading(a)} min read</span>
<span>{esc(a["country"])} &middot; {esc(a["era_label"])}</span></p>
<div class="article-tools">
<button type="button" data-bookmark="{a["slug"]}" aria-pressed="false">Bookmark</button>
<button type="button" data-share>Share</button>
<button type="button" data-copy-link>Copy link</button>
<a class="chip trust" href="/discover/" style="align-self:center">Evidence vs theory tool</a>
</div>
<figure class="featured-img"><img src="/assets/img/{a["slug"]}.svg" alt="Illustrated cover art for {esc(a["title"])}" width="1200" height="570" loading="eager" fetchpriority="high">
<figcaption>Cover illustration: original artwork created for {SITE} by the Mysteries Editorial Desk, in gold on dark tones. Not a photograph of the event. Trust label: {esc(a["trust_label"])}.</figcaption></figure>
<nav aria-label="Table of Contents"><details class="toc-dropdown">
<summary><span>Table of Contents</span><span class="toc-arrow" aria-hidden="true">&#9662;</span></summary>
<ol>{toc_items}</ol></details></nav>
</div>
<div class="article-layout">
<article class="article-body">
<p class="intro">{esc(a["intro"])}</p>
{ad_slot()}
{_sections_html}
<div class="feedback" data-feedback="{a["slug"]}"><strong>Was this investigation helpful?</strong>
<button type="button" data-value="helpful">Helpful</button>
<button type="button" data-value="not-helpful">Not helpful</button>
<span class="meta" data-feedback-note></span></div>
<p>{tags}</p>
<h2 id="faqs">Frequently Asked Questions</h2><div class="faq">{faqs}</div>
<h2 id="references">References and Further Reading</h2>
<p class="refs">Institutions and publications consulted for this investigation, linked where a verified source page exists. We never invent links or quotations, per our <a href="/sources-policy/" style="color:var(--gold)">sources policy</a>.</p>
<ul class="refs">{refs}</ul>
<div class="author-box"><img src="/assets/img/logo.svg" alt="Mysteries and Unexplained Events logo" width="64" height="64">
<div><h3>About the author</h3>
<p style="color:var(--muted)">Written and reviewed by the Mysteries Editorial Desk, our evidence-first research team. We label speculation, correct errors openly, and never present a popular theory as a documented fact. <a href="/authors/" style="color:var(--gold)">Meet the desk</a> &middot; <a href="/fact-checking-policy/" style="color:var(--gold)">How we fact-check</a></p></div></div>
<div class="prev-next">{pn}</div>
{ad_slot()}
</article>
<aside><div class="toc-side">{ad_slot("Sidebar advertisement space")}</div></aside>
</div>
<section style="padding-top:20px"><div class="sec-head"><div><div class="kicker">Keep investigating</div><h2>Related Investigations</h2></div></div>
<div class="grid g3">{"".join(card(x) for x in related)}</div></section>
</div>
{newsletter_block()}'''
    schema={"@context":"https://schema.org","@graph":[
      breadcrumb_schema([("Mysteries","/mysteries/"),(cat["name"],f"/mysteries/{cat['slug']}/"),(a["title"],f"/articles/{a['slug']}/")]),
      {"@type":"Article","headline":a["title"],"description":a["dek"],
       "image":{"@type":"ImageObject","url":BASE+f"/assets/img/{a['slug']}.svg","caption":"Original cover illustration, not a photograph."},
       "author":{"@type":"Organization","name":"Mysteries Editorial Desk","url":BASE+"/authors/"},
       "publisher":{"@type":"Organization","name":SITE_PLAIN,"logo":{"@type":"ImageObject","url":BASE+"/assets/img/logo.svg"}},
       "datePublished":pub_of(a),"dateModified":upd_of(a),"mainEntityOfPage":BASE+f"/articles/{a['slug']}/",
       "articleSection":cat["name"],"keywords":", ".join(a["tags"])},
      {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":f["q"],"acceptedAnswer":{"@type":"Answer","text":f["a"]}} for f in a["faqs"]]}]}
    title_tag = a["title"] if len(a["title"]) > 30 else f"{a['title']} | {SITE_PLAIN}"
    return page(title_tag, a["dek"], f"/articles/{a['slug']}/", body, counts,
                schema=schema, og_image=f"/assets/img/{a['slug']}.svg", og_type="article")
def articles_index(arts, counts):
    cat_opts='<option value="">All categories</option>'+"".join(f'<option value="{s}">{esc(n)}</option>' for s,n,d,m,sub in CATEGORIES)
    trust_opts='<option value="">All trust labels</option>'+"".join(f'<option>{t}</option>' for t in
      ["Documented Fact","Historical Record","Scientific Explanation","Unverified Report","Popular Theory","Still Unexplained"])
    body=f'''<div class="wrap page-head">{crumbs([("Investigations",None)])}
<div class="kicker">The full library</div><h1>All Investigations</h1>
<p class="lede">{len(arts)} original investigations across 20 hubs. Filter by category or trust label, or search titles, topics and tags.</p></div>
<section><div class="wrap" data-article-filter>
<div class="searchbar">
<label class="sr-only" for="f-q">Filter investigations</label>
<input id="f-q" type="search" data-filter-input placeholder="Filter by keyword, place or tag">
<label class="sr-only" for="f-cat">Category</label><select id="f-cat" data-filter-category>{cat_opts}</select>
<label class="sr-only" for="f-trust">Trust label</label><select id="f-trust" data-filter-trust>{trust_opts}</select>
</div>
<p class="meta" data-filter-status role="status"></p>
<div class="grid g3" data-filter-grid style="margin-top:18px">{"".join(card(a) for a in latest_sort(arts)[:9])}</div>
</div></section>
{newsletter_block()}'''
    return page(f"All Investigations | {SITE_PLAIN}",
      f"Browse {len(arts)} evidence-first investigations into mysteries and unexplained events, filterable by category and trust label.",
      "/articles/", body, counts, schema=breadcrumb_schema([("Investigations","/articles/")]))

# ---------- Info / legal / tools pages ----------
INFO = {
"about-us":("About Us","Who we are, what we publish, and how we separate documented fact from popular theory.",
"""<p>Mysteries &amp; Unexplained Events is a premium investigative magazine covering unsolved history, disappearances, paranormal claims, UFO reports, ancient technology, ocean mysteries, codes, creatures and unexplained science.</p>
<h2>Our promise</h2><p>Some mysteries have no easy answers, and we refuse to invent easy ones. Every investigation separates documented facts from historical records, scientific explanations, unverified reports and popular theories, and states plainly what remains unexplained.</p>
<h2>What we do not do</h2><ul><li>We do not present speculation, conspiracy claims or paranormal beliefs as established fact.</li>
<li>We do not fabricate statistics, quotations, sources, reviews or view counts.</li>
<li>We do not use gore or cheap horror framing, especially where real people died or disappeared.</li>
<li>Our cover images are original illustrations, labelled as artwork, never passed off as photographs of events.</li></ul>
<h2>How the site is organised</h2><p>Twenty category hubs hold the library, each investigation lives at one stable address, and cross-listed stories appear in related hubs without duplicate pages. Start at <a href="/mysteries/">all categories</a> or use <a href="/discover/">discovery tools</a> to explore by timeline, location and evidence.</p>"""),
"contact-us":("Contact Us","How to reach the editorial desk with corrections, tips and source suggestions.",
"""<p>Corrections make this magazine better. If you spot an error, hold a primary source we should see, or want to suggest an investigation, we want to hear from you.</p>
<div class="notice"><strong>Contact form status:</strong> email delivery is not connected yet, so this page does not pretend to send messages. The form below saves your note locally on this device only. A monitored editorial inbox will be published here once it is genuinely connected. We do not publish personal email addresses.</div>
<form data-newsletter novalidate>
<p><label for="c-name"><strong>Your name</strong></label><br><input id="c-name" name="name" type="text" style="width:100%;padding:.8rem;border-radius:10px;border:1px solid var(--border);background:var(--card);color:var(--text)"></p>
<p><label for="c-email"><strong>Your email</strong></label><br><input id="c-email" name="email" type="email" required style="width:100%;padding:.8rem;border-radius:10px;border:1px solid var(--border);background:var(--card);color:var(--text)"></p>
<p><label for="c-msg"><strong>Message</strong></label><br><textarea id="c-msg" name="message" rows="5" style="width:100%;padding:.8rem;border-radius:10px;border:1px solid var(--border);background:var(--card);color:var(--text)"></textarea></p>
<button class="btn" type="submit">Save note on this device</button>
<p class="form-msg" data-news-msg role="status" aria-live="polite"></p></form>
<h2>Corrections</h2><p>Please include the article title, the claim you believe is wrong, and the source that shows it. Verified corrections are applied to the article and reflected in its updated date.</p>"""),
"editorial-policy":("Editorial Policy","Our standards for accuracy, fairness, labelling and respectful coverage.",
"""<h2>Accuracy first</h2><p>Investigations are built from records, investigations and reputable reporting. Established explanations are stated as established, even when a legend is more exciting.</p>
<h2>Trust labels</h2><ul><li><strong>Documented Fact:</strong> supported by records or direct measurement.</li>
<li><strong>Historical Record:</strong> attested in period sources, with the limits that implies.</li>
<li><strong>Scientific Explanation:</strong> supported by tested research.</li>
<li><strong>Unverified Report:</strong> claimed by witnesses or sources, not independently confirmed.</li>
<li><strong>Popular Theory:</strong> widely repeated, weakly supported.</li>
<li><strong>Still Unexplained:</strong> the honest residue after evidence is weighed.</li></ul>
<h2>Fairness and respect</h2><p>Alternative explanations get a fair hearing and a clear assessment. Deaths and disappearances are covered respectfully, without gore, speculation about named living people, or conspiracy claims presented as fact.</p>
<h2>Corrections</h2><p>Errors are corrected in place, the updated date changes, and significant corrections are noted in the article.</p>"""),
"fact-checking-policy":("Fact-Checking Policy","How claims are verified before publication and corrected afterwards.",
"""<h2>Before publication</h2><ul><li>Key claims are checked against primary records, official investigations or peer reviewed research where available.</li>
<li>Dates, names and places are cross-checked across at least two reputable sources.</li>
<li>Statistics and quotations are used only when traceable. If we cannot trace it, we do not print it.</li>
<li>Speculation is labelled with a trust label, never blended into factual narrative.</li></ul>
<h2>After publication</h2><p>Reader corrections with sources are reviewed, applied where verified, and the article updated date is changed. Outdated investigations are revised when new evidence, such as a solved cipher or a located wreck, changes the picture.</p>
<h2>What we will not do</h2><p>We do not invent sources, ratings, reviews, author credentials or audience numbers, and we do not present AI generated or illustrative imagery as documentary photography.</p>"""),
"authors":("Authors and Editorial Desk","Who writes and reviews investigations at Mysteries and Unexplained Events.",
"""<p>Investigations are written and reviewed by the <strong>Mysteries Editorial Desk</strong>, our in-house research team. We publish under the desk byline rather than inventing individual author personas or credentials.</p>
<h2>How the desk works</h2><ul><li>Researchers assemble records, investigations and leading explanations for each case.</li>
<li>Editors assign trust labels and check that speculation is never stated as fact.</li>
<li>Every article lists the institutions and publications consulted.</li></ul>
<h2>Accountability</h2><p>The desk owns corrections. See our <a href="/editorial-policy/">editorial policy</a>, <a href="/fact-checking-policy/">fact-checking policy</a> and <a href="/contact-us/">contact page</a> to challenge anything we publish.</p>"""),
"sources-policy":("Sources Policy","How we choose, cite and label sources.",
"""<h2>Source hierarchy</h2><ol><li>Primary records: official investigations, court and inquest records, archival documents, direct measurements.</li>
<li>Peer reviewed research and museum or university publications.</li>
<li>Reputable reference works and established news organisations.</li>
<li>Witness accounts and popular retellings, always labelled as unverified reports or popular theory.</li></ol>
<h2>Citation practice</h2><p>Each investigation names the institutions and publications consulted. We do not invent article titles, quotations or links. Where a claim rests on a single weak source, the trust label says so.</p>
<h2>Images</h2><p>Cover art is original illustration created for this magazine and captioned as artwork. We do not pass illustrations off as photographs, and we respect image licensing for any future photography.</p>"""),
"privacy-policy":("Privacy Policy","What data this site stores, where, and your choices.",
"""<h2>What we store today</h2><p>This site currently stores preferences only on your own device, using browser local storage: theme choice, bookmarks, article feedback, recent searches, cookie choice, and newsletter or contact notes you choose to save locally. That data does not leave your device.</p>
<h2>Analytics and advertising</h2><p>No analytics or advertising account is connected yet, so no analytics cookies are set. If analytics is added later, it will run only after consent and this policy will name the provider. Reserved advertisement spaces currently show no advertisements.</p>
<h2>Newsletter</h2><p>Email delivery is not connected. Addresses entered in newsletter forms are stored locally on your device only and are not transmitted, sold or shared.</p>
<h2>Your choices</h2><p>You can clear local storage in your browser at any time to remove bookmarks, preferences and saved notes. Cookie choices can be changed by clearing site data and revisiting.</p>
<h2>Changes</h2><p>When server accounts, a real newsletter provider or analytics are connected, this policy will be updated before those features collect data.</p>"""),
"terms":("Terms of Use","The terms governing use of this magazine.",
"""<h2>Content</h2><p>Articles are original editorial content provided for information and education. Cover illustrations are original artwork. You may link to our pages and quote brief excerpts with attribution.</p>
<h2>Accuracy</h2><p>We work to the standards in our editorial and fact-checking policies, but historical and scientific understanding changes. Content is provided without warranty that every detail is complete or current.</p>
<h2>Acceptable use</h2><p>Do not scrape the site in ways that degrade service, misrepresent our content, or present our labelled speculation as our factual claim.</p>
<h2>External references</h2><p>We name institutions and publications for further reading. Their content is their own, and naming them does not imply endorsement.</p>"""),
"disclaimer":("Disclaimer","Important limits on the information published here.",
"""<p>This magazine investigates mysteries and unexplained events for education and entertainment. Trust labels show how strong the evidence is for each claim.</p>
<ul><li>Unverified reports and popular theories are published as claims to examine, not as facts we endorse.</li>
<li>Nothing here is medical, legal, financial or safety advice.</li>
<li>Historical and scientific accounts reflect evidence available at the updated date shown on each article.</li>
<li>Cover images are illustrations, not documentary photographs.</li></ul>
<p>If you believe an article contains an error, please use the <a href="/contact-us/">contact page</a> with a source so we can review it.</p>"""),
"cookie-policy":("Cookie Policy","Cookies and local storage used by this site, and how consent works.",
"""<h2>What we use</h2><p>We use browser local storage, which is similar to cookies, for: theme preference, bookmarks, article feedback, recent searches, your cookie consent choice, and locally saved newsletter or contact notes. These stay on your device.</p>
<h2>What we do not use yet</h2><p>No analytics, advertising or social media tracking cookies are set, because no such accounts are connected. Reserved advertisement spaces show no advertisements.</p>
<h2>Consent</h2><p>The consent banner stores your accept or decline choice locally. If analytics is connected in future, it will run only after acceptance, and this policy will be updated first.</p>
<h2>Managing storage</h2><p>Clear site data in your browser settings to remove all locally stored preferences and reset your consent choice.</p>"""),
}
def info_page(slug, counts):
    title,desc,body_html=INFO[slug]
    body=f'''<div class="wrap page-head">{crumbs([(title,None)])}
<div class="kicker">Information</div><h1>{esc(title)}</h1><p class="lede">{esc(desc)}</p></div>
<section style="padding-top:18px"><div class="wrap prose">{body_html}
<p class="meta" style="margin-top:30px">Last updated {PUB_H}</p></div></section>
{newsletter_block()}'''
    return page(f"{title} | {SITE_PLAIN}", desc, f"/{slug}/", body, counts,
                schema=breadcrumb_schema([(title,f"/{slug}/")]))
def search_page(arts, counts):
    cat_opts='<option value="">All categories</option>'+"".join(f'<option value="{s}">{esc(n)}</option>' for s,n,d,m,sub in CATEGORIES)
    body=f'''<div class="wrap page-head">{crumbs([("Search",None)])}
<div class="kicker">Search the library</div><h1>Search Investigations</h1>
<p class="lede">Search titles, summaries, categories and tags across {len(arts)} investigations. Suggestions appear as you type, matches are highlighted, and results are ranked by relevance.</p></div>
<section><div class="wrap" data-search-page>
<div class="searchbar">
<div class="suggest"><label class="sr-only" for="s-q">Search</label>
<input id="s-q" type="search" data-search-input placeholder="Try Bermuda, cipher, pyramid, signal" autocomplete="off">
<div class="suggest-list" data-suggest-list style="display:none"></div></div>
<label class="sr-only" for="s-cat">Category</label><select id="s-cat" data-search-category>{cat_opts}</select>
</div>
<p class="meta" data-recent-searches></p>
<p><strong>Editorial suggestions:</strong>
<a class="chip trust" href="/search/?q=signal">signal</a> <a class="chip trust" href="/search/?q=pyramid">pyramid</a>
<a class="chip trust" href="/search/?q=cipher">cipher</a> <a class="chip trust" href="/search/?q=ship">ship</a>
<a class="chip trust" href="/search/?q=treasure">treasure</a></p>
<p class="meta" data-search-status role="status"></p>
<div data-search-results style="margin-top:18px"></div>
</div></section>
{newsletter_block()}'''
    return page(f"Search Investigations | {SITE_PLAIN}",
      "Search evidence-first investigations by keyword, category and tag, with instant suggestions and highlighted matches.",
      "/search/", body, counts, noindex=True)
def discover_page(arts, counts):
    body=f'''<div class="wrap page-head">{crumbs([("Discover",None)])}
<div class="kicker">Interactive explorers</div><h1>Discover the Unexplained</h1>
<p class="lede">Four working tools built on the published library: travel the timeline, browse by country, compare evidence against theory, and follow related cases.</p></div>
<section><div class="wrap">
<div class="tool-panel" data-timeline-tool><h2>Mystery Timeline</h2>
<p class="lede" style="font-size:1rem">Slide through history, from ancient structures to modern airspace reports.</p>
<label for="tl-range"><strong data-timeline-label>Timeline</strong></label>
<input id="tl-range" type="range" data-timeline-range step="1">
<div data-timeline-results></div></div>

<div class="tool-panel" data-country-explorer><h2>Location Explorer</h2>
<p class="lede" style="font-size:1rem">Investigations by documented country or ocean, with real counts.</p>
<div class="country-chips" data-country-chips></div>
<div data-country-results style="margin-top:14px"></div></div>

<div class="tool-panel" data-compare-tool><h2>Evidence vs Theory</h2>
<p class="lede" style="font-size:1rem">Pick an investigation and see documented evidence beside leading explanations and our assessment of each.</p>
<label for="cmp-sel"><strong>Investigation</strong></label>
<select id="cmp-sel" data-compare-select style="width:100%;padding:.85rem;border-radius:10px;border:1px solid var(--border);background:var(--card);color:var(--text);margin:10px 0 18px"></select>
<div data-compare-results></div></div>

<div class="tool-panel" data-related-tool><h2>Related Mystery Explorer</h2>
<p class="lede" style="font-size:1rem">Follow the threads: same hub, cross-listed categories, or the same country.</p>
<label for="rel-sel"><strong>Start from</strong></label>
<select id="rel-sel" data-related-select style="width:100%;padding:.85rem;border-radius:10px;border:1px solid var(--border);background:var(--card);color:var(--text);margin:10px 0 18px"></select>
<div data-related-results></div></div>

<div class="tool-panel"><h2>Your Bookmarks</h2>
<p class="lede" style="font-size:1rem">Saved on this device, no account needed.</p>
<p><a class="btn small" href="/saved/">Open my bookmarks</a></p></div>
</div></section>
{newsletter_block()}'''
    return page(f"Discover: Timeline, Location and Evidence Tools | {SITE_PLAIN}",
      "Interactive mystery timeline, location explorer, evidence vs theory comparison and related case explorer, built on the published library.",
      "/discover/", body, counts, schema=breadcrumb_schema([("Discover","/discover/")]))
def saved_page(counts):
    body=f'''<div class="wrap page-head">{crumbs([("My bookmarks",None)])}
<div class="kicker">Saved on this device</div><h1>My Bookmarks</h1>
<p class="lede">Investigations you bookmarked, stored locally in your browser. No account, no tracking.</p></div>
<section><div class="wrap" data-saved-page></div></section>
{newsletter_block()}'''
    return page(f"My Bookmarks | {SITE_PLAIN}", "Your bookmarked investigations, saved locally on this device.",
      "/saved/", body, counts, noindex=True)
def not_found(counts):
    body='''<div class="wrap page-head" style="text-align:center;padding-bottom:70px">
<div class="kicker">404: case not found</div><h1>This Page Vanished Without a Trace</h1>
<p class="lede" style="margin:0 auto 26px">Unlike our investigations, this one has a simple explanation: the address does not exist. Try search, or explore a category hub.</p>
<p><a class="btn" href="/search/">Search investigations</a> <a class="btn ghost" href="/mysteries/">Explore categories</a></p>
<img src="/assets/img/hero.svg" alt="Illustration of moonlit mountains and sea" width="1200" height="675" style="border-radius:18px;margin:36px auto 0">
</div>'''
    return page(f"Page Not Found | {SITE_PLAIN}", "The page you requested could not be found. Search investigations or explore 20 mystery category hubs.",
      "/404.html", body, counts, noindex=True)

# ---------- Build ----------
def write(path, content):
    p=ROOT/path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
def main():
    arts=[]
    for f in sorted(glob.glob(str(ROOT/"data-src"/"pack*.json"))):
        arts+=json.loads(Path(f).read_text(encoding="utf-8"))
    slugs=[a["slug"] for a in arts]
    assert len(slugs)==len(set(slugs)), "duplicate slugs"
    titles=[a["title"] for a in arts]; assert len(titles)==len(set(titles)), "duplicate titles"
    for a in arts:
        assert a["category"] in CAT, a
        for s in a.get("secondary",[]): assert s in CAT, (a["slug"],s)
        assert "\u2014" not in json.dumps(a), a["slug"]
    counts={s:len(in_cat(arts,s)) for s,_,_,_,_ in CATEGORIES}
    empty=[s for s,c in counts.items() if c==0]
    assert not empty, f"empty categories {empty}"
    # clean generated page dirs (preserve assets, data-src, scripts, db, docs, admin)
    for d in ["articles","mysteries","discover","search","saved"]+list(INFO.keys()):
        shutil.rmtree(ROOT/d, ignore_errors=True)
    # artwork
    write("assets/img/hero.svg", hero_svg())
    write("assets/img/logo.svg", '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img" aria-label="Mysteries and Unexplained Events logo">
<title>Mysteries and Unexplained Events</title><circle cx="50" cy="50" r="46" fill="#191A1F" stroke="#C6A15B" stroke-width="3"/>
<path d="M22 68 V34 L50 58 L78 34 V68" fill="none" stroke="#C6A15B" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="50" cy="26" r="5" fill="#F5F1E8"/></svg>''')
    for a in arts:
        write(f"assets/img/{a['slug']}.svg", art_svg(a["slug"], a.get("motif","moon"), f"Illustrated cover art for {a['title']}"))
    for slug,name,desc,motif,subs in CATEGORIES:
        write(f"assets/img/category-{slug}.svg", art_svg("cat-"+slug, motif, f"Illustrated cover art for {name}"))
    write("favicon.svg", (ROOT/"assets/img/logo.svg").read_text(encoding="utf-8"))
    write("manifest.webmanifest", json.dumps({
      "name":SITE_PLAIN,"short_name":"Mysteries","start_url":"/","display":"standalone",
      "background_color":"#101114","theme_color":"#101114",
      "icons":[{"src":"/favicon.svg","sizes":"any","type":"image/svg+xml"}]}, indent=2))
    # pages
    urls=[]
    def emit(path, content, indexable=True):
        write(path, content)
        if indexable:
            url="/"+path.replace("index.html","")
            urls.append(url)
    emit("index.html", homepage(arts,counts))
    emit("mysteries/index.html", mysteries_index(arts,counts))
    for slug,_,_,_,_ in CATEGORIES:
        emit(f"mysteries/{slug}/index.html", hub_page(slug,arts,counts))
    emit("articles/index.html", articles_index(arts,counts))
    for a in arts:
        emit(f"articles/{a['slug']}/index.html", article_page(a,arts,counts))
    for slug in INFO:
        emit(f"{slug}/index.html", info_page(slug,counts))
    emit("discover/index.html", discover_page(arts,counts))
    emit("search/index.html", search_page(arts,counts), indexable=False)
    emit("saved/index.html", saved_page(counts), indexable=False)
    write("404.html", not_found(counts))
    # search index + data export
    index={"generated":max(pub_of(a) for a in arts),"categories":[{"slug":s,"name":n,"description":d,"count":counts[s]} for s,n,d,m,sub in CATEGORIES],
      "articles":[{"slug":a["slug"],"title":a["title"],"dek":a["dek"],"category":a["category"],
        "categoryName":CAT[a["category"]]["name"],"secondary":a.get("secondary",[]),
        "country":a["country"],"year":a["year"],"era":a["era_label"],"trust":a["trust_label"],
        "tags":a["tags"],"published":pub_of(a),"reading":reading(a),"url":f"/articles/{a['slug']}/",
        "image":f"/assets/img/{a['slug']}.svg","alt":f"Illustrated cover art for {a['title']}",
        "evidence":a["evidence"],"explanations":[{"title":e["title"],"assessment":e["assessment"]} for e in a["explanations"]],
        "text":(a["intro"]+" "+a["background"])[:300]} for a in arts]}
    write("assets/search-index.json", json.dumps(index, ensure_ascii=False, indent=1))
    write("data/articles.json", json.dumps(arts, ensure_ascii=False, indent=1))
    # sitemap + robots
    sm=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    art_pub={f"/articles/{a['slug']}/":upd_of(a) for a in arts}
    newest=max(pub_of(a) for a in arts)
    for u in urls:
        pr="1.0" if u=="/" else ("0.8" if u.count("/")<=2 else "0.7")
        lm=art_pub.get(u, newest)
        sm.append(f"<url><loc>{BASE}{u}</loc><lastmod>{lm}</lastmod><priority>{pr}</priority></url>")
    sm.append("</urlset>")
    write("sitemap.xml","\n".join(sm)+"\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /admin/\n\nSitemap: {BASE}/sitemap.xml\n")
    print(f"articles={len(arts)} categories={len(CATEGORIES)} sitemap_urls={len(urls)} words={sum(words(a) for a in arts)}")
    print("counts:", counts)
if __name__=="__main__":
    main()
