"""The Horsfall Chapel's past: one version, the chapel as it was consecrated. Not on the map. It is today's building (chapel.py) in another year, so that
walls, levels, roofs, windows and fleche are the same geometry; only what follows differs.

1917 to 1958, before the low rooms on the north. Dates: consecrated 24 November 1917; the rooms dedicated 31 July 1958 (Fleur-de-Lys, 1958).
  The vestry wing stands free and comes down to the ground on three sides, as do the nave's and the chancel's bays beside it. Under its square west
  window, hard by the corner pier, is a plain boarded door under a stone lintel, up one step: read from MM 000200 (Trinity College Archives; on the college's
  page as of the 1930s, more likely the winter of 1957), to about 0.3 m. Its east face is blind: in MM 002838 of 1937, the sharpest view of the north
  side, no pale lintel, sill or quoin shows on it, which every opening in the building has, so that is likely and not sure.
  Under the belfry's sill a round stone boss is where a painted shield hangs now. MM 000204 and 000199 show it on the north and west faces; the south
  and east are drawn to match.
  Gone with the later work: the handrails and lanterns of the west door, the bluestone tablet in the plinth, and the longer rod on the spire (short in the
  photographs of about 1957; its length then, 0.35 m, is by eye).
  Left out: the creeper on the south-west turret, the beams that held the great window from the 1930s, and the stone's soot, which was darker then.
Before 1914 this was open paddock (Board of Works plan 1168, 1897). Alexander North's design of about 1911 with its cloister, and the stepped stair wing
on the drawings of 1914, were never built, and are not versions.
The dossier behind this is the history-west session's, .geo/trinity/history/chapel/DOSSIER.md.
"""
from cities.trinity.chapel import chapel


def as_built(): return chapel(1917)


PAST = [(1917, 1958, as_built, 'the chapel as consecrated, its vestry wing standing free, before the low rooms on the north')]
