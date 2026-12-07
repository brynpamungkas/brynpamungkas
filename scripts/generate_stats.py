#!/usr/bin/env python3
"""Generate auditable profile cards from public GitHub REST data; stdlib only."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


class GitHubAPI:
    def __init__(self, token=None):
        self.token = token

    def get(self, path):
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "brynpamungkas-profile-visuals",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        for attempt in range(3):
            try:
                request = Request(f"https://api.github.com{path}", headers=headers)
                with urlopen(request, timeout=30) as response:
                    return json.load(response)
            except HTTPError as error:
                if error.code not in (429, 500, 502, 503, 504) or attempt == 2:
                    # Do not log response bodies or request headers containing credentials.
                    raise RuntimeError(f"GitHub API request failed (HTTP {error.code})") from None
            except (URLError, TimeoutError):
                if attempt == 2:
                    raise RuntimeError("GitHub API unavailable after three attempts") from None
            time.sleep(2 ** attempt)

    def repositories(self, username):
        repos = []
        page = 1
        while True:
            batch = self.get(
                f"/users/{quote(username, safe='')}/repos"
                f"?type=owner&sort=full_name&per_page=100&page={page}"
            )
            if not isinstance(batch, list):
                raise ValueError("Expected a public repository list")
            repos.extend(batch)
            if len(batch) < 100:
                return repos
            page += 1


def count(value):
    if type(value) is not int or value < 0:
        raise ValueError("Expected a non-negative integer from GitHub")
    return value


def collect(api, username, updated=None):
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})", username):
        raise ValueError("Invalid GitHub username")
    account = api.get(f"/users/{username}")
    repos = [
        repo for repo in api.repositories(username)
        if repo["private"] is False
        and repo["fork"] is False
        and repo["owner"]["login"].casefold() == username.casefold()
    ]
    languages = Counter()
    for repo in repos:
        owner, name = repo["full_name"].split("/")
        path = f"/repos/{quote(owner, safe='')}/{quote(name, safe='')}/languages"
        data = api.get(path)
        for language, size in data.items():
            languages[language] += count(size)
    return {
        "username": username,
        "updated_utc": updated or datetime.now(timezone.utc).date().isoformat(),
        "source": "https://docs.github.com/en/rest/repos/repos#list-repository-languages",
        "scope": "Public, non-fork repositories owned by this account, including archives.",
        "repositories": len(repos),
        "stars": sum(count(repo["stargazers_count"]) for repo in repos),
        "forks": sum(count(repo["forks_count"]) for repo in repos),
        "followers": count(account["followers"]),
        "language_bytes": dict(sorted(languages.items(), key=lambda item: (-item[1], item[0]))),
    }


def text(x, y, content, size=14, color="#DFEAFB", extra=""):
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>'
        f"{escape(str(content))}</text>"
    )


def card(title, description, body):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="306" '
        'viewBox="0 0 480 306" role="img" aria-labelledby="title desc">\n'
        f"<title id=\"title\">{escape(title)}</title>\n"
        f"<desc id=\"desc\">{escape(description)}</desc>\n"
        '<rect x="1" y="1" width="478" height="304" rx="14" fill="#0B1424" stroke="#243A55"/>\n'
        '<path d="M26 75H454" stroke="#243A55"/>\n'
        '<g font-family="Arial, Helvetica, sans-serif">\n'
        + text(26, 35, title, 20, "#68D8FF", 'font-weight="700"') + "\n"
        + text(26, 57, "PUBLIC REPOSITORY SNAPSHOT", 11, "#A9BDD3", 'letter-spacing="1.1"') + "\n"
        + "\n".join(body) + "\n</g>\n</svg>\n"
    )


def render_stats(data):
    body = []
    for x, y, key, label in [
        (26, 125, "repositories", "Owned repositories"),
        (257, 125, "stars", "Stars received"),
        (26, 218, "forks", "Forks received"),
        (257, 218, "followers", "Account followers"),
    ]:
        body.append(text(x, y, f"{count(data[key]):,}", 34, "#DFEAFB", 'font-weight="700"'))
        body.append(text(x, y + 25, label, 14, "#A9BDD3"))
    body.append(text(26, 282, f"Non-fork repos · Updated {data['updated_utc']} UTC", 12, "#A9BDD3"))
    description = (
        f"{data['repositories']} public non-fork repositories, {data['stars']} stars received, "
        f"{data['forks']} forks received, and {data['followers']} account followers."
    )
    return card("GitHub at a glance", description, body)


def language_rows(languages):
    ordered = sorted(
        ((name, count(size)) for name, size in languages.items() if count(size)),
        key=lambda item: (-item[1], item[0]),
    )
    rows = ordered[:5]
    if len(ordered) > 5:
        rows.append(("Other languages", sum(size for _, size in ordered[5:])))
    return rows


def render_languages(data):
    rows = language_rows(data["language_bytes"])
    total = sum(count(size) for size in data["language_bytes"].values())
    body = []
    colors = ["#68D8FF", "#A78BFA", "#74C9BE", "#E8C77B", "#B5C9EB", "#8C9DB6"]
    for index, (name, size) in enumerate(rows):
        y = 99 + index * 28
        percent = size / total * 100
        label = "<0.1%" if percent < 0.1 else f"{percent:.1f}%"
        body.extend([
            text(26, y, name[:35], 13),
            text(454, y, label, 13, "#A9BDD3", 'text-anchor="end"'),
            f'<rect x="26" y="{y + 5}" width="428" height="4" rx="2" fill="#14263D"/>',
            f'<rect x="26" y="{y + 5}" width="{428 * size / total:.3f}" '
            f'height="4" rx="2" fill="{colors[index]}"/>',
        ])
    if not rows:
        body.append(text(26, 135, "No language bytes reported by GitHub yet."))
    body.append(text(26, 282, f"By code bytes · Updated {data['updated_utc']} UTC", 12, "#A9BDD3"))
    description = "Public non-fork repository language bytes; not a measure of proficiency. "
    description += ", ".join(f"{name}: {size} bytes" for name, size in rows)
    return card("Most used languages", description, body)


def write_outputs(data, output):
    output.mkdir(parents=True, exist_ok=True)
    # Fetch and render everything first. API errors never replace good cards with placeholders.
    files = {
        "stats.svg": render_stats(data),
        "top-langs.svg": render_languages(data),
        "metrics.json": json.dumps(data, ensure_ascii=False, indent=2) + "\n",
    }
    for name, contents in files.items():
        temporary = output / f".{name}.tmp"
        temporary.write_text(contents, encoding="utf-8")
        temporary.replace(output / name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", default="brynpamungkas")
    parser.add_argument("--output", type=Path, default=Path("assets"))
    args = parser.parse_args()
    data = collect(GitHubAPI(os.environ.get("GITHUB_TOKEN")), args.username)
    write_outputs(data, args.output)
    print(f"Generated cards from {data['repositories']} public non-fork repositories.")


if __name__ == "__main__":
    main()
