import base64, io, json, math, os, random, re, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape as _e
from PIL import Image, ImageDraw, ImageFont

U = "am1938213"
ROLE = "Full stack developer who builds cinematic portfolio sites"
LOCATION = "Bengaluru, India"
PINNED = ["mari-birthday", "National-training-programme-V2", "Eid-al-Adha-V1", "National-training-programme-V1"]
SOCIALS = {"instagram": "https://instagram.com/neev_builds", "linkedin": "https://linkedin.com/in/neevbuilds", "email": "hello@neevbuilds.com"}
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CACHE = Path(__file__).resolve().parent / ".cache"
API = "https://api.github.com"
CA = "https://github-contributions-api.jogruber.de/v4"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
BG = "#070709"; PANEL = "#0b0b0d"; LINE = "#17171b"; RED = "#ff2a33"; RED_DIM = "#7a141a"
MUTED = "#85858c"; FAINT = "#5c5c63"
FONT = "'JetBrains Mono','JBM',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
TTF = "https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/fonts/ttf/JetBrainsMono-ExtraBold.ttf"
WOFF = "https://fonts.gstatic.com/s/jetbrainsmono/v24/tDbv2o-flEEny0FZhsfKu5WU4zr3E_BX0PnT8RD8yKwBNntkaToggR7BYRbKPxDcwg.woff2"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
DEV = {
    "JavaScript": ("javascript/javascript-original", "JS"), "TypeScript": ("typescript/typescript-original", "TS"),
    "HTML": ("html5/html5-original", "H5"), "CSS": ("css3/css3-original", "C3"), "SCSS": ("sass/sass-original", "Sc"),
    "Python": ("python/python-original", "Py"), "Java": ("java/java-original", "Jv"), "C": ("c/c-original", "C"),
    "C++": ("cplusplus/cplusplus-original", "C+"), "C#": ("csharp/csharp-original", "C#"),
    "Go": ("go/go-original-wordmark", "Go"), "Rust": ("rust/rust-original", "Rs"), "Ruby": ("ruby/ruby-original", "Rb"),
    "PHP": ("php/php-original", "PH"), "Shell": ("bash/bash-original", "Sh"), "Swift": ("swift/swift-original", "Sw"),
    "Kotlin": ("kotlin/kotlin-original", "Kt"), "Dart": ("dart/dart-original", "Da"), "Vue": ("vuejs/vuejs-original", "Vu"),
    "Svelte": ("svelte/svelte-original", "Sv"), "Lua": ("lua/lua-original", "Lu"), "R": ("r/r-original", "R"),
    "Dockerfile": ("docker/docker-original", "Do"), "Jupyter Notebook": ("jupyter/jupyter-original", "Jp"),
    "PowerShell": ("powershell/powershell-original", "PS"),
}
# Stack and languages taken from https://ayham-portfolio.pages.dev/ ("stack I ship with")
DEMO = ["Python", "JavaScript", "Java", "Dart", "HTML", "CSS", "Flutter", "Node.js", "SQL", "React", "Next.js", "Three.js", "AI Tools", "Claude", "ChatGPT", "Gemini", "n8n", "Git", "Docker", "Vercel", "Figma"]
DEMO_SLUG = {"Flutter": "flutter/flutter-original", "Node.js": "nodejs/nodejs-original", "SQL": "mysql/mysql-original", "React": "react/react-original", "Next.js": "nextjs/nextjs-original", "Three.js": "threejs/threejs-original", "Claude": "https://cdn.jsdelivr.net/npm/@lobehub/icons-static-svg@latest/icons/claude-color.svg", "ChatGPT": "https://cdn.jsdelivr.net/npm/@lobehub/icons-static-svg@latest/icons/openai.svg", "Gemini": "https://cdn.jsdelivr.net/npm/@lobehub/icons-static-svg@latest/icons/gemini-color.svg", "n8n": "n8n/n8n-original", "Docker": "docker/docker-original", "Figma": "figma/figma-original", "Git": "git/git-original", "Vercel": "vercel/vercel-original"}
DEMO_SVG = {"AI Tools": '<path fill="#ff5c64" d="M10.5 2.2l2.1 6.2 6.2 2.1-6.2 2.1-2.1 6.2-2.1-6.2-6.2-2.1 6.2-2.1z"/><path fill="#ff2a33" d="M19.2 1.8l.9 2.4 2.4.9-2.4.9-.9 2.4-.9-2.4-2.4-.9 2.4-.9z"/>'}
DEMO_FB = {"Flutter": "Fl", "Node.js": "No", "SQL": "SQL", "AI Tools": "AI", "React": "Re", "Next.js": "Nx", "Three.js": "3j", "Claude": "Cl", "ChatGPT": "GP", "Gemini": "GM", "n8n": "n8", "Docker": "Do", "Figma": "Fi", "Git": "Gi", "Vercel": "Vc"}
LANGUAGES = [("Python", 24.0), ("JavaScript", 22.0), ("HTML", 16.0), ("CSS", 14.0), ("Java", 12.0), ("Dart", 12.0)]


