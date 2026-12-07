"""Every download the trip ends are made from: where it comes from, what it is called here, its registry record and licence.

`fetch(dl, keys)` gets what is missing into `dl` (the city-shared `.geo/dl/ends/`), politely: one request at a time, a plain
user agent with no contact details, no key, no login. A file already there is not fetched again; delete it to refresh.
"""
import os, re, sys, time, urllib.request

UA = 'living-cities-bake'
ABS = 'https://www.abs.gov.au'
ASGS = ABS + '/statistics/standards/australian-statistical-geography-standard-asgs-edition-3/jul2021-jun2026/access-and-downloads/digital-boundary-files'
PACK = ABS + '/census/find-census-data/datapacks/download'
HTS = 'https://opendata.transport.nsw.gov.au/data/dataset/c0f9a300-38e5-4086-90fb-c7a1f0b0fe31/resource'
COM = 'https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets'
VISTA = 'https://opendata.transport.vic.gov.au/dataset/174fbf40-bef0-434a-8af0-891c7f3d2323/resource'
RIDERLOG = 'https://citydata.ada.unsw.edu.au/downloads/shapefiles'
OVERTURE_RELEASE = '2026-11-18.0'  # pinned, so that a rebuild gives the same places; the registry record names it
CCBY_ABS = 'CC BY 4.0 (ABS copyright page); attribute Australian Bureau of Statistics'

