from cards import *
def lang_data(langs, repos=None):
    colors = ["#ff2a33", "#e8e8e8", "#ff8a8f", "#c51722", "#5c5c63", "#9a9aa2", "#ff5c64", "#b3b3b9"]
    items = [(k, v) for k, v in (langs or {}).items() if v and v > 0]
    if not items and repos:
        cnt = {}
        for r in repos:
            l = r.get("language")
            if l:
                cnt[l] = cnt.get(l, 0) + 1
        items = list(cnt.items())
    total = sum(v for _, v in items) or 1
    items.sort(key=lambda kv: (-kv[1], kv[0]))
    return [{"name": n, "pct": round(v / total * 100.0, 1), "color": colors[i % len(colors)]} for i, (n, v) in enumerate(items)]


def build_stats_langs(d):
    W, H = 900, 300
    u, repos, contrib = d["user"], d["repos"], d["contrib"]
    stats = [
        ("commits", d.get("commits_total") or (contrib.get("total") or {}).get("lastYear", 0)),
        ("PRs", d["prs"]),
        ("issues", d["issues"]),
        ("stars", sum(r.get("stargazers_count", 0) for r in repos)),
        ("repos", u.get("public_repos", len(repos))),
    ]
    maxv = max(1, max(v for _, v in stats))
    out = [svg_open(W, H, "stats and languages"), style(), panel(W, H)]
    out.append('<defs><linearGradient id="bar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff2f39"/><stop offset="1" stop-color="#c51722"/></linearGradient></defs>')
    out.append(sec_head(30, 42, "stats"))
    base = 256
    for i, (label, val) in enumerate(stats):
        cx = 32 + 396 / 5 * (i + 0.5)
        segs = max(2, round(12 * math.sqrt(val / maxv)))
        top = base - (segs * 11 + (segs - 1) * 4)
        out.append(txt(cx, top - 12, "{:,}".format(val), 19, "#fdfdff", 700, anchor="middle", cls="up", st="animation-delay:%.2fs" % (0.05 + i * 0.06)))
        for j in range(segs):
            if j == segs - 1:
                fill = "#ff5c64"
            else:
                k = (segs - 2 - j) / float(segs - 2) if segs > 2 else 0.0
                fill = "#%02x%02x%02x" % (round(242 - 86 * k), round(38 - 18 * k), round(47 - 19 * k))
            out.append('<rect x="%.1f" y="%d" width="58" height="11" rx="1" fill="%s" class="p d%d"/>' % (cx - 29, base - (j + 1) * 11 - j * 4, fill, bucket(0.14 + j * 0.05 + i * 0.05)))
        out.append(txt(cx, 280, label, 10.5, "#a8a8ae", anchor="middle", cls="up", st="animation-delay:.28s"))
    lx = 480
    out.append(sec_head(lx, 42, "languages"))
    langs = lang_data(d.get("langs"), repos)
    if not langs:
        out.append(txt(lx, 130, "No published repositories yet", 12.5, FAINT, cls="up", st="animation-delay:.12s"))
        out.append("</svg>")
        return "".join(out)
    COLS, ROWS = 12, 6
    TOTAL = COLS * ROWS
    used, cc = 0, []
    for i, l in enumerate(langs):
        if i == len(langs) - 1:
            cc.append(TOTAL - used)
        else:
            c = round(l["pct"] / 100 * TOTAL)
            used += c
            cc.append(c)
    mx, my, idx = lx, 84, 0
    for col in range(COLS):
        for row in range(ROWS):
            acc, li = 0, 0
            for j, c in enumerate(cc):
                acc += c
                if idx < acc:
                    li = j
                    break
            out.append('<rect x="%d" y="%d" width="12" height="12" rx="1" fill="%s" class="p d%d"/>' % (mx + col * 15, my + row * 15, langs[li]["color"], bucket(0.04 + idx * 0.012)))
            idx += 1
    lx2 = mx + COLS * 15 + 14
    step = 22 if len(langs) <= 7 else max(14, 176 // max(1, len(langs) - 1))
    for i, l in enumerate(langs):
        y = my + 16 + i * step
        out.append('<g class="fade" style="animation-delay:%.2fs"><rect x="%d" y="%d" width="8" height="8" rx="1" fill="%s"/>%s%s</g>' % (0.12 + i * 0.06, lx2, y - 8, l["color"], txt(lx2 + 16, y, l["name"], 11.5, "#e4e4e8"), txt(W - 30, y, "%.1f%%" % l["pct"], 11, FAINT, anchor="end")))
    out.append("</svg>")
    return "".join(out)


def build_streak(d):
    W, H = 900, 300
    contrib = d["contrib"]
    days = contrib.get("contributions") or []
    total = (contrib.get("total") or {}).get("lastYear", 0)
    ds, cur, cs0, ce, best, bs, be = calc_streaks(days)
    cells, months = build_heat(days)
    out = [svg_open(W, H, "contributions and streak"), style(), panel(W, H)]
    out.append(sec_head(30, 42, "streak"))
    hx, hy, cs, gap = 58, 86, 9, 2.5
    step = cs + gap
    for m in months:
        if m["col"] <= 48:
            out.append(txt(hx + (m["col"] - 1) * step, 78, m["label"], 10, FAINT))
    for nm, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        out.append(txt(30, hy + row * step + 8.5, nm, 9.5, FAINT))
    levels = ["#141417", "#4e1116", "#8f1b23", "#d4252f", "#ff4751"]
    for i, c in enumerate(cells):
        out.append('<rect x="%.1f" y="%.1f" width="%d" height="%d" rx="2" fill="%s" class="p d%d"/>' % (hx + c["w"] * step, hy + c["d"] * step, cs, cs, levels[c["lvl"]], bucket(0.03 + i * 0.0035)))
    sx = 672
    def plural(n):
        return "%d day" % n if n == 1 else "%d days" % n
    out.append(txt(sx, 108, "{:,}".format(total), 26, RED, 800, cls="up", st="animation-delay:.08s"))
    out.append(txt(sx, 126, "contributions this year", 10.5, "#b3b3b9", cls="up", st="animation-delay:.08s"))
    out.append(txt(sx, 182, plural(cur), 26, "#f4f4f6", 800, cls="up", st="animation-delay:.16s"))
    lab = "current streak"
    out.append(txt(sx, 200, lab, 10.5, "#b3b3b9", cls="up", st="animation-delay:.16s"))
    r1 = range_label(ds, cs0, ce) if cur else ""
    if r1:
        out.append(txt(sx + len(lab) * 6.4 + 9, 200, r1, 10.5, FAINT, cls="up", st="animation-delay:.16s"))
    out.append(txt(sx, 254, plural(best), 26, "#f4f4f6", 800, cls="up", st="animation-delay:.24s"))
    lab2 = "longest streak"
    out.append(txt(sx, 272, lab2, 10.5, "#b3b3b9", cls="up", st="animation-delay:.24s"))
    r2 = range_label(ds, bs, be) if best else ""
    if r2:
        out.append(txt(sx + len(lab2) * 6.4 + 9, 272, r2, 10.5, FAINT, cls="up", st="animation-delay:.24s"))
    out.append("</svg>")
    return "".join(out)


def wrap(s, width, size):
    per = max(8, int(width / (size * 0.6)))
    words, lines, cur = s.split(), [], ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= per:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


CARD_W, CARD_GAP = 412, 8
CARD_DEFS = '<defs><linearGradient id="cbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c0c0f"/><stop offset="1" stop-color="#08080a"/></linearGradient></defs>'


def _project_body(repo, index):
    W, H = 412, 144
    out = []
    out.append('<rect x="0.5" y="0.5" width="%d" height="%d" rx="8" fill="url(#cbg)" stroke="#1a1a1f"/>' % (W - 1, H - 1))
    g = ['<g class="up" style="animation-delay:%.2fs">' % (0.1 + index * 0.09)]
    g.append('<g transform="translate(18,17) scale(0.875)" fill="none" stroke="#8b8b92" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 2.5A1.5 1.5 0 0 1 3.5 1h7.3a1.5 1.5 0 0 1 1.5 1.5V9"/><path d="M2 2.5v9A1.5 1.5 0 0 0 3.5 13H6"/><path d="M2.8 3.2h8.2"/><circle cx="11" cy="12" r="2"/><path d="M11 14v1"/></g>')
    title = repo["name"]
    if len(title) > 26:
        title = title[:25] + "…"
    g.append(txt(40, 32, title, 15, RED, 700))
    bx = 40 + len(title) * 9 + 9
    g.append('<rect x="%.1f" y="19" width="46" height="16" rx="8" fill="none" stroke="#2b2b32"/>' % bx)
    g.append(txt(bx + 23, 30.5, "Public", 9.5, "#8f8f96", anchor="middle"))
    sn = str(repo.get("stargazers_count", 0))
    g.append(txt(W - 18, 32, sn, 11, RED, 600, anchor="end"))
    g.append('<g transform="translate(%.1f,20) scale(0.6875)" fill="%s"><path d="M8 .9l2.2 4.5 5 .7-3.6 3.5.9 5-4.5-2.4L3.5 14.6l.9-5L.8 6.1l5-.7z"/></g>' % (W - 18 - len(sn) * 6.6 - 15, RED))
    desc = (repo.get("description") or "No description yet.").strip()
    lines = wrap(desc, W - 38, 12.5)
    if len(lines) > 2:
        lines = lines[:2]
    if " ".join(lines) != desc:
        lines[-1] = lines[-1][:-1].rstrip() + "…" if len(lines[-1]) > 2 else lines[-1] + "…"
    g.append(txt(19, 64, lines[0], 12.5, "#b0b0b6"))
    if len(lines) > 1:
        g.append(txt(19, 82, lines[1], 12.5, "#b0b0b6"))
    tags = ([repo["language"]] if repo.get("language") else []) + [t for t in (repo.get("topics") or []) if t != repo.get("language")]
    tx = 19
    for t in tags[:4]:
        g.append('<rect x="%d" y="112" width="7" height="7" fill="%s"/>' % (tx, RED))
        g.append(txt(tx + 13, 120, t, 11, "#c2c2c8"))
        tx += 13 + len(t) * 6.6 + 13
    g.append("</g>")
    out.append("".join(g))
    return "".join(out)


def build_project_card(repo, index):
    W, H = 412, 144
    return svg_open(W, H, "project " + repo["name"]) + style() + CARD_DEFS + _project_body(repo, index) + "</svg>"


def build_projects_row(items):
    W, H = CARD_W * len(items) + CARD_GAP * (len(items) - 1), 144
    label = "projects: " + ", ".join(r["name"] for _, r in items)
    out = [svg_open(W, H, label), style(), CARD_DEFS]
    for k, (i, r) in enumerate(items):
        out.append('<g transform="translate(%d,0)">%s</g>' % (k * (CARD_W + CARD_GAP), _project_body(r, i)))
    out.append("</svg>")
    return "".join(out)


ICONS = {
    "gh": '<path fill="#e8e8ec" d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56v-2.17c-3.2.7-3.87-1.37-3.87-1.37-.52-1.33-1.28-1.68-1.28-1.68-1.05-.72.08-.71.08-.71 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.23-1.28-5.23-5.68 0-1.26.45-2.28 1.19-3.09-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11 11 0 0 1 5.8 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.83 1.19 3.09 0 4.41-2.69 5.38-5.25 5.67.41.36.78 1.06.78 2.14v3.17c0 .31.21.68.8.56A11.51 11.51 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5z"/>',
    "ig": '<g fill="none" stroke="#ff3b5c" stroke-width="2"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.4"/><circle cx="17.6" cy="6.4" r="1.2" fill="#ff3b5c" stroke="none"/></g>',
    "li": '<path fill="#4aa3ff" d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.06c.53-1 1.82-2.05 3.75-2.05 4 0 4.74 2.64 4.74 6.07V21h-4v-5.5c0-1.31-.02-3-1.83-3-1.83 0-2.11 1.43-2.11 2.9V21H9z"/>',
    "ml": '<g fill="none" stroke="#c9c9cf" stroke-width="2"><rect x="2.5" y="4.5" width="19" height="15" rx="2"/><path d="M3.5 6.5L12 13l8.5-6.5"/></g>',
}


def build_socials(buttons):
    bw, bh = 210, 46
    cards = []
    for b in buttons:
        out = [svg_open(bw, bh, b["label"]), style(False)]
        sx = (bw - (22 + 9 + len(b["label"]) * 8.6)) / 2
        out.append('<g transform="translate(%.1f,12) scale(0.9167)">%s</g>' % (sx, ICONS[b["icon"]]))
        out.append(txt(sx + 31, 29.5, b["label"], 14, "#e6e6ea", 700))
        out.append("</svg>")
        cards.append("".join(out))
    return cards, bw


def build_projects_header():
    W, H = 900, 62
    out = [svg_open(W, H, "projects"), style(), panel(W, H)]
    out.append(sec_head(30, 34, "projects", "gh repo list --pinned"))
    out.append("</svg>")
    return "".join(out)


def build_footer(d):
    W, H = 900, 120
    total = (d["contrib"].get("total") or {}).get("lastYear", 0)
    out = [svg_open(W, H, "git push origin main"), style(), panel(W, H)]
    out.append(txt(30, 33, "$", 15, RED, 700))
    out.append(txt(49, 33, "git push", 15, "#f4f4f6", 700))
    out.append(txt(49 + len("git push") * 9 + 9, 33, "origin main", 15, "#d2d2d7", 700))
    out.append(txt(30, 58, "Writing objects: 100%% (%s/%s), done." % ("{:,}".format(total), "{:,}".format(total)), 12.5, "#c6c6cb", cls="up", st="animation-delay:.08s"))
    out.append(txt(W - 30, 58, "Everything up-to-date", 11.5, RED, anchor="end", cls="up", st="animation-delay:.08s"))
    n = 44
    sw, gap = 12, 6
    x0 = 30
    for i in range(n):
        on = i < n - 3
        out.append('<rect x="%d" y="78" width="%d" height="%d" rx="1" fill="%s" class="p d%d"/>' % (x0 + i * (sw + gap), sw, sw, RED if on else "#3a0d11", bucket(0.12 + i * 0.025)))
    out.append("</svg>")
    return "".join(out)
