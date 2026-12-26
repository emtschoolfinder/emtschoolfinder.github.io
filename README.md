# EMTSchoolFinder.com

Static directory of EMT and paramedic training programs, starting with Texas. Hosted on GitHub Pages at https://emtschoolfinder.com.

No analytics, ads, tracking scripts, cookies, or external fonts.

## How the site is built

- `data/texas_programs.json` holds the program listings.
- `data/pages.json` lists every page: URL path, title, meta description, content file, breadcrumbs, and last-modified date.
- `content/*.html` holds the body of each page (everything between the header and footer).
- `build.py` renders each page into `<path>/index.html`, and writes `sitemap.xml`, `robots.txt` and `404.html`.
- `assets/style.css` is the single stylesheet.
- `CNAME` tells GitHub Pages to serve the custom domain `emtschoolfinder.com`.
- `data/dshs_initial_education_programs_aug2022.csv` is the Texas DSHS list of EMS Initial Education Programs from the August 2022 DSHS map data (213 records). It is a reference list for finding programs to verify; it is not published as listings directly, because it is several years old.

Build locally:

```bash
python3 build.py
python3 -m http.server 8000   # then open http://localhost:8000
```

Publish: commit and push to `main`. GitHub Pages redeploys automatically within a minute or two.

## Add a new page (nightly publishing)

1. Create the page body in `content/`, for example `content/texas-mclennan-county.html`. Write only the content; the header, nav and footer are added by `build.py`. Use `<h1>` once, then `<h2>` sections.
2. Add an entry to `data/pages.json`:

   ```json
   {
     "path": "/texas/mclennan-county/",
     "title": "EMT Classes in McLennan County, TX | EMTSchoolFinder",
     "description": "EMT and paramedic programs in McLennan County, including Waco and West, with levels, schedules and sources.",
     "content": "content/texas-mclennan-county.html",
     "breadcrumb": [["/", "Home"], ["/texas/", "Texas EMS Guide"], ["/texas/programs/", "Texas Programs"], ["/texas/mclennan-county/", "McLennan County"]],
     "lastmod": "2026-12-27"
   }
   ```

3. Optional placeholders you can use in a content file:
   - `{{PROGRAM_COUNT}}`: number of Texas programs.
   - To show program cards filtered from the data, add `"programs": "central"` to list Central Texas programs. For a county or level page, add the matching cards by hand or extend `build.py` with a filter (for example by county or level) so the cards stay in sync with `data/texas_programs.json`.
4. Link the new page from a related page (for example the Texas programs page or the Texas guide) so visitors and search engines can find it.
5. Run `python3 build.py`, check the page locally, then commit and push.

## Add or update a program

Edit `data/texas_programs.json`. Each entry has:

| Field | Meaning |
|---|---|
| `slug` | Unique id, used as the anchor on the listing page |
| `name`, `city`, `county`, `region` | Program name and location; `region` groups the listing page |
| `levels` | Levels the program's own site describes: `EMR/ECA`, `EMT`, `AEMT`, `Paramedic` |
| `schedule`, `cost` | Only if published by the program; leave empty to show "Contact program" |
| `accreditation`, `phone`, `address`, `notes` | Optional |
| `website`, `source_url` | Program page used as the source |
| `dshs_license`, `dshs_rank` | License number and level from the DSHS August 2022 list |
| `last_checked` | Month and year the listing was last verified |

Rules: never invent costs, schedules or details. Only list a program after confirming on a current official or program source that it offers EMS training. Update `last_checked` whenever you re-verify an entry. Then run `python3 build.py`.

## Sources

- Texas DSHS EMS Initial Education Programs, August 2022 (DSHS ArcGIS map data): https://services3.arcgis.com/vljlarU2635mITsl/arcgis/rest/services/EMS_Initial_Education_Programs_August_2022/FeatureServer/14
- Texas DSHS Initial Certification-Licensure: https://www.dshs.texas.gov/dshs-ems-trauma-systems/ems-personnel-certification-licensure/initial-certification-licensure
- Individual program websites (linked on each listing).