# key: (url, file under dl, registry id, licence, what it is)
SOURCES = {
    'mb_counts': (ABS + '/census/guide-census-data/mesh-block-counts/2021/Mesh%20Block%20Counts%2C%202021.xlsx', 'mb_counts_2021.xlsx',
                  'abs-mesh-block-counts-2021', CCBY_ABS, 'persons and dwellings counted in each mesh block, Census night 10 August 2021'),
    'mb_shp': (ASGS + '/MB_2021_AUST_SHP_GDA2020.zip', 'MB_2021_AUST_SHP_GDA2020.zip', 'abs-asgs-2021-boundaries', CCBY_ABS,
               'mesh block boundaries, ASGS Edition 3 (2021), GDA2020'),
    'lga_shp': (ASGS + '/LGA_2021_AUST_GDA2020_SHP.zip', 'LGA_2021_AUST_GDA2020_SHP.zip', 'abs-asgs-2021-boundaries', CCBY_ABS,
                'local government area boundaries, 2021, GDA2020'),
    'sa2_2016_shp': (ABS + '/AUSSTATS/subscriber.nsf/log?openagent&1270055001_sa2_2016_aust_shape.zip&1270.0.55.001&Data%20Cubes&A09309ACB3FA50B8CA257FED0013D420&0&July%202016&12.07.2016&Latest',
                     'SA2_2016_AUST_SHP.zip', 'abs-asgs-2021-boundaries', CCBY_ABS, 'SA2 boundaries, ASGS 2016, GDA94: the areas the 2016 counts are given for'),
    'wpp2021_nsw': (PACK + '/2021_WPP_SA2_for_NSW_short-header.zip', '2021_WPP_SA2_NSW.zip', 'abs-census-2021-wpp-pow-sa2', CCBY_ABS, 'Working Population Profile 2021, NSW, by place-of-work SA2'),
    'wpp2021_vic': (PACK + '/2021_WPP_SA2_for_VIC_short-header.zip', '2021_WPP_SA2_VIC.zip', 'abs-census-2021-wpp-pow-sa2', CCBY_ABS, 'Working Population Profile 2021, Victoria, by place-of-work SA2'),
    'wpp2016_nsw': (PACK + '/2016_WPP_SA2_for_NSW_short-header.zip', '2016_WPP_SA2_NSW.zip', 'abs-census-2021-wpp-pow-sa2', CCBY_ABS, 'Working Population Profile 2016, NSW, by place-of-work SA2'),
    'wpp2016_vic': (PACK + '/2016_WPP_SA2_for_VIC_short-header.zip', '2016_WPP_SA2_VIC.zip', 'abs-census-2021-wpp-pow-sa2', CCBY_ABS, 'Working Population Profile 2016, Victoria, by place-of-work SA2'),
    'gcp2016_nsw': (PACK + '/2016_GCP_SA2_for_NSW_short-header.zip', '2016_GCP_SA2_NSW.zip', 'abs-census-travel-to-work-api', CCBY_ABS, 'General Community Profile 2016, NSW, by usual-residence SA2'),
    'gcp2016_vic': (PACK + '/2016_GCP_SA2_for_VIC_short-header.zip', '2016_GCP_SA2_VIC.zip', 'abs-census-travel-to-work-api', CCBY_ABS, 'General Community Profile 2016, Victoria, by usual-residence SA2'),
    'gcp2021_nsw': (PACK + '/2021_GCP_SA1_for_NSW_short-header.zip', '2021_GCP_SA1_NSW.zip', 'abs-census-2021-datapack-gcp-sa1', CCBY_ABS, 'General Community Profile 2021, NSW, by SA1 (101 MB)'),
    'gcp2021_vic': (PACK + '/2021_GCP_SA1_for_VIC_short-header.zip', '2021_GCP_SA1_VIC.zip', 'abs-census-2021-datapack-gcp-sa1', CCBY_ABS, 'General Community Profile 2021, Victoria, by SA1 (125 MB)'),
    'fes': ('https://services1.arcgis.com/cNVyNtjGVZybOQWZ/arcgis/rest/services/FES2022_Block_Data/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson',
            'cos_fes2022_blocks.geojson', 'cos-floor-space-employment-2022', 'CC BY 4.0 (City of Sydney hub); attribute City of Sydney', 'Floor Space and Employment Survey 2022, jobs by block'),
    'clue_jobs': (COM + '/employment-by-block-by-clue-industry/exports/csv?delimiter=%2C', 'clue_jobs_by_block.csv', 'com-clue-jobs-floor-space',
                  'CC BY 4.0; attribute City of Melbourne', 'Census of Land Use and Employment, jobs by block and year'),
    'clue_blocks': (COM + '/blocks-for-census-of-land-use-and-employment-clue/exports/geojson', 'clue_blocks.geojson', 'com-clue-jobs-floor-space',
                    'CC BY 4.0; attribute City of Melbourne', 'the blocks CLUE counts by'),
    'clue_cafes': (COM + '/cafes-and-restaurants-with-seating-capacity/exports/csv?delimiter=%2C', 'clue_cafes.csv', 'com-clue-cafes',
                   'CC BY 4.0; attribute City of Melbourne', 'cafes and restaurants with their seats, each CLUE year'),
    'clue_bars': (COM + '/bars-and-pubs-with-patron-capacity/exports/csv?delimiter=%2C', 'clue_bars.csv', 'com-clue-bars',
                  'CC BY 4.0; attribute City of Melbourne', 'bars and pubs with their patron capacity, each CLUE year'),
    'nsw_schools': ('https://data.nsw.gov.au/data/dataset/78c10ea3-8d04-4c9c-b255-bbf8547e37e7/resource/3e6d5f6a-055c-440d-a690-fc0537c31095/download/master_dataset.csv',
                    'nsw_schools_master.csv', 'nsw-public-schools-master', 'CC BY 4.0 except ACARA items (ICSEA), which are not read; attribute NSW Department of Education',
                    'NSW government schools with their latest enrolment (full-time equivalent)'),
    'vic_school_locations': ('https://content.vic.gov.au/DE-School-Locations%20-2026', 'vic_school_locations_2026.csv', 'vic-school-locations-enrolments',
                             'CC BY 4.0; attribute Victorian Department of Education', 'every Victorian school, all sectors, with its place, 2026'),
    'vic_school_enrolments': ('https://content.vic.gov.au/DE-All-Schools-Enrolments-2026', 'vic_school_enrolments_2026.csv', 'vic-school-locations-enrolments',
                              'CC BY 4.0; attribute Victorian Department of Education', 'every Victorian school\'s enrolment, February census 2026'),
    'vic_dates': ('https://discover.data.vic.gov.au/dataset/a8bc540d-181b-4fb5-8110-5fe52a04f6a7/resource/caaa47de-8626-46a6-aa28-3d948c15c5d9/download/important-dates-october-2026.csv',
                  'vic_important_dates.csv', 'vic-important-dates', 'CC BY 4.0; attribute State of Victoria', 'Victoria\'s school terms and public holidays'),
    'nsw_terms_2026': ('https://education.nsw.gov.au/content/dam/main-education/schooling/calendars/2026/2026Calendar_v2.ics', 'nsw_terms/2026Calendar_v2.ics',
                       'nsw-school-calendars', 'CC BY 4.0 (education.nsw.gov.au/about-us/copyright); attribute NSW Department of Education',
                       'NSW school calendar 2026 (terms, eastern and western divisions)'),
    'nsw_terms_2027': ('https://education.nsw.gov.au/content/dam/main-education/schooling/calendars/2027/2027_Calendar.ics', 'nsw_terms/2027_Calendar.ics',
                       'nsw-school-calendars', 'CC BY 4.0 (education.nsw.gov.au/about-us/copyright); attribute NSW Department of Education',
                       'NSW school calendar 2027'),
    'npws_tracks': ('https://datasets.seed.nsw.gov.au/dataset/d814e21d-56d0-4ee6-a594-afb57d142de9/resource/162c4a2c-5e73-42b9-bc10-6555ab8b30c2/download/infrastructure_npws_tracksection.zip',
                    'npws_tracksection.zip', 'npws-track-sections', 'CC BY; attribute NSW Department of Climate Change, Energy, the Environment and Water',
                    'NPWS walking track sections with their class'),
    'nsw_visits': ('https://data.nsw.gov.au/data/dataset/59ca6acc-8b14-4e53-a7d1-a82af31af27f/resource/116834cb-9c89-4925-9c43-fb50def37f5d/download/annual-visitation-dciths-cultural-institutions.xlsx',
                   'nsw_cultural_visitation.xlsx', 'nsw-cultural-institutions-visitation', 'CC BY; attribute NSW Government',
                   'annual visits to the State\'s cultural institutions'),
    'hts_lga': (HTS + '/8b0a7e54-9dea-43c3-9804-5e2917bf4f1f/download/data-by-lga-2020_21-to-2024_25.xlsx', 'hts_lga.xlsx', 'tfnsw-household-travel-survey',
                'CC BY; attribute Transport for NSW', 'Household Travel Survey, trips by mode and journeys by purpose, by council area of home'),
    'hts_sa3': (HTS + '/e95e31d5-64ed-44f1-b845-250498849758/download/data-by-sa3-2020_21-to-2024_25.xlsx', 'hts_sa3.xlsx', 'tfnsw-household-travel-survey',
                'CC BY; attribute Transport for NSW', 'Household Travel Survey by SA3 of home'),
    'hts_region': (HTS + '/116c8de1-e840-49f1-96de-60ec94b1fecb/download/data-by-region-2020_21-to-2024_25.xlsx', 'hts_region.xlsx', 'tfnsw-household-travel-survey',
                   'CC BY; attribute Transport for NSW', 'Household Travel Survey by region (Sydney GCCSA)'),
    'riderlog_sydney': (RIDERLOG + '/greatersydney_nsw_riderlog_2010to2013.zip', 'riderlog_sydney_2010to2013.zip', 'riderlog-sydney-2010-2013',
                        'CC BY (UNSW catalogue); cite Leao and Pettit (2017), City Futures Research Centre', 'RiderLog rides in Greater Sydney, 2010 to 2013'),
}
for _y in (2010, 2011, 2012, 2013):
    SOURCES[f'riderlog_melbourne_{_y}'] = (RIDERLOG + f'/greatermelbourne_vic_riderlogpublic_{_y}.zip', f'riderlog_melbourne_{_y}.zip', 'riderlog-melbourne',
                                           'CC BY (UNSW catalogue); cite Leao and Pettit (2017), City Futures Research Centre', f'RiderLog rides in Greater Melbourne, {_y}')
