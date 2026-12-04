# Weekly price refresh: runbook

Read this before each weekly refresh of the trip site
(repo `ehhrrenn/aarons-40th-trip`, live at https://ehhrrenn.github.io/aarons-40th-trip/).

## Where everything lives

All trip data is one JSON block inside `index.html`:
`<script type="application/json" id="trip-data"> ... </script>`.
Don't hand-edit it. Use the helper, which validates before it saves:

```
git pull -q
python3 tools/trip_data.py dump > /tmp/d.json     # edit /tmp/d.json
python3 tools/trip_data.py load /tmp/d.json       # writes it back into index.html
python3 tools/trip_data.py check                  # prints "ok" when valid
```

Top-level keys:

- `checked`: date the listing prices were last checked, `YYYY-MM-DD`. The footer shows it.
- `faresChecked`: date the flight fares were last checked. The footer shows it too.
- `fares`: `fares[origin][dest] = {p, ap, s, al, x?}`.
  Origins: `sfo` (SFO), `tx` (Houston IAH/HOU and San Antonio), `chi` (O'Hare, Midway), `dc` (DCA, Dulles, BWI).
  Dests: `cr` LIR, `ar` AUA, `pm` PVR, `cn` CUN, `tc` PLS.
  `p` round-trip economy fare per person in USD, `ap` airport label ("SFO", "Houston (IAH)", "O'Hare", "Dulles", "BWI", "San Antonio"...),
  `s` "" for nonstop, otherwise "1 stop" or "1 to 2 stops", `al` airline, `x` optional note such as "1 stop from $508".
- `options`: one object per listing, in display order (unavailable ones are moved to the end on the page automatically).

Option fields:

| field | meaning |
|---|---|
| `id` | permanent key. Hearts and comments in Firebase are stored by this id. **Never change or reuse an id, and never delete an option.** |
| `type` | `resort` or `house` |
| `dest` | `cr`, `ar`, `pm`, `cn`, `tc` |
| `name`, `rate`, `pros`, `cons` | shown on the card. `rate` looks like `"9.2 (3,692 reviews)"` |
| `hid` | Expedia hotel_id (the link is built from it) |
| resorts: `solo`, `dbl`, `k4`, `k9` | Expedia week totals: 1 adult, 2 adults, and what a 4-year-old / 9-year-old adds to the 2-adult room |
| houses: `total` | Expedia week total for 8 adults + kids aged 4, 6, 9 |
| `allin` | true only if the listing says meals or a chef are included in the rate |
| `photo`, `photoPage`, `photoBy` | photo already on the card. Leave as is. New options get no photo fields (the card draws a beach) |
| `checked` | date this option's price was last confirmed |
| `gone` | date it was first found unavailable. Its presence grays the card out |
| `replacedBy` | id of the option added in its place (set on the gone one) |
| `replaces`, `added` | set on a new option: the id it replaces and the date it was added |

## Pricing (Expedia connector only)

Use `mcp__Expedia__search_hotels` and `mcp__Expedia__search_flights`. Dates: check-in 2027-08-07, check-out 2027-08-14.
In every call pass `user_location: null`, `user_locale: "en-US"` and a generic `query_text` like "group beach trip Aug 7 to 14".
Don't open Expedia in any browser or fetch it, don't use anyone's Chrome, don't sign in anywhere, and don't write to Firebase.

- Resorts: per area, 4 searches with `property_types: ["RESORT"]`, limit 30: 1 adult; 2 adults; 2 adults + child [4]; 2 adults + child [9].
  `k4` = (2 adults + age 4) − `dbl`; `k9` = (2 adults + age 9) − `dbl`. Match by `hotel_id` = `hid`.
- Houses: 8 adults, `children_age_list: [4, 6, 9]`, `property_types: ["VR"]`, limit 30, `min_bed_rooms` near the house's size.
- Flights: for each origin group and dest, the cheapest nonstop (`number_of_stops: 0`, `filter_nearby_airport: true` per airport) and the cheapest fare with stops.
  If a nonstop exists it is `p` (with `s: ""`), and a cheaper connecting fare goes in `x`; otherwise `p` is the cheapest with stops.
- If a price moved, also fix any dollar figure that the option's own `pros`/`cons` quote (e.g. "Each kid adds $834").
  Comparative claims ("cheapest house on the list") may go stale: fix them if clearly wrong, otherwise mention them in the summary.

## Unavailable listings

- An option is unavailable only if its `hid` can't be found after at least 3 different searches
  (other town names in the area, `min_total_price`/`max_total_price` around its old price, sort CHEAPEST and MOST_EXPENSIVE).
  One missing search proves nothing.
- Mark it by adding `"gone": "<today>"`. Keep its last prices, name, pros, cons and id. Never delete it.
- If a gone option shows up again in a later week, remove `gone` and refresh its prices (keep any replacement).

## Replacements

For each newly gone option, try to add one similar option found in the same searches:
same dest and type; for houses about the same bedrooms (within 1) and sleeps 11+; price within about 40%;
the same key features (beachfront, chef or staff, meals included); rating 9.0+ with several reviews preferred; `hid` not already on the list.

- New option: a new unique kebab-case `id`, `type`, `dest`, `name` (shorten Expedia's title into plain words),
  `hid`, prices, `rate`, 1 to 3 `pros` and `cons` stated only from what the search result shows,
  `allin` true only if the result says meals or a chef are included, `replaces: <old id>`, `added: <today>`, `checked: <today>`.
- Insert it right after the gone option in `options`, and set `replacedBy` on the gone option.
- If nothing fits, add nothing and leave `replacedBy` unset (the card then says no close match yet).

## Publish

1. Set `checked` and `faresChecked` to today, `load`, then `check` (must print "ok").
2. Syntax check: `python3 -c "import re;h=open('index.html').read();open('/tmp/t.js','w').write(h.rsplit('<script>',1)[1].rsplit('</script>',1)[0])" && node --check /tmp/t.js`
3. Commit and push to `main`:
   `git -c user.name=ehhrrenn -c user.email=ehhrrenn@users.noreply.github.com commit -qam "Weekly price refresh <date>"` then `git -c push.negotiate=true push -q`.
4. Wait for the Pages deploy:
   `gh api "repos/ehhrrenn/aarons-40th-trip/actions/runs?per_page=1" --jq '.workflow_runs[0]|.head_sha[0:7]+" "+.status+" "+(.conclusion//"")'`
   until it shows your commit, `completed success`.
5. Copy `index.html` to `/mnt/project-files/trip-vote-site/index.html`.

## Summary to post

A few lines: how many options were rechecked, the biggest price moves (listing and flight),
which options went unavailable and what replaced each, and anything you couldn't check.
