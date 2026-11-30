#!/usr/bin/env python3
"""Checks that the profile, the essays and the site agree with each other and with the repos.

The same script runs in wavde/wavde and wavde/wavde.github.io. Files from the repo it runs
in are read from disk; the other repo's files come from GitHub. It checks:
  - the essays in writing/, the writing index and the site list the same essays, the site
    groups them under the same themes in the same order, and every essay count is right;
  - every "<number> case studies / problems / games / modules / experiments" claim about a
    repo in the profile, the site and the repos' GitHub descriptions matches that repo,
    counted from GitHub at check time;
  - the experiment-toolkit version the profile and site quote is the latest on PyPI;
  - relative links, site links and links to files in wavde's public repos resolve;
  - no tracked text file and no public repo description has an em or en dash.
Usage (repo root): python .github/checks/consistency.py   (GITHUB_TOKEN avoids rate limits)
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.request
from functools import cache
from pathlib import Path

OWNER = "wavde"
ROOT = Path.cwd()
HERE = "wavde.github.io" if (ROOT / "index.html").exists() else "wavde"
ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
        "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
        "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
WORDS = {(ONES[n] if n < 20 else TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")): n
         for n in range(100)}
NUMBER = r"(\d+|" + "|".join(sorted(WORDS, key=len, reverse=True)) + r")"
NOUNS = {"essays": r"essays?", "case studies": r"(?:case[- ]stud(?:y|ies)|cases)",
         "problems": r"problems?", "games": r"games?", "modules": r"modules?",
         "experiments": r"experiments?"}
DASH = re.compile("[\u2013\u2014]")
fails: list[str] = []
warnings: list[str] = []


def fetch(url: str) -> str:
    headers = {"User-Agent": "wavde-consistency-check", "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN") and "api.github.com" in url:
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode("utf-8").replace("\r\n", "\n")


@cache
def tree(repo: str) -> frozenset[str]:
    """Every file path on the repo's default branch (from disk for the repo this runs in)."""
    if repo == HERE:
        return frozenset(local_files())
    url = f"https://api.github.com/repos/{OWNER}/{repo}/git/trees/HEAD?recursive=1"
    return frozenset(i["path"] for i in json.loads(fetch(url))["tree"] if i["type"] == "blob")


def local_files() -> list[str]:
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True)
    return [f for f in out.stdout.splitlines() if (ROOT / f).is_file()]


def text(repo: str, path: str) -> str:
    if repo == HERE:
        return read(path)
    return fetch(f"https://raw.githubusercontent.com/{OWNER}/{repo}/HEAD/{path}")


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8").replace("\r\n", "\n")


def claims(prose: str, noun: str) -> list[tuple[str, int]]:
    """Every '<number> [up to two words] <noun>' phrase, with its number."""
    pattern = rf"\b{NUMBER}\s+(?:[\w-]+\s+){{0,2}}?{NOUNS[noun]}\b"
    return [(m[0], int(m[1]) if m[1].isdigit() else WORDS[m[1].lower()])
            for m in re.finditer(pattern, prose, re.IGNORECASE)]


def strip_tags(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).replace("&amp;", "&")


def fail(message: str) -> None:
    fails.append(message)


def compare(label: str, got: list[str], want: list[str]) -> None:
    for what, items in [("missing", sorted(set(want) - set(got))),
                        ("unknown", sorted(set(got) - set(want))),
                        ("listed twice", sorted({x for x in got if got.count(x) > 1}))]:
        if items:
            fail(f"{label}: {what} {', '.join(items)}")


# What exists in each repo, counted at check time.
def case_studies(repo: str) -> list[str]:
    return sorted({p.split("/")[1] for p in tree(repo)
                   if p.startswith("case-studies/") and p.count("/") > 1})


def top_dirs_with(repo: str, *names: str) -> set[str]:
    dirs = [{p.split("/")[0] for p in tree(repo) if re.fullmatch(rf"[\w-]+/{n}", p)} for n in names]
    return set.intersection(*dirs)


