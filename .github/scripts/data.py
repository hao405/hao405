"""Read hao405's public GitHub contribution calendar."""
import json
import os
import re
import sys
from datetime import date, timedelta
from html.parser import HTMLParser
from http.client import HTTPException
from urllib.request import Request, urlopen


def _calendar(days):
    """Reject incomplete responses before they can replace the existing image."""
    result = []
    previous = None
    for day, count in sorted(days):
        current = date.fromisoformat(day)
        if type(count) is not int or count < 0:
            raise ValueError("Invalid contribution count")
        if previous and current - previous != timedelta(days=1):
            raise ValueError("Missing or duplicate calendar date")
        weekday = current.isoweekday() % 7  # Sunday is 0 on GitHub.
        if not result or weekday == 0:
            result.append({"contributionDays": []})
        result[-1]["contributionDays"].append(
            {"date": day, "weekday": weekday, "contributionCount": count}
        )
        previous = current
    if len(result) not in (53, 54) or len(days) < 365:
        raise ValueError("Expected a full year of GitHub contributions")
    return result


class _CalendarHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dates = {}
        self.labels = {}
        self.target = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs:
            self.dates[attrs["id"]] = attrs["data-date"]
        if tag == "tool-tip":
            self.target = attrs.get("for")

    def handle_data(self, text):
        if self.target:
            self.labels[self.target] = self.labels.get(self.target, "") + text

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.target = None


def parse_html(html: str):
    """Match each date to the exact count in its tooltip, not the color level."""
    page = _CalendarHTML()
    page.feed(html)
    page.close()
    days = []
    for cell, day in page.dates.items():
        label = page.labels.get(cell, "").strip()
        match = re.match(r"(No|[0-9,]+) contributions?\b", label)
        if not match:
            raise ValueError("Missing GitHub contribution count")
        count = match.group(1).replace(",", "")
        days.append((day, 0 if count == "No" else int(count)))
    return _calendar(days)


def _graphql(token):
    query = """{
      user(login: "hao405") {
        contributionsCollection {
          contributionCalendar { weeks { contributionDays { date contributionCount } } }
        }
      }
    }"""
    request = Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                      headers={"Content-Type": "application/json"})
    request.add_unredirected_header("Authorization", "Bearer " + token)
    with urlopen(request, timeout=20) as response:
        payload = json.load(response)
    if "errors" in payload:
        raise ValueError("GitHub GraphQL returned errors")
    activity = payload["data"]["user"]["contributionsCollection"]
    return _calendar([(d["date"], d["contributionCount"])
                      for week in activity["contributionCalendar"]["weeks"]
                      for d in week["contributionDays"]])


def weeks():
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        try:
            return _graphql(token)
        except (OSError, HTTPException, KeyError, TypeError, ValueError):
            print("GraphQL unavailable. Using the public GitHub calendar.", file=sys.stderr)
    request = Request("https://github.com/users/hao405/contributions",
                      headers={"Accept-Language": "en-US"})
    with urlopen(request, timeout=20) as response:
        return parse_html(response.read().decode("utf-8"))
