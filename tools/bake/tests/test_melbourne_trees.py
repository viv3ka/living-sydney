"""Melbourne's council tree readers, each on rows in its file's own shape (taken from the files of 5 December 2026), and the
shared pieces they use. Standard library only: python3 -m unittest discover -s tools/bake/tests (tests/bake-python.test.ts
runs it with the rest)."""
import collections, csv, io, json, math, os, struct, sys, tempfile, unittest, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from cities import melbourne_trees as mt
from cities.tree_inventory import (Tree, binomial, clean, display, key, middle, num, rows_dbf, text, trait_key, utd_height, dedupe, fit_heights, fitted,
                                   NOT_A_NAME, load_names)


def rows(s):
    return list(csv.DictReader(io.StringIO(s.lstrip('\n'))))


COM = '''
com_id,scientific_name,common_name,genus,diameter_breast_height,year_planted,age_description,located_in,latitude,longitude,uploaddate
1023218,Platanus x acerifolia,London Plane,Platanus,27,1900,Mature,Street,-37.80498629,144.968114,
1731708,Platanus x acerifolia Ÿ??BloodgoodŸ??,Ÿ??BloodgoodŸ?? London Planetree,Platanus,,2018,Semi-mature,Street,-37.81822503,144.9497801,
'''
CASEY = '''
assetnumber,geo_point_2d,description,treetype,shortdescription,treeage,treehealth,treeheight_m,diameterbreast_hcm,canopyewwidth_m,canopynswidth_m
10609311,"-38.044908, 145.293681",Wallangarra White Gum,Street Tree,Street Tree,Mature,Fair,14,60,10,8
10524101,"-38.124407, 145.305693",Eucalypt,Street Tree,Street Tree,Mature,Not Appliable,0,0,0,0
10475949,"-38.1377150394, 145.2561509889",Dead species,Street Tree,Street Tree,Senescent,Not Appliable,5,0,0,0
10600037,"-38.0603261333, 145.3642861604",Chinese Elm,Street Tree,Testing,To be determined,To be determined,0,0,0,0
'''
HB = '''
type,suburb,ward_name,easting,northing,melway_ref,dbh_mm,Genus,Species
Park Tree,Altona Meadows,Wetlands,305374.38,5806778.69,53:H10,150-300,Eucalyptus,tricarpa
Park Tree,Altona Meadows,Wetlands,305376.94,5806767.2,53:H10,Not Applicable,Unknown,Unknown
Vacant,Spotswood,Strand,313713.86,5811221.93,41:K12,Not Applicable,Unknown,Unknown
Street Tree,Altona North,Cherry Lake,311447.81,5810588.03,Unknown,150-300,Dead,flexuosa
'''
MANN = '''
date1,house,street,str_type,suburb,pcode,alphatree,species,height,dbh,treearea,lat,lon
28/07/2010,2-4,Pine,Av,PARK ORCHARDS,3114,P,Pinus radiata,15+m,500 - 1000mm,Area 6,-37.77979866800,145.22110411100
21/05/2008,1-3,Websters,Rd,TEMPLESTOWE,3106,V,Vacant Planting,0-2m,0 - 100mm,Area 5,-37.74946970400,145.16898059500
7/07/2008,48,King,Str,DONCASTER EAST,3109,S,Stump,0-2m,0 - 100mm,Area 3,-37.77369350200,145.15116623300
'''
PP = '''
lat,lon,species,common,dbh,crown,crown_min,crown_max,height,location,ref,planted,updated,TABLE_ROW_ID
-37.876099,144.980742,Platanus X acerifolia,London Plane,90,20.5,19,22,25+,street,1449,1/01/1960,22/04/2021,1449
-37.883181,144.978761,Eucalyptus conferruminata,X,60,8,8,8,10,street,367,1/01/1980,18/02/2021,367
-37.877444,144.989049,Ulmus glabra ‘Horizontalis’,Horizontal Elm,30,7.5,7,8,0,street,2324,1/01/1970,23/04/2021,2324
'''
GE = [
    '{"type": "Feature", "properties": {"ogr_fid": 1, "id": 1, "feature_id": "TS56201", "DBH": 12.0, "Height": 4.0, "Spread": 2.0, "Botanical": "Corymbia ficifolia", "Common_Name": "Red Flowering Gum", "easting": 326794.69, "northing": 5804111.73, "LocationType": "Street Tree"}, "geometry": {"type": "Point", "coordinates": [145.03014155146732, -37.894044171115624]}}',
    '{"type": "Feature", "properties": {"ogr_fid": 709, "id": 709, "feature_id": "TP114024", "DBH": 3.0, "Height": 0.0, "Spread": 0.0, "Botanical": "Magnolia x soulangeana", "Common_Name": "Saucer Magnolia", "easting": 326519.8, "northing": 5806574.96, "LocationType": "Park Tree"}, "geometry": {"type": "Point", "coordinates": [145.02760903099283, -37.871803724324856]}}']
