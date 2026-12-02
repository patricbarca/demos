"""Turns the finished Salmon Plumbing landing into the reusable template (template.html).

Run once from this folder (python make_template.py). It replaces every Salmon-specific piece with a
{{placeholder}} that build.py fills from each business's site.json. If an anchor is missing the script
stops, so a later change to the Salmon page can't silently produce a broken template.
"""
import re
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE.parent / "salmon-plumbing" / "index.html"
s = SRC.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, f"expected {count}x, found {n}: {old[:80]!r}"
    s = s.replace(old, new)


def rep_between(start, end, new, keep_end=True):
    """Replace from `start` (inclusive) up to `end` (kept)."""
    global s
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + new + (s[j:] if keep_end else s[j + len(end):])


# ---------- Head ----------
rep('<meta name="theme-color" content="#001c3b">', '<meta name="theme-color" content="{{c_dark}}">')
rep("<title>Salmon Plumbing &amp; Hot Water · design concept by Arthic AI</title>", "<title>{{name}} · design concept by Arthic AI</title>")
rep('<meta name="description" content="Design concept by Arthic AI for Salmon Plumbing &amp; Hot Water, Brisbane. Not the official website.">',
    '<meta name="description" content="Design concept by Arthic AI for {{name}}, {{region}}. Not the official website.">')
rep('<link rel="icon" type="image/svg+xml" href="design/logo/favicon.svg">', '<link rel="icon" type="image/svg+xml" href="favicon.svg">')
rep('<link rel="preload" as="image" href="design/media/hero-loop-poster.jpg" fetchpriority="high">', '<link rel="preload" as="image" href="media/hero.jpg" fetchpriority="high">')
rep('<link rel="stylesheet" href="design/tokens.css">\n<link rel="stylesheet" href="design/components.css">',
    '<link rel="stylesheet" href="../shared/tokens.css">\n<link rel="stylesheet" href="../shared/components.css">\n'
    '<style>\n  /* Brand palette for this business (build.py, from site.json). Everything else comes from the shared design system. */\n'
    '  :root { --p-navy-950: {{c_deep}}; --p-navy-900: {{c_dark}}; --p-navy-800: {{c_raised}}; --p-blue-700: {{c_mid}}; --p-blue-500: {{c_line}}; --p-blue-300: {{c_line_soft}}; --p-blue-100: {{c_tint}}; --p-salmon-500: {{c_accent}}; --p-salmon-100: {{c_accent_soft}}; --ov: {{c_dark_rgb}}; }\n'
    '</style>')

# Dark overlays follow the brand's dark colour instead of Salmon navy.
for trip in ["rgba(0,18,42,", "rgba(0,28,59,", "rgba(0, 28, 59,", "rgba(4, 24, 52,", "rgba(0, 18, 40,", "rgba(0,8,22,"]:
    s = s.replace(trip, "rgba(var(--ov),")
s = s.replace("background: #001c3b;", "background: var(--color-surface-inverse);")

# Hero: one still photo instead of the Salmon video scenes (the rotator JS skips itself when there is no video).
rep("  .hero-media video { display: block; width: 100%; height: 100%; object-fit: cover; object-position: 62% 50%; }",
    "  .hero-media video, .hero-media img { display: block; width: 100%; height: 100%; object-fit: cover; object-position: {{hero_pos}}; }\n"
    "  @media (max-width: 620px) { .hero-media img { object-position: {{hero_pos_m}}; } }")

# Logo tile: a monogram instead of the Salmon fish (the concept logo is the business's own job).
rep("  .brand-tile .brand-mark { width: 33px; height: 33px; margin: 0 0 0 -1px; }",
    "  .brand-tile .brand-mark { width: 33px; height: 33px; margin: 0; }")
rep("  .brand-mark { color: #f06e55; filter: drop-shadow(0 -0.5px 0 rgba(255,214,200,.55)) drop-shadow(0 1.5px 1px rgba(0,0,0,.55)); }",
    "  .brand-mark { color: #fff; filter: drop-shadow(0 1.5px 1px rgba(0,0,0,.45)); }")
rep("  .hdr:not(.on-light) .brand-mark { color: #e85a40; filter: drop-shadow(0 1px 0 rgba(255,255,255,.9)) drop-shadow(0 -0.5px 0 rgba(120,30,10,.35)); }",
    "  .hdr:not(.on-light) .brand-mark { color: var(--color-heading); filter: none; }")
rep("  .brand-tile { background: linear-gradient(180deg, #1d4a80 0%, #0a2a50 38%, #001c3b 70%, #00122a 100%);",
    "  .brand-tile { background: linear-gradient(180deg, var(--p-blue-700) 0%, var(--p-navy-800) 38%, var(--p-navy-900) 70%, var(--p-navy-950) 100%);")

rep_between("    <!-- Salmon mark (concept", "    <symbol id=\"i-arrow\"",
            '    <!-- Monogram mark (concept; the real logo replaces it) -->\n'
            '    <symbol id="i-mark" viewBox="0 0 32 32"><text x="16" y="21.5" text-anchor="middle" font-family="Archivo, Arial, sans-serif" font-weight="900" font-size="{{mono_size}}" letter-spacing=".5" fill="currentColor">{{monogram}}</text></symbol>\n')
