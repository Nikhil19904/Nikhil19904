"""Draw the last 30 days of GitHub contributions as an SVG."""
import datetime as dt
import json
import os
import urllib.request

QUERY = """query($u:String!,$from:DateTime!,$to:DateTime!){user(login:$u){
contributionsCollection(from:$from,to:$to){contributionCalendar{
weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    now = dt.datetime.now(dt.timezone.utc)
    variables = {"u": os.environ["USERNAME"], "to": now.isoformat(),
                 "from": (now - dt.timedelta(days=29)).isoformat()}
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": variables}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]
    return days[-30:]


def render(days):
    top = max([c for _, c in days] + [1])
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 300" '
           'font-family="Segoe UI,Helvetica,Arial,sans-serif">',
           '<rect width="900" height="300" rx="12" fill="#1a1b27"/>',
           '<text x="30" y="36" font-size="18" font-weight="600" fill="#70a5fd">'
           'Daily contributions, last 30 days</text>',
           f'<text x="870" y="36" font-size="14" text-anchor="end" fill="#38bdae">'
           f'Total: {sum(c for _, c in days)}</text>',
           '<line x1="30" y1="255" x2="870" y2="255" stroke="#414868"/>']
    for i, (date, count) in enumerate(days):
        x = 33 + i * 28
        h = max(round(180 * count / top), 3)
        out.append(f'<rect x="{x}" y="{255 - h}" width="22" height="{h}" rx="4" '
                   f'fill="{"#38bdae" if count else "#414868"}"/>')
        if count:
            out.append(f'<text x="{x + 11}" y="{248 - h}" font-size="11" '
                       f'text-anchor="middle" fill="#c0caf5">{count}</text>')
        if i % 5 == 4:
            label = dt.date.fromisoformat(date).strftime("%d %b")
            out.append(f'<text x="{x + 11}" y="277" font-size="12" '
                       f'text-anchor="middle" fill="#a9b1d6">{label}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    with open("assets/daily-contributions.svg", "w", encoding="utf-8") as f:
        f.write(render(fetch()))