YARRA = '''
"lat, lon",genus,species,dbh,year_min,year_max,crown,height,common,location,ref,maintenance,maturity,planted,updated,health,structure,description,family,"ule_min, ule_max",address
"-37.7991264799069, 144.997923851431",Agonis,A. flexuosa 'After Dark',15,,,,4,After Dark Willow Myrtle,,13672,,Semi-mature,,14/11/2016,,,,,20,"3 BATH STREET, ABBOTSFORD 3067"
"-37.7847964312689, 144.971156777702",Stump,,60,,,,1,Stump,,1702,,Young,,29/06/2016,,,,,20,"839 DRUMMOND STREET, CARLTON NORTH 3054"
"-37.7846187119359, 144.987747593485",Ulmus,,5,,,,1,Elm,,4080,,Young,,14/11/2016,,,,,0,"24 FALCONER STREET, FITZROY NORTH 3068"
"-37.7755470374459, 144.980444386129",Callistemon,C. 'Kings Park Special',2,,,,2,Crimson Bottlebrush,,2037,,Young,,24/08/2016,,,,,20,"18 TAYLOR STREET, FITZROY NORTH 3068"
'''
WYN = '''
"TreeInspect_CanopyWidth","TreeInspect_DateUpdated","TreeInspect_Dbh","TreeInspect_Health","TreeInspect_Height","TreeInspect_MultiDbh","TreeInspect_Problems","TreeInspect_RecommendedWorks","TreeInspect_Structure","TreeInspect_TreeAge","TreeInspect_Trunk","TreeInspect_Ule","TreeInspect_inspection_date","TreeInspect_inspection_date_obj","TreeInspect_inspection_type","TreeInspect_latitude","TreeInspect_longitude","TreeInspect_tree_botanical","TreeInspect_tree_common","TreeInspect_tree_origin"
"2","2015-04-23 23:30:00","10","Fair","2","None","None","Visibility/clearance","Fair","Mature","None","5 to 10 years","2012-09-12 00:00:00","2012-09-12 00:00:00","Tree","-37.853530121","144.67116416","Callistemon citrinus","Crimson Bottle Brush","Victoria"
"9","2017-11-24 09:38:45","40","Fair","5.1 - 10 m","None","None","None","Fair","Semi-Mature","None","20+ years","2017-11-24 09:37:39","2017-11-24 09:37:39","Tree","-37.859607866","144.67776485","Eucalyptus camaldulensis","River Red Gum","Victoria"
"5","2015-04-23 23:30:00","35","Good","5","None","None","No works","Fair","Mature","None","10 to 20 years","2012-09-14 00:00:00","2012-09-14 00:00:00","Tree","-37.8698765918","144.65258201","Removed","Removed","N/A"
"1","2015-04-23 23:30:00","2","Dead","3","None","Canopy deadwood","Removal","Poor","Semi mature","None","0 years","2012-09-12 00:00:00","2012-09-12 00:00:00","Tree","-37.852496889","144.67161476","Melia azedarach","White Cedar","Australia"
'''
# one Moreton Bay fig inspected four times (2014 to 2017), and a mahogany inspected twice, the later finding it dead
WYN_LOG = WYN.strip().split('\n')[0] + '''
"4","2015-04-23 23:30:00","32","Good","7","None","Roots mechanical damage, Trunk codominant","Mulch required","Fair","Semi mature","None","20-30 years","2014-06-12 01:08:26","2014-06-12 01:08:26","Tree","-37.9046319941","144.650796037","Ficus macrophylla","Moreton Bay Fig","Native"
"5","2017-09-13 16:32:31","25","Fair","9","18-18","None","No works","Fair","Mature","2","9-20 years","2017-09-13 16:32:31","2017-09-13 16:32:31","Tree","-37.9046319941","144.650796037","Ficus macrophylla","Moreton Bay Fig","Native"
"5","15/09/2016 4:26:03 PM","28","Fair","7","20-20","None","No works","Fair","Mature","2","9-20 years","10-May-16","10-May-16","Tree","-37.9046319941","144.650796037","Ficus macrophylla","Moreton Bay Fig","Native"
"4","2015-12-08 19:26:01","32","Good","7","None","Mechanical damage to roots, Codominant trunks","Mulch required","Fair","None","None","20-30 years","2015-09-18 05:54:14","2015-09-18 05:54:14","Tree","-37.9046319941","144.650796037","Ficus macrophylla","Moreton Bay Fig","Native"
"5","2015-04-23 23:30:00","60","Fair","16","None","None","No works","Fair","Mature","None","20-30 years","2014-07-06 22:30:04","2014-07-06 22:30:04","Tree","-37.9046313643","144.666510891","Eucalyptus botryoides","Southern Mahogany","Native"
"5","15/09/2016 4:27:34 PM","60","Dead","16","60","None","Removal","Poor","Mature","1","1-5 years","21-Jun-16","21-Jun-16","Tree","-37.9046313643","144.666510891","Eucalyptus botryoides","Southern Mahogany","Native"
'''
GEEL = '''
tree_id,geo_point_2d,genus,species,common,unittype,age,height,crown_width,dbh,plant_year,height_range
15127,"-38.11955472545436, 144.6318604914856",FRAXINUS,ANGUSTIFOLIA,NARROW LEAFED ASH,STREET,Semi-mature,6.0,5.0,0.2 - 0.4,,5-10 metres
15127,"-38.11955472545436, 144.6318604914856",FRAXINUS,ANGUSTIFOLIA,NARROW LEAFED ASH,STREET,Semi-mature,,5.0,0.2 - 0.4,,5-10 metres
175107,"-38.24574379546925, 144.34450945233658",,,,NOTREE,,,,,,
'''


