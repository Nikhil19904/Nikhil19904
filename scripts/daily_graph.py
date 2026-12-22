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
    points = [(44 + i * 28, 255 - round(180 * count / top)) for i, (_, count) in enumerate(days)]
    line = " ".join(f"{x},{y}" for x, y in points)
    out.append(f'<polygon points="{points[0][0]},255 {line} {points[-1][0]},255" '
               'fill="#38bdae" fill-opacity="0.18"/>')
    out.append(f'<polyline points="{line}" fill="none" stroke="#38bdae" '
               'stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
    for i, ((date, count), (x, y)) in enumerate(zip(days, points)):
        out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{"#70a5fd" if count else "#414868"}"/>')
        if count:
            out.append(f'<text x="{x}" y="{y - 10}" font-size="11" '
                       f'text-anchor="middle" fill="#c0caf5">{count}</text>')
        if i % 5 == 4:
            label = dt.date.fromisoformat(date).strftime("%d %b")
            out.append(f'<text x="{x}" y="277" font-size="12" '
                       f'text-anchor="middle" fill="#a9b1d6">{label}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    with open("assets/daily-contributions.svg", "w", encoding="utf-8") as f:
        f.write(render(fetch()))
