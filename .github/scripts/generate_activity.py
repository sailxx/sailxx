"""Render the public GitHub contribution calendar as a profile SVG."""
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
import re
import sys


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.tips = {}
        self.tip_for = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs and "data-level" in attrs:
            self.days[attrs["id"]] = (date.fromisoformat(attrs["data-date"]), int(attrs["data-level"]))
        if tag == "tool-tip":
            self.tip_for = attrs.get("for")

    def handle_data(self, data):
        if self.tip_for:
            match = re.search(r"([\d,]+) contributions? on", data)
            if match:
                self.tips[self.tip_for] = int(match.group(1).replace(",", ""))

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tip_for = None


def render():
    request = Request("https://github.com/users/sailxx/contributions",
                      headers={"User-Agent": "sailxx-profile-activity/1.0"})
    with urlopen(request, timeout=45) as response:
        html = response.read().decode("utf-8")
    parser = CalendarParser()
    parser.feed(html)
    today = datetime.now(timezone.utc).date()
    days = sorted((day, level, parser.tips.get(key, 0))
                  for key, (day, level) in parser.days.items() if day <= today)
    if len(days) < 350 or any(level > 0 and count == 0 for _, level, count in days):
        raise RuntimeError("GitHub contribution calendar was incomplete; keeping the previous image.")
    first = days[0][0]
    sunday = first - timedelta(days=(first.weekday() + 1) % 7)
    colors = ["#eeece8", "#ecd5a9", "#d7a24b", "#ab7529", "#754710"]
    total = sum(count for _, _, count in days)
    parts = [
        "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"880\" height=\"246\" viewBox=\"0 0 880 246\" role=\"img\" aria-label=\"Public GitHub contribution calendar\">",
        "<rect x=\".5\" y=\".5\" width=\"879\" height=\"245\" rx=\"24\" fill=\"#fff\" stroke=\"#e2e2e6\"/>",
        "<g font-family=\"M,ui-monospace,Consolas,monospace\">",
        "<text x=\"32\" y=\"34\" font-size=\"16\" font-weight=\"700\" fill=\"#784b18\">GitHub activity</text>",
        f'<text x="848" y="34" text-anchor="end" font-size="13" fill="#784b18">{total:,} contributions · last year</text>',
        "<path d=\"M32 52H848\" stroke=\"#e2d5c4\"/>",
    ]
    # Reuse the exact monospace face embedded in the profile card.
    hero = (Path(__file__).resolve().parents[2] / "assets" / "hero-arch.svg").read_text(encoding="utf-8")
    font = re.search(r'@font-face\{font-family:"M";[^}]+\}', hero)
    if not font:
        raise RuntimeError("Profile monospace font not found")
    parts.insert(1, "<style>" + font.group(0) + "</style>")
    last_month = None
    last_label = -100
    for day, level, count in days:
        week = (day - sunday).days // 7
        row = (day.weekday() + 1) % 7
        x, y = 33 + week * 15, 80 + row * 17
        month = (day.year, day.month)
        if month != last_month and x - last_label >= 39:
            parts.append(f'<text x="{x}" y="69" font-size="11" fill="#655c51">{day:%b}</text>')
            last_label = x
        last_month = month
        parts.append(f'<rect x="{x}" y="{y}" width="12" height="13" rx="2" fill="{colors[level]}"><title>{day.isoformat()}: {count} contributions</title></rect>')
    parts.append("<path d=\"M32 203H848\" stroke=\"#e9e3da\"/>")
    parts.extend([
        '<text x="33" y="224" font-size="12" fill="#655c51">Public contributions</text>',
        '<text x="690" y="224" font-size="11" fill="#655c51">Less</text>',
    ])
    for index, color in enumerate(colors):
        parts.append(f'<rect x="{723 + index * 19}" y="213" width="13" height="13" rx="2" fill="{color}"/>')
    parts.extend(['<text x="823" y="224" font-size="11" fill="#655c51">More</text>', '</g></svg>\n'])
    return "\n".join(parts)


if __name__ == "__main__":
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "assets" / "activity.svg"
    output.write_text(render(), encoding="utf-8")
