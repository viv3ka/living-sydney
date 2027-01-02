"""Central Melbourne's classical and art deco buildings on its street corners, and the Old Melbourne Gaol, hand-built, each in a file of its own: where the bake,
the council's footprints (melbourne_com.py's HAND_BUILT) and the tests find them, so that adding one touches nothing shared."""
# the council's structures they take the place of: the Manchester Unity Building, the former General Post Office, and the Old
# Melbourne Gaol's two, the Immigration Museum, the Town Hall, and the
# Century, Nicholas and T&G Buildings, the Bank of Australasia, Goode House,
# the Mail Exchange, Mitchell House, and the Argus Building
CORNERS = {'809639', '813516', '815346', '800343', '814997', '818838', '814802', '811467', '810258', '811756', '805552', '811370', '818107', '817886'}


def corners():
    from cities.melbourne_manchester_unity import manchester_unity
    from cities.melbourne_gpo import former_gpo
    from cities.melbourne_gaol import old_melbourne_gaol
    from cities.melbourne_customs_house import immigration_museum
    from cities.melbourne_town_hall import town_hall
    from cities.melbourne_century import century_building
    from cities.melbourne_nicholas import nicholas_building
    from cities.melbourne_tandg import tandg_building
    from cities.melbourne_bank_australasia import bank_of_australasia
    from cities.melbourne_national_mutual import national_mutual
    from cities.melbourne_mail_exchange import mail_exchange
    from cities.melbourne_mitchell_house import mitchell_house
    from cities.melbourne_argus import argus_building
    return manchester_unity() + former_gpo() + old_melbourne_gaol() + immigration_museum() + town_hall() + century_building() + nicholas_building() + tandg_building() + bank_of_australasia() + national_mutual() + mail_exchange() + mitchell_house() + argus_building()
