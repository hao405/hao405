"""Draw one self-contained stats and activity card for the profile."""
from pathlib import Path
from xml.etree import ElementTree

from data import weeks
from snake import snake


def card(calendar):
    counts = [day["contributionCount"] for week in calendar
              for day in week["contributionDays"]]
    stats = (
        (sum(counts), "Contributions", "#57f6d3",
         "M0 25h9v16H0z M15 13h9v28h-9z M30 0h9v41h-9z"),
        (sum(n > 0 for n in counts), "Active days", "#b79aff",
         "M0 6h40v36H0z M5 17v20h30V17z M8 0h5v11H8z M27 0h5v11h-5z M11 23h7v7h-7z"),
        (max(counts), "Best day", "#ffafcc",
         "M18 0h17L22 16h13L8 44l7-19H3z"),
    )
    cells = []
    for i, (value, label, color, icon) in enumerate(stats):
        x = [48, 464, 844][i]
        cells.append(f'''<g transform="translate({x} 33)">
  <path fill="{color}" fill-rule="evenodd" transform="translate(0 5)" d="{icon}"/>
  <text x="60" y="45" font-size="55" font-weight="700" fill="#eff5ff">{value:,}</text>
  <text x="0" y="88" font-size="34" font-weight="500" fill="#afbddf">{label}</text>
</g>''')
    descr = ", ".join(f"{v:,} {label.lower()}" for v, label, *_ in stats)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="358" viewBox="0 0 1200 358">
<title>GitHub activity in the past year</title>
<desc>{descr}. The snake visits the days I contributed.</desc>
<rect x="1" y="1" width="1198" height="356" rx="22" fill="#090e20" stroke="#30395b" stroke-width="2"/>
<path d="M424 38v85m374-85v85" stroke="#30395b" stroke-width="2"/>
<g font-family="Menlo,Consolas,monospace">
{chr(10).join(cells)}
</g>
<g transform="translate(0 142)">
{snake(calendar)}
</g>
</svg>'''
    ElementTree.fromstring(svg)
    return svg + "\n"


if __name__ == "__main__":
    dest = Path(__file__).resolve().parents[2] / "assets" / "activity.svg"
    dest.write_text(card(weeks()), encoding="utf-8")
