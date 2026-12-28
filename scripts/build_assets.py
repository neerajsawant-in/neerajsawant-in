#!/usr/bin/env python3
"""Draw every image used in README.md, in a light and a dark version.

    python3 scripts/build_assets.py

Standard library only. Edit PROJECTS, LINKS or FOCUS below and run it again.
Any failed download stops the script before a file is written, so the last
good images stay in place.
"""
import html
import json
import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

USER = "neerajsawant-in"
OUT = Path(__file__).resolve().parent.parent / "assets"

FOCUS = ["agentic AI", "web & mobile apps", "cyber security"]

LINKS = [
    ("portfolio", "Portfolio"),
    ("resume", "Resume"),
    ("linkedin", "LinkedIn"),
    ("leetcode", "LeetCode"),
    ("x", "X"),
    ("instagram", "Instagram"),
    ("email", "Email"),
]

# file name, title, up to two description lines, footer
PROJECTS = [
    ("blueroute", "Blueroute", ["Website for a truck transport and", "logistics company"], "TypeScript"),
    ("swatchx", "SwatchX", ["Intelligent framework for classifying", "and managing plastic waste"], "JavaScript, AI service"),
    ("pod-studio", "POD Studio", ["Turns an Excel sheet of deliveries into", "Proof of Delivery workbooks"], "Python"),
    ("elocker", "eLocker", ["Secure cloud file storage on AWS with", "end-to-end encryption"], "AWS, CSS"),
    ("movie-review", "Movie Review App", ["Browse, rate and review films, with cast,", "synopsis and trailers"], "Flutter, Dart"),
    ("coding-focus", "Coding Focus", ["Chrome extension that blocks distracting", "sites during focus sessions"], "JavaScript"),
]

# Build files that Flutter generates, not code anyone wrote.
IGNORED_LANGUAGES = {"CMake"}

THEMES = {
    "dark": dict(bg="#1a1b26", bar="#24283b", line="#343a55", fg="#c0caf5", muted="#8c95bf",
                 accent="#7aa2f7", on_accent="#1a1b26", string="#9ece6a", key="#ff9e64",
                 heat=["#24283b", "#2f4678", "#456ab5", "#6a95ef", "#b4ceff"]),
    "light": dict(bg="#f7f8fc", bar="#e6e9f4", line="#cdd2e4", fg="#24283b", muted="#59607f",
                  accent="#2e5fd0", on_accent="#ffffff", string="#456619", key="#9c4510",
                  heat=["#e6e9f4", "#b5c9f6", "#7d9fec", "#4874d9", "#1f429c"]),
}

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
esc = html.escape