FACTS = {
    "causal-inference-playbook": lambda: {"case studies": len(case_studies("causal-inference-playbook"))},
    # Case 00 of paid-media-playbook is the method-selection guide, not a case study.
    "paid-media-playbook": lambda: {"case studies": len([c for c in case_studies("paid-media-playbook")
                                                         if not c.startswith("00-")])},
    "product-analytics-deepdive": lambda: {"case studies": len(case_studies("product-analytics-deepdive"))},
    "analytics-sandbox": lambda: {"problems": len([p for p in tree("analytics-sandbox") if re.fullmatch(
        r"sql-interview-problems/\d+-[\w-]+\.sql", p)])},
    "games": lambda: {"games": len(top_dirs_with("games", "index.html", "game.js"))},
    "experiment-toolkit": lambda: {"modules": len([p for p in tree("experiment-toolkit") if re.fullmatch(
        r"src/experiment_toolkit/\w+\.py", p) and not p.endswith(("/__init__.py", "/cli.py"))])},
    "curiosity-lab": lambda: {"experiments": len(top_dirs_with("curiosity-lab", "index.html"))},
}


@cache
def facts(repo: str) -> dict[str, int]:
    return FACTS[repo]()


def check_repo_claims(label: str, repo: str, prose: str) -> None:
    for noun, real in facts(repo).items():
        for phrase, n in claims(prose, noun):
            if n != real:
                fail(f'{label}: says "{phrase}" about {repo}, which has {real} {noun}')