_VISTA_FILES = {
    'trips_vista_2024_2025.csv': 'f8d93c74-cf02-48d7-a368-fc207c0b3c4f', 'person_vista_2024_2025.csv': '2a38732d-04dc-4af5-8a52-f281a8ecebb7',
    'household_vista_2024_2025.csv': '1b73f806-1565-4243-96d7-78f9002c3e8f', 'trips_vista_2023_2024.csv': 'c37bf08d-f4d0-4c92-b341-499ceb0eab1d',
    'person_vista_2023_2024.csv': '6b8ec11b-a94d-465a-93ae-a3c514ff84bc', 'household_vista_2023_2024.csv': '539ca066-f4d2-4e59-b61a-899970a353c6',
    'trips_vista_2022_2023.csv': '0ca7e68d-24f4-4124-854a-346336a0a7b8', 'person_vista_2022_2023.csv': '6a963ad0-fe4e-4303-a15d-9a1322557cf1',
    'household_vista_2022_2023.csv': 'e9d250fe-ceb6-4244-8250-5a0f143db35e', 'trips_vista_2012_2020_lga_v1.csv': 'a05137c7-9593-40d7-9310-9a2bdfdbfe5d',
    'persons_vista_2012_2020_lga_v1.csv': '992a1ab5-6c41-43be-855c-7d4c3e24c3ef', 'households_vista_2012_2020_lga_v1.csv': '0c174bda-2645-4b15-a46a-6da0046858b1',
}
for _f, _r in _VISTA_FILES.items():
    SOURCES['vista_' + _f[:-4]] = (f'{VISTA}/{_r}/download/{_f}', 'vista/' + _f, 'vista-travel-survey', 'CC BY 4.0; attribute Department of Transport and Planning, Victoria',
                                   'VISTA, the Victorian Integrated Survey of Travel and Activity: ' + _f[:-4].replace('_', ' '))