class Readers(unittest.TestCase):
    def test_com(self):
        a, b = [mt.com_row(r) for r in rows(COM)]
        self.assertEqual((a.spelling, a.common, a.dbh, a.h, a.planted), ('Platanus x acerifolia', 'London Plane', 27.0, None, 0))   # 1900: a placeholder
        self.assertAlmostEqual(a.lat, -37.80498629); self.assertAlmostEqual(a.lon, 144.968114)
        self.assertEqual((b.spelling, b.planted), ("Platanus x acerifolia 'Bloodgood'", 2018))
        self.assertEqual(binomial(b.spelling), 'Platanus x acerifolia')

    def test_casey(self):
        a, b, c, d = [mt.casey_row(r) for r in rows(CASEY)]
        self.assertEqual((a.spelling, a.h, a.hhow, a.crown, a.dbh), ('Wallangarra White Gum', 14.0, 'measured', 9.0, 60.0))
        self.assertEqual((a.lat, a.lon), (-38.044908, 145.293681))
        self.assertEqual((b.spelling, b.h, b.hhow, b.crown, b.dbh), ('Eucalypt', None, '', None, None))   # 0 is not measured
        self.assertEqual((c, d), ('dead', 'test record'))

    def test_brimbank(self):
        base = {'Name': 'Denton Avenue', 'Location': 'Front 136 DENTON AVENUE, St Albans', 'Type': 'TR-Street Tree', 'Comment': 'No',
                'Status': 'Existing', 'Genus': 'Eucalyptus', 'Species': "cladocalyx 'Nana'", 'dbh': '50-70', 'Long': '144.80133256228862',
                'Lat': '-37.762952144816374', 'height': '06-10', 'canopy': '>20', 'overhead_w': 'Other', 'program': 'Not Specified'}
        t = mt.brimbank_row(base)
        self.assertEqual((t.spelling, t.h, t.hhow, t.crown, t.dbh), ("Eucalyptus cladocalyx 'Nana'", 8.0, 'class', 22.5, 60.0))
        self.assertEqual(mt.brimbank_row(base | {'Status': 'Removed'}), 'removed')
        u = mt.brimbank_row(base | {'Genus': 'Not Specified', 'Species': 'Not Specified', 'height': 'Not Specified', 'Canopy': '02-06', 'canopy': None})
        self.assertEqual((u.spelling, u.h, u.crown), ('Not Specified', None, 4.0))
        self.assertTrue(NOT_A_NAME.match(u.spelling))
        self.assertEqual(mt.brimbank_row(base | {'Species': 'Not Specified'}).spelling, 'Eucalyptus')

    def test_hobsons_bay(self):
        a, b, c, d = [mt.hobsons_bay_row(r) for r in rows(HB)]
        self.assertEqual((a.spelling, a.dbh, a.h), ('Eucalyptus tricarpa', 22.5, None))
        self.assertAlmostEqual(a.lat, -37.8656970, places=6); self.assertAlmostEqual(a.lon, 144.7874060, places=6)   # PROJ, EPSG:28355
        self.assertEqual(b.spelling, 'Unknown')
        self.assertEqual((c, d), ('vacant site', 'dead'))

    def test_manningham(self):
        a, b, c = [mt.manningham_row(r) for r in rows(MANN)]
        self.assertEqual((a.spelling, a.h, a.hhow, a.dbh), ('Pinus radiata', 17.5, 'class', 75.0))
        self.assertEqual((b, c), ('vacant site', 'stump'))

    def test_port_phillip(self):
        a, b, c = [mt.port_phillip_row(r) for r in rows(PP)]
        self.assertEqual((a.spelling, a.common, a.h, a.hhow, a.crown, a.dbh, a.planted), ('Platanus X acerifolia', 'London Plane', 25.0, 'measured', 20.5, 90.0, 1960))
        self.assertEqual(b.common, '')                                  # 'X': no common name
        self.assertEqual((c.spelling, c.h, c.hhow), ("Ulmus glabra 'Horizontalis'", None, ''))

    def test_port_phillip_bytes(self):
        """The file is Windows-1252 where it is not ASCII."""
        with tempfile.NamedTemporaryFile('wb', suffix='.csv', delete=False) as f:
            f.write(PP.lstrip('\n').encode('cp1252'))
        try: self.assertIn('‘Horizontalis’', text(f.name))
        finally: os.unlink(f.name)

    def test_glen_eira(self):
        a, b = [mt.glen_eira_row(json.loads(s)) for s in GE]
        self.assertEqual((a.spelling, a.common, a.h, a.crown, a.dbh), ('Corymbia ficifolia', 'Red Flowering Gum', 4.0, 2.0, 12.0))
        self.assertAlmostEqual(a.lon, 145.0301416, places=6); self.assertAlmostEqual(a.lat, -37.8940442, places=6)
        self.assertEqual((b.h, b.crown, b.hhow), (None, None, ''))

    def test_yarra(self):
        a, b, c, d = [mt.yarra_row(r) for r in rows(YARRA)]
        self.assertEqual((a.spelling, a.h, a.dbh), ("Agonis flexuosa 'After Dark'", 4.0, 15.0))
        self.assertAlmostEqual(a.lat, -37.79912648)
        self.assertEqual(b, 'stump')
        self.assertEqual(c.spelling, 'Ulmus')
        self.assertEqual(d.spelling, "Callistemon 'Kings Park Special'")
        self.assertEqual(binomial(d.spelling), 'Callistemon')

    def test_wyndham(self):
        a, b, c, d = [mt.wyndham_row(r) for r in rows(WYN)]
        self.assertEqual((a.spelling, a.common, a.h, a.hhow, a.crown, a.dbh), ('Callistemon citrinus', 'Crimson Bottle Brush', 2.0, 'measured', 2.0, 10.0))
        self.assertEqual((b.h, b.hhow), (7.55, 'class'))
        self.assertEqual((c, d), ('removed', 'dead'))

    def test_wyndham_inspections(self):
        """One tree per position and name, judged by its latest inspection: the fig of 2017 kept, the mahogany found dead in
        2016 dropped, and the earlier rows counted as earlier inspections."""
        d = tempfile.mkdtemp()
        try:
            open(os.path.join(d, 'trees-wyndham-2018.csv'), 'w', encoding='utf-8').write(WYN_LOG.lstrip('\n'))
            got = [mt.wyndham_row(r) for r in mt.wyndham_rows(d)]
        finally:
            os.unlink(os.path.join(d, 'trees-wyndham-2018.csv')); os.rmdir(d)
        trees = [t for t in got if not isinstance(t, str)]
        self.assertEqual([(t.spelling, t.h, t.dbh) for t in trees], [('Ficus macrophylla', 9.0, 25.0)])
        self.assertEqual(sorted(t for t in got if isinstance(t, str)), ['an earlier inspection of the same tree'] * 4 + ['dead'])
        self.assertEqual([mt._when(x) for x in ('2014-06-12 01:08:26', '15/09/2016 4:26:03 PM', '10-May-16', '')],
                         [(2014, 6, 12), (2016, 9, 15), (2016, 5, 10), (0, 0, 0)])

    def test_geelong(self):
        a, b, c = [mt.geelong_row(r) for r in rows(GEEL)]
        self.assertEqual((a.spelling, a.common, a.h, a.hhow, a.crown, a.dbh), ('FRAXINUS ANGUSTIFOLIA', 'NARROW LEAFED ASH', 6.0, 'measured', 5.0, 30.0))
        self.assertEqual((b.h, b.hhow), (7.5, 'class'))                # the same row without its height: the middle of its range
        self.assertEqual(c, 'no tree (NOTREE)')
        self.assertEqual(binomial(a.spelling), 'Fraxinus angustifolia')

    def test_every_council_has_a_reader_and_a_file(self):
        self.assertEqual(len(mt.COUNCILS), 10)
        # the councils first, so their trees keep their source numbers; Vicmap's aerial survey after them
        self.assertEqual([s['id'] for s in mt.TREE_SOURCES[:10]], [c[0] for c in mt.COUNCILS])
        self.assertEqual((len(mt.TREE_SOURCES), mt.AERIAL, mt.TREE_SOURCES[10]['id'], mt.TREE_SOURCES[10]['kind']), (11, 10, 'vicmap-tree-urban', 'aerial'))
        self.assertNotIn('kind', mt.TREE_SOURCES[0])   # an inventory is the default
        for sid, name, asof, lic, parts in mt.COUNCILS:
            self.assertTrue(asof[:4].isdigit() and lic.startswith('CC BY'), sid)
            for f, _, fn in parts: self.assertIn(f, mt.FILES)


