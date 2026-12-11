# Using this map for another county

The map has no Bucks County details built into its code. Everything about the county is in one file,
`county-config.js`, plus the list of zoning ordinance links in `zoning-links.json`. To make a map for
another county, copy the site and change those two files.

## What the other county needs

The county (or the state, as Pennsylvania does through PASDA) must publish its zoning and parcels as a
public **ArcGIS map service**: a web address ending in `/MapServer` or `/FeatureServer`. It needs:

- a **zoning layer** with, at least, the municipality name and the district code for each area, and
- a **parcel layer** with, at least, the address and municipality of each parcel.

To find one, search the web for the county's name with "GIS", "ArcGIS REST" or "MapServer", or ask the
county planning or GIS office. Open the service address in a browser and add `?f=pjson` to see its layers.

The flood zones, wildfire risk, street maps and township outlines come from national sources (FEMA,
Esri and the U.S. Census Bureau), so they work in any U.S. county with no extra setup.

## Step by step

1. **Copy the site.** On GitHub, fork this repository, or copy all its files into a new one.
2. **Edit `county-config.js`.** Each setting has a comment saying what it is. You'll change:
   - `countyName`, `pageTitle`, `heading` and `footer`: the names and source credit shown on the page.
   - `center` and `zoom`: where the map opens. Find the county's center on any web map (right-click in
     Google Maps shows the latitude and longitude).
   - `state`, `stateFips` and `countyFips`: the two-letter state abbreviation and the county's Census
     codes. Search for "<county name> FIPS code": a five-digit code like 42017 is the state (42) plus
     the county (017).
   - `mapService`: the county's ArcGIS service address.
   - `zoningLayer` and `parcelLayer`: a word or two from each layer's name, so the map can find them.
   - `zoningFields` and `parcelFields`: the county's field names. Open a layer in the browser
     (the service address, then `/` and the layer number, then `?f=pjson`) and look at its "fields" list.
     Leave a setting as `''` if the county has no such field.
   - `ownerInfo`, `moneyFields` and `dateFields`: what the Owner info tab and the printable summary show.
   - `landUse`: what the county's land use codes mean in plain words. Ask the county assessment office for
     its code list and put each code's meaning in `codes`, then set `note` to `''`. Remove the Bucks County
     `codes` and `groups`, which only fit Bucks County's codes.
   - `censusTownshipLayer`: leave as `'County Subdivisions'` in states with townships (Pennsylvania,
     New Jersey, New York, New England, the Midwest). Elsewhere use `'Incorporated Places'`.
   - `wildfireShowFrom`: the lowest FEMA wildfire rating that shows a wildfire warning on a parcel.
3. **Replace `zoning-links.json`** with the new county's municipalities, or start with just
   `{ "_help": "..." }` (keep the `_help` text from this one). With no entries, the Zoning tab's button uses
   the county's own link for each district, if its zoning layer has one, and otherwise shows none.
   You can add municipalities one at a time later; `_help` at the top of the file explains the format.
   Do the same with `permitted-uses.json` (the uses each district allows): start with just its `_help`, and the
   search finds districts by the kind of district only until you add municipalities.
4. **Remove the Bucks County files** you don't need: `ZONING-CHECKLIST.md` and
   `bedminster-zoning-ordinance.pdf`.
5. **Publish it** the same way as this one (for example GitHub Pages), then open the map and click a
   parcel. If a layer can't be found, a red message at the top says which one: check the layer names and
   field names in `county-config.js`.

## Checking the zoning links

`tools/check-zoning-links.py` tests every link in `zoning-links.json` and reports any that are broken.
It works for any county's file:

```bash
python3 tools/check-zoning-links.py
```