# The State parts each city uses (the national files are read for the city's own state)
STATE = {'sydney': ('1', 'NSW'), 'melbourne': ('2', 'VIC')}
VISTA_KEYS = [k for k in SOURCES if k.startswith('vista_')]


def keys_for(city):
    st = STATE[city][1].lower()
    ks = ['mb_counts', 'mb_shp', 'lga_shp', 'sa2_2016_shp', f'wpp2021_{st}', f'wpp2016_{st}', f'gcp2016_{st}', f'gcp2021_{st}', 'vic_school_enrolments']
    if city == 'sydney':
        ks += ['fes', 'nsw_schools', 'nsw_terms_2026', 'nsw_terms_2027', 'npws_tracks', 'nsw_visits', 'hts_lga', 'hts_sa3', 'hts_region', 'riderlog_sydney'] + VISTA_KEYS
    else:
        ks += ['clue_jobs', 'clue_blocks', 'clue_cafes', 'clue_bars', 'vic_school_locations', 'vic_dates'] + VISTA_KEYS + \
              [f'riderlog_melbourne_{y}' for y in (2010, 2011, 2012, 2013)]
    return ks


def path(dl, key): return os.path.join(dl, SOURCES[key][1])


def fetch(dl, keys):
    for k in keys:
        url, rel = SOURCES[k][0], SOURCES[k][1]
        out = os.path.join(dl, rel)
        if os.path.exists(out) and os.path.getsize(out) > 0: continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        print(f'  fetching {rel}', file=sys.stderr)
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=600) as r, open(out + '.part', 'wb') as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b: break
                        f.write(b)
                os.replace(out + '.part', out); break
            except OSError as e:
                if attempt == 2: raise SystemExit(f'could not fetch {url}: {e}')
                time.sleep(10 * (attempt + 1))
        time.sleep(1)


def fetch_places(dl, city, bounds):
    """Overture's places in the city's box, from the pinned release, read over S3 with DuckDB (no key)."""
    out = os.path.join(dl, f'overture_places_{city}_{OVERTURE_RELEASE}.parquet')
    if os.path.exists(out): return out
    import duckdb
    S, W, N, E = bounds
    c = duckdb.connect(); c.execute("install spatial;load spatial;install httpfs;load httpfs;set s3_region='us-west-2'")
    c.execute(f"""copy (select id, names.primary as name, basic_category, taxonomy.primary as tax, taxonomy.hierarchy as hier, confidence,
        operating_status, sources[1].dataset as ds, sources[1].license as lic, ST_X(geometry) lon, ST_Y(geometry) lat
        from read_parquet('s3://overturemaps-us-west-2/release/{OVERTURE_RELEASE}/theme=places/type=place/*')
        where bbox.xmin<{E} and bbox.xmax>{W} and bbox.ymin<{N} and bbox.ymax>{S}) to '{out}.part' (format parquet)""")
    os.replace(out + '.part', out)
    return out


# read from the bake's caches or over S3, not downloaded by fetch(): their licences, for the arrays made from them
OTHER_LICENCES = {
    'overture': 'per row: CDLA-Permissive-2.0 (Meta, Microsoft), Apache-2.0 (Foursquare: keep its notice), CC0 (AllThePlaces)',
    'overture_buildings': 'ODbL 1.0 (OpenStreetMap) and CDLA-Permissive-2.0 (Overture); attribute OpenStreetMap contributors and Overture Maps Foundation',
    'osm': 'ODbL 1.0; attribute OpenStreetMap contributors (arrays made from it are a derived database under the same licence)',
    # a table exported by hand from Census TableBuilder and saved in .geo/dl/ends/tablebuilder/ (journeys.py): only when there is one
    'tablebuilder_sydney': 'CC BY 4.0 (ABS site notice); attribute Australian Bureau of Statistics',
    'tablebuilder_melbourne': 'CC BY 4.0 (ABS site notice); attribute Australian Bureau of Statistics',
}


def licence(key): return SOURCES[key][3] if key in SOURCES else OTHER_LICENCES[key]
def registry(key): return SOURCES[key][2]
def url(key): return SOURCES[key][0]
