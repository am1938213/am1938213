#!/usr/bin/env python3
"""Builds the profile README cards (assets/*.svg) and README.md from the GitHub account."""
import re
import sys
from cards import ASSETS, CYCLE, PINNED, ROOT, SOCIALS, U, build_about, build_hero, build_stack, esc, get_data
from cards2 import CARD_GAP, CARD_W, build_footer, build_projects_header, build_projects_row, build_socials, build_stats_langs, build_streak


def social_buttons():
    b = []
    if SOCIALS.get("instagram"):
        b.append({"label": "Instagram", "href": SOCIALS["instagram"], "icon": "ig"})
    b.append({"label": "GitHub", "href": "https://github.com/" + U, "icon": "gh"})
    if SOCIALS.get("linkedin"):
        b.append({"label": "LinkedIn", "href": SOCIALS["linkedin"], "icon": "li"})
    if SOCIALS.get("email"):
        b.append({"label": "Email", "href": "mailto:" + SOCIALS["email"], "icon": "ml"})
    return b


def pick_projects(repos):
    by = {r["name"].lower(): r for r in repos}
    chosen = []
    for n in PINNED:
        r = by.get(str(n).lower())
        if r and r not in chosen:
            chosen.append(r)
    for r in repos:
        if len(chosen) >= 4:
            break
        if r not in chosen:
            chosen.append(r)
    return chosen[:4]


def img(src, alt, width, href=None):
    tag = '<img src="assets/%s" alt="%s" width="%s" loading="lazy" />' % (src, esc(alt), width)
    if href:
        tag = '<a href="%s">%s</a>' % (esc(href), tag)
    return tag


def apply_phase(svg, off):
    svg = re.sub(r'animation-delay:(-?[0-9.]+)s', lambda m: 'animation-delay:calc(%ss + var(--ph,0s))' % m.group(1), svg)
    if off:
        svg = svg.replace('<svg ', '<svg style="--ph:%ss" ' % round(off - CYCLE, 2), 1)
    return svg


def main():
    ASSETS.mkdir(exist_ok=True)
    d = get_data()
    projects = pick_projects(d["repos"])
    files = {
        "assets/hero.svg": build_hero(d),
        "assets/about.svg": build_about(d),
        "assets/stack.svg": build_stack(d),
        "assets/stats-langs.svg": build_stats_langs(d),
        "assets/streak.svg": build_streak(d),
    }
    rows = []
    if projects:
        files["assets/projects-header.svg"] = build_projects_header()
        for row_i in range(0, len(projects), 2):
            chunk = projects[row_i:row_i + 2]
            fn = "projects-row-%d.svg" % (row_i // 2 + 1)
            files["assets/" + fn] = build_projects_row(list(enumerate(chunk, start=row_i)))
            rows.append((fn, chunk, CARD_W * len(chunk) + CARD_GAP * (len(chunk) - 1)))
    else:
        for old in ASSETS.glob("projects-*.svg"):
            old.unlink()
    buttons = social_buttons()
    social_cards, social_w = build_socials(buttons)
    for i, svg in enumerate(social_cards):
        files["assets/social-%d.svg" % (i + 1)] = svg
    files["assets/footer.svg"] = build_footer(d)

    md = ['<div align="center">',
          '  ' + img("hero.svg", "portrait and name made of contribution squares", 900),
          '</div>', '']
    for fn, alt in (("about.svg", "about — git log --graph"), ("stack.svg", "stack"),
                    ("stats-langs.svg", "stats and languages"), ("streak.svg", "contributions and streak")):
        md += ['<div align="center">', '  ' + img(fn, alt, 900), '</div>', '']
    if projects:
        md += ['<div align="center">', '  ' + img("projects-header.svg", "projects — gh repo list --pinned", 900), '</div>', '']
    for fn, chunk, w in rows:
        alt = "projects: " + ", ".join(p["name"] for p in chunk)
        md += ['<div align="center">', '  ' + img(fn, alt, w), '</div>', '']
    md += ['<div align="center">',
           "  " + "&nbsp;&nbsp;".join(img("social-%d.svg" % (i + 1), b["label"], social_w, b["href"]) for i, b in enumerate(buttons)),
           '</div>', '']
    md += ['<div align="center">', '  ' + img("footer.svg", "git push origin main", 900), '</div>', '']
    files["README.md"] = "\n".join(md).rstrip() + "\n"

    offs = {"assets/hero.svg": 0.0, "assets/about.svg": 0.0, "assets/stack.svg": 0.5,
            "assets/stats-langs.svg": 1.0, "assets/streak.svg": 1.5, "assets/projects-header.svg": 2.0}
    for k, (fn, _, _) in enumerate(rows):
        offs["assets/" + fn] = 2.5 + k * 0.4
    for i in range(len(buttons)):
        offs["assets/social-%d.svg" % (i + 1)] = 4.4
    offs["assets/footer.svg"] = 5.0
    for rel in list(files):
        if rel.endswith(".svg"):
            files[rel] = apply_phase(files[rel], offs.get(rel, 0.0))

    for rel, content in files.items():
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        print("wrote %s (%d KB)" % (rel, len(content) // 1024))
    print("done:", d["user"].get("login"), len(d["repos"]), "repos,", len(d["commits"]), "commits,", d.get("commits_total"), "total commits")
    return 0


if __name__ == "__main__":
    sys.exit(main())