rep('href="#i-salmon"', 'href="#i-mark"', count=3)

# ---------- Header ----------
rep('<a class="brand" href="#panel-hero" aria-label="Salmon Plumbing &amp; Hot Water, home">', '<a class="brand" href="#panel-hero" aria-label="{{name}}, home">')
rep("<span class=\"brand-txt\"><b>SALMON</b><small>Plumbing &amp; Hot Water</small></span>", "<span class=\"brand-txt\"><b>{{short_name}}</b><small>{{tagline_small}}</small></span>")
rep('<a href="#finder">Services</a>', '<a href="#finder">{{nav_services}}</a>')
rep('<a href="#story">About</a>', '<a href="#story">{{nav_about}}</a>')

# ---------- Hero ----------
rep_between('      <!-- Scenes cross-fade every ~6 s.', '    </div>\n    <div class="wrap">',
            '      <img src="media/hero.jpg" alt="" width="1920" height="1080" fetchpriority="high" decoding="async">\n')
rep_between('      <!-- Google rating pill', '      <h1 class="h-hero" id="h1">', '{{rating_pill}}')
rep("<h1 class=\"h-hero\" id=\"h1\">Don't get<br>mucked around.</h1>", '<h1 class="h-hero" id="h1">{{hero_h1}}</h1>')
rep('<p class="lead">Brisbane plumbers since 1991. On time, tidy and fairly priced.</p>', '<p class="lead">{{hero_lead}}</p>')
rep('<p class="after">Answers in seconds, day or night. It books the job for you.</p>', '<p class="after">{{hero_after}}</p>')
rep('<p class="concept-note">Design concept by Arthic AI · not the official website</p>',
    '<p class="concept-note">Design concept by Arthic AI · not the official website · everything here can be changed to suit you</p>')

# ---------- Finder ----------
rep('data-panel="What\'s going on?"', 'data-panel="{{finder_title_attr}}"')
rep('<h2 class="h2" id="fd-h">What\'s going on?</h2>', '<h2 class="h2" id="fd-h">{{finder_title}}</h2>')
rep("<p>Tap one. We'll tell you what happens next.</p>", "<p>{{finder_sub}}</p>")
rep_between('        <button class="card shine" type="button" data-k="burst"', '        <div class="detail" id="detail"', '{{finder_cards}}')
rep('$("dt-chat").classList.toggle("urgent", card.dataset.k === "burst");', '$("dt-chat").classList.toggle("urgent", Boolean(a.urgent));')

# ---------- System ----------
rep('<h2 class="h2" id="sys-h"><span class="nb">Answers now.</span> <span class="thin nb">Not later.</span></h2>', '<h2 class="h2" id="sys-h">{{sys_h2}}</h2>')
rep_between('          <li class="glass dark"><svg width="18" height="18"><use href="#i-bolt"/></svg>Replies in seconds, 24/7</li>', '        </ul>', '{{sys_chips}}')
rep('aria-label="Open the WhatsApp reply from Salmon Plumbing"', 'aria-label="Open the WhatsApp reply from {{name}}"')
rep("<span class=\"txt\"><b>Salmon Plumbing &amp; Hot Water</b><span>Sorry to hear. Any leak or gas smell? If so, tell me and I'll send the on-call plumber now.</span></span>",
    '<span class="txt"><b>{{name}}</b><span>{{banner_text}}</span></span>')
rep('<span><b>Salmon Plumbing &amp; Hot Water</b><small id="iosPresence">online</small></span>', '<span><b>{{name}}</b><small id="iosPresence">online</small></span>')
rep('<div class="ios-lock" aria-hidden="true"><span class="d">Sunday</span><span class="t">9:42</span></div>', '<div class="ios-lock" aria-hidden="true"><span class="d">{{lock_day}}</span><span class="t">{{lock_time}}</span></div>')
rep('              <span>9:42</span>\n', '              <span>{{lock_time}}</span>\n')
rep_between("  const SEED = [", "  const escapeHtml", "  const SEED = {{phone_seed}};\n  const LIVE = {{phone_live}};\n")

# ---------- Story ----------
rep('data-panel="Since 1991"', 'data-panel="{{story_panel}}"')
rep_between('      <figure class="photo ios-photo rv"><img src="design/media/van-brisbane.jpg"', '      <div class="copy rv"',
            '      <figure class="photo ios-photo rv"><img src="media/story.jpg" alt="{{story_alt}}" width="1920" height="1200" loading="lazy" decoding="async"></figure>\n')
