# bucks-county-gis-map
Interactive live GIS map of Bucks County, Pennsylvania with roads, parcels, township boundaries, county boundary, and zoning colors.

- **Parcels:** click one for owner details (with land use in plain words), a flood zone lookup (FEMA, live), and a printable one-page summary.
- **Zoning:** colors by district, with a button that opens each district's permitted uses in the township's ordinance (`zoning-links.json`).
  Where a township's use table has been entered (`zoning-uses.json`), the Zoning tab also shows a chart of the district's
  uses: permitted by right, by special exception, by conditional use, and not permitted, with a filter box.
  Each township shows when its links were last verified, and the result of the weekly automatic check.
- **Weekly link check:** every Monday a GitHub workflow (`.github/workflows/check-zoning-links.yml`) tests every ordinance
  link, saves the results in `link-status.json`, and opens an issue named "Zoning links need a look" when a link breaks
  or a township posts a new ordinance PDF. eCode360 and American Legal block automated checks, so those links rely on
  the "last verified" date.
- **Flood zones:** turn on "Flood zones (FEMA)" in the layer list to see FEMA's flood maps when zoomed in.
- **Search:** find zoning districts by everyday words ("warehouse", "retail") or by a use ("restaurant", "daycare"),
  parcels by address, or parcels by owner ("owner Smith"), or lots by size ("10 acres", "5-10 acres", "under 2 acres"; add a zoning word to find lots of that size in those districts). A ZIP code or school district limits any search.

All county-specific settings are in `county-config.js`. To make the same map for another county, see [REUSE.md](REUSE.md).
