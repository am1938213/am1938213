#!/usr/bin/env python3
"""Builds the profile README cards (assets/*.svg) and README.md from the GitHub account."""
import sys
from cards import ASSETS, PINNED, ROOT, SOCIALS, U, build_about, build_hero, build_stack, esc, get_data
from cards2 import build_project_card, build_socials, build_stats_langs, build_streak


def social_buttons():
    b = []
    if SOCIALS.get("instagram"):
        b.append({"label": "INSTAGRAM", "href": SOCIALS["instagram"], "icon": "ig"})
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


def main():
    ASSETS.mkdir(exist_ok=True)
    d = get_data()
    projects = pick_projects(d["repos"])
    if not projects:
        print("no public repositories found")
        return 1
    files = {
        "assets/hero.svg": build_hero(d),
        "assets/about.svg": build_about(d),
        "assets/stack.svg": build_stack(d),
        "assets/stats-langs.svg": build_stats_langs(d),
        "assets/streak.svg": build_streak(d),
    }
    for i, r in enumerate(projects):
        files["assets/project-%d.svg" % (i + 1)] = build_project_card(r, i)
    socials_svg, socials_w = build_socials(social_buttons())
    files["assets/socials.svg"] = socials_svg

    md = ['<div align="center">',
          '  <img src="assets/hero.svg" alt="portrait and name made of contribution squares" width="900" />',
          '</div>', '']
    for fn, alt in (("about.svg", "about \u2014 git log --graph"), ("stack.svg", "stack"),
                    ("stats-langs.svg", "stats and languages"), ("streak.svg", "contributions and streak")):
        md += ['<div align="center">', '  <img src="assets/%s" alt="%s" width="900" />' % (fn, esc(alt)), '</div>', '']
    for pair in range(0, len(projects), 2):
        parts = []
        for i, p in enumerate(projects[pair:pair + 2]):
            idx = pair + i + 1
            parts.append('<a href="%s"><img src="assets/project-%d.svg" alt="%s" width="412" /></a>' % (esc(p["html_url"]), idx, esc(p["name"])))
        md += ['<div align="center">', "  " + "&nbsp;&nbsp;".join(parts), '</div>', '']
    for b in social_buttons():
        md += ['<div align="center">', '  <a href="%s"><img src="assets/socials.svg" alt="%s" width="%d" /></a>' % (esc(b["href"]), esc(b["label"]), socials_w), '</div>', '']
    files["README.md"] = "\n".join(md).rstrip() + "\n"

    for rel, content in files.items():
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        print("wrote %s (%d KB)" % (rel, len(content) // 1024))
    print("done:", d["user"].get("login"), len(d["repos"]), "repos,", len(d["commits"]), "commits")
    return 0


if __name__ == "__main__":
    sys.exit(main())