rep('<h2 class="h2" id="st-h">Local <span class="thin">since 1991.</span></h2>', '<h2 class="h2" id="st-h">{{story_h2}}</h2>')
rep("<p class=\"lead\">John Salmon started the business in Northgate. It's still local and independent.</p>", '<p class="lead">{{story_lead}}</p>')
rep_between('          <div class="stat"><div class="n">24/7</div>', '        </div>\n      </div>', '{{story_stats}}')
rep_between('      <!-- Reviews quoted word for word', '    </div>\n  </section>\n\n  <!-- 5 · Close', '{{reviews_block}}')

# ---------- Close + footer ----------
rep("<h2 class=\"h2\" id=\"fi-h\">Tell us <span class=\"thin\">what's going on.</span></h2>", '<h2 class="h2" id="fi-h">{{final_h2}}</h2>')
rep('<svg width="18" height="18"><use href="#i-chat"/></svg>Ask us now <svg class="arr"', '<svg width="18" height="18"><use href="#i-chat"/></svg>{{final_cta}} <svg class="arr"')
rep('<p>Emergency? Call <a href="tel:+61738622600">(07) 3862 2600</a>, any time.</p>', '<p>{{final_line}}</p>')
rep("<p class=\"pricing-line\">One call-out fee however many visits it takes, a fixed price on drains after a camera check, and you pay when it's done.</p>", '<p class="pricing-line">{{final_small}}</p>')
rep('<img src="design/media/detail-copper.jpg" alt="Brazed copper pipework and a pressure gauge on a navy wall" width="1920" height="1920"',
    '<img src="media/final.jpg" alt="{{final_alt}}" width="1600" height="1200"')
rep('<p>Unit 3/180 Northgate Rd, Northgate QLD 4013. Office Monday to Friday, 7am to 5pm. <a href="tel:+61738622600">(07) 3862 2600</a> for emergencies, any time.</p>',
    '<p>{{footer_line}}</p>')
rep_between('<p class="note"><b>Design concept by Arthic AI, not the official Salmon Plumbing website.</b>', '</p>\n  </div>\n</footer>',
            '<p class="note"><b>Design concept by Arthic AI, not the official {{name}} website. Everything here can be changed to suit you.</b> <span class="more">Business details{{reviews_note}} come from {{official_domain}}. </span>Photos are illustrative; example chats are made up. Official site: <a href="{{official_url}}" target="_blank" rel="noopener">{{official_domain}}</a>. <a href="system/" target="_blank" rel="noopener">See the owner\'s booking system (demo) ↗</a>')

# ---------- Floating chat ----------
rep("<b>Salmon Plumbing · online now</b><span class=\"long\">Hi! Burst pipe, no hot water or a blocked drain? Tell me what's going on and I'll book you in.</span><span class=\"short\">Need a plumber? Ask me here 👋</span>",
    '<b>{{name}} · online now</b><span class="long">{{bubble_long}}</span><span class="short">{{bubble_short}}</span>')
rep('aria-label="Chat with Salmon Plumbing"', 'aria-label="Chat with {{name}}"', count=2)
rep('<iframe id="drawerChat" title="Salmon Plumbing live chat demo"></iframe>', '<iframe id="drawerChat" title="{{name}} live chat demo"></iframe>')
rep('try { seen = sessionStorage.getItem("salmon-bubble") === "1"; } catch {}', 'try { seen = sessionStorage.getItem("{{slug}}-bubble") === "1"; } catch {}')
rep('try { sessionStorage.setItem("salmon-bubble", "1"); } catch {}', 'try { sessionStorage.setItem("{{slug}}-bubble", "1"); } catch {}')

# ---------- Config ----------
rep('const DEMO_ID = "salmon-plumbing-947642"; // seed: demos/demo/seed/demos/salmon-plumbing-947642.json',
    'const DEMO_ID = "{{demo_id}}"; // seed: demos/demo/seed/demos/{{demo_id}}.json')
rep_between("  const ANSWERS = {", "  const reduceMotion", "  const ANSWERS = {{answers_json}};\n\n")
rep("// Problem cards: one sentence each, from salmonplumbing.com.au.", "// Problem cards: one sentence each, from the business's own website.")

# Panels without reviews still work: the review script stops if the track is missing.
rep('const track = $("revTrack"), count = $("revCount"), cards = [...track.children], N = cards.length;',
    'const track = $("revTrack"); if (!track) return;\n    const count = $("revCount"), cards = [...track.children], N = cards.length;')

s = s.replace("4 · Local since 1991: van photo, three numbers that count in, one real review", "4 · Story: photo, three numbers that count in, reviews")
s = s.replace("4 · Local since 1991 ----------", "4 · Story ----------")
# "--p-salmon-*" are only the names of the accent tokens in the shared design system.
leftover = [(i, l.strip()[:140]) for i, l in enumerate(s.splitlines(), 1) if re.search(r"(?<!-p-)[Ss]almon|1991|3862|Northgate|Chermside", l)]
assert not leftover, "Salmon text left in the template:\n" + "\n".join(f"  {i}: {l}" for i, l in leftover)
(HERE / "template.html").write_text(s, encoding="utf-8", newline="\n")
print("template.html written,", len(s.splitlines()), "lines;", len(set(re.findall(r"{{(\w+)}}", s))), "placeholders")
