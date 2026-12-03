"""Builds a demo landing for one business from its site.json.

    python build.py beenleigh-podiatry        (folder name next to _template)
    python build.py --all

Writes <slug>/index.html, <slug>/system/index.html and <slug>/favicon.svg. The photos are expected in
<slug>/media/ (hero.jpg, card-<k>.jpg, story.jpg, final.jpg); the script lists any that are missing.
Every text comes from site.json, which is written from the business's own website (see README.md).
"""
import colorsys
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
API = "https://demo-chat-production-e54d2761.up.railway.app"
esc = html.escape


# ---------- Colours: a whole palette from two or three brand colours ----------
def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c))):02x}" for c in rgb)


def shade(h, lightness=None, mix_white=None, mix_black=None):
    r, g, b = hex_to_rgb(h)
    if mix_white is not None:
        return rgb_to_hex(tuple(c + (255 - c) * mix_white for c in (r, g, b)))
    if mix_black is not None:
        return rgb_to_hex(tuple(c * (1 - mix_black) for c in (r, g, b)))
    hh, ll, ss = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    r2, g2, b2 = colorsys.hls_to_rgb(hh, lightness, ss)
    return rgb_to_hex((r2 * 255, g2 * 255, b2 * 255))


def palette(c):
    dark, line, accent = c["dark"], c.get("line", c["dark"]), c["accent"]
    return {
        "c_deep": c.get("deep") or shade(dark, mix_black=0.35),
        "c_dark": dark,
        "c_raised": c.get("raised") or shade(dark, mix_white=0.08),
        "c_mid": c.get("mid") or shade(line, mix_black=0.25),
        "c_line": line,
        "c_line_soft": c.get("line_soft") or shade(line, mix_white=0.55),
        "c_tint": c.get("tint") or shade(line, mix_white=0.86),
        "c_accent": accent,
        "c_accent_soft": c.get("accent_soft") or shade(accent, mix_white=0.85),
        "c_dark_rgb": ", ".join(str(v) for v in hex_to_rgb(shade(dark, mix_black=0.3))),
    }


# ---------- Pieces of HTML ----------
STAR = "M12 2.2l3 6.5 7.1.8-5.3 4.8 1.5 7L12 17.7 5.7 21.3l1.5-7L1.9 9.5 9 8.7z"
GOOGLE_G = ('<svg class="g" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>'
            '<path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>'
            '<path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>'
            '<path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>')


def rating_pill(r):
    if not r:
        return ""
    v = float(r["value"])
    stars = "".join(f'<path transform="translate({25 * i} 0)" d="{STAR}"/>' for i in range(5))
    count = f" from {r['count']} reviews" if r.get("count") else ""
    return (
        f'      <!-- Google rating pill: {v} as published ({esc(r["source_note"])}); opens their Google listing -->\n'
        f'      <a class="gpill" id="gpill" href="{esc(r["url"])}" target="_blank" rel="noopener" title="Rating as shown on {esc(r["source_note"])}" '
        f'aria-label="Google rating {v} out of 5{count}, as shown on {esc(r["source_note"])}. Read the reviews on Google (opens in a new tab)">\n'
        f'        {GOOGLE_G}\n'
        f'        <span class="gp-t"><span class="gp-l">Google Rating</span><span class="gp-r"><b>{v}</b><svg class="gp-s" viewBox="0 0 124 24" aria-hidden="true"><defs>'
        f'<linearGradient id="gpg" x1="0" x2="124" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop offset="{v / 5:.3f}" stop-color="#E7711B"/><stop offset="{v / 5:.3f}" stop-color="#DADCE0"/></linearGradient></defs>'
        f'<clipPath id="gpc">{stars}</clipPath><rect width="124" height="24" fill="url(#gpg)" clip-path="url(#gpc)"/></svg></span></span>\n'
        f'      </a>\n'
    )


def finder_cards(cards):
    out = []
    for c in cards:
        dot = '<i aria-hidden="true"></i>' if c.get("urgent") else ""
        out.append(
            f'        <button class="card shine" type="button" data-k="{esc(c["k"])}" aria-haspopup="dialog"><img class="tile" src="media/card-{esc(c["k"])}.jpg" alt="" width="600" height="750" decoding="async">'
            f'<span class="hint glass" aria-hidden="true"><svg width="16" height="16"><use href="#i-plus"/></svg></span><span class="label">{dot}{esc(c["label"])}</span></button>'
        )
    return "\n".join(out) + "\n"


def answers(cards):
    return json.dumps({c["k"]: {"t": c["label"], "text": c["text"], "q": c["q"], "img": f"media/card-{c['k']}.jpg", "urgent": bool(c.get("urgent"))} for c in cards}, ensure_ascii=False, indent=4).replace("\n", "\n  ")