def text(x, y, value, size, fill, font=SANS, weight=400, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{esc(font)}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" {extra}>{esc(value)}</text>')


def svg(width, height, title, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" xml:space="preserve">'
            f"<title>{esc(title)}</title><style>{style}</style>\n" + "\n".join(body) + "\n</svg>\n")


def panel(width, height, c):
    return (f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" '
            f'fill="{c["bg"]}" stroke="{c["line"]}"/>')


def hero(c):
    w, h, left = 840, 350, 74
    b = [panel(w, h, c),
         f'<path d="M1 40V11a10 10 0 0 1 10-10h818a10 10 0 0 1 10 10v29z" fill="{c["bar"]}"/>',
         f'<rect x="20" y="8" width="176" height="33" rx="6" fill="{c["bg"]}"/>',
         text(38, 30, "neeraj.lua", 18, c["fg"], MONO)]
    for n, y in enumerate([80, 130, 180, 222, 264], 1):
        b.append(text(44, y, str(n), 18, c["muted"], MONO, extra='text-anchor="end"'))
    b.append(text(left, 80, "-- Mumbai, India", 20, c["muted"], MONO))
    b.append(text(left - 4, 158, "Neeraj Sawant", 78, c["fg"], SANS, 700))

    def assign(y, key, value, extra=""):
        return (f'<text x="{left}" y="{y}" font-family="{esc(MONO)}" font-size="22" {extra}>'
                f'<tspan fill="{c["key"]}">{key}</tspan><tspan fill="{c["muted"]}"> = </tspan>'
                f'<tspan fill="{c["string"]}">"{esc(value)}"</tspan></text>')

    b.append(assign(222, "role ", "Software Development Engineer"))
    for i, item in enumerate(FOCUS):
        b.append(assign(264, "focus", item, f'class="f f{i}"'))
    b += [f'<rect x="1" y="292" width="838" height="30" fill="{c["bar"]}"/>',
          f'<rect x="1" y="292" width="104" height="30" fill="{c["accent"]}"/>',
          text(53, 313, "NORMAL", 17, c["on_accent"], MONO, 700, 'text-anchor="middle"'),
          text(122, 313, "main", 17, c["fg"], MONO),
          text(820, 313, "i use neovim btw", 17, c["muted"], MONO, extra='text-anchor="end"'),
          text(20, 341, ":", 17, c["fg"], MONO),
          f'<rect class="cursor" x="32" y="327" width="10" height="17" fill="{c["accent"]}"/>']
    step = 100 / len(FOCUS)
    total = 3.5 * len(FOCUS)
    style = (".f{opacity:0}.f0{opacity:1}"
             "@media (prefers-reduced-motion:no-preference){"
             f"@keyframes show{{0%{{opacity:0}}3%,{step - 3:.1f}%{{opacity:1}}{step:.1f}%,100%{{opacity:0}}}}"
             "@keyframes blink{50%{opacity:0}}"
             f".f{{opacity:0;animation:show {total}s infinite both}}"
             + "".join(f".f{i}{{animation-delay:{i * 3.5}s}}" for i in range(len(FOCUS)))
             + ".cursor{animation:blink 1.2s steps(1) infinite}}")
    return svg(w, h, "Neeraj Sawant, Software Development Engineer, Mumbai, India", b, style)


def button(label, c):
    w = 36 + round(sum(4.6 if ch in "fijlrtI" else 9.3 for ch in label))
    return svg(w, 40, label, [
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="39" rx="8" fill="{c["bar"]}" stroke="{c["line"]}"/>',
        text(w / 2, 25.5, label, 15, c["fg"], SANS, 600, 'text-anchor="middle"')])


def card(title, lines, footer, c):
    b = [panel(400, 150, c), text(22, 40, title, 21, c["accent"], SANS, 700)]
    b += [text(22, 69 + 22 * i, line, 16, c["fg"]) for i, line in enumerate(lines)]
    b.append(text(22, 128, footer, 14, c["muted"], MONO))
    # The extra height keeps a gap between cards when they stack on a phone.
    return svg(400, 160, title, ['<g transform="translate(0 5)">', *b, "</g>"])


def activity(days, c):
    counts = [n for _, n, _ in days]
    longest = run = 0
    for n in counts:
        run = run + 1 if n else 0
        longest = max(longest, run)
    # A quiet today does not break a streak: the day is not over yet.
    current = 0
    for n in reversed(counts if counts[-1] else counts[:-1]):
        if not n:
            break
        current += 1
    stats = [(f"{sum(counts):,}", "contributions in a year"), (sum(1 for n in counts if n), "active days"),
             (current, "current streak, days"), (longest, "longest streak, days")]
    b = [panel(840, 264, c)]
    for i, (value, label) in enumerate(stats):
        x = 28 + i * 204
        b += [text(x, 54, str(value), 34, c["fg"], SANS, 700), text(x, 78, label, 15, c["muted"])]
    first = days[0][0]
    offset = (first.weekday() + 1) % 7  # columns start on Sunday
    last_month, last_x = None, -99
    for d, n, level in days:
        col, row = divmod((d - first).days + offset, 7)
        x, y = 28 + col * 14.8, 126 + row * 15.2
        if d.month != last_month:
            if x - last_x > 34 and x < 790:
                b.append(text(round(x, 1), 116, f"{d:%b}", 13, c["muted"]))
                last_x = x
            last_month = d.month
        b.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="12.4" height="12.4" rx="3" fill="{c["heat"][level]}"/>')
    b.append(text(28, 251, "Fewer", 13, c["muted"]))
    b += [f'<rect x="{72 + i * 16}" y="240" width="12.4" height="12.4" rx="3" fill="{f}"/>'
          for i, f in enumerate(c["heat"])]
    b.append(text(158, 251, "More", 13, c["muted"]))
    return svg(840, 264, "GitHub activity: " + ", ".join(f"{v} {l}" for v, l in stats), b)


def languages(shares, c):
    h = 62 + 30 * len(shares)
    b = [panel(840, h, c), text(28, 36, "Share of code in my public repositories", 16, c["muted"])]
    top = shares[0][1]
    for i, (name, share) in enumerate(shares):
        y = 56 + i * 30
        width = max(4, 560 * share / top)
        b += [text(28, y + 15, name, 16, c["fg"]),
              f'<rect x="150" y="{y + 3}" width="{width:.1f}" height="14" rx="4" fill="{c["accent"]}"/>',
              text(round(162 + width, 1), y + 15, f"{share:.0%}", 15, c["fg"], SANS, 600)]
    return svg(840, h, "Languages: " + ", ".join(f"{n} {s:.0%}" for n, s in shares), b)


def fetch(url):
    headers = {"User-Agent": "profile-readme-assets"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode()


def load_days():
    page = fetch(f"https://github.com/users/{USER}/contributions")
    tips = {}
    for attrs, tip in re.findall(r"<tool-tip([^>]*)>([^<]*)", page):
        target = re.search(r'\bfor="([^"]+)"', attrs)
        count = re.match(r"\s*(No|[\d,]+) contribution", tip)
        if target and count:
            tips[target[1]] = 0 if count[1] == "No" else int(count[1].replace(",", ""))
    days = []
    for cell in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        attr = dict(re.findall(r'([\w-]+)="([^"]*)"', cell))
        days.append((date.fromisoformat(attr["data-date"]), tips[attr["id"]], int(attr["data-level"])))
    if len(days) < 360:
        raise SystemExit(f"Expected a year of contributions, found {len(days)} days")
    return sorted(days)


def load_languages(limit=6):
    repos = json.loads(fetch(f"https://api.github.com/users/{USER}/repos?per_page=100"))
    urls = [r["languages_url"] for r in repos if not r["fork"] and r["name"] != USER]
    totals = {}
    with ThreadPoolExecutor(8) as pool:
        for result in pool.map(fetch, urls):
            for name, size in json.loads(result).items():
                if name not in IGNORED_LANGUAGES:
                    totals[name] = totals.get(name, 0) + size
    if not totals:
        raise SystemExit("No languages found")
    ranked = sorted(totals.items(), key=lambda kv: -kv[1])[:limit]
    return [(name, size / sum(totals.values())) for name, size in ranked]


def main():
    days, shares = load_days(), load_languages()
    files = {}
    for theme, c in THEMES.items():
        files[f"hero-{theme}.svg"] = hero(c)
        files[f"activity-{theme}.svg"] = activity(days, c)
        files[f"languages-{theme}.svg"] = languages(shares, c)
        for name, label in LINKS:
            files[f"link-{name}-{theme}.svg"] = button(label, c)
        for name, title, lines, footer in PROJECTS:
            files[f"project-{name}-{theme}.svg"] = card(title, lines, footer, c)
    OUT.mkdir(exist_ok=True)
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
    print(f"Wrote {len(files)} images to {OUT}")


if __name__ == "__main__":
    main()
