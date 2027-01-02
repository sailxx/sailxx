"""Render the public GitHub contribution calendar as a profile SVG."""
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
import re
import sys
from svg_typography import outline_text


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
    colors = ["#eee8df", "#eacb91", "#d6a049", "#ad7326", "#784b18"]
    total = sum(count for _, _, count in days)
    active = sum(count > 0 for _, _, count in days)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="271" viewBox="0 0 880 271" role="img" aria-label="Public GitHub activity over the last year: {total:,} contributions across {active} active days">',
        '<rect x=".5" y=".5" width="879" height="270" rx="24" fill="#fffdf9" stroke="#ded8cc"/>',
        "<g font-family=\"M,ui-monospace,Consolas,monospace\">",
        '<rect x="28" y="23" width="5" height="41" rx="2.5" fill="#b8792e"/>',
        '<text x="47" y="42" font-size="24" font-weight="700" fill="#22232a">GitHub activity</text>',
        '<text x="48" y="63" font-size="13" fill="#495160">Public contributions - last year</text>',
        f'<text x="676" y="42" text-anchor="end" font-size="24" font-weight="700" fill="#784b18">{total:,}</text>',
        '<text x="676" y="63" text-anchor="end" font-size="13" fill="#495160">contributions</text>',
        '<path d="M699 26V64" stroke="#ded8cc"/>',
        f'<text x="848" y="42" text-anchor="end" font-size="24" font-weight="700" fill="#784b18">{active}</text>',
        '<text x="848" y="63" text-anchor="end" font-size="13" fill="#495160">active days</text>',
        '<path d="M32 79H848" stroke="#ded8cc"/>',
    ]
    last_month = None
    last_label = -100
    for day, level, count in days:
        week = (day - sunday).days // 7
        row = (day.weekday() + 1) % 7
        x, y = 33 + week * 15, 107 + row * 17
        month = (day.year, day.month)
        if month != last_month and day.day <= 7 and x - last_label >= 39:
            parts.append(f'<text x="{x}" y="98" font-size="12" fill="#495160">{day:%b}</text>')
            last_label = x
        last_month = month
        parts.append(f'<rect x="{x}" y="{y}" width="12" height="13" rx="2" fill="{colors[level]}"><title>{day.isoformat()}: {count} contributions</title></rect>')
    parts.append('<path d="M32 233H848" stroke="#ded8cc"/>')
    parts.append('<text x="675" y="254" font-size="12" fill="#495160">Less</text>')
    for index, color in enumerate(colors):
        parts.append(f'<rect x="{716 + index * 19}" y="243" width="13" height="13" rx="2" fill="{color}"/>')
    parts.extend(['<text x="848" y="254" text-anchor="end" font-size="12" fill="#495160">More</text>', '</g></svg>\n'])
    return outline_text("\n".join(parts))


if __name__ == "__main__":
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "assets" / "activity.svg"
    output.write_text(render(), encoding="utf-8")