class Pieces(unittest.TestCase):
    def test_mga(self):
        # PROJ 9 (EPSG:7855 to EPSG:7844) puts Casey's easting 351490, northing 5779003 at -38.1246120153, 145.3056788467
        lon, lat = mt.mga_lonlat(351490, 5779003, 55)
        self.assertAlmostEqual(lat, -38.1246120153, places=7); self.assertAlmostEqual(lon, 145.3056788467, places=7)

    def test_binomial(self):
        for s, b in [('Platanus X acerifolia', 'Platanus x acerifolia'), ('XCupressocyparis leylandii cv', 'Cupressocyparis leylandii'),
                     ('Eucalyptus leucoxylon-Dwarf', 'Eucalyptus leucoxylon'), ("Acer 'Crimson Sentry'", 'Acer'),
                     ('Olea europaea subsp europaea', 'Olea europaea'), ('FRAXINUS ANGUSTIFOLIA', 'Fraxinus angustifolia'),
                     ('Eucalyptus species', 'Eucalyptus'), ("Acer x freemanii 'Autumn Blaze'", 'Acer x freemanii'), ('Callistemon sp.', 'Callistemon'),
                     ('NATIVES - MIXED', None), ('Unknown sp.', None), ('Not Specified', None), ('Vacant Planting', None)]:
            self.assertEqual(binomial(s), b, s)

    def test_names(self):
        self.assertEqual(clean("Zelkova serrata Ÿ??Green VaseŸ??"), "Zelkova serrata 'Green Vase'")
        self.assertEqual(key(' Platanus  X acerifolia '), 'platanus x acerifolia')
        self.assertEqual(display('Platanus x hispanica'), 'Platanus × hispanica')
        self.assertEqual(display('x Cuprocyparis leylandii'), '× Cuprocyparis leylandii')
        self.assertEqual(trait_key('Platanus × hispanica'), 'platanus-x-hispanica')
        self.assertEqual(trait_key('Eucalyptus'), 'eucalyptus')

    def test_names_csv(self):
        n = load_names()
        if not n: self.skipTest('names.csv not written yet')
        for k, (name, common, rank) in n.items():
            self.assertIn(rank, ('species', 'genus', ''), k)
            self.assertEqual(bool(name), bool(rank), k)
            if name: self.assertNotIn("'", name, k)                         # cultivars folded

    def test_numbers(self):
        self.assertEqual([num(v) for v in ('14', '0', '', 'None', '25+', 'Not Specified', 2.5)], [14.0, None, None, None, 25.0, None, 2.5])
        self.assertEqual(middle('06-10', {}), 8.0); self.assertEqual(middle('5.1 - 10 m', {}), 7.55); self.assertEqual(middle('>20', {'>20': 22.5}), 22.5)
        self.assertIsNone(middle('Not Specified', {}))

    def test_utd(self):
        self.assertAlmostEqual(utd_height(('R', 'lin', [2.0, 0.2, 0, 0, 0], 1.0, 30.0), 40), 10.0)
        self.assertEqual(utd_height(('R', 'lin', [2.0, 0.2, 0, 0, 0], 1.0, 9.0), 40), 9.0)          # kept inside the equation's range
        y = utd_height(('R', 'loglogw1', [1.0, 1.5, 0.04, 0, 0], 1.0, 40.0), 30)
        self.assertAlmostEqual(y, math.exp(1.0 + 1.5 * math.log(math.log(31)) + 0.02))

    def test_dedupe(self):
        a = Tree(144.9, -37.8, 'Ulmus procera'); b = Tree(144.900005, -37.800005, 'Ulmus x hollandica')   # 0.7 m apart
        c = Tree(144.90001, -37.8, 'Quercus robur')                                                         # 0.9 m from a
        drop, across, within = dedupe([a, b, c], ['f1', 'f2', 'f2'], ['Ulmus', 'Ulmus', 'Quercus'], [1, 2, 2])
        self.assertEqual(drop, {0: 'listed by two files'}); self.assertEqual((across, within), (1, 0))
        drop, across, within = dedupe([a, a], ['f1', 'f1'], ['Ulmus', 'Ulmus'], [1, 1])
        self.assertEqual(drop, {1: 'listed twice in one file'})
        drop, across, within = dedupe([a, a], ['f1', 'f1'], ['Ulmus', 'Ulmus'], [1, 2])   # of a repeat, the measured one stays
        self.assertEqual(drop, {0: 'listed twice in one file'})

    def test_dbf(self):
        """rows_dbf on a two-record dBASE file in a zip, in the shape of Brimbank's (character fields, one deleted record)."""
        fields = [('Status', 10), ('Genus', 12), ('Lat', 20)]
        rlen = 1 + sum(n for _, n in fields); hlen = 32 + 32 * len(fields) + 1
        head = struct.pack('<BBBBIHH20x', 3, 119, 1, 29, 3, hlen, rlen)
        desc = b''.join(n.encode().ljust(11, b'\0') + b'C' + b'\0' * 4 + bytes([ln, 0]) + b'\0' * 14 for n, ln in fields) + b'\r'
        def rec(flag, *v): return flag + b''.join(x.encode().ljust(ln) for x, (_, ln) in zip(v, fields))
        body = rec(b' ', 'Existing', 'Eucalyptus', '-37.76') + rec(b'*', 'Existing', 'Gone', '-37.7') + rec(b' ', 'Removed', 'Acacia', '-37.75')
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as f: pass
        try:
            with zipfile.ZipFile(f.name, 'w') as z: z.writestr('Trees.dbf', head + desc + body)
            got = list(rows_dbf(f.name))
            self.assertEqual(got, [{'Status': 'Existing', 'Genus': 'Eucalyptus', 'Lat': '-37.76'}, {'Status': 'Removed', 'Genus': 'Acacia', 'Lat': '-37.75'}])
        finally: os.unlink(f.name)

    def test_cut(self):
        t = dict(lon=[144.95, 145.2, 144.96], lat=[-37.81, -37.81, -37.9], h=[5, 6, 7], src=[0, 1, 2], hsrc=[0, 1, 2])
        self.assertEqual(mt.cut(t, (-37.86, 144.88, -37.79, 144.99)), dict(lon=[144.95], lat=[-37.81], h=[5], src=[0], hsrc=[0]))

    def test_hsrc(self):
        self.assertEqual([mt.HSRC.get(w, 2) for w in ('measured', 'class', 'vicmap', 'fit', 'usfs', 'genus median')], [0, 0, 1, 2, 2, 2])

    def test_fit_heights(self):
        # height = 1.5 x diameter^0.6, every tenth tree's diameter in millimetres by mistake; and a genus with too few trees
        pairs = [('Ulmus', d * (10 if d % 10 == 0 else 1), 1.5 * d ** 0.6) for d in range(5, 105)] + [('Ginkgo', 20, 5)] * 10
        f = fit_heights(pairs)
        self.assertEqual(list(f), ['Ulmus'])
        a, b, d1, d99, h1, h99 = f['Ulmus']
        self.assertAlmostEqual(b, 0.6, places=6); self.assertAlmostEqual(math.exp(a), 1.5, places=6)
        self.assertAlmostEqual(fitted(f['Ulmus'], 40), 1.5 * 40 ** 0.6, places=6)
        self.assertAlmostEqual(fitted(f['Ulmus'], 5000), h99)                 # held inside what was measured
        self.assertAlmostEqual(fitted(f['Ulmus'], 0.1), h1)
        self.assertEqual(fit_heights([('Acer', 30, 9)] * 80), {})         # one diameter only: no line

    def test_plausible(self):
        # a magnolia whose trunk makes it about 6 m: Vicmap's 20 m is the crown above it, its 6.5 m stands
        f = (math.log(6 / 30 ** 0.5), 0.5, 5, 100, 2, 11)                    # 6 m at 30 cm; the tallest 1% at 11 m
        p = fitted(f, 30)
        self.assertAlmostEqual(p, 6)
        self.assertFalse(mt.plausible(20, 30, f)); self.assertTrue(mt.plausible(6.5, 30, f))
        self.assertTrue(mt.plausible(p * mt.BAND[0], 30, f)); self.assertTrue(mt.plausible(p * mt.BAND[1], 30, f))
        self.assertFalse(mt.plausible(p * mt.BAND[0] - 0.01, 30, f)); self.assertFalse(mt.plausible(p * mt.BAND[1] + 0.01, 30, f))
        self.assertTrue(mt.plausible(11, None, f)); self.assertFalse(mt.plausible(11.5, None, f))   # no trunk: up to the genus's tallest 1%
        self.assertTrue(mt.plausible(40, 30, None))                         # no fit for the genus: nothing contradicts it