ICONS = {"fast": "i-bolt", "urgent": "i-alert", "book": "i-book", "chat": "i-chat"}


def sys_chips(chips):
    return "".join(
        f'          <li class="glass dark{" urgent" if c.get("icon") == "urgent" else ""}"><svg width="18" height="18"><use href="#{ICONS[c.get("icon", "fast")]}"/></svg>{esc(c["text"])}</li>\n'
        for c in chips
    )


def story_stats(stats):
    out = []
    for st in stats:
        n = st["n"]
        if re.fullmatch(r"\d+(\.\d)?", str(n)):
            dec = 1 if "." in str(n) else 0
            unit = f'<span class="u">{esc(st["unit"])}</span>' if st.get("unit") else ""
            num = f'<span data-count="{n}"{f" data-dec={chr(34)}1{chr(34)}" if dec else ""}>{n}</span>{unit}'
        else:
            num = esc(str(n))
        src = f'<span class="src">, {esc(st["src"])}</span>' if st.get("src") else ""
        out.append(f'          <div class="stat"><div class="n">{num}</div><div class="t">{esc(st["t"])}{src}</div></div>\n')
    return "".join(out)


def reviews_block(site):
    revs = site.get("reviews") or []
    if not revs:
        return ""
    figs = "".join(f'          <figure class="rev glass light"><blockquote>{esc(r["q"])}</blockquote><figcaption>{esc(r["by"])}</figcaption></figure>\n' for r in revs)
    return (
        f'      <!-- Reviews quoted word for word from {esc(site["reviews_source"])} -->\n'
        f'      <div class="reviews rv" style="--d:.12s" aria-roledescription="carousel" aria-label="What customers say on {esc(site["reviews_source"])}">\n'
        f'        <div class="rev-track" id="revTrack" tabindex="0">\n{figs}        </div>\n'
        f'        <div class="rev-ctl">\n'
        f'          <span class="rev-src">Reviews from {esc(site["reviews_source"])}</span>\n'
        f'          <span class="rev-count" id="revCount" aria-live="polite">1 / {len(revs)}</span>\n'
        f'          <button class="rev-btn glass light" type="button" id="revPrev" aria-label="Previous review"><svg width="16" height="16" style="transform:scaleX(-1)"><use href="#i-arrow"/></svg></button>\n'
        f'          <button class="rev-btn glass light" type="button" id="revNext" aria-label="Next review"><svg width="16" height="16"><use href="#i-arrow"/></svg></button>\n'
        f'        </div>\n'
        f'      </div>\n'
    )


def favicon(site, pal):
    m = esc(site["monogram"])
    size = 15 if len(site["monogram"]) <= 2 else 11
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        f'<defs><linearGradient id="t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{pal["c_mid"]}"/><stop offset=".7" stop-color="{pal["c_dark"]}"/><stop offset="1" stop-color="{pal["c_deep"]}"/></linearGradient></defs>'
        f'<rect width="32" height="32" rx="8" fill="url(#t)"/>'
        f'<text x="16" y="{16 + size * 0.36:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="{size}" fill="#fff">{m}</text></svg>\n'
    )


# ---------- Hero-01 pieces (03-12-2026) ----------
def hero_h1_01(h1):
    """hero-01 sets the last line in an italic serif. If the site's h1 has no <em>, the part after the last <br> gets it."""
    if "<em" in h1 or "<br>" not in h1:
        return h1
    head, _, tail = h1.rpartition("<br>")
    return f"{head}<br><em>{tail}</em>"


def hero_thumbs(cards):
    return "".join(f'<li><img src="media/card-{esc(c["k"])}.jpg" alt="" width="42" height="42" decoding="async"></li>' for c in cards[:4])


