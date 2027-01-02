"""Central Melbourne's classical and art deco buildings on its street corners, hand-built, each in a file of its own: where the bake,
the council's footprints (melbourne_com.py's HAND_BUILT) and the tests find them, so that adding one touches nothing shared."""
# the council's structures they take the place of: the Manchester Unity Building, and the former General Post Office
CORNERS = {'809639', '813516'}


def corners():
    from cities.melbourne_manchester_unity import manchester_unity
    from cities.melbourne_gpo import former_gpo
    return manchester_unity() + former_gpo()
