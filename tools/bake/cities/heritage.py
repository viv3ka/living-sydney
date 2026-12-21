"""What Sydney's hand-built sandstone landmarks share (cities/sydney_qvb.py and its neighbours): one palette, so the Queen
Victoria Building's stone is the Conservatorium's, and the lights each surface takes (cities/painted.py).

Sydney's public buildings of the nineteenth century are Pyrmont and Hawkesbury "yellow block" sandstone, which weathers from
honey to a greyer brown; their roofs are Welsh slate, copper gone green, lead and painted corrugated iron. The colours are
matched by eye to photographs in afternoon light and are the same for every building here.
"""
from cities.painted import PAINT, LIT, DARK, GLASS   # floodlit at night · lit itself · left dark · window glass

STONE = '#c9ad80'         # yellow block sandstone, dressed and in the sun
STONE_LIGHT = '#d9c39b'   # freshly cleaned or carved work: balustrades, statuary, string courses that catch the light
STONE_DARK = '#ab8f66'    # weathered stone: plinths, rusticated bases, the undersides and backs of things
RENDER = '#d8cdb4'        # stucco and painted render
SLATE = '#4d535a'         # Welsh slate
COPPER = '#6ea392'        # verdigris copper: domes, cupolas, flashings
LEAD = '#8b9093'          # lead and zinc roofs, flat roofs behind parapets
IRON = '#9a9b97'          # corrugated iron, galvanised or painted grey
TIMBER = '#ece7da'        # painted joinery: window frames, verandah posts, shutters in white
WINDOW = '#27313b'        # a pane of glass by day: give it the GLASS light
DOOR = '#3b2c22'          # timber doors, and anything in deep shadow that should stay dark (give it DARK)
