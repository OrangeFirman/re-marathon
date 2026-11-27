"""Refresh the 'last updated' date of every mod and fan port in data.json.

Sources:
  nx:<game domain>/<mod id>     Nexus Mods public GraphQL API (no key needed)
  gh:<owner>/<repo>             GitHub: latest release (date + tag) and last commit on the default branch
                                (add "nightlyRepo" to also read a separate nightly-builds repo)
  ghrel:<owner>/<repo>@<tag>    GitHub: newest asset in one release
  moddb:<path>|<regex>          ModDB downloads RSS feed: newest file whose title matches the regex

Run:  python update_dates.py      (then python build.py to rebuild the page)
Set GITHUB_TOKEN to lift GitHub's 60-requests-an-hour limit if you need to.
"""
import json, os, re, sys, urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data.json"
UA = {"User-Agent": "re-marathon-tracker"}


def get(url, data=None, headers=None):
    h = dict(UA, **(headers or {}))
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def gh(path):
    h = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    return json.loads(get("https://api.github.com/" + path, headers=h))


def nexus(ids):
    parts = ",".join('{gameDomain:"%s", modId:%s}' % tuple(i.split("/")) for i in ids)
    q = "{ legacyModsByDomain(ids:[%s]) { nodes { modId version updatedAt game { domainName } } } }" % parts
    body = json.dumps({"query": q}).encode()
    res = json.loads(get("https://api.nexusmods.com/v2/graphql", body, {"Content-Type": "application/json"}))
    out = {}
    for n in res["data"]["legacyModsByDomain"]["nodes"]:
        out[f'{n["game"]["domainName"]}/{n["modId"]}'] = (n["updatedAt"][:10], n["version"])
    return out


def moddb(spec):
    path, _, pat = spec.partition("|")
    xml = get(f"https://rss.moddb.com/{path}/downloads/feed/rss.xml")
    best = None
    for item in re.findall(r"<item>(.*?)</item>", xml, re.S):
        title = unescape(re.search(r"<title>(.*?)</title>", item, re.S).group(1)).strip()
        if pat and not re.search(pat, title, re.I):
            continue
        d = parsedate_to_datetime(re.search(r"<pubDate>(.*?)</pubDate>", item).group(1))
        if not best or d > best[0]:
            best = (d, title)
    return (best[0].date().isoformat(), best[1]) if best else None


def gh_info(ref):
    """Latest proper release (date, tag) and the last commit on the default branch.
    Not pushed_at: that counts pushes to any branch, including work nobody can download yet."""
    out = {}
    try:
        r = gh(f"repos/{ref}/releases/latest")
        out["rel"], out["ver"] = r["published_at"][:10], r.get("tag_name")
    except Exception:
        pass
    c = gh(f"repos/{ref}/commits?per_page=1")
    out["commit"] = c[0]["commit"]["committer"]["date"][:10]
    return out


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    mods = [m for it in data for m in (it.get("mods") or []) if m.get("src")]
    nx_ids = sorted({m["src"][3:] for m in mods if m["src"].startswith("nx:")})
    nx = nexus(nx_ids) if nx_ids else {}
    cache, rel_cache = {}, {}
    for m in mods:
        kind, _, ref = m["src"].partition(":")
        for k in ("upd", "ver", "kind", "commit", "nightly", "file"):
            m.pop(k, None)
        try:
            if kind == "nx":
                hit = nx.get(ref)
                if hit:
                    m["upd"], m["kind"] = hit[0], "updated"
                    if hit[1]: m["ver"] = hit[1]
            elif kind == "gh":
                if ref not in cache:
                    cache[ref] = gh_info(ref)
                info = cache[ref]
                m["commit"] = info["commit"]
                if info.get("rel"):
                    m["upd"], m["kind"] = info["rel"], "release"
                    if info.get("ver"): m["ver"] = info["ver"]
                else:
                    m["upd"], m["kind"] = info["commit"], "commit"
                if m.get("nightlyRepo"):
                    n = gh(f"repos/{m['nightlyRepo']}/releases?per_page=1")
                    if n: m["nightly"] = n[0]["published_at"][:10]
            elif kind == "ghrel":
                repo, _, tag = ref.partition("@")
                if repo not in rel_cache:
                    rel_cache[repo] = gh(f"repos/{repo}/releases?per_page=100")
                rel = next(r for r in rel_cache[repo] if r["tag_name"] == tag)
                dates = [a["updated_at"] for a in rel["assets"]] or [rel["published_at"]]
                m["upd"], m["kind"] = max(dates)[:10], "release"
            elif kind == "moddb":
                hit = moddb(ref)
                if hit:
                    m["upd"], m["kind"], m["file"] = hit[0], "file", hit[1]
        except Exception as e:
            print(f"  ! {m['n']}: {e}", file=sys.stderr)
            continue
        if m.get("upd"):
            extra = "".join(f"  {k}={m[k]}" for k in ("ver", "commit", "nightly") if m.get(k))
            print(f"  {m['kind']:8} {m['upd']}  {m['n']}{extra}")
    meta = {"checked": datetime.now(timezone.utc).date().isoformat()}
    (HERE / "dates_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("checked", meta["checked"])


if __name__ == "__main__":
    main()