def esc(s):
    return _e(str(s), {'"': "&quot;"})


def fetch(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-cards"})
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def api(url):
    h = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        h["Authorization"] = "Bearer " + TOKEN
    return json.loads(fetch(url, h).decode("utf-8"))


def cached(url, name):
    CACHE.mkdir(exist_ok=True)
    p = CACHE / name
    if p.exists() and p.stat().st_size > 0:
        return p.read_bytes()
    d = fetch(url)
    p.write_bytes(d)
    return d


def woff_uri():
    try:
        return "data:font/woff2;base64," + base64.b64encode(cached(WOFF, "jbmono.woff2")).decode("ascii")
    except Exception as e:
        print("font fetch failed:", e)
        return ""


def font_ttf():
    CACHE.mkdir(exist_ok=True)
    p = CACHE / "jb800.ttf"
    if not p.exists() or p.stat().st_size == 0:
        p.write_bytes(fetch(TTF))
    return p


CYCLE = 6.0
TAIL = 0.4


def _pct(t):
    s = "%.2f" % (t / CYCLE * 100.0)
    return s.rstrip("0").rstrip(".")


def _kf(name, frm, to, dur, ease):
    return "@keyframes %s{0%%{%s;animation-timing-function:%s}%s%%{%s}%s%%{%s;animation-timing-function:ease-out}100%%{%s;opacity:0}}" % (
        name, frm, ease, _pct(dur), to, _pct(CYCLE - TAIL), to, to)


DELAYS = "\n".join(".d%d{animation-delay:calc(%.2fs + var(--ph,0s))}" % (i, i * 0.05) for i in range(41))
KEYS = "".join([
    _kf("pop", "opacity:0;transform:scale(.2)", "opacity:1;transform:scale(1)", 0.48, "cubic-bezier(.2,.8,.25,1)"),
    _kf("lock", "opacity:.25;transform:translate(var(--dx,0px),var(--dy,0px)) scale(.35)", "opacity:1;transform:translate(0px,0px) scale(1)", 0.62, "cubic-bezier(.2,.8,.25,1)"),
    _kf("rowin", "opacity:0;transform:translateX(-14px)", "opacity:1;transform:translateX(0px)", 0.45, "cubic-bezier(.2,.8,.25,1)"),
    _kf("up", "opacity:0;transform:translateY(8px)", "opacity:1;transform:translateY(0px)", 0.55, "ease"),
    _kf("fade", "opacity:0", "opacity:1", 0.5, "ease"),
    _kf("grow", "transform:scaleY(0)", "transform:scaleY(1)", 0.9, "cubic-bezier(.3,.7,.3,1)"),
] + [
    "@keyframes popH{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:scale(1)}}",
    "@keyframes lockH{from{opacity:.25;transform:translate(var(--dx,0px),var(--dy,0px)) scale(.35)}to{opacity:1;transform:translate(0px,0px) scale(1)}}",
    "@keyframes rowinH{from{opacity:0;transform:translateX(-14px)}to{opacity:1;transform:translateX(0px)}}",
    "@keyframes upH{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0px)}}",
    "@keyframes fadeH{from{opacity:0}to{opacity:1}}",
    "@keyframes growH{from{transform:scaleY(0)}to{transform:scaleY(1)}}",
])
MOTION = """
text{font-family:%s}
.p{animation:pop %ss both infinite}
.n{animation:lock %ss both infinite;transform-box:fill-box;transform-origin:50%% 50%%}
.t{animation:pop %ss both infinite;transform-box:fill-box;transform-origin:50%% 50%%}
.row{animation:rowin %ss both infinite}
.up{animation:up %ss both infinite}
.fade{animation:fade %ss both infinite}
.grow{animation:grow %ss both infinite;transform-box:fill-box;transform-origin:50%% 0%%}
svg:hover{--ph:0s!important}
svg:hover .p{animation-name:popH;animation-duration:.48s;animation-timing-function:cubic-bezier(.2,.8,.25,1);animation-iteration-count:1}
svg:hover .n{animation-name:lockH;animation-duration:.62s;animation-timing-function:cubic-bezier(.2,.8,.25,1);animation-iteration-count:1}
svg:hover .t{animation-name:popH;animation-duration:.5s;animation-timing-function:cubic-bezier(.2,.8,.25,1);animation-iteration-count:1}
svg:hover .row{animation-name:rowinH;animation-duration:.45s;animation-timing-function:cubic-bezier(.2,.8,.25,1);animation-iteration-count:1}
svg:hover .up{animation-name:upH;animation-duration:.55s;animation-timing-function:ease;animation-iteration-count:1}
svg:hover .fade{animation-name:fadeH;animation-duration:.5s;animation-timing-function:ease;animation-iteration-count:1}
svg:hover .grow{animation-name:growH;animation-duration:.9s;animation-timing-function:cubic-bezier(.3,.7,.3,1);animation-iteration-count:1}
%s
.inv{filter:invert(1) brightness(1.4)}
%s
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
""" % (FONT, CYCLE, CYCLE, CYCLE, CYCLE, CYCLE, CYCLE, CYCLE, KEYS, DELAYS)


def style(font=True):
    css = MOTION
    if font:
        uri = woff_uri()
        if uri:
            css = "@font-face{font-family:'JBM';font-style:normal;font-weight:100 900;src:url(%s) format('woff2')}\n" % uri + css
    return "<style>" + css + "</style>"


def svg_open(w, h, label):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (w, h, w, h, esc(label))


def panel(w, h, rx=12):
    return '<rect x="0.5" y="0.5" width="%d" height="%d" rx="%d" fill="%s" stroke="#15151b"/>' % (w - 1, h - 1, rx, BG)


def txt(x, y, s, size, fill, weight=400, anchor="start", cls="", st="", op=None):
    o = ' opacity="%s"' % op if op is not None else ""
    c = ' class="%s"' % cls if cls else ""
    q = ' style="%s"' % st if st else ""
    return '<text x="%.1f" y="%.1f" font-size="%s" font-weight="%d" fill="%s" text-anchor="%s"%s%s%s>%s</text>' % (x, y, size, weight, fill, anchor, o, c, q, esc(s))


def sec_head(x, cy, name, cmd=""):
    out = ['<rect x="%d" y="%.1f" width="9" height="9" fill="%s"/>' % (x, cy - 4.5, RED)]
    nx = x + 19
    out.append(txt(nx, cy + 5.3, name, 15, "#f4f4f6", 700))
    if cmd:
        out.append(txt(nx + len(name) * 9 + 14, cy + 4.4, cmd, 12.5, FAINT))
    return "".join(out)


def clamp(v, a, b):
    return max(a, min(b, v))


def bucket(t):
    return min(40, max(0, int(round(t / 0.05))))


def get_data():
    u = api(API + "/users/" + U)
    repos = [r for r in api(API + "/users/" + U + "/repos?per_page=100&sort=pushed&type=owner") if not r.get("fork") and r.get("name", "").lower() != U.lower()]
    try:
        events = api(API + "/users/" + U + "/events/public?per_page=100")
    except Exception:
        events = []
    def cnt(kind):
        try:
            return api(API + "/search/issues?q=author:%s+type:%s&per_page=1" % (U, kind)).get("total_count", 0)
        except Exception:
            return 0
    prs, issues = cnt("pr"), cnt("issue")
    try:
        commits_total = api(API + "/search/commits?q=author:%s&per_page=1" % U).get("total_count", 0)
    except Exception:
        commits_total = 0
    contrib = json.loads(fetch(CA + "/" + U + "?y=last").decode("utf-8"))
    avatar = fetch(u["avatar_url"] + ("&" if "?" in u["avatar_url"] else "?") + "s=160")
    langs = {}
    for r in repos:
        try:
            for k, v in api(API + "/repos/%s/%s/languages" % (U, r["name"])).items():
                langs[k] = langs.get(k, 0) + int(v)
        except Exception:
            continue
    commits = []
    for ev in events or []:
        if ev.get("type") != "PushEvent":
            continue
        for c in (ev.get("payload") or {}).get("commits") or []:
            commits.append({"sha": c.get("sha", ""), "msg": (c.get("message") or "").split("\n")[0], "date": ev.get("created_at", "")})
    if not commits:
        for r in repos[:3]:
            try:
                for c in api(API + "/repos/%s/%s/commits?author=%s&per_page=6" % (U, r["name"], U)):
                    commits.append({"sha": c.get("sha", ""), "msg": ((c.get("commit") or {}).get("message") or "").split("\n")[0], "date": ((c.get("commit") or {}).get("author") or {}).get("date", "")})
                if commits:
                    break
            except Exception:
                continue
    return {"user": u, "repos": repos, "commits": commits[:6], "commits_total": commits_total, "prs": prs, "issues": issues, "contrib": contrib, "avatar": avatar, "langs": langs}


def rel_date(iso):
    try:
        d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except Exception:
        return ""
    days = (datetime.now(timezone.utc) - d).days
    if days <= 0:
        return "today"
    if days == 1:
        return "yesterday"
    if days < 7:
        return "this week"
    if days < 14:
        return "last week"
    return "%s %d" % (MONTHS[d.month - 1], d.year)


def calc_streaks(days):
    ds = sorted([d for d in days if d.get("date")], key=lambda d: d["date"])
    n = len(ds)
    end = n - 1
    if end >= 0 and not ds[end].get("count"):
        end -= 1
    cur, i = 0, end
    while i >= 0 and ds[i].get("count", 0) > 0:
        cur += 1
        i -= 1
    best, bs, run = 0, 0, 0
    for k in range(n):
        if ds[k].get("count", 0) > 0:
            run += 1
            if run > best:
                best, bs = run, k - run + 1
        else:
            run = 0
    return ds, cur, i + 1, end, best, bs, bs + best - 1


def range_label(ds, a, b):
    if a < 0 or b < 0 or a >= len(ds) or b >= len(ds) or b < a:
        return ""
    def f(s):
        y, m, d = s.split("-")
        return "%s %d" % (MONTHS[int(m) - 1], int(d))
    A, B = f(ds[a]["date"]), f(ds[b]["date"])
    return A if A == B else A + " \u2013 " + B


def build_heat(days):
    by = {d["date"]: d for d in days if d.get("date")}
    today = date.today()
    start = today - timedelta(days=(today.weekday() + 1) % 7) - timedelta(weeks=51)
    cells, months = [], []
    for w in range(52):
        for d in range(7):
            t = start + timedelta(days=w * 7 + d)
            rec = by.get(t.isoformat())
            lvl = 0 if (t > today or not rec) else clamp(int(rec.get("level", 0)), 0, 4)
            cells.append({"w": w, "d": d, "lvl": lvl})
            if t.day == 1:
                months.append({"label": MONTHS[t.month - 1], "col": w + 1})
    return cells, months


def build_hero(d):
    u, avatar = d["user"], d["avatar"]
    W, H = 900, 380
    name = (u.get("name") or u.get("login") or U).upper()
    role = ROLE
    loc = LOCATION
    rnd = random.Random(1337)
    out = [svg_open(W, H, name + " — portrait and name made of squares"), style(), panel(W, H)]
    out.append('<defs><radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ff2a33" stop-opacity=".22"/><stop offset="1" stop-color="#ff2a33" stop-opacity="0"/></radialGradient></defs>')
    out.append('<ellipse cx="180" cy="190" rx="170" ry="160" fill="url(#glow)"/>')
    img = Image.open(io.BytesIO(avatar)).convert("RGB")
    iw, ih = img.size
    side = min(iw, ih)
    sx, sy = (iw - side) // 2, int((ih - side) * 0.32)
    px = img.crop((sx, sy, sx + side, sy + side)).resize((42, 42), Image.LANCZOS).load()
    corners = [px[x, y] for x in (0, 41) for y in (0, 41)]
    bgc = tuple(sum(c[i] for c in corners) / 4.0 for i in range(3))
    cells = {}
    for cy in range(42):
        for cx in range(42):
            r, g, b = px[cx, cy]
            if math.sqrt((r - bgc[0]) ** 2 + (g - bgc[1]) ** 2 + (b - bgc[2]) ** 2) < 45:
                continue
            cells[(cx, cy)] = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    if len(cells) < 10:
        cells = {}
        for cy in range(42):
            for cx in range(42):
                r, g, b = px[cx, cy]
                cells[(cx, cy)] = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    vals = sorted(cells.values())
    lo, hi = vals[max(0, len(vals) // 50)], vals[min(len(vals) - 1, len(vals) - len(vals) // 50)]
    if hi - lo < 0.08:
        lo, hi = 0.0, 1.0
    PX, PY, PS, gap = 30, 40, 300, 1.6
    cell = PS / 42.0
    for (cx, cy) in sorted(cells):
        lum = cells[(cx, cy)]
        lvl = clamp((lum - lo) / (hi - lo), 0, 1)
        if lvl <= 0.02:
            continue
        k = math.pow(lvl, 0.6)
        r = round(45 + 210 * k); g = round(10 + 52 * k * k); b = round(12 + 48 * k * k)
        delay = 0.05 + cx * 0.017 + cy * 0.008 + rnd.random() * 0.28
        out.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#%02x%02x%02x" class="p d%d"/>' % (PX + cx * cell + gap / 2, PY + cy * cell + gap / 2, cell - gap, cell - gap, r, g, b, bucket(delay)))
    W0, H0, STEP = 560, 190, 9
    n = len(name)
    size = 134
    tw = n * size * 0.6 + max(0, n - 1) * 4
    if tw > W0 - 26:
        size = int(size * (W0 - 26) / tw)
        tw = n * size * 0.6 + max(0, n - 1) * 3
    spacing = 4 if size >= 130 else 3
    font = ImageFont.truetype(str(font_ttf()), size)
    off = Image.new("L", (W0, H0), 0)
    dr = ImageDraw.Draw(off)
    x = (W0 - tw) / 2
    for ch in name:
        dr.text((x, H0 / 2), ch, font=font, fill=255, anchor="lm")
        x += size * 0.6 + spacing
    ox = off.load()
    cols, rows = W0 // STEP, H0 // STEP
    NX, NY, S = 370, 95, 500.0 / W0
    half = (STEP - 1.4) / 2
    rnd2 = random.Random(42)
    for ry in range(rows):
        for rx in range(cols):
            if ox[min(W0 - 1, rx * STEP + STEP // 2), min(H0 - 1, ry * STEP + STEP // 2)] < 120:
                continue
            tx = NX + (rx * STEP + STEP / 2) * S
            ty = NY + (ry * STEP + STEP / 2) * S
            delay = 0.55 + (rx / cols) * 0.55 + rnd2.random() * 0.32
            dx = (rnd2.random() * 2 - 1) * 26
            dy = (rnd2.random() * 2 - 1) * 18
            s = half * 2 * S * 0.94
            out.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#ff3039" class="n d%d" style="--dx:%.0fpx;--dy:%.0fpx"/>' % (tx - s / 2, ty - s / 2, s, s, bucket(delay), dx, dy))
    rsize = 17
    if len(role) * rsize * 0.6 > 484:
        rsize = max(10, int(484 / (len(role) * 0.6)))
    out.append(txt(370, 306.5, role, rsize, "#f1f1f3", 700, cls="up", st="animation-delay:1.35s"))
    if loc:
        loc_short = loc if len(loc) <= 54 else loc[:53].rstrip() + "…"
        out.append('<rect x="370" y="331" width="7" height="7" fill="%s" class="up" style="animation-delay:1.5s"/>' % RED)
        out.append(txt(386, 339.5, loc_short, 13.5, "#e8e8ec", 700, cls="up", st="animation-delay:1.5s"))
    out.append("</svg>")
    return "".join(out)


def build_about(d):
    W = 900
    commits = d["commits"] or [{"sha": "0000000", "msg": "init: @" + U + " on GitHub", "date": ""}]
    rows = []
    for i, c in enumerate(commits[:6]):
        msg = c["msg"] or "update"
        if len(msg) > 66:
            msg = msg[:65].rstrip() + "…"
        rows.append({"hash": (c["sha"] or "")[:7], "head": i == 0, "msg": msg, "date": rel_date(c["date"])})
    top0, rh = 78, 44
    H = top0 + len(rows) * rh + 14
    out = [svg_open(W, H, "about — git log --graph"), style(), panel(W, H)]
    out.append(sec_head(30, 42, "about", "git log --graph"))
    lx = 38
    ms = 14
    cy0 = top0 + 22
    cy_last = top0 + (len(rows) - 1) * rh + 22
    out.append('<rect x="%.2f" y="%d" width="2.2" height="%d" fill="%s" class="grow" style="animation-delay:.05s"/>' % (lx - 1.1, cy0 - 12, cy_last - (cy0 - 12), RED))
    for i, r in enumerate(rows):
        top = top0 + i * rh
        g = ['<g class="row" style="animation-delay:%.2fs">' % (0.1 + i * 0.08)]
        if i == 0:
            g.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s" stroke="%s" stroke-width="2.2"/>' % (lx - ms / 2, top + 22 - ms / 2, ms, ms, BG, RED))
        else:
            g.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s"/>' % (lx - ms / 2, top + 22 - ms / 2, ms, ms, RED))
        base = top + 27
        g.append(txt(62, base, r["hash"], 15, "#e6e6ea", 700))
        cur = 62 + len(r["hash"]) * 9.0 + 9
        if r["head"]:
            label = "(HEAD \u2192 main)"
            g.append(txt(cur, base, label, 13.5, RED, 700))
            cur += len(label) * 8.1 + 9
        g.append(txt(cur, base, r["msg"], 14.5, "#e4e4e8", 600))
        g.append(txt(W - 30, base - 1, r["date"], 12, FAINT, anchor="end"))
        g.append("</g>")
        out.append("".join(g))
    out.append("</svg>")
    return "".join(out)


def devicon(slug, prefix):
    try:
        url = slug if slug.startswith("http") else "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/" + slug + ".svg"
        raw = fetch(url).decode("utf-8")
    except Exception:
        return None, "0 0 128 128"
    vb = re.search(r'viewBox="([^"]+)"', raw)
    vb = vb.group(1) if vb else "0 0 128 128"
    raw = re.sub(r"<\?xml[^>]*\?>", "", raw)
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    raw = re.sub(r"<title>.*?</title>", "", raw, flags=re.S)
    root = re.search(r"<svg([^>]*)>", raw)
    root = root.group(1) if root else ""
    m = re.search(r"<svg[^>]*>(.*)</svg>", raw, flags=re.S)
    inner = m.group(1) if m else raw
    inner = re.sub(r'id="([^"]+)"', lambda mm: 'id="%s%s"' % (prefix, mm.group(1)), inner)
    inner = re.sub(r'url\(#([^)]+)\)', lambda mm: "url(#%s%s)" % (prefix, mm.group(1)), inner)
    inner = re.sub(r'href="#([^"]+)"', lambda mm: 'href="#%s%s"' % (prefix, mm.group(1)), inner)
    attrs = ""
    if "currentColor" in raw:
        inner = inner.replace("currentColor", "#e8e8ec")
        if "currentColor" in root:
            attrs += ' fill="#e8e8ec"'
    fr = re.search(r'fill-rule="([^"]+)"', root)
    if fr:
        attrs += ' fill-rule="%s"' % fr.group(1)
    if attrs:
        inner = "<g%s>%s</g>" % (attrs, inner)
    return inner, vb


def stack_tiles(repos):
    tiles = []
    for nm in DEMO:
        dv = DEV.get(nm)
        slug = dv[0] if dv else DEMO_SLUG.get(nm, "")
        fb = dv[1] if dv else DEMO_FB.get(nm, nm[:2].upper())
        tiles.append({"n": nm, "s": slug, "fb": fb, "svg": DEMO_SVG.get(nm, ""), "inv": nm in ("Next.js", "Vercel")})
    return tiles


def build_stack(d):
    W = 900
    tiles = stack_tiles(d["repos"])
    rows = (len(tiles) + 7) // 8
    top0, th = 78, 92
    H = top0 + rows * th + (rows - 1) * 12 + 26
    out = [svg_open(W, H, "stack"), style(), panel(W, H)]
    out.append(sec_head(30, 42, "stack", "ls ~/stack | wc -l %d" % len(tiles)))
    tw = (W - 60 - 7 * 12) / 8.0
    for i, t in enumerate(tiles):
        col, row = i % 8, i // 8
        x = 30 + col * (tw + 12)
        y = top0 + row * (th + 12)
        cx = x + tw / 2
        g = ['<g class="t" style="animation-delay:%.2fs">' % (0.1 + i * 0.035)]
        inner, vb = (None, "0 0 128 128")
        if t.get("svg"):
            inner, vb = t["svg"], "0 0 24 24"
        elif t["s"]:
            inner, vb = devicon(t["s"], "i%d-" % i)
        if inner:
            inv = ' class="inv"' if t.get("inv") else ""
            g.append('<svg x="%.1f" y="%d" width="44" height="44" viewBox="%s"%s>%s</svg>' % (cx - 22, y + 14, vb, inv, inner))
        else:
            g.append('<rect x="%.1f" y="%d" width="36" height="36" rx="5" fill="#1b1114" stroke="rgba(255,42,51,0.35)"/>' % (cx - 18, y + 18))
            g.append(txt(cx, y + 41.5, t["fb"], 12, RED, 700, anchor="middle"))
        g.append(txt(cx, y + th - 12, t["n"], 12.5, "#e6e6ea", 700, anchor="middle"))
        g.append("</g>")
        out.append("".join(g))
    out.append("</svg>")
    return "".join(out)
