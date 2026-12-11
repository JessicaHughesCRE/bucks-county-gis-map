# bucks-county-gis-map
Interactive live GIS map of Bucks County, Pennsylvania with roads, parcels, township boundaries, county boundary, and zoning colors.

- **Parcels:** click one for owner details (with land use in plain words), a flood zone lookup (FEMA, live), and a printable one-page summary.
- **Zoning:** colors by district, with a button that opens each district's permitted uses in the township's ordinance (`zoning-links.json`).
- **Flood zones:** turn on "Flood zones (FEMA)" in the layer list to see FEMA's flood maps when zoomed in.
- **Search:** find zoning districts by everyday words ("warehouse", "retail") or by a use ("restaurant", "daycare"),
  parcels by address, or parcels by owner ("owner Smith"). A ZIP code or school district limits any search.
- **Permitted uses:** in 17 municipalities, a use search shows the districts whose ordinance allows it, by right, by
  special exception or by conditional use, with a link to the use table (`permitted-uses.json`). These were read from
  the ordinances: Bedminster, Bridgeton, Bristol Township, Buckingham, Durham, Haycock, Hilltown, Milford and Tinicum
  Townships, and Hulmeville, Ivyland, Langhorne, Langhorne Manor, Morrisville, Newtown, Riegelsville and
  Trumbauersville Boroughs. The other municipalities post their ordinances on code sites that block automated
  reading, so there the search shows districts of the kind that usually allow the use, marked "not checked".

All county-specific settings are in `county-config.js`. To make the same map for another county, see [REUSE.md](REUSE.md).
