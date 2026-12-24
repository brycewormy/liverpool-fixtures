# liverpool-fixtures

liverpool fixture calendars, one per competition, kept current by a weekly check.

- `fixtures.json` is the source of truth: one entry per fixture, kick-off in uk time.
- `build.py` turns it into the files in `calendars/` (titles "home vs. away", 2 hours, nothing else). events are written in america/phoenix time with a matching time zone block, so apple calendar shows one time only; keep it that way.
- each fixture keeps the same uid forever, so a moved date or time updates the event instead of adding a new one.

## weekly check

1. pull the next six weeks of fixtures from liverpoolfc.com and premierleague.com, plus the cups and europe.
2. edit `fixtures.json`: change `date` / `time_uk`, add new fixtures (new unique `id`), set `status` to `confirmed` once a placeholder kick-off time is confirmed, `cancelled` for dropped ones (past games are never removed), and set `updated` to today on anything changed.
3. run `python3 build.py`, commit, push.
4. only report when something changed.
