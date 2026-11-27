#!/usr/bin/env python3
"""Compose a self-contained, animated portfolio page from profile.json.

    python3 build.py profile.json --out site/index.html

There is no fixed page: "design" picks the look and hero layout, and "sections"
is an ordered list of building blocks chosen for this person. Standard library
only. The field reference is in references/profile-schema.md.
"""
import argparse, base64, colorsys, datetime, html, json, math, mimetypes, pathlib, random, re, sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"
TONES = ["product", "c3", "c4", "c5", "team"]


class ProfileError(Exception):
    pass


# ---------------------------------------------------------------- helpers
def esc(v):
    return html.escape(str(v), quote=True)


def need(obj, key, where):
    if not isinstance(obj, dict) or obj.get(key) in (None, "", []):
        raise ProfileError(f"{where}.{key} is required")
    return obj[key]


def items(obj, key, where, most):
    v = obj.get(key) or []
    if not isinstance(v, list):
        raise ProfileError(f"{where}.{key} must be a list")
    if len(v) > most:
        raise ProfileError(f"{where}.{key} has {len(v)} entries; the layout holds at most {most}")
    return v


def url(v):
    if not re.match(r"^(https?://|mailto:)", str(v)):
        raise ProfileError(f"unsupported link (use https://, http:// or mailto:): {v}")
    return esc(v)


