"""Central Melbourne's classical and art deco buildings on its street corners, and the Old Melbourne Gaol, hand-built, each in a file of its own: where the bake,
the council's footprints (melbourne_com.py's HAND_BUILT) and the tests find them, so that adding one touches nothing shared."""
# the council's structures they take the place of: the Manchester Unity Building, the former General Post Office, and the Old
# Melbourne Gaol's two, the Immigration Museum, and the Town Hall
CORNERS = {'809639', '813516', '815346', '800343', '814997', '818838'}


def corners():
    from cities.melbourne_manchester_unity import manchester_unity
    from cities.melbourne_gpo import former_gpo
    from cities.melbourne_gaol import old_melbourne_gaol
    from cities.melbourne_customs_house import immigration_museum
    from cities.melbourne_town_hall import town_hall
    return manchester_unity() + former_gpo() + old_melbourne_gaol() + immigration_museum() + town_hall()
