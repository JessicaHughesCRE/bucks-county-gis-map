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
    owner: 'OWNER1'
  },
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

  // The layer and field that name each parcel's school district (leave match '' if the county has none).
  schoolDistrict: { match: 'School Districts', field: 'Name' },

  // More county layers people can turn on in the layer list. Each is drawn by the county's map service in the colors
  // given here. 'info' lists [label, field] shown in a parcel's window when the layer is on and covers that spot.
  // 'colorField' and 'colors' color shapes by a field's value instead of one color.
  extraLayers: [
    { label: 'School districts', match: 'School Districts', color: '#7c3aed', fillOpacity: 0, width: 2.5,
      info: [['School district', 'Name']] },
    { label: 'Preserved farmland and open space', match: 'Preserved Parcels', color: '#15803d', fillOpacity: 0.35,
      info: [['Preserved as', 'Type'], ['Preserved acres', 'Acreage']] },
    { label: 'Municipal parks and open space', match: 'Municipal Parks Open Space', color: '#0891b2', fillOpacity: 0.35,
      info: [['Park or open space', 'Park_Name_']] },
    { label: 'Steep slopes', match: 'Steep Slopes', minZoom: 13, fillOpacity: 0.45, width: 0,
      colorField: 'SlopeCode', colors: { '2': ['#facc15', '8-15%'], '3': ['#f97316', '15-25%'], '4': ['#b91c1c', '25% or more'] },
      info: [['Steep slope (percent)', 'SlopePerce']] },
    { label: 'Proposed developments', match: 'Proposed Developments', color: '#db2777', fillOpacity: 0.25, dashed: true,
      info: [['Proposed development', 'Proposal'], ['Applicant', 'Applicant'], ['Review stage', 'SubLevel'], ['Year', 'Year'], ['County review letter', 'ReviewLett']] }
  ],

  // The Census layer for the township and borough outlines. In most of the Northeast and Midwest this is
  // 'County Subdivisions'. Where towns are incorporated places instead, use 'Incorporated Places'.
  censusTownshipLayer: 'County Subdivisions',

  // Wildfire risk (FEMA National Risk Index) appears only for parcels rated this or higher:
  // 'Very Low', 'Relatively Low', 'Relatively Moderate', 'Relatively High' or 'Very High'.
  wildfireShowFrom: 'Relatively Moderate',

  // The file that says where each district's permitted uses are in each township's ordinance.
  zoningLinksFile: 'zoning-links.json'
};
