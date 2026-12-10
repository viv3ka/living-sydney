"""Unit tests for the day-of-week means and a feed's spread in tools/movement/_counts.py (standard library only), on a few
invented days whose answer can be worked by hand. Workstream C, the contract's amendment of 8 December 2026.

    python3 -I -m unittest discover -s tools/movement/tests -p 'test_counts.py'
"""
import os
import statistics
import sys
import unittest
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import _counts as C  # noqa: E402

MON = [date(2026, 11, 2) + timedelta(weeks=i) for i in range(4)]  # four Mondays
HOL = {MON[1]: 'a holiday'}


def site(sid, s):
    wk, _, first, last = s.week(HOL)
    return C.site(sid, 0, 'walk', sid, -37.8, 145.0, first, last, wk, byWeekday=s.by_weekday(HOL))


def whole(s, d, n, skip=None):
    for h in range(24):
        if h != skip:
            s.add(d, h, n)


class CountsTest(unittest.TestCase):
    def setUp(self):
        # A counts every hour of every Monday, 20 on the holiday; B counts 5, but the last Monday is short an hour and so
        # is no whole day; and both count one Tuesday
        self.a, self.b = C.Series(), C.Series()
        for d, n in zip(MON, (10, 20, 10, 30)):
            whole(self.a, d, n)
        for d in MON:
            whole(self.b, d, 5, skip=5 if d == MON[3] else None)
        tue = MON[0] + timedelta(days=1)
        whole(self.a, tue, 8)
        whole(self.b, tue, 2)
        self.sa, self.sb = site('x:a', self.a), site('x:b', self.b)

    def test_by_weekday_takes_the_very_days_of_weekday(self):
        b = self.sa['byWeekday']
        self.assertEqual(b['days'], [3, 1, 0, 0, 0])  # not the holiday
        self.assertEqual(b['monday'], [16.7] * 24)  # 50 / 3, as the table writes it
        self.assertEqual(b['tuesday'], [8.0] * 24)
        self.assertEqual(b['wednesday'], [None] * 24)
        self.assertEqual(sum(b['days']), self.sa['days'][0])
        self.assertEqual(self.sa['weekday'], [14.5] * 24)  # (10 + 10 + 30 + 8) / 4
        self.assertEqual(self.sb['byWeekday']['days'], [2, 1, 0, 0, 0])  # not the holiday, not the day short an hour

    def test_spread_sums_the_sites_that_counted_that_day_against_their_own_usual(self):
        sp, ratios = C.spread([(self.a, None, None, self.sa), (self.b, None, None, self.sb)], HOL)
        # the first and third Mondays both sites counted; the last only A did; the holiday is out
        want = [(10 + 5) / (16.7 + 5), (10 + 5) / (16.7 + 5), 30 / 16.7]
        for h in range(24):
            self.assertEqual(len(ratios[(0, h)]), 3)
            for got, w in zip(ratios[(0, h)], want):
                self.assertAlmostEqual(got, w, 12)
        self.assertEqual(sp['weeks'][0], [3] * 24)
        self.assertEqual(sp['mean'][0], [round(sum(want) / 3, 3)] * 24)
        self.assertEqual(sp['sd'][0], [round(statistics.stdev(want), 3)] * 24)
        # one Tuesday: a mean, and no spread from one week
        self.assertEqual(sp['weeks'][1], [1] * 24)
        self.assertEqual(sp['mean'][1], [1.0] * 24)
        self.assertEqual(sp['sd'][1], [None] * 24)
        # no Wednesday at all
        self.assertEqual((sp['weeks'][2], sp['mean'][2], sp['sd'][2]), ([0] * 24, [None] * 24, [None] * 24))
        self.assertEqual(sp['period'], [MON[0].isoformat(), MON[3].isoformat()])

    def test_spread_is_nothing_where_the_same_site_counts_the_same_every_week(self):
        s = C.Series()
        for d in MON:
            whole(s, d, 7)
        sp, _ = C.spread([(s, None, None, site('x:c', s))], HOL)
        self.assertEqual(sp['mean'][0], [1.0] * 24)
        self.assertEqual(sp['sd'][0], [0.0] * 24)

    def test_spread_keeps_to_the_days_given(self):
        sp, _ = C.spread([(self.a, MON[0], MON[2], self.sa)], HOL)
        self.assertEqual(sp['weeks'][0], [2] * 24)  # the first and third Mondays: the holiday out, the last past the end
        self.assertEqual(sp['period'], [MON[0].isoformat(), MON[2].isoformat()])

    def test_week_means_reads_byweekday_then_saturday_and_sunday(self):
        m = C.week_means(self.sa)
        self.assertEqual(len(m), 7)
        self.assertEqual(m[0], [16.7] * 24)
        self.assertEqual(m[5], self.sa['saturday'])
        plain = {k: v for k, v in self.sa.items() if k != 'byWeekday'}
        self.assertEqual(C.week_means(plain)[0], plain['weekday'])


class LineKind(unittest.TestCase):
    """What a count line is drawn across, read from the City's CountLineName."""

    def setUp(self):
        import counts_melbourne as M
        self.kind = M.line_kind

    def test_southern_cross_is_a_place_not_a_crossing(self):
        # countlineid 49131, sensor 943: the City names it a path; its year has no car, van, bus or truck
        self.assertEqual(self.kind('S11_SouthernCrossBridge_path_bn003'), 'path')

    def test_crossings_are_still_crossings(self):
        self.assertEqual(self.kind('S28_FlindersSt_crossing_LHS_bn003'), 'crossing')
        self.assertEqual(self.kind('S27_AlbertSt_corssing_west_bn003'), 'crossing')
        self.assertEqual(self.kind('S26_SwanstonSt_road_crossing_bn003'), 'crossing')


if __name__ == '__main__':
    unittest.main()