def hero_trust(site):
    """Real Google rating if published; otherwise the 24/7 promise. Never invented numbers or reviews."""
    r = site.get("rating")
    if r:
        v = float(r["value"])
        full = int(v + .25)
        stars = "".join(f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="{"currentColor" if i < full else "#DADCE0"}" d="{STAR}"/></svg>' for i in range(5))
        return f'<div class="stars" role="img" aria-label="{v} out of 5 on Google">{stars}</div><span><b>{v}</b> on Google, as shown on {esc(r["source_note"])}</span>'
    return f'<span><b>Online 24/7</b></span><span>{esc(site["hero"]["after"])}</span>'


def mq_items(site):
    words = [c["label"] for c in site["finder"]["cards"]] + [c["text"] for c in site["system"]["chips"]]
    one = "".join(f'<span><i></i>{esc(w)}</span>' for w in words)
    return one + one.replace("<span>", '<span aria-hidden="true">')


# Inline values must not break out of the HTML or the <script>.
def inline_json(v):
    return json.dumps(v, ensure_ascii=False).replace("</", "<\\/")


def build(slug):
    folder = ROOT / slug
    site = json.loads((folder / "site.json").read_text(encoding="utf-8"))
    pal = palette(site["colors"])
    mono = site["monogram"]
    v = {
        **pal,
        "slug": slug,
        "name": esc(site["name"]),
        "region": esc(site["region"]),
        "short_name": esc(site["short_name"]),
        "tagline_small": esc(site["tagline_small"]),
        "monogram": esc(mono),
        "mono_size": "15" if len(mono) <= 2 else "11",
        "nav_services": esc(site.get("nav_services", "Services")),
        "nav_about": esc(site.get("nav_about", "About")),
        "hero_pos": site.get("hero_pos", "62% 50%"),
        "hero_pos_m": site.get("hero_pos_m", "70% 50%"),
        "rating_pill": rating_pill(site.get("rating")),
        "hero_h1": hero_h1_01(site["hero"]["h1_html"]),
        "rating_pill_01": "",
        "hero_thumbs": hero_thumbs(site["finder"]["cards"]),
        "hero_trust": hero_trust(site),
        "mq_title": esc(site.get("mq_title", "What we can help with")),
        "mq_items": mq_items(site),
        "hero_lead": esc(site["hero"]["lead"]),
        "hero_after": esc(site["hero"]["after"]),
        "finder_title": esc(site["finder"]["title"]),
        "finder_title_attr": esc(site["finder"]["title"]),
        "finder_sub": esc(site["finder"]["sub"]),
        "finder_cards": finder_cards(site["finder"]["cards"]),
        "answers_json": answers(site["finder"]["cards"]),
        "sys_h2": site["system"]["h2_html"],
        "sys_chips": sys_chips(site["system"]["chips"]),
        "banner_text": esc(site["system"]["banner"]),
        "lock_day": esc(site["system"].get("lock_day", "Sunday")),
        "lock_time": esc(site["system"].get("lock_time", "9:42")),
        "phone_seed": inline_json(site["system"]["seed"]),
        "phone_live": inline_json(site["system"]["live"]),
        "story_panel": esc(site["story"]["panel"]),
        "story_alt": esc(site["story"]["alt"]),
        "story_h2": site["story"]["h2_html"],
        "story_lead": esc(site["story"]["lead"]),
        "story_stats": story_stats(site["story"]["stats"]),
        "reviews_block": reviews_block(site),
        "reviews_note": " and the reviews" if site.get("reviews") else "",
        "final_h2": site["final"]["h2_html"],
        "final_cta": esc(site["final"]["cta"]),
        "final_line": site["final"]["line_html"],
        "final_small": esc(site["final"]["small"]),
        "final_alt": esc(site["final"]["alt"]),
        "footer_line": site["footer_html"],
        "official_url": esc(site["official_url"]),
        "official_domain": esc(site["official_domain"]),
        "bubble_long": esc(site["bubble"]["long"]),
        "bubble_short": esc(site["bubble"]["short"]),
        "demo_id": esc(site["demo_id"]),
    }
    page = (HERE / "template.html").read_text(encoding="utf-8")
    page = re.sub(r"{{(\w+)}}", lambda m: v[m.group(1)], page)
    left = re.findall(r"{{\w+}}", page)
    assert not left, f"unfilled: {left}"
    (folder / "index.html").write_text(page, encoding="utf-8", newline="\n")

    system = (HERE / "system.html").read_text(encoding="utf-8")
    sv = {"name": esc(site["name"]), "demo_id": esc(site["demo_id"]), "accent": site["colors"]["dark"].lstrip("#"), "dark": pal["c_dark"], "api": API,
          "who_line": esc(site.get("system_page_line", "What the owner sees: every booking from the website chat lands here."))}
    system = re.sub(r"{{(\w+)}}", lambda m: sv[m.group(1)], system)
    (folder / "system").mkdir(exist_ok=True)
    (folder / "system" / "index.html").write_text(system, encoding="utf-8", newline="\n")
    (folder / "favicon.svg").write_text(favicon(site, pal), encoding="utf-8", newline="\n")

    need = ["hero.jpg", "story.jpg", "final.jpg"] + [f"card-{c['k']}.jpg" for c in site["finder"]["cards"]]
    missing = [n for n in need if not (folder / "media" / n).exists()]
    print(f"{slug}: index.html, system/index.html, favicon.svg written." + (f" Missing photos: {', '.join(missing)}" if missing else " All photos present."))


if __name__ == "__main__":
    args = sys.argv[1:]
    slugs = [p.parent.name for p in ROOT.glob("*/site.json")] if args == ["--all"] else args
    if not slugs:
        sys.exit(__doc__)
    for s in slugs:
        build(s)
