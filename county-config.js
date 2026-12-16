// Settings for one county. To use this map for another county, copy the whole site and change this file:
// see REUSE.md for a step-by-step guide. Nothing in index.html needs to change.
window.COUNTY_CONFIG = {
  // Names shown on the page.
  countyName: 'Bucks County',
  pageTitle: 'Bucks County Zoning and Parcel Map',
  heading: 'Bucks County zoning and parcels',
  footer: 'Parcel and zoning data: Bucks County Planning Commission (via PASDA). Township and county outlines: U.S. Census Bureau. Flood zones: FEMA. Verify zoning with the township before relying on it.',

  // Where the map opens: [latitude, longitude], and how far zoomed in (10 shows a whole county).
  center: [40.34, -75.13],
  zoom: 10,
  minZoom: 9,

  // The state's two-letter abbreviation, and the Census codes for the state and county
  // (Bucks County, Pennsylvania is state 42, county 017). These draw the outlines and pick the county's flood map panels.
  state: 'PA',
  stateFips: '42',
  countyFips: '017',

  // The county's public ArcGIS map service with zoning and parcel layers.
  mapService: 'https://services.pasda.psu.edu/server/rest/services/pasda/BucksCounty/MapServer',
  // How to recognize the two layers by name in that service (a layer whose name matches 'match' and not 'exclude').
  zoningLayer: { match: 'Municipal Zoning' },
  parcelLayer: { match: 'Parcels', exclude: 'Owned|Preserved' },

  // A sharper aerial photo offered in the layer list (leave out for none): the Delaware Valley Regional Planning
  // Commission's spring 2025 photos, 1 foot per pixel, served by PASDA. layers: which of the service's layers to draw.
  aerialPhotos: {
    url: 'https://imagery.pasda.psu.edu/arcgis/rest/services/pasda/DVRPC2025/MapServer',
    layers: [0],
    label: 'Aerial photo 2025 (sharper)',
    credit: 'Aerial photo: DVRPC 2025 (Nearmap), via PASDA'
  },

  // The field names the county uses in the zoning layer.
  zoningFields: {
    municipality: 'Municipali',   // township or borough name
    district: 'ZoningAbbr',       // district code, like R-1
    districtName: 'Zoning',       // district name, like Residential
    generalType: 'GenZoning',     // broad type, like Residential or Commercial (leave '' if none)
    acres: 'Acre',                // acres in the district (leave '' if none)
    link: 'Website'               // link to the district's section of the ordinance (leave '' if none)
  },
  // The field names the county uses in the parcel layer.
  parcelFields: {
    address: 'ADDRESS',
    municipality: 'MUNICIPALI',
    parcelNumber: 'PARCEL_NUM',
    owner: 'OWNER1',              // searched by "owner Smith" in the search box
    owner2: 'OWNER2',             // a second owner name, also searched (leave '' if none)
    // Lot size, searched by "10 acres", "5-10 acres" or "under 2 acres". The county writes the deed area as text,
    // like "22.98000000 AC" or "14956.00000000 SQFT" (a few say "2.14000000 1", also acres); many parcels leave it
    // blank, and those use their size on the map (Shape_Area, in Web Mercator square meters). Leave '' if none.
    lotSize: 'DEED_AREA',
    mappedArea: 'Shape_Area',
    buildingValue: 'BUILDING_V',  // assessed building value, searched on the search page (leave '' if none)
    landUse: 'LAND_USE_C'         // land use code, used to leave common ground out of building value searches
  },
  // Land use codes for common ground (HOA and condo open space), left out of building value searches.
  commonAreaLandUse: ['2106'],
  // What the Owner info tab shows: [label, field name], in order. Empty values are skipped.
  ownerInfo: [
    ['Owner', 'OWNER1'], ['Second owner', 'OWNER2'], ['In care of', 'CARE_OF'],
    ['Property address', 'ADDRESS'], ['Municipality', 'MUNICIPALI'], ['Parcel number', 'PARCEL_NUM'],
    ['Deed area', 'DEED_AREA'], ['Land use', 'LAND_USE_C'],
    ['Assessed land value', 'LAND_VALUE'], ['Assessed building value', 'BUILDING_V'], ['Total assessed value', 'TOTAL_VALU'],
    ['County record updated', 'MODIFY_DAT']
  ],
  // A line shown under the owner details (leave '' for none).
  ownerInfoNote: 'Assessed values are the county\'s values for figuring property taxes, based on 1972 prices. They are not market value.',
  moneyFields: ['LAND_VALUE', 'BUILDING_V', 'TOTAL_VALU'],  // shown as dollars
  dateFields: ['MODIFY_DAT'],                                // shown as dates

  // Land use in plain words. The parcel layer has only a number code (like 1001).
  // 'codes' gives the meaning of single codes; it wins over 'groups'.
  // 'groups' gives a broad meaning to every code that starts with the same digits.
  // Bucks County does not publish its code list, so both were worked out from the county's own parcels: what most
  // parcels with a code have in common (who owns them, whether they have a building). Codes in no group, or in a
  // group whose parcels were too mixed to name, show only the number. If you get the county assessment office's
  // own list, put its meanings in 'codes' and set 'note' to ''.
  landUse: {
    field: 'LAND_USE_C',
    codes: {
      '4204': 'Apartment complex', '4205': 'Apartment complex',
      '4259': 'Gas station',
      '4261': 'Golf course or country club'
    },
    groups: [
      ['10', 'Home (house, townhouse or condo)'],            // 206,000 parcels, almost all owned by people, with a building
      ['20', 'Empty land (no building)'], ['21', 'Empty land (no building)'],   // 94-100% have no building
      ['22', 'Empty land (no building)'], ['23', 'Empty land (no building)'], ['24', 'Empty land (no building)'],
      ['30', 'Industrial (factory, warehouse or similar)'], ['33', 'Industrial (factory, warehouse or similar)'],
      ['34', 'Industrial (factory, warehouse or similar)'], ['35', 'Industrial (factory, warehouse or similar)'],
      ['40', 'Business (store, office, restaurant or similar)'], ['41', 'Business (store, office, restaurant or similar)'],
      ['42', 'Business (store, office, restaurant or similar)'], ['43', 'Business (store, office, restaurant or similar)'],
      ['44', 'Business (store, office, restaurant or similar)'], ['45', 'Business (store, office, restaurant or similar)'],
      ['60', 'Retirement community'],
      ['88', 'Utility (water, sewer, electric or similar)'], ['89', 'Utility (water, sewer, electric or similar)'],
      ['98', 'Public land (owned by a township, borough, the county or the state)'],
      ['99', 'Public land (owned by a township, borough, the county or the state)']
    ],
    // Shown under the owner details when a code's words are shown (leave '' for none).
    note: 'Land use words are worked out from what the county\'s parcels with each code have in common, since the county does not publish its code list. For the exact meaning of a code, ask the Bucks County Board of Assessment.'
  },

  // The layer and field that name each parcel's school district (leave match '' if the county has none).
  // School districts can also be searched by name in the search box.
  schoolDistrict: { match: 'School Districts', field: 'Name' },

  // More county layers people can turn on in the layer list. Each is drawn by the county's map service in the colors
  // given here. 'info' lists [label, field] shown in a parcel's window when the layer is on and covers that spot.
  // 'colorField' and 'colors' color shapes by a field's value instead of one color.
  extraLayers: [
    { label: 'Preserved farmland and open space', match: 'Preserved Parcels', color: '#15803d', fillOpacity: 0.35,
      info: [['Preserved as', 'Type'], ['Preserved acres', 'Acreage']] },
    { label: 'Municipal parks and open space', match: 'Municipal Parks Open Space', color: '#0891b2', fillOpacity: 0.35,
      info: [['Park or open space', 'Park_Name_']] },
    { label: 'Steep slopes', match: 'Steep Slopes', minZoom: 13, fillOpacity: 0.45, width: 0,
      colorField: 'SlopeCode', colors: { '2': ['#facc15', '8-15%'], '3': ['#f97316', '15-25%'], '4': ['#b91c1c', '25% or more'] },
      info: [['Steep slope (percent)', 'SlopePerce']] }
  ],

  // The Census layer for the township and borough outlines. In most of the Northeast and Midwest this is
  // 'County Subdivisions'. Where towns are incorporated places instead, use 'Incorporated Places'.
  censusTownshipLayer: 'County Subdivisions',

  // Wildfire risk (FEMA National Risk Index) appears only for parcels rated this or higher:
  // 'Very Low', 'Relatively Low', 'Relatively Moderate', 'Relatively High' or 'Very High'.
  wildfireShowFrom: 'Relatively Moderate',

  // The file that says where each district's permitted uses are in each township's ordinance.
  zoningLinksFile: 'zoning-links.json',
  // The file with each township's chart of permitted and not-permitted uses per district.
  zoningUsesFile: 'zoning-uses.json',
  // The results of the weekly automatic link check, written by the Check zoning links workflow.
  linkStatusFile: 'link-status.json'
};
