#!/usr/bin/env python3
"""CricGo -> matches.json (Event_match format). Channel page URLs only, each ending with <Capture>."""
import html, json, re, sys
from datetime import datetime, timezone, timedelta
import requests

SITE = "https://cricgo.pro"
SUFFIX = "<Capture>"
BD = timezone(timedelta(hours=6))
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0 Safari/537.36"

def get(u):
    r = S.get(u, timeout=40); r.raise_for_status(); return r.text

def clean(s): return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

def event(path):
    t = get(SITE + path)
    league = clean((re.search(r'class="event-league">(.*?)</div>', t, re.S) or [None, ""])[1])
    league_logo = (re.search(r'class="event-icon"\s+src="([^"]+)"', t) or [None, ""])[1]
    when = (re.search(r'data-localtime="([^"]+)"', t) or [None, ""])[1]
    status = (re.search(r'data-status="([^"]+)"', t) or [None, ""])[1]
    teams = re.findall(r'class="versus-icon" src="([^"]+)"\s+alt="([^"]*)"', t)
    names = [clean(n) for n in re.findall(r'class="versus-name">(.*?)</span>', t, re.S)]
    rows = re.findall(r'<tr>\s*<td>.*?</td>\s*<td>(.*?)</td>\s*<td class="hide-mobile">(.*?)</td>.*?href="([^"]+)"', t, re.S)
    links, seen = [], set()
    for name, lang, url in rows:
        url = html.unescape(url).strip()
        if url in seen or not url.startswith("http"): continue
        seen.add(url)
        label = clean(name) + (f" ({clean(lang)})" if clean(lang) else "")
        links.append(f"{label},,{url}{SUFFIX}")
    title = clean((re.search(r'<title>(.*?)</title>', t, re.S) or [None, path])[1]).split("|")[0].split(" Live")[0].strip()
    if len(teams) >= 2:
        (l1, n1), (l2, n2) = teams[0], teams[1]
        n1 = names[0] if names else n1; n2 = names[1] if len(names) > 1 else n2
    else:      # tournament card (one side)
        l1 = l2 = (teams[0][0] if teams else league_logo)
        n1 = n2 = (names[0] if names else (league or title))
    mt = ""
    if when:
        mt = datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone(BD).isoformat()
    return {"eventTitle": league or title, "matchTime": mt, "team1Logo": l1, "team2Logo": l2,
            "team1Title": n1, "team2Title": n2, "streamLink": ",)".join(links), "isHot": status == "live"}

def main():
    try: home = get(SITE + "/")
    except Exception as e: print("site down, keeping old file:", e); return
    paths = list(dict.fromkeys(re.findall(r'href="(/events/[^"]+)"', home)))
    out = []
    for p in paths:
        try:
            ev = event(p)
            if ev["streamLink"]: out.append(ev)
        except Exception as e: print("skip", p, e)
    if not out and paths:
        print("no events parsed, keeping old file"); return
    out.sort(key=lambda e: (not e["isHot"], e["matchTime"]))
    json.dump(out, open("matches.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(len(out), "events,", sum(e["streamLink"].count(SUFFIX) for e in out), "links")

if __name__ == "__main__": main()