def link(l, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="{url(need(l, "url", "link"))}" target="_blank" rel="noopener">{esc(need(l, "label", "link"))}</a>'


def tone(i):
    return f"var(--{TONES[i % len(TONES)]})"


# ---------------------------------------------------------------- colour
def rgb(h):
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", str(h))
    if not m:
        raise ProfileError(f"colours must look like #1a2b3c, got {h!r}")
    return tuple(int(m[1][i:i + 2], 16) / 255 for i in (0, 2, 4))


def hexs(c):
    return "#" + "".join(f"{round(max(0, min(1, x)) * 255):02x}" for x in c)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def lum(c):
    f = lambda x: x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def contrast(a, b):
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def readable(c, bg, ratio=4.8):
    """Nudge a brand colour towards white or black until text in it is legible on bg."""
    toward = (1, 1, 1) if lum(bg) < 0.4 else (0, 0, 0)
    for step in range(101):
        out = mix(c, toward, step / 100)
        if contrast(out, bg) >= ratio:
            return out
    return toward


def palette(theme):
    primary = rgb(need(theme, "primary", "theme"))
    accent = rgb(need(theme, "accent", "theme"))
    h, l, s = colorsys.rgb_to_hls(*primary)
    default_bg = hexs(colorsys.hls_to_rgb(h, 0.09, min(s, 0.8)))
    dbg = rgb(theme.get("dark_background", default_bg))
    if lum(dbg) > 0.1:
        raise ProfileError("theme.dark_background is too light for the dark theme")
    white, black = (1, 1, 1), (0, 0, 0)

    def block(dark):
        bg = dbg if dark else mix(primary, white, 0.95)
        surface = mix(bg, primary, 0.11) if dark else white
        # check text colours against the card surface, the hardest background they sit on
        p, a = readable(primary, surface), readable(accent, surface)
        v = {
            "bg": bg, "surface": surface,
            "ink": white if dark else mix(dbg, black, 0.15),
            "muted": readable(mix(primary, (0.68, 0.7, 0.76) if dark else (0.3, 0.32, 0.42), 0.8), surface),
            "rule": mix(bg, primary, 0.24 if dark else 0.14),
            "product": p, "team": a,
            "product-soft": mix(bg, primary, 0.24) if dark else mix(primary, white, 0.86),
            "team-soft": mix(bg, accent, 0.2) if dark else mix(accent, white, 0.84),
            "c3": readable(mix(primary, white if dark else black, 0.25), surface),
            "c4": readable(mix(primary, (0.5, 0.45, 1), 0.4), surface),
            "c5": readable(mix(accent, white if dark else black, 0.3), surface),
            "on-accent": bg if dark else white,
        }
        return " ".join(f"--{k}:{hexs(c)};" for k, c in v.items())

    stage = hexs(mix(dbg, black, 0.3))
    fixed = (f"--hi-a:{hexs(readable(primary, dbg, 6))}; --hi-b:{hexs(readable(accent, dbg, 8))}; "
             f"--stage:{stage}; --stage-rule:{hexs(mix(dbg, primary, 0.24))};"
             "--shadow:0 1px 2px rgba(0,0,0,.12),0 8px 24px rgba(0,0,0,.14);")
    return (f":root {{ {fixed} {block(False)} }}\n"
            f"@media (prefers-color-scheme: dark) {{ :root:not([data-theme=\"light\"]) {{ {block(True)} color-scheme: dark; }} }}\n"
            f":root[data-theme=\"dark\"] {{ {block(True)} color-scheme: dark; }}\n")


# ---------------------------------------------------------------- design choices
FONTS = {  # name: (display stack, body stack, Google Fonts query)
    "tech": ('"Space Grotesk",system-ui,sans-serif', '"Inter",system-ui,sans-serif', "family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600"),
    "editorial": ('"Fraunces",Georgia,serif', '"Inter",system-ui,sans-serif', "family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,700;1,9..144,600&family=Inter:wght@400;500;600"),
    "friendly": ('"Nunito",system-ui,sans-serif', '"Nunito Sans",system-ui,sans-serif', "family=Nunito:wght@600;700;800&family=Nunito+Sans:wght@400;600"),
    "classic": ('"Libre Baskerville",Georgia,serif', '"Source Sans 3",system-ui,sans-serif', "family=Libre+Baskerville:wght@400;700&family=Source+Sans+3:wght@400;600"),
}
CHOICES = {
    "hero": ("split", "centered", "type"),
    "art": ("globe", "orbit", "rings", "waves", "particles", "none"),
    "fonts": tuple(FONTS),
    "motion": ("lively", "calm", "none"),
    "corners": ("round", "soft", "sharp"),
}


def design_of(p):
    d = need(p, "design", "profile")
    unknown = set(d) - set(CHOICES)
    if unknown:
        raise ProfileError("unknown design keys: " + ", ".join(sorted(unknown)))
    out = {}
    for key, allowed in CHOICES.items():
        v = need(d, key, "design")  # every choice is deliberate: there is no house style
        if v not in allowed:
            raise ProfileError(f"design.{key} must be one of: {', '.join(allowed)}")
        out[key] = v
    return out


# ---------------------------------------------------------------- shared pieces
def headline(text):
    """[[word]] = primary accent, {{word}} = second accent, | = line break."""
    out = esc(text)
    out = re.sub(r"\[\[(.+?)\]\]", r'<span class="grad">\1</span>', out)
    out = re.sub(r"\{\{(.+?)\}\}", r'<span class="grad two">\1</span>', out)
    return out.replace("|", "<br>")


def image(rel, base, notes, what):
    path = (base / rel).resolve()
    if not path.is_file():
        raise ProfileError(f"{what} not found: {path}")
    mime = mimetypes.guess_type(path.name)[0]
    if mime not in ("image/jpeg", "image/png", "image/webp"):
        raise ProfileError(f"{what} must be a .jpg, .png or .webp file")
    data = path.read_bytes()
    if len(data) > 400_000:
        notes.append(f"{path.name} is {len(data) // 1024} KB and is embedded in the page; resize it.")
    if b"Exif\x00\x00" in data[:65536]:
        notes.append(f"{path.name} carries EXIF metadata, which can include GPS location. Strip it before publishing.")
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def some(sec, key, most, where):
    lst = items(sec, key, where, most)
    if not lst:
        raise ProfileError(f"{where}.{key} is empty; remove the section instead")
    return lst


def bullets(values):
    return "".join(f"<li>{esc(v)}</li>" for v in values)


# ---------------------------------------------------------------- hero
def hero(p, person, d, base, notes):
    h = need(p, "hero", "profile")
    name = person["name"]
    art = "" if d["art"] == "none" else f'<canvas id="art" data-art="{d["art"]}" aria-hidden="true"></canvas>'
    pill = f'<div class="pill"><i></i>{esc(h["badge"])}</div>\n      ' if h.get("badge") else ""
    role = " · ".join([name] + ([person["role"]] if person.get("role") else []))
    rot = ""
    if h.get("rotating"):
        topics = some(h["rotating"], "items", 8, "hero.rotating")
        rot = (f'      <p class="now">{esc(need(h["rotating"], "label", "hero.rotating"))} <span class="rot" aria-hidden="true"><span id="rot" data-topics="{esc(json.dumps(topics))}">{esc(topics[0])}</span></span>'
               f'<span class="vh">{esc(", ".join(topics))}</span></p>\n')
    buttons = "".join("        " + link(b, "btn" if i == 0 else "btn alt") + "\n" for i, b in enumerate(items(h, "buttons", "hero", 3)))
    tags = "".join(f"<span>{esc(t)}</span>" for t in items(h, "tags", "hero", 8))
    words = f'''    <div class="words">
      {pill}<h1>{headline(need(h, "headline", "hero"))}</h1>
      <div class="role">{esc(role)}</div>
      <p class="lede">{esc(need(h, "summary", "hero"))}</p>
{rot}      <div class="cta">
{buttons}      </div>
      <div class="facts">{tags}</div>
    </div>
'''
    if d["hero"] == "type":  # words lead; art becomes a band below, never behind the text
        if person.get("photo"):
            notes.append('The "type" hero shows no photo. Pick "split" or "centered" if the photo matters.')
        band = f'    <div class="band">{art}</div>\n' if art else ""
        return f'  <header class="hero type">\n{words}{band}  </header>\n\n'
    if person.get("photo"):
        pic = f'<img src="{image(person["photo"], base, notes, "photo")}" alt="Portrait of {esc(name)}">'
    else:
        initials = "".join(w[0] for w in name.split() if w[0].isalnum())[:2].upper()
        pic = f'<div class="mono" role="img" aria-label="{esc(name)}">{esc(initials)}</div>'
    st = h.get("photo_badge")
    stamp = f'<div class="stamp"><b>{esc(need(st, "value", "photo_badge"))}</b>{esc(need(st, "label", "photo_badge"))}</div>' if st else ""
    visual = f'    <div class="visual">{art}<div class="portrait">{pic}{stamp}</div></div>\n'
    parts = visual + words if d["hero"] == "centered" else words + visual
    return f'  <header class="hero {d["hero"]}">\n{parts}  </header>\n\n'


# ---------------------------------------------------------------- section blocks
def head(sec):
    eyebrow = f'    <div class="eyebrow">{esc(sec["eyebrow"])}</div>\n' if sec.get("eyebrow") else ""
    sub = f'\n    <p class="sub">{esc(sec["intro"])}</p>' if sec.get("intro") else ""
    gap = "" if sub else ' class="bare"'
    return eyebrow + f'    <h2{gap}>{esc(need(sec, "title", "section"))}</h2>{sub}\n'


def s_stats(sec, ctx):
    cards = some(sec, "cards", 3, "stats")
    out = ""
    for i, c in enumerate(cards):
        nums = "".join(f'<div class="num"><b>{esc(need(n, "value", "stat"))}</b><span>{esc(need(n, "label", "stat"))}</span></div>' for n in items(c, "stats", "stats card", 2))
        tag = f'<div class="tag">{esc(c["tag"])}</div>' if c.get("tag") else ""
        text = f"<p>{esc(c['text'])}</p>" if c.get("text") else ""
        out += f'    <div class="half {"ptp"[i]}">{tag}<h3>{esc(need(c, "title", "stats card"))}</h3>{text}<div class="nums">{nums}</div></div>\n'
    note = f'    <p class="small note">{esc(sec["note"])}</p>\n' if sec.get("note") else ""
    return f'    <div class="halves" style="--n:{len(cards)}">\n{out}    </div>\n{note}'


def s_skills(sec, ctx):
    variant = need(sec, "variant", "skills")
    if variant == "pillars":  # several strengths of similar weight
        groups = some(sec, "groups", 4, "skills")
        cols = "".join(
            f'<article class="pillar glow" style="--c:{tone(i)}"><h3>{esc(need(g, "title", "pillar"))}</h3>'
            + (f'<p>{esc(g["text"])}</p>' if g.get("text") else "") + f'<ul>{bullets(items(g, "skills", "pillar", 12))}</ul></article>'
            for i, g in enumerate(groups))
        return f'    <div class="pillars" style="--n:{len(groups)}">{cols}</div>\n'
    if variant == "levels":  # one plain list where honesty about depth matters
        rows = "".join(
            f'<li class="level" style="--c:{tone(i)}"><b>{esc(need(x, "name", "level"))}</b><span class="chip">{esc(need(x, "level", "level"))}</span><p>{esc(x.get("evidence", ""))}</p></li>'
            for i, x in enumerate(some(sec, "items", 10, "skills")))
        return f'    <ul class="levels">{rows}</ul>\n'
    if variant != "tee":
        raise ProfileError("skills.variant must be tee, pillars or levels")
    # only for someone with one clear specialism plus real breadth
    breadth = some(sec, "breadth", 6, "skills")
    if len(breadth) < 2:
        raise ProfileError("a T needs at least 2 breadth areas; use pillars or levels instead")
    d = need(sec, "depth", "skills")
    across = "".join(
        f'<article class="area glow" style="--c:{tone(i)}"><span>{esc(need(a, "level", "breadth"))}</span><h3>{esc(need(a, "name", "breadth"))}</h3><p>{esc(need(a, "evidence", "breadth"))}</p></article>'
        for i, a in enumerate(breadth))
    groups = some(d, "groups", 4, "skills.depth")
    if len(groups) < 2:
        raise ProfileError("skills.depth needs at least 2 groups; one group looks lopsided, so split it or use pillars")
    slots = [1, 3] if len(groups) == 2 else [1, 2, 3, 4]  # two groups sit either side of the centre
    grp = [f'<div class="grp g{slots[i]} glow" style="--c:{tone(i)}"><h4>{esc(need(g, "title", "group"))}</h4><ul>{bullets(need(g, "skills", "group"))}</ul></div>' for i, g in enumerate(groups)]
    stats = items(d, "stats", "skills.depth", 3)
    device = ""
    if stats:
        cells = "".join(f'<div><b>{esc(need(x, "value", "stat"))}</b><small>{esc(need(x, "label", "stat"))}</small></div>' for x in stats)
        phone = d.get("device") == "phone"
        device = f'<div class="device{"" if phone else " plain"}" aria-hidden="true"><div class="screen">{"<i class=island></i>" if phone else ""}{cells}</div></div>'
    half = (len(grp) + 1) // 2
    kicker = f'<span>{esc(d["eyebrow"])}</span>' if d.get("eyebrow") else ""
    return (f'    <div class="tee"><div class="across" style="--n:{len(breadth)}">{across}</div><div class="drop" aria-hidden="true"></div>\n'
            f'      <div class="stem{"" if stats else " nodevice"}"><header>{kicker}<h3>{esc(need(d, "name", "skills.depth"))}</h3></header>{"".join(grp[:half])}{device}{"".join(grp[half:])}</div></div>\n')


def work_parts(pr, ctx):
    flow = items(pr, "diagram", "work item", 4)
    visual = ""
    if pr.get("image"):
        visual = f'<img class="work-img" src="{image(pr["image"], ctx["base"], ctx["notes"], "work image")}" alt="{esc(need(pr, "image_alt", "work item"))}">'
    elif flow:
        tag, cls = ("ol", "flow") if pr.get("diagram_is_sequence") else ("ul", "flow set")
        nodes = "".join(f'<li><b>{esc(need(n, "label", "diagram"))}</b><span>{esc(need(n, "detail", "diagram"))}</span></li>' for n in flow)
        visual = f'<{tag} class="{cls}">{nodes}</{tag}>'
    meta = f'<span>{esc(pr["date"])}</span>' if pr.get("date") else ""
    meta += "".join(link(l) for l in items(pr, "links", "work item", 4))
    if pr.get("private"):
        meta += "<span>Private</span>"
        ctx["private"] = True
    chip = f'<span class="chip">{esc(pr["tag"])}</span>' if pr.get("tag") else ""
    text = (f'{chip}<h3>{esc(need(pr, "name", "work item"))}</h3><p>{esc(need(pr, "description", "work item"))}</p>'
            f'<div class="links">{meta}</div>')
    return text, visual


def s_work(sec, ctx):
    variant = need(sec, "variant", "work")
    lst = some(sec, "items", 8 if variant == "slider" else 12, "work")
    if variant == "slider":
        if ctx.get("slider"):
            raise ProfileError("only one work section can be a slider; use grid or list for the others")
        ctx["slider"] = True
        out = ""
        for i, pr in enumerate(lst):
            text, visual = work_parts(pr, ctx)
            out += f'<article class="panel{"" if visual else " solo"}"><div><span class="no" aria-hidden="true">{i + 1:02d}</span>{text}</div>{visual}</article>\n'
        return ('    <div class="showcase"><div class="pin"><div class="rail-ui"><span class="count"></span><span class="line"><i></i></span></div>'
                f'<div class="viewport"><div class="track">\n{out}</div></div></div></div>\n')
    if variant not in ("grid", "list"):
        raise ProfileError("work.variant must be slider, grid or list")
    out = ""
    for pr in lst:
        text, visual = work_parts(pr, ctx)
        out += (f'<article class="workcard glow">{visual}<div>{text}</div></article>\n' if variant == "grid"
                else f'<article class="workrow{"" if visual else " solo"}"><div>{text}</div>{visual}</article>\n')
    return f'    <div class="work{variant}">\n{out}    </div>\n'


def s_timeline(sec, ctx):
    lst = some(sec, "items", 12, "timeline")
    jobs = ""
    for j in lst:
        more = (" " + link(j["link"])) if j.get("link") else ""
        jobs += f'<div class="job"><div class="when">{esc(need(j, "when", "timeline"))}</div><div><h3>{esc(need(j, "title", "timeline"))}</h3><p>{esc(j.get("text", ""))}{more}</p></div></div>\n'
    row = " row" if 2 <= len(lst) <= 4 else ""
    return f'    <div class="timeline{row}" style="--n:{len(lst)}">\n{jobs}    </div>\n'


def s_steps(sec, ctx):
    steps = some(sec, "items", 5, "steps")
    li = "".join(f'<li><h3>{esc(need(x, "title", "step"))}</h3><p>{esc(need(x, "text", "step"))}</p></li>' for x in steps)
    proof = f'<div class="proof">{esc(sec["proof"])}</div>' if sec.get("proof") else ""
    return f'    <div class="ai"><ol class="steps" style="--n:{len(steps)}">{li}</ol>{proof}</div>\n'


def s_cards(sec, ctx):
    lst = some(sec, "items", 8, "cards")
    variant = need(sec, "variant", "cards")
    if variant == "tiles":
        cells = "".join(f'<li class="glow" style="--c:{tone(i)}"><b>{esc(need(x, "title", "card"))}</b><span>{esc(x.get("text", ""))}</span></li>' for i, x in enumerate(lst))
        return f'    <ul class="sources" style="--n:{ {5: 5, 6: 3}.get(len(lst), min(len(lst), 4)) }">{cells}</ul>\n'
    if variant != "list":
        raise ProfileError("cards.variant must be tiles or list")
    cells = "".join(f'<div class="principle"><h3>{esc(need(x, "title", "card"))}</h3><p>{esc(need(x, "text", "card"))}</p></div>' for x in lst)
    return f'    <div class="principles{" one" if len(lst) == 1 else ""}">{cells}</div>\n'


def s_quotes(sec, ctx):
    ctx["quotes"] = True
    q = "".join(f'<figure class="quote" style="--c:{tone(i)}"><blockquote>{esc(need(x, "quote", "quote"))}</blockquote><figcaption>{esc(need(x, "by", "quote"))}</figcaption></figure>'
                for i, x in enumerate(some(sec, "items", 6, "quotes")))
    return f'    <div class="quotes">{q}</div>\n'


def s_gallery(sec, ctx):
    shots = ""
    for x in some(sec, "items", 12, "gallery"):
        cap = f'<figcaption>{esc(x["caption"])}</figcaption>' if x.get("caption") else ""
        shots += f'<figure class="shot"><img src="{image(need(x, "image", "gallery"), ctx["base"], ctx["notes"], "gallery image")}" alt="{esc(need(x, "alt", "gallery"))}">{cap}</figure>'
    return f'    <div class="gallery">{shots}</div>\n'


def s_text(sec, ctx):
    return '    <div class="prose">' + "".join(f"<p>{esc(x)}</p>" for x in some(sec, "paragraphs", 6, "text")) + "</div>\n"


def wave(seed):
    rnd, n, bars = random.Random(seed), 96, ""
    env = [(0, .15), (.16, .38), (.3, .72), (.34, 1), (.52, .88), (.58, .34), (.68, .55), (.72, 1), (.9, .82), (1, .12)]
    for i in range(n):
        x = i / (n - 1)
        e = next(va + (vb - va) * (x - a) / (b - a) for (a, va), (b, vb) in zip(env, env[1:]) if a <= x <= b)
        bars += f'<i style="--h:{max(.07, e * (.55 + .45 * rnd.random()) * (1 if i % 4 == 0 else .82)):.2f};--i:{i}"></i>'
    return f'<div class="wave" aria-hidden="true">{bars}</div>'


EMBEDS = {  # provider: (id pattern, address, height)
    "spotify": (r"(artist|album|track|playlist)/[A-Za-z0-9]{10,40}", "https://open.spotify.com/embed/{}", 352),
    "youtube": (r"[A-Za-z0-9_-]{11}", "https://www.youtube-nocookie.com/embed/{}", 420),
    "vimeo": (r"\d{6,12}", "https://player.vimeo.com/video/{}", 420),
}


def s_media(sec, ctx):
    """A player or listening/watching link for anything: talks, reels, music, demos."""
    out = wave(sec.get("title", "")) if sec.get("audio_waveform") else ""
    e = sec.get("embed")
    if e:
        provider = need(e, "provider", "embed")
        if provider not in EMBEDS:
            raise ProfileError("embed.provider must be one of: " + ", ".join(EMBEDS))
        pattern, address, height = EMBEDS[provider]
        ident = str(need(e, "id", "embed"))
        if not re.fullmatch(pattern, ident):
            raise ProfileError(f"embed.id is not a valid {provider} id: {ident}")
        out += (f'<iframe title="{provider} player" src="{address.format(ident)}" height="{height}" loading="lazy" '
                'allow="encrypted-media; clipboard-write; fullscreen; picture-in-picture"></iframe>')
        ctx["notes"].append(f"The {provider} player loads third-party content and may set cookies. Tell the user; a plain link avoids this.")
    if sec.get("link"):
        out += link(sec["link"], "btn")
    if not out:
        raise ProfileError("a media section needs an embed, a link or audio_waveform")
    return f'    <div class="disco">{out}</div>\n'


BLOCKS = {"stats": s_stats, "skills": s_skills, "work": s_work, "timeline": s_timeline, "steps": s_steps,
          "cards": s_cards, "quotes": s_quotes, "gallery": s_gallery, "text": s_text, "media": s_media}


def ticker(sec):
    out = ""
    for cls, row in zip("ab", some(sec, "rows", 2, "ticker")):
        run = "".join(f"<span>{esc(x)}</span>" for x in row)
        out += f'<div class="ribbon {cls}"><div>{run}{run}</div></div>'
    return f'  <div class="ribbons" aria-hidden="true">{out}</div>\n\n'


def slug(text, used):
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"
    if base[0].isdigit() or base in ("art", "rot", "theme", "contact"):
        base = "s-" + base
    out, n = base, 2
    while out in used:
        out, n = f"{base}-{n}", n + 1
    used.add(out)
    return out


def contact(p, person):
    c = need(p, "contact", "profile")
    buttons = "".join(link(b, "btn" if i == 0 else "btn alt") for i, b in enumerate(items(c, "buttons", "contact", 3)))
    small = f"© {c.get('year', datetime.date.today().year)} {esc(person['name'])}"
    if c.get("email"):
        mail = c["email"]
        if not re.fullmatch(r"[^@\s<>\"?&]+@[^@\s<>\"?&]+\.[A-Za-z]{2,}", mail):
            raise ProfileError(f"contact.email does not look like an address: {mail}")
        small += f' · <a href="mailto:{esc(mail)}">{esc(mail)}</a>'
    if not buttons and not c.get("email"):
        raise ProfileError("contact needs at least one button or an email so visitors can reach the person")
    text = f"<p>{esc(c['text'])}</p>" if c.get("text") else ""
    return f'''  <footer id="contact">
    <div><h2>{esc(need(c, "title", "contact"))}</h2>{text}</div>
    <div class="cta" style="margin:0">{buttons}</div>
    <div class="small">{small}</div>
  </footer>
'''


# ---------------------------------------------------------------- page
KNOWN = {"person", "design", "theme", "hero", "sections", "contact", "meta"}


def build(p, base):
    notes = []
    unknown = sorted(set(p) - KNOWN)
    if unknown:
        raise ProfileError("unknown top-level keys (typo?): " + ", ".join(unknown))
    person = need(p, "person", "profile")
    name = need(person, "name", "person")
    d = design_of(p)
    theme = need(p, "theme", "profile")
    mode = theme.get("mode", "auto")
    if mode not in ("dark", "light", "auto"):
        raise ProfileError("theme.mode must be dark, light or auto")
    ctx = {"base": base, "notes": notes}
    used, body, nav = set(), "", []
    top = hero(p, person, d, base, notes)
    for n, sec in enumerate(need(p, "sections", "profile"), 1):
        kind = need(sec, "type", f"sections[{n}]")
        if kind == "ticker":
            body += ticker(sec)
            continue
        if kind not in BLOCKS:
            raise ProfileError(f"sections[{n}].type must be one of: ticker, " + ", ".join(BLOCKS))
        sid = slug(sec.get("nav") or sec.get("title", kind), used)
        cls = "sec stage" if sec.get("stage") else "sec"
        inner = BLOCKS[kind](sec, ctx)
        # media on a dark stage keeps its heading and player in one panel
        body += f'  <section class="{cls} is-{kind}" id="{sid}">\n    <div>\n{head(sec)}    </div>\n{inner}  </section>\n\n'
        if sec.get("nav"):  # a section joins the menu only when it is given a label
            nav.append((sid, sec["nav"]))
    nav.append(("contact", p.get("contact", {}).get("nav", "Contact")))
    meta = p.get("meta") or {}
    title = meta.get("title") or " | ".join(x for x in (name, person.get("role")) if x)
    desc = meta.get("description") or p["hero"]["summary"][:155]
    display, text_font, query = FONTS[d["fonts"]]
    leading = 1.18 if d["fonts"] in ("editorial", "classic") else 1.06
    fonts = f':root {{ --headline-leading:{leading}; --display:{display}; --body:{text_font}; --mono:"JetBrains Mono",ui-monospace,Menlo,monospace; }}\n'
    css = palette(theme) + fonts + (ASSETS / "styles.css").read_text()
    js = (ASSETS / "app.js").read_text()
    navhtml = "".join(f'<a href="#{i}">{esc(l)}</a>' for i, l in nav)
    attr = ("" if mode == "auto" else f' data-theme="{mode}"') + f' data-motion="{d["motion"]}" data-corners="{d["corners"]}"'
    aurora = '<div class="aurora" aria-hidden="true"><i></i><i></i><i></i>' + ("<b></b><b></b><b></b>" if d["motion"] == "lively" else "") + "</div>"
    page = f"""<!doctype html>
<html lang="{esc(meta.get("lang", "en"))}"{attr}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{query}&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
{css}</style>
</head>
<body>
{aurora}
<div class="bar"><div class="wrap">
  <b>{esc(name)}</b>
  <nav aria-label="Sections">{navhtml}</nav>
  <button class="toggle" id="theme" type="button" aria-label="Switch colour theme">Theme</button>
</div><div class="progress" aria-hidden="true"></div></div>

<main class="wrap">
{top}{body}{contact(p, person)}</main>

<script>
{js}</script>
</body>
</html>
"""
    notes += review(p, ctx)
    return page, notes


def review(p, ctx):
    """Things a person should look at before publishing. They never block the build."""
    notes, blob = [], json.dumps(p, ensure_ascii=False)
    if re.search(r"\b(TODO|TBD|lorem ipsum|XXX)\b", blob, re.I):
        notes.append("Placeholder text is still in the profile.")
    if re.search(r"(?<![\w/])\+?\d[\d ()-]{8,}\d(?![\w/])", re.sub(r"https?://\S+|\d{4}\s*[-–]\s*\d{4}", "", blob)):
        notes.append("Something looks like a phone number. Confirm the person wants it public.")
    if (p.get("contact") or {}).get("email"):
        notes.append("The email address will be public and can be harvested; confirm it is the one they want to publish.")
    if ctx.get("private"):
        notes.append("Private work is described. Confirm the description may be public.")
    if ctx.get("quotes"):
        notes.append("Quotes must be real, word for word, and shown with the speaker's permission.")
    badge = p.get("hero", {}).get("badge", "").lower().strip()
    if badge and badge in (p.get("person", {}).get("role", "") + " " + p.get("hero", {}).get("summary", "")).lower():
        notes.append("The badge repeats the role or summary. Say something new there or remove it.")
    words = len(p.get("hero", {}).get("summary", "").split())
    if words > 70:
        notes.append(f"Summary is {words} words; aim for 70 or fewer so it can be scanned.")
    return notes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("profile")
    ap.add_argument("--out", default="site/index.html")
    a = ap.parse_args()
    src = pathlib.Path(a.profile)
    try:
        profile = json.loads(src.read_text(encoding="utf-8"))
        page, notes = build(profile, src.resolve().parent)
    except (ProfileError, json.JSONDecodeError, FileNotFoundError) as e:
        sys.exit(f"error: {e}")
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"built {out} ({len(page) // 1024} KB)")
    for n in notes:
        print("check:", n)


if __name__ == "__main__":
    main()
