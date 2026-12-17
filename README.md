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
- **Search page:** a full page of choices, like Bright MLS, on its own tab: townships and boroughs, ZIP codes, school
  district, address, zoning types, district codes, permitted uses, lot size (minimum and maximum, in acres or square
  feet) and owner. Search shows a Results tab first, like Bright MLS: a sortable table of every matching parcel (address, township, county, zoning, owner, lot size), where clicking an address opens it on the map and the Map button shows them all; Back to search returns to change them, and Clear starts
  over. Zoning choices with a lot size, address or owner find the parcels inside those districts.

All county-specific settings are in `county-config.js`. To make the same map for another county, see [REUSE.md](REUSE.md).
