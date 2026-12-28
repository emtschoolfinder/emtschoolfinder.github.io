# EMTSchoolFinder.com

Static directory of EMT and paramedic training programs in Texas, Louisiana, Oklahoma, New Mexico and Arkansas. Hosted on GitHub Pages at https://emtschoolfinder.com.

No analytics, ads, tracking scripts, cookies, or external fonts.

## How the site is built

- `data/states.json` lists the states: slug (used in URLs), name, abbreviation, county/parish wording, program data file, level filter options, and the region shown first.
- Program listings live in one file per state:
  - `data/texas_programs.json` (Texas; kept at this path so earlier instructions still work)
  - `data/programs/louisiana.json`
  - `data/programs/oklahoma.json`
  - `data/programs/new-mexico.json`
  - `data/programs/arkansas.json`
- `data/pages.json` lists every page: URL path, title, meta description, content file, breadcrumbs, the state it belongs to (`"state"`, defaults to Texas), and last-modified date.
- `content/*.html` holds the body of each page (everything between the header and footer).
- `build.py` renders each page into `<path>/index.html`, and writes `sitemap.xml`, `robots.txt` and `404.html`. The nav and footer link to every state automatically from `data/states.json`.
- `assets/style.css` is the single stylesheet.
- `CNAME` tells GitHub Pages to serve the custom domain `emtschoolfinder.com`.
- `data/dshs_initial_education_programs_aug2022.csv` is the Texas DSHS list of EMS Initial Education Programs from the August 2022 DSHS map data (213 records). It is a reference list for finding programs to verify; it is not published as listings directly, because it is several years old.

URL pattern for every state: `/<state>/` is the certification guide and `/<state>/programs/` is the program listing, for example `/louisiana/` and `/louisiana/programs/`. The Texas URLs `/texas/` and `/texas/programs/` are unchanged.

Build locally:

```bash
python3 build.py
python3 -m http.server 8000   # then open http://localhost:8000
```

Publish: commit and push to `main`. GitHub Pages redeploys automatically within a minute or two.

## Add a new page (nightly publishing)

1. Create the page body in `content/`, for example `content/louisiana-lafayette.html`. Write only the content; the header, nav and footer are added by `build.py`. Use `<h1>` once, then `<h2>` sections.
2. Add an entry to `data/pages.json`:

   ```json
   {
     "path": "/louisiana/lafayette/",
     "title": "EMT Classes in Lafayette, LA | EMTSchoolFinder",
     "description": "EMT and paramedic programs in Lafayette, Louisiana, with levels, schedules and sources.",
     "content": "content/louisiana-lafayette.html",
     "breadcrumb": [["/", "Home"], ["/louisiana/", "Louisiana EMS Guide"], ["/louisiana/programs/", "Louisiana Programs"], ["/louisiana/lafayette/", "Lafayette"]],
     "state": "louisiana",
     "lastmod": "2026-12-27"
   }
   ```

   Set `"state"` to the state slug (`texas`, `louisiana`, `oklahoma`, `new-mexico`, `arkansas`). It controls which state's programs the placeholders use.
3. Optional placeholders you can use in a content file:
   - `{{PROGRAM_COUNT}}`: number of programs in the page's state.
   - `{{COUNT:<state-slug>}}`: number of programs in a given state, for example `{{COUNT:oklahoma}}`.
   - `{{TOTAL_COUNT}}`: programs across all states.
   - `{{STATE_PICKER}}`: the homepage state picker cards.
   - `{{GEAR_SECTION}}`: the "Gear for EMT students" section from `gear_section()` in `build.py`, with the Medical Gear Outfitters affiliate link and its disclosure. Nightly pages may include this gear snippet where relevant, once per page and near the end of the guide. Do not add it to program listings or individual program cards.
   - To show program cards, add `"programs": "central"` to list Central Texas programs, or `"programs": "all"` to show the full filterable listing for the page's state. For a county, parish, city or level page, add the matching cards by hand or extend `build.py` with a filter so the cards stay in sync with the state's program file.
