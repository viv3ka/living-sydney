import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import streets as S

class Line:
    def __init__(s, x, y, length): s.x, s.y, s.length = x, y, length
    def interpolate(s, d, normalized=False): return s if normalized else Line(s.x + d, s.y, 0)   # it runs east

class Streets(unittest.TestCase):
    def names(s, *r): return [q[0] for q in S.streets(r)]
    def test_lanes_and_malls(s):
        s.assertEqual(s.names((Line(0, 0, 52), 6, 'AC/DC Lane', 'alley'), (Line(0, 0, 9), 6, 'Hosier Lane', ''), (Line(0, 0, 9), 7, 'Block Place', '')), ['AC/DC Lane', 'Hosier Lane', 'Block Place'])
    def test_left_out(s):
        s.assertEqual(s.names((Line(0, 0, 9), 8, 'A Trail', ''), (Line(0, 0, 9), 9, 'A Track', ''), (Line(0, 0, 9), 6, '2', 'parking_aisle'), (Line(0, 0, 9), 6, 'Burger Drive Thru', 'drive-through'), (Line(0, 0, 9), 6, '', 'alley')), [])
    def test_street_before_lane(s):   # a lane never moves a street of its name, however long
        s.assertEqual(S.streets([(Line(5, 5, 900), 6, 'High Street', ''), (Line(1, 1, 10), 5, 'High Street', ''), (Line(2, 2, 20), 5, 'High Street', ''), (Line(9000, 0, 5), 6, 'High Street', '')]), [['High Street', 2, 2], ['High Street', 9000, 0, 90]])
    def test_bearing(s):   # a lane says which way it runs, whatever its class; a street does not
        s.assertEqual(S.streets([(Line(0, 0, 50), 5, 'Hardware Lane', ''), (Line(0, 0, 50), 5, 'Queen Street', '')]), [['Hardware Lane', 0, 0, 90], ['Queen Street', 0, 0]])

if __name__ == '__main__': unittest.main()
