#!/usr/bin/env python3
"""build one .ics per competition from fixtures.json.

titles are lowercase "home vs. away", events are exactly 2 hours,
times are converted from uk local time to america/phoenix (his time zone,
so apple calendar shows no second time zone), and nothing else is added.
fixtures with status "confirmed" or "provisional" (league placeholder time)
are published; "cancelled" ones are dropped.
"""
import json
import pathlib
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent
UK = ZoneInfo("Europe/London")
LOCAL_TZ = "America/Phoenix"  # his time zone: events are written in it so apple calendar shows one time only
LOCAL = ZoneInfo(LOCAL_TZ)
VTIMEZONE = [
    "BEGIN:VTIMEZONE",
    f"TZID:{LOCAL_TZ}",
    "BEGIN:STANDARD",
    "DTSTART:19700101T000000",
    "TZOFFSETFROM:-0700",
    "TZOFFSETTO:-0700",
    "TZNAME:MST",
    "END:STANDARD",
    "END:VTIMEZONE",
]


def title(f):
    home, away = ("liverpool", f["opponent"]) if f["venue"] == "h" else (f["opponent"], "liverpool")
    return f"{home} vs. {away}"


def esc(text):
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    raw = line.encode("utf-8")
    if len(raw) <= 75:
        return line
    out, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        if len(cur) + len(b) > (75 if not out else 74):
            out.append(cur.decode("utf-8"))
            cur = b""
        cur += b
    out.append(cur.decode("utf-8"))
    return "\r\n ".join(out)


def utc(dt):
    return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def local(dt):
    return dt.astimezone(LOCAL).strftime("%Y%m%dT%H%M%S")


def build():
    data = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    out_dir = ROOT / "calendars"
    out_dir.mkdir(exist_ok=True)
    for key, cal in data["calendars"].items():
        lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//liverpool-fixtures//EN",
            "CALSCALE:GREGORIAN",
            "METHOD:PUBLISH",
            f"X-WR-CALNAME:{esc(cal['name'])}",
            "REFRESH-INTERVAL;VALUE=DURATION:PT6H",
            "X-PUBLISHED-TTL:PT6H",
            f"X-WR-TIMEZONE:{LOCAL_TZ}",
            *VTIMEZONE,
        ]
        fixtures = sorted(
            (f for f in data["fixtures"] if f["comp"] == key and f.get("status") != "cancelled"),
            key=lambda f: (f["date"], f["time_uk"]),
        )
        for f in fixtures:
            start = datetime.fromisoformat(f"{f['date']}T{f['time_uk']}").replace(tzinfo=UK)
            stamp = datetime.fromisoformat(f["updated"]).replace(tzinfo=timezone.utc)
            lines += [
                "BEGIN:VEVENT",
                f"UID:{f['id']}@liverpool-fixtures",
                f"DTSTAMP:{utc(stamp)}",
                f"DTSTART;TZID={LOCAL_TZ}:{local(start)}",
                f"DTEND;TZID={LOCAL_TZ}:{local(start + timedelta(hours=2))}",
                f"SUMMARY:{esc(title(f))}",
                "END:VEVENT",
            ]
        lines.append("END:VCALENDAR")
        text = "\r\n".join(fold(l) for l in lines) + "\r\n"
        (out_dir / cal["file"]).write_bytes(text.encode("utf-8"))
        print(f"{cal['file']}: {len(fixtures)} events")


if __name__ == "__main__":
    build()
