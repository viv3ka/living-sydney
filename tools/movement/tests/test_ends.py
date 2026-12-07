"""Unit tests for the pure parts of tools/movement/ends.py (standard library and numpy only, as the bake's tests).

    python3 -m unittest discover -s tools/movement/tests -p 'test_*.py'
"""
import datetime as dt, io, json, os, struct, subprocess, sys, tempfile, unittest, zipfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'movement'))
from endslib import gravity, riderlog, schools, survey  # noqa: E402
from endslib.grid import Grid, frame, share_by_weight  # noqa: E402
from endslib.xlsx import sheets, rows  # noqa: E402


class GridTest(unittest.TestCase):
    def test_frame_is_the_bakes(self):
        for city in ('sydney', 'melbourne'):
            r = subprocess.run([sys.executable, '-c', 'import json, geo; print(json.dumps([geo.TX0, geo.TY0, geo.TX1, geo.TY1, geo.M_LAT, geo.M_LON, geo.X0, geo.N0]))'],
                               cwd=os.path.join(ROOT, 'tools', 'bake'), env={**os.environ, 'CITY': city, 'BAKE_BOX': ''}, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            tx0, ty0, tx1, ty1, m_lat, m_lon, x0, n0 = json.loads(r.stdout)
            f = frame(city)
            self.assertEqual(f['tiles'], (tx0, ty0, tx1, ty1))
            self.assertAlmostEqual(f['m_lat'], m_lat, 9); self.assertAlmostEqual(f['m_lon'], m_lon, 9)
            self.assertAlmostEqual(f['box'][0], x0, 6); self.assertAlmostEqual(f['box'][1], n0, 6)

    def test_cells_start_at_the_first_tile_and_row_zero_is_south(self):
        g = Grid('sydney')
        self.assertEqual(g.x0 % 1000, 0); self.assertEqual(g.n0 % 1000, 0)
        a = g.points([g.box[0] + 50], [g.box[1] + 50])
        r, c = np.argwhere(a)[0]
        self.assertEqual((r, c), ((g.box[1] + 50 - g.n0) // 100, (g.box[0] + 50 - g.x0) // 100))
        self.assertEqual(g.points([g.box[2] + 10], [g.box[3] - 10]).sum(), 0)  # east of the box: left out
        self.assertEqual(g.coarsen(np.ones((g.h, g.w)), 5).sum(), g.h * g.w)

    def test_share_by_weight_keeps_each_count_and_spreads_evenly_where_nothing_weighs(self):
        area = np.array([0, 0, 1, 1, -1]); weight = np.array([1.0, 3.0, 0.0, 0.0, 5.0]); cell = np.array([0, 1, 1, 2, 2])
        out, placed = share_by_weight(np.array([8.0, 6.0]), area, weight, cell, 3, inbox_share=np.array([1.0, 0.5]))
        self.assertEqual(out.tolist(), [2.0, 6.0 + 1.5, 1.5])
        self.assertEqual(placed.tolist(), [8.0, 3.0])


class GravityTest(unittest.TestCase):
    def test_balancing_meets_both_sides(self):
        O = np.array([10.0, 5.0, 5.0]); D = np.array([4.0, 8.0, 8.0])
        rows_, cols = np.repeat(np.arange(3), 3), np.tile(np.arange(3), 3)
        d = np.abs(rows_ - cols).astype(float)
        T, miss, _ = gravity.balance(O, D, rows_, cols, np.exp(-d))
        self.assertLess(miss, 1e-6)
        self.assertTrue(np.allclose(np.bincount(rows_, T), O)); self.assertTrue(np.allclose(np.bincount(cols, T), D))
        self.assertGreater(T[0], T[2])  # nearer pairs draw more

    def test_mean_of_a_square(self):
        rng = np.random.default_rng(1); p = rng.random((200000, 4))
        self.assertAlmostEqual(np.hypot(p[:, 0] - p[:, 2], p[:, 1] - p[:, 3]).mean(), gravity.SQUARE_MEAN, 2)


def _shapefile(points):
    """A point shapefile's .shp bytes."""
    recs = b''.join(struct.pack('>ii', i + 1, 10) + struct.pack('<idd', 1, x, y) for i, (x, y) in enumerate(points))
    return struct.pack('>i', 9994) + b'\0' * 20 + struct.pack('>i', (100 + len(recs)) // 2) + struct.pack('<ii', 1000, 1) + b'\0' * 64 + recs


def _dbf(fields, records):
    head = b''.join(n.encode().ljust(11, b'\0') + t.encode() + b'\0' * 4 + bytes([w, 0]) + b'\0' * 14 for n, t, w in fields) + b'\r'
    rlen = 1 + sum(w for _, _, w in fields)
    body = b''.join(b' ' + b''.join(str(v).encode().rjust(w) if t == 'N' else str(v).encode().ljust(w) for (n, t, w), v in zip(fields, r)) for r in records)
    return bytes([3, 126, 12, 7]) + struct.pack('<IHH', len(records), 32 + len(head), rlen) + b'\0' * 20 + head + body


class RiderLogTest(unittest.TestCase):
    def test_reads_only_the_ride_and_never_the_rider(self):
        fields = [('fid', 'N', 9), ('RouteId', 'N', 9), ('RiderID', 'N', 9), ('RidePurpos', 'C', 30), ('Gender', 'C', 10), ('YOB', 'C', 6),
                  ('Age', 'C', 6), ('startyear', 'N', 9), ('starthour', 'N', 9)]
        recs = [(0, 11, 900001, 'Transport', 'Female', '1970', '40', 2011, 8), (1, 11, 900001, 'Transport', 'Female', '1970', '40', 2011, 8),
                (2, 12, 900002, 'Recreation', 'Male', '1980', '30', 2012, 17)]
        with tempfile.TemporaryDirectory() as d:
            z = os.path.join(d, 'r.zip')
            with zipfile.ZipFile(z, 'w') as zf:
                zf.writestr('r.shp', _shapefile([(151.2, -33.87), (151.21, -33.87), (151.3, -33.8)])); zf.writestr('r.dbf', _dbf(fields, recs))
            lon, lat, rid, purp, year, hour, n = riderlog.read_rides(z, block=2)
        self.assertEqual(n, 3); self.assertEqual(rid.tolist(), [11, 11, 12]); self.assertEqual(purp.tolist(), ['Transport', 'Transport', 'Recreation'])
        self.assertEqual(hour.tolist(), [8, 8, 17]); self.assertAlmostEqual(lon[2], 151.3)
        self.assertTrue(set(riderlog.NEVER).isdisjoint(riderlog.WANT))

    def test_leaves_small_cells_empty_and_what_subtraction_would_give_away(self):
        total = np.array([[3.0, 12.0, 20.0]])
        t, (a, b) = riderlog.suppress(total, [np.array([[1.0, 9.0, 10.0]]), np.array([[2.0, 3.0, 10.0]])])
        self.assertTrue(np.isnan(t[0, 0])); self.assertEqual(t[0, 1], 12.0)
        self.assertTrue(np.isnan(a[0, 1]) and np.isnan(b[0, 1]))  # 3 alone would be had from 12 - 9
        self.assertEqual((a[0, 2], b[0, 2]), (10.0, 10.0))


class SchoolsTest(unittest.TestCase):
    def test_kind(self):
        self.assertEqual(schools.kind_from_name('St Mary\'s Catholic Primary School', {}), 'primary')
        self.assertEqual(schools.kind_from_name('Trinity Grammar School', {}), 'combined')
        self.assertEqual(schools.kind_from_name('Some College', {'isced:level': '2;3'}), 'secondary')
        self.assertEqual(schools.kind_from_name('Some College', {'isced:level': '1;2;3'}), 'combined')
        self.assertTrue(schools.NOT_A_SCHOOL.search('Sydney Dance School') and not schools.NOT_A_SCHOOL.search('Newington College'))

    def test_nsw_days_from_a_calendar(self):
        ics = ('BEGIN:VCALENDAR\r\n' + ''.join(f'BEGIN:VEVENT\r\nDTEND;VALUE=DATE:{b}\r\nDTSTART;VALUE=DATE:{a}\r\nSUMMARY;LANGUAGE=en-us:{s}\r\nEND:VEVENT\r\n' for s, a, b in [
            ('Term 1 Week 1 (10 Wk Term)', '20260127', '20260131'), ('School Development Day (E)', '20260127', '20260128'),
            ('School Development Day (W)', '20260129', '20260130'), ('Australia Day', '20260126', '20260127'), ('Term 1 Week 2 (10 Wk Term)', '20260202', '20260207'),
            ('Harmony Day', '20260203', '20260204'), ('Good Friday', '20260204', '20260205'), ('Term 1 Week 3 (10 Wk Term)', '20260210', '20260214')]) + 'END:VCALENDAR\r\n')
        t = schools.nsw_school_days([ics], 'E')  # week 3 leaves out its Monday, as the real calendars leave out Easter Monday
        self.assertEqual(t, [{'year': 2026, 'term': 1, 'first': '2026-01-28', 'last': '2026-02-13', 'days': 11, 'closed': ['2026-02-04', '2026-02-09']}])

    def test_vic_days_from_the_important_dates(self):
        rows_ = [{'dateType': 'SCHOOL_TERM', 'name': 'Term 1 2026 - Start date - students start 28 January in government schools', 'important_date': '27/01/2026'},
                 {'dateType': 'SCHOOL_TERM', 'name': 'Term 1 2026 - End date', 'important_date': '2/02/2026'},
                 {'dateType': 'PUBLIC_HOLIDAY', 'name': 'Something', 'important_date': '30/01/2026'}]
        self.assertEqual(schools.vic_school_days(rows_), [{'year': 2026, 'term': 1, 'first': '2026-01-28', 'last': '2026-02-02', 'days': 3, 'closed': ['2026-01-30']}])

    def test_median_of_non_government_schools(self):
        rs = [{'Education_Sector': s, 'School_Type': 'Primary', 'Grand Total': str(n)} for s, n in [('Catholic', 100), ('Independent', 300), ('Government', 900), ('Catholic', 200)]]
        self.assertEqual(schools.median_enrolment_vic_nongov(rs)['primary'], (200.0, 3))


class SurveyTest(unittest.TestCase):
    def test_exponential_fit(self):
        rng = np.random.default_rng(3); km = rng.exponential(1 / 1.3, 4000)
        f = survey.fit_beta(km, np.ones(len(km)), boot=200)
        self.assertAlmostEqual(f['beta'], 1.3, delta=0.08)
        self.assertLess(f['ci95'][0], f['beta']); self.assertGreater(f['ci95'][1], f['beta'])
        self.assertAlmostEqual(f['betaFromMedian'], 1.3, delta=0.12)

    def test_stars(self):
        self.assertEqual([survey.reliability(x) for x in ('Walk only', 'Other*', 'Other**')], [None, '*', '**'])

    def test_weighted_quantiles(self):
        self.assertEqual(survey._wq(np.array([1.0, 2.0, 3.0]), np.array([1.0, 1.0, 1.0]), [0.5]), [2.0])


class XlsxTest(unittest.TestCase):
    def test_reads_shared_strings_numbers_and_gaps(self):
        ns = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
        rel = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
        b = io.BytesIO()
        with zipfile.ZipFile(b, 'w') as z:
            z.writestr('xl/workbook.xml', f'<workbook xmlns="{ns}" xmlns:r="{rel}"><sheets><sheet name="Table 1" sheetId="1" r:id="rId1"/></sheets></workbook>')
            z.writestr('xl/_rels/workbook.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
            z.writestr('xl/sharedStrings.xml', f'<sst xmlns="{ns}"><si><t>MB_CODE_2021</t></si><si><t>Residential</t></si></sst>')
            z.writestr('xl/worksheets/sheet1.xml', f'<worksheet xmlns="{ns}"><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c></row>'
                       f'<row r="2"><c r="A2"><v>10000010000</v></c><c r="C2" t="s"><v>1</v></c></row></sheetData></worksheet>')
        sh = sheets(b.getvalue())
        self.assertEqual(list(rows(sh['Table 1'])), [['MB_CODE_2021'], [10000010000.0, None, 'Residential']])


if __name__ == '__main__':
    unittest.main()