class Matching(unittest.TestCase):
    """match_names.judge on the Atlas's answers as it gave them on 5 December 2026."""
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'trees'))
        import match_names
        cls.m = match_names

    class Fake:
        def __init__(self, answers): self.a = answers
        def sci(self, q): return self.a.get(q, {'success': False})

    def a(self, sci, rank, mt_, genus, species=None, syn=None, vern=None):
        return {'success': True, 'scientificName': sci, 'rank': rank, 'matchType': mt_, 'synonymType': syn, 'vernacularName': vern,
                'genus': genus, 'species': species, 'kingdom': 'Plantae', 'issues': ['noIssue']}

    def test_binomial_formula(self):
        self.assertEqual(binomial('Acer truncatum x A. platanoides \'Keithsform\''), 'Acer')
        self.assertEqual(binomial('Ulmus davidiana var. japonica x pumila'), 'Ulmus')
        self.assertEqual(binomial('Platanus x acerifolia'), 'Platanus x acerifolia')
        self.assertEqual(binomial('Prunus Xblireana'), 'Prunus x blireana')
        self.assertEqual(binomial('Platanus xacerifolia'), 'Platanus x acerifolia')
        self.assertEqual(binomial('Eucalyptus xanthoclada'), 'Eucalyptus xanthoclada')

    def test_common_names_from_councils(self):
        g = self.m.genus_common
        self.assertEqual(g("Magnolia 'Inspiration'"), 'Magnolia')            # a cultivar's label is the genus's name
        self.assertEqual(g('She-Oak Species'), 'She-Oak')
        self.assertEqual(g('Lilly Pilly sp.'), 'Lilly Pilly')
        self.assertIsNone(g('Unknown')); self.assertIsNone(g('TBA'))
        self.assertIsNone(g('Brachychiton populneus x acerifolius'))          # a hybrid names no genus
        s = self.m.spelt_common
        self.assertEqual(s('American Elm', 'Ulmus americana', 'by hand, to a species'), 'American Elm')
        self.assertEqual(s('Tibetan Cherry, Prunus serrula', 'Prunus serrula', 'gbif exact'), 'Tibetan Cherry')
        self.assertEqual(s('Prunus serrula', 'Prunus serrula', 'gbif exact'), '')
        self.assertEqual(s('Unknown', 'Ulmus americana', 'by hand'), '')

    def test_genus_names(self):
        """genus-common.csv's names, each borne out by where it says it came from, on GBIF's answers of 5 December 2026."""
        m = self.m
        self.assertEqual(m.vkey('Plane Trees'), m.vkey('plane tree')); self.assertEqual(m.vkey('Confetti Bushes'), m.vkey('Confetti Bush'))
        self.assertEqual(m.vkey("angel's trumpets"), m.vkey("Angel's Trumpet")); self.assertEqual(m.vkey('Rātā'), 'rata')
        self.assertEqual(m.vkey('Cypress'), 'cypress')
        v = lambda *r: {'results': [{'vernacularName': n, 'language': l, 'source': s} for n, l, s in r]}
        plat = v(('Plane', 'eng', 'Catalogue of Life'), ('sycamore', 'eng', 'Catalogue of Life'), ('Plane', 'eng', 'United Kingdom Species Inventory (UKSI)'),
                 ('Plataan', 'nld', 'Catalogue of Life'), ('Plane Tree', 'eng', "Martha's Vineyard species checklist"))
        self.assertEqual(m.gbif_gives('Plane', plat), ['Catalogue of Life'])          # sources the wiki cannot carry are not counted
        self.assertEqual(m.gbif_gives('Plane Tree', plat), ['Catalogue of Life'])     # 'Plane Tree' is the plane
        self.assertEqual(m.gbif_gives('Firewheel Tree', v(('Firewheels', 'eng', 'Catalogue of Life'))), ['Catalogue of Life'])
        self.assertEqual(m.gbif_gives('Plataan', plat), [])                            # not English
        self.assertEqual(m.dominant(collections.Counter({'Melia azedarach': 9})), 'Melia azedarach')
        self.assertIsNone(m.dominant(collections.Counter({'Araucaria heterophylla': 68, 'Araucaria cunninghamii': 32})))   # under three quarters
        self.assertIsNone(m.dominant(collections.Counter({'Howea forsteriana': 4})))                                          # too few
        class G:
            def ask(self, what, **q): return {'species/1/vernacularNames': plat}.get(what, {'results': []})
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'g.csv')
            with open(p, 'w', encoding='utf-8') as f:
                f.write('genus,common,from,gbif_key,why\nPlatanus,Plane,GBIF: Catalogue of Life,1,\nPlatanus,Sycamore,GBIF: Martha\'s Vineyard species checklist,1,\n'
                        'Melia,White Cedar,species: Melia azedarach,,\nAraucaria,Norfolk Island Pine,species: Araucaria heterophylla,,\n')
            final = {'a': ('species', 'Melia azedarach', 'White Cedar', ''), 'b': ('genus', 'Melia', '', ''), 'c': ('species', 'Araucaria heterophylla', 'Norfolk Island Pine', ''),
                     'd': ('species', 'Araucaria cunninghamii', 'Hoop Pine', '')}
            count = collections.Counter(a=20, b=3, c=68, d=32)
            self.assertEqual(m.genus_names(G(), final, count, p), {'Platanus': 'Plane', 'Melia': 'White Cedar'})
        rows = list(csv.DictReader(open(m.GENUS_CSV, encoding='utf-8')))
        self.assertTrue(all(r['from'].startswith(('GBIF: ', 'species: ')) and r['common'] and r['why'] for r in rows))
        self.assertTrue(all(set(r['from'][6:].split('; ')) <= set(m.CARRIED) for r in rows if r['from'].startswith('GBIF')))
        self.assertEqual({r['genus']: r['common'] for r in rows}['Platanus'], 'Plane')

    def test_mended(self):
        known = ['Quercus', 'Jacaranda', 'Populus', 'Pyrus', 'Prunus', 'Eucalyptus']
        self.assertEqual(self.m.mended('Qurecus coccinea', known), 'Quercus coccinea')
        self.assertEqual(self.m.mended('Jacarandra mimosifolia', known), 'Jacaranda mimosifolia')
        self.assertEqual(self.m.mended('Poplus', known), 'Populus')
        self.assertIsNone(self.m.mended('Quercus robur', known))                 # spelt right already
        self.assertEqual(self.m.mended('Pyrrus calleryana', known), 'Pyrus calleryana')   # Prunus is further
        self.assertIsNone(self.m.mended('Marus alba', ['Morus', 'Malus']))              # Morus and Malus as near: no guess
        self.assertEqual(self.m.mended('Ulnus glabra', ['Ulmus', 'Alnus']), 'Ulmus glabra')  # Alnus begins otherwise
        self.assertIsNone(self.m.mended('Ginkgo biloba', known))                 # nothing near
        self.assertIsNone(self.m.mended('Saucer Magnolia', ['Acer', 'Magnolia']))      # a common name, and A is not S
        self.assertIsNone(self.m.mended('Flinders Range Wattle', ['Flindersia']))      # a common name
        self.assertTrue(all(' ' in v or v[:1].isupper() for v in self.m.HAND.values()))

    def test_gbif(self):
        """GBIF's backbone, as it answered on 5 December 2026: its spelling and the species' being, never its synonymy."""
        g = lambda cn, rank, st, mt_, conf, genus, sp: {'canonicalName': cn, 'rank': rank, 'status': st, 'matchType': mt_, 'confidence': conf,
                                                         'genus': genus, 'species': sp, 'kingdom': 'Plantae'}
        self.assertEqual(self.m.gbif_judge('Zelkova serrata', g('Zelkova serrata', 'SPECIES', 'ACCEPTED', 'EXACT', 100, 'Zelkova', 'Zelkova serrata')),
                         ('Zelkova serrata', 'gbif exact', None))
        self.assertEqual(self.m.gbif_judge('Melaleuca stypheloides', g('Melaleuca styphelioides', 'SPECIES', 'ACCEPTED', 'FUZZY', 96, 'Melaleuca', 'Melaleuca styphelioides')),
                         ('Melaleuca styphelioides', 'gbif fuzzy', None))
        self.assertEqual(self.m.gbif_judge('Prunus x blireana', g('Prunus blireana', 'SPECIES', 'SYNONYM', 'EXACT', 100, 'Prunus', 'Prunus bifrons')),
                         ('Prunus x blireana', 'gbif exact', 'Prunus bifrons'))                 # the hybrid kept; its synonym only offered
        self.assertIsNone(self.m.gbif_judge('Fraxinus raywoodii', g('Fraxinus', 'GENUS', 'ACCEPTED', 'HIGHERRANK', 96, 'Fraxinus', None)))
        self.assertIsNone(self.m.gbif_judge('Prunus blireiana', g('Prunus blireiana', 'SPECIES', 'DOUBTFUL', 'EXACT', 100, 'Prunus', 'Prunus blireiana')))
        self.assertIsNone(self.m.gbif_judge('Hebe speciosa', g('Veronica speciosa', 'SPECIES', 'ACCEPTED', 'EXACT', 98, 'Veronica', 'Veronica speciosa')))

    def test_hybrid_cultivar_group(self):
        d = self.a("Platanus x hispanica 'Acerifolia'", 'unranked', 'exactMatch', 'Platanus', syn='OBJECTIVE_SYNONYM', vern='London Plane')
        self.assertEqual(self.m.judge('Platanus x acerifolia', d, self.Fake({})), ('species', 'Platanus x hispanica', 'atlas exactMatch synonym'))

    def test_synonym_and_subspecies(self):
        d = self.a('Syzygium floribundum', 'species', 'exactMatch', 'Syzygium', 'Syzygium floribundum', 'OBJECTIVE_SYNONYM')
        self.assertEqual(self.m.judge('Waterhousea floribunda', d, self.Fake({}))[:2], ('species', 'Syzygium floribundum'))
        d = self.a('Olea europaea subsp. europaea', 'subspecies', 'exactMatch', 'Olea', 'Olea europaea')
        self.assertEqual(self.m.judge('Olea europaea', d, self.Fake({}))[:2], ('species', 'Olea europaea'))

    def test_fuzzy(self):
        d = self.a('Pyrus calleryana', 'species', 'fuzzyMatch', 'Pyrus', 'Pyrus calleryana')
        self.assertEqual(self.m.judge('Pyrus calleryanna', d, self.Fake({})), ('species', 'Pyrus calleryana', 'atlas fuzzyMatch'))

    def test_genus_only(self):
        d = self.a('Callistemon', 'genus', 'higherMatch', 'Callistemon')
        self.assertEqual(self.m.judge('Callistemon harkness', d, self.Fake({}))[:2], ('genus', 'Callistemon'))

    def test_synonym_genus(self):
        d = self.a('Cupressus', 'genus', 'higherMatch', 'Cupressus', syn='SYNONYM')
        ok = self.a('Cupressus x leylandii', 'species', 'exactMatch', 'Cupressus', 'Cupressus x leylandii')
        self.assertEqual(self.m.judge('Cupressocyparis leylandii', d, self.Fake({'Cupressus x leylandii': ok}))[:2], ('species', 'Cupressus x leylandii'))

    def test_not_a_plant_name(self):
        d = self.a('Plantae', 'kingdom', 'higherMatch', None)
        self.assertIsNone(self.m.judge('Natives', d, self.Fake({})))
        self.assertIsNone(self.m.judge('Gum', {'success': False}, self.Fake({})))


if __name__ == '__main__':
    unittest.main()