# Essays: writing/, the writing index, the profile and the site.
def essays_check(profile: str, site: str) -> None:
    files = sorted(p.removeprefix("writing/") for p in tree("wavde")
                   if re.fullmatch(r"writing/[\w-]+\.md", p) and p != "writing/README.md")
    index = text("wavde", "writing/README.md")
    index_themes = [(m[1].strip(), re.findall(r"^- \[[^\]]+\]\(([\w-]+\.md)\)", m[2], re.MULTILINE))
                    for m in re.finditer(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", index, re.MULTILINE | re.DOTALL)]
    compare("writing/README.md", [e for _, essays in index_themes for e in essays], files)

    block = site[site.index('class="label essays-head"'):]
    block = block[:block.rindex("</details>")]
    site_themes = []
    for m in re.finditer(r"<summary>([^<]+?) <span class=\"count\">(\d+)<(.*?)</ul>", block, re.DOTALL):
        essays = re.findall(r'href="https://github\.com/wavde/wavde/blob/main/writing/([\w-]+\.md)"', m[3])
        if int(m[2]) != len(essays):
            fail(f"site: theme {m[1]} says {m[2]} essays but lists {len(essays)}")
        site_themes.append((m[1].replace("&amp;", "&"), essays))
    compare("site essay list", [e for _, essays in site_themes for e in essays], files)
    if site_themes != index_themes:
        fail("site and writing/README.md group the essays differently (themes, order or essays)")

    real = len(files)
    site_prose = strip_tags(re.sub(r"<summary>.*?</summary>", "", site, flags=re.DOTALL))
    for label, prose in [("profile README", profile), ("writing/README.md", index),
                         ("site", site_prose)]:
        for phrase, n in claims(prose, "essays"):
            if n != real and n > 3:  # "start with these three" picks a few; it isn't a count
                fail(f'{label}: says "{phrase}" but there are {real} essays')
    if not re.search(rf"\b{real} short essays\b", profile):
        fail(f'profile README: should say "{real} short essays"')
    if not re.search(rf"\bAll {real} essays\b", strip_tags(site)):
        fail(f'site: should say "All {real} essays"')


# Cross-repo counts in the profile, the site and the GitHub descriptions.
def counts_check(profile: str, site: str) -> None:
    for line in profile.splitlines():
        for repo in FACTS:
            if f"github.com/{OWNER}/{repo})" in line:
                check_repo_claims("profile README", repo, line)
    for item in re.findall(r"<li>(.*?)</li>", site, re.DOTALL):
        title = re.search(r'class="row-title" href="https://(?:github\.com/wavde/|wavde\.github\.io/)'
                          r'([\w.-]+)/?"', item)
        if title and title[1] in FACTS:
            check_repo_claims("site", title[1], strip_tags(item))
    for r in public_repos().values():
        description = r["description"] or ""
        if DASH.search(description):
            fail(f"GitHub description of {r['name']} has an em/en dash: {description}")
        if r["name"] in FACTS:
            check_repo_claims(f"GitHub description of {r['name']}", r["name"], description)


@cache
def public_repos() -> dict[str, dict]:
    url = f"https://api.github.com/users/{OWNER}/repos?per_page=100&type=owner"
    return {r["name"]: r for r in json.loads(fetch(url)) if not r["private"]}


def version_check(profile: str, site: str) -> None:
    latest = json.loads(fetch("https://pypi.org/pypi/experiment-toolkit/json"))["info"]["version"]
    on_main = re.search(r'^version = "([^"]+)"', text("experiment-toolkit", "pyproject.toml"),
                        re.MULTILINE)[1]
    quoted = [("profile README", v) for v in re.findall(r"PyPI\]\([^)]*\) \((\d+\.\d+\.\d+)\)", profile)]
    quoted += [("site", v) for v in re.findall(r"Python package \(v(\d+\.\d+\.\d+)\)", site)]
    if len(quoted) < 2:
        fail("couldn't find the experiment-toolkit version in both the profile and the site")
    for label, version in quoted:
        if version == latest:
            continue
        if version == on_main:  # bumped on main, release not published yet
            warnings.append(f"{label} quotes experiment-toolkit {version}; PyPI still has {latest}")
        else:
            fail(f"{label} quotes experiment-toolkit {version}, but PyPI has {latest}")


def links_check() -> None:
    for f in local_files():
        if not f.endswith((".md", ".html")):
            continue
        content = read(f)
        for md, html in re.findall(r"\]\(([^)\s]+)\)|(?:href|src)=\"([^\"]+)\"", content):
            target = (md or html).split("#")[0].split("?")[0]
            gh = re.match(rf"https://github\.com/{OWNER}/([\w.-]+)/(?:blob|tree)/main/(.+)", target)
            on_site = re.match(r"https://wavde\.github\.io/(.*)", target)
            if gh:
                path = gh[2].rstrip("/")
                if not any(p == path or p.startswith(path + "/") for p in tree(gh[1])):
                    fail(f"{f}: link to a missing file: {target}")
            elif on_site and HERE == "wavde.github.io":
                first, _, rest = on_site[1].partition("/")
                if first and not (ROOT / first).exists() and first in public_repos():
                    ok = any(p.startswith(rest) for p in tree(first))  # that repo's own Pages
                else:
                    ok = not on_site[1] or (ROOT / on_site[1]).exists()
                if not ok:
                    fail(f"{f}: link to a missing site page: {target}")
            elif target and not re.match(r"[a-z]+:", target) and not target.startswith("/"):
                if not ((ROOT / f).parent / target).exists():
                    fail(f"{f}: broken relative link: {target}")


def dashes_check() -> None:
    for f in local_files():
        if f.endswith((".png", ".jpg", ".ico", ".woff2", ".gif")):
            continue
        for i, line in enumerate(read(f).splitlines(), 1):
            if DASH.search(line):
                fail(f"{f}:{i}: em/en dash: {line.strip()[:80]}")


def main() -> int:
    try:
        profile = text("wavde", "README.md")
        site = text("wavde.github.io", "index.html")
        essays_check(profile, site)
        counts_check(profile, site)
        version_check(profile, site)
        links_check()
    except OSError as e:  # a check that can't reach GitHub or PyPI fails rather than passing
        fail(f"couldn't fetch what a check needs: {e}")
    dashes_check()
    for w in warnings:
        print("warning: " + w)
    if fails:
        print(f"{len(fails)} consistency problem(s):\n" + "\n".join(fails), file=sys.stderr)
        return 1
    print("Consistency: essays, cross-repo counts, PyPI version, links and dashes agree.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
