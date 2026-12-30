"""Render a self-contained animated contribution calendar, with a static fallback."""
from bisect import bisect_left, bisect_right


def _segment(x, a, b):
    step = 1 if a <= b else -1
    return [(x, y) for y in range(a, b + step, step)]


def _route(width, food):
    """Find two disjoint paths across the grid, joined at the ends.

    Each state records the rows where the two paths leave a column. Any cells
    between the incoming and outgoing rows are visited on that vertical run.
    """
    targets = [set() for _ in range(width)] + [set()]
    for x, y in food:
        targets[x].add(y)
    states = [(a, b) for a in range(7) for b in range(a + 1, 7)]

    def covers(rows, lo, hi):
        return all(lo <= y <= hi for y in rows)

    scores = {(a, b): (b - a, [(a, b)]) for a, b in states
              if covers(targets[0], a, b)}
    # An odd, fully lit grid needs an extra column in the right margin.
    for x in range(1, width + 1):
        if x >= width - 1:
            paths = [(cost + b - a, path) for (a, b), (cost, path) in scores.items()
                     if covers(targets[x], a, b)]
            if paths:
                break
        updated = {}
        for (p, q), (cost, path) in scores.items():
            for a, b in states:
                if max(p, a) >= min(q, b):
                    continue
                if any(not (min(p, a) <= y <= max(p, a) or min(q, b) <= y <= max(q, b))
                       for y in targets[x]):
                    continue
                # Prefer fewer turns and leave a little space between the rails.
                value = (cost + abs(p - a) + abs(q - b) + .3 * ((p != a) + (q != b))
                         + .05 * (abs(a - 1) + abs(b - 5)))
                if (a, b) not in updated or value < updated[a, b][0]:
                    updated[a, b] = value, path + [(a, b)]
        scores = updated

    _, path = min(paths)
    points = _segment(0, path[0][1], path[0][0])
    for x in range(1, len(path)):
        points += _segment(x, path[x - 1][0], path[x][0])
    points += _segment(len(path), *path[-1])
    for x in range(len(path) - 1, 0, -1):
        points += _segment(x, path[x][1], path[x - 1][1])
    return points


def _start(points, food, width, size):
    """Choose an attractive resting pose near a contribution."""
    def score(i):
        x, y = points[i]
        ahead = points[(i + 1) % len(points)]
        body = [points[i - j] for j in range(size)]
        turns = sum(a[0] != c[0] and a[1] != c[1] for a, c in zip(body, body[2:]))
        return (8 * (ahead in food) - 5 * sum(p in food or p[0] >= width for p in body)
                + 5 * (ahead[0] > x) + 3 * (points[i - 1][0] < x)
                - abs(turns - 2) - .35 * abs(x - width * .53) - abs(y - 3))
    i = max(range(len(points)), key=score)
    return points[i:] + points[:i]


def snake(weeks):
    """Return SVG text from GitHub GraphQL contributionCalendar.weeks."""
    weeks = list(weeks)[-54:]
    width = max(53, len(weeks))
    food = {}
    for x, week in enumerate(weeks, width - len(weeks)):
        for day in week["contributionDays"]:
            y, n = int(day["weekday"]), int(day["contributionCount"])
            if 0 <= y < 7 and n > 0:
                food[x, y] = n
    tail = ("#53f9d2", "#46edca", "#3fdfc0", "#36d1b7", "#30c3ae",
            "#29b3a4", "#239e96", "#1e8989", "#1c757e", "#1a6271")
    points = _start(_route(width, food), food, width, len(tail))
    length = len(points)
    tick = 120  # milliseconds per cell
    period = tick * length
    # Tail cells were just visited. Start these timers in the preceding loop.
    arrival = {p: (i - length if i > length - len(tail) else i) * tick
               for i, p in enumerate(points)}
    left = 600 - width * 21 / 2

    def xy(p):
        x, y = p
        return f"{left + 10.5 + x * 21:g}", str(42 + y * 21)

    def angle(i):
        x, y = points[i]
        a, b = points[(i + 1) % length]
        return {(1, 0): 0, (0, 1): 90, (-1, 0): 180, (0, -1): 270}[a-x, b-y]

    move, look = [], []
    for i, p in enumerate(points):
        if i and angle(i) == angle(i - 1):
            continue
        t = f"{100 * i / length:.4f}%"
        x, y = xy(p)
        move.append(f"{'0%,100%' if not i else t}{{transform:translate({x}px,{y}px)}}")
        look.append(f"{t}{{transform:rotate({angle(i)}deg)}}")

    svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="210" viewBox="0 0 1200 210">
<defs>
<rect id="tile" x="-8.5" y="-8.5" width="17" height="17" rx="4"/>
<pattern id="field" width="21" height="21" patternUnits="userSpaceOnUse">
<use xlink:href="#tile" x="10.5" y="10.5" fill="#19223e"/>
</pattern>
</defs>
<style>
@media (prefers-reduced-motion:no-preference){{
@keyframes eat{{0%,29%{{opacity:0}}40%,100%{{opacity:1}}}}
@keyframes travel{{{''.join(move)}}}
@keyframes turn{{{''.join(look)}}}
.days use{{animation:eat {period}ms linear infinite}}
.body>g{{animation:travel {period}ms linear infinite}}
.eyes{{animation:turn {period}ms step-end infinite}}
}}
</style>
<g transform="translate({left:g} 31.5)"><rect width="{width * 21}" height="147" fill="url(#field)"/></g>
<g class="days">''']
    values = sorted(food.values())
    colors = ("#6845b4", "#9060e8", "#b58aff", "#e1c6ff")
    for level, color in enumerate(colors):
        svg.append(f'<g fill="{color}">')
        for p, n in food.items():
            rank = (bisect_left(values, n) + bisect_right(values, n)) * 2 // len(values)
            if rank == level:
                x, y = xy(p)
                hidden = ' opacity="0"' if arrival[p] <= 0 else ''
                svg.append(f'<use xlink:href="#tile" x="{x}" y="{y}"{hidden} style="animation-delay:{arrival[p]}ms"/>')
        svg.append('</g>')
    svg.append('</g><g class="body">')
    for j in reversed(range(len(tail))):
        x, y = xy(points[-j])
        w = (20, 18, 18, 17, 17, 16, 15, 14, 12, 10)[j]
        svg.append(f'<g transform="translate({x} {y})" style="animation-delay:{(j-length)*tick}ms">')
        if not j:
            svg.append('<rect x="-14" y="-14" width="28" height="28" rx="10" fill="#53f9d2" opacity=".13"/>')
        svg.append(f'<rect x="{-w/2:g}" y="{-w/2:g}" width="{w}" height="{w}" rx="{min(w//3, 6)}" fill="{tail[j]}"/>')
        if not j:
            svg.append(f'<g class="eyes" transform="rotate({angle(0)})" fill="#071b27"><circle cx="3.5" cy="-4" r="2.2"/><circle cx="3.5" cy="4" r="2.2"/></g>')
        svg.append('</g>')
    svg.append('</g></svg>')
    return '\n'.join(svg)