4. Link the new page from a related page (for example that state's programs page or guide) so visitors and search engines can find it.
5. Run `python3 build.py`, check the page locally, then commit and push.

## Add or update a program

Edit the program file for that state (see the list above). Each entry has:

| Field | Meaning |
|---|---|
| `slug` | Unique id, used as the anchor on the listing page |
| `name`, `city`, `county`, `region` | Program name and location; `county` holds the parish in Louisiana; `region` groups the listing page |
| `levels` | Levels the program's own site describes, for example `EMR`, `EMT`, `AEMT`, `Paramedic` (Texas uses `EMR/ECA`; New Mexico listings may use `EMS First Responder` and `EMT-Intermediate (AEMT)`) |
| `schedule`, `cost` | Only if published by the program; leave empty to show "Contact program" |
| `accreditation`, `phone`, `address`, `notes` | Optional |
| `website`, `source_url` | Program page used as the source |
| `dshs_license`, `dshs_rank`, `dshs_source` | Texas only: license number and level from the DSHS August 2022 list |
| `state_list_note` | Other states: a sentence shown after the source link, for example which state list the program appears on |
| `last_checked` | Month and year the listing was last verified |

Rules: never invent costs, schedules or details. Only list a program after confirming on a current official or program source that it offers EMS training. Update `last_checked` whenever you re-verify an entry. Then run `python3 build.py`.

## Add a new state

1. Add the state to `data/states.json` with its slug, name, abbreviation, county wording, program file and level filter options.
2. Create `data/programs/<state>.json` (an empty list `[]` is fine to start).
3. Create `content/<state>.html` (guide) and `content/<state>-programs.html` (listing, using `{{PROGRAM_COUNT}}` and `{{PROGRAM_LIST}}`), and add both to `data/pages.json` with `"state": "<state>"`. The listing page needs `"programs": "all"`.
4. Add the state to the nav by adding it to `NAV` in `build.py`. The footer and homepage state picker update automatically.
5. Run `python3 build.py`.

## Sources

- Texas DSHS EMS Initial Education Programs, August 2022 (DSHS ArcGIS map data): https://services3.arcgis.com/vljlarU2635mITsl/arcgis/rest/services/EMS_Initial_Education_Programs_August_2022/FeatureServer/14
- Texas DSHS Initial Certification-Licensure: https://www.dshs.texas.gov/dshs-ems-trauma-systems/ems-personnel-certification-licensure/initial-certification-licensure
- Louisiana Bureau of EMS, EMS Education: https://ldh.la.gov/bureau-of-emergency-medical-services/ems-education
- Oklahoma State Department of Health, "Oklahoma Licensed EMS Training Programs" (PDF last modified October 2020): https://oklahoma.gov/content/dam/ok/en/health/health2/documents/training-program-listing.pdf
- New Mexico 7.27.11.9 NMAC, Approved Training Programs: https://www.law.cornell.edu/regulations/new-mexico/N-M-Admin-Code-SS-7.27.11.9
- Arkansas Department of Health, 2026 Arkansas EMS Education Programs: https://healthy.arkansas.gov/wp-content/uploads/EMS-Education-Programs-9.23.26.pdf
- Individual program websites (linked on each listing).

## Template snippets & interactive maps

- `{{GEAR_CALLOUT}}` renders the prominent Medical Gear Outfitters affiliate callout (with disclosure and `rel="sponsored noopener"`). Include it near the top of every new local page after the lead paragraph. (`{{GEAR_CALLOUT_COMPACT}}` is the compact homepage variant; `{{GEAR_SECTION}}` is the longer lower section on state guides.)
- `{{HERO_PHOTO:<slug>}}` / `{{HERO_PHOTO_EAGER:<slug>}}` renders a self-hosted responsive WebP photo from `assets/img/`.
- `{{STATE_MAP}}` renders the self-hosted inline SVG program map for the page's `state`, using state outlines in `data/state_maps.json` and each program's `lat` / `lng` fields.

### Adding coordinates for new programs

Each entry in `data/texas_programs.json` or `data/programs/<state>.json` can include numeric `"lat"` and `"lng"` fields (WGS84 decimal degrees for the program's city or campus, e.g. `"lat": 31.5493, "lng": -97.1467`).

- Programs sharing the same `lat`/`lng` are grouped automatically into a single numbered dot on the state map.
- Programs without `lat`/`lng` (such as mobile or multi-location rural programs) are simply left off the map while still appearing in the searchable program directory.
- Run `python3 build.py` after editing any program JSON to regenerate the state maps and pages.
