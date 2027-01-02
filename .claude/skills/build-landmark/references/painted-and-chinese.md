# Painted, lettered and carved faces; and Chinese building

Learned on Chinatown's gates and Cohen Place in Melbourne (`melbourne_chinatown_gates.py`, `melbourne_cohen_place.py`). Read it for any front whose detail is
painting, lettering, tiles or low carving, and for any Chinese gate, temple or garden.

## A picture with a bump map, not triangles

Detail that lies on a flat face belongs in a picture (`tools/bake/pictures.py`). The user asked for it in those words, and it took a gate from 75,000 triangles to 15,000
while showing more. Keep triangles for what breaks the outline or stands out more than about 5 cm.

1. In the model's module draw a `Canvas` for each picture (metres, colours as photographs show them, a height from 0 to 1 for each patch), return them from
   `pictures()`, and list the faces that wear them in `PLACES`: the face's middle on the map, its foot, its relief in metres. One picture serves many places.
2. Put the mesh under it with `hang(paint, row)`. Any shape will do; where a point falls on the picture follows from where it stands. All sides of a post and both faces of a
   beam wear it alike and letters read the right way. `repeat=True` runs it up a post; `fold` wears it twice, turned over, either side of the middle (brackets, a pair of finials).
   Give a board a plain body and a picture only on a thin plate in front, or its ends show a sliver of the lettering.
3. Add the module to `CITIES`, run `CITY=<city> .geo/venv/bin/python tools/bake/pictures.py`, and reload the app: a changed picture needs no bake. A changed *row*
   does. New places go at the end. `tests/test_pictures.py` checks that the sheet, the rows and the models agree.
4. Name the row's variable something no loop or helper in the function uses. `n` was taken again further down, and half the posts wore nothing.

Strong colours need `soft()`: the app's light takes the weakest part of a strong red or blue to nothing, and a painted post comes out as a lamp.

## Tracing a pattern

- Square the face up from one photograph (its four corners, or a solved camera where there is relief).
- Fold it on its own symmetries before tracing: left on right, top on bottom, each repeat on the next, each shifted to fit best. Blur, glare and noise go and the drawing stays.
- Give every point the nearest of the painter's few colours (sharpen first; smooth the edges by a vote). Keep the result as an indexed PNG beside the model. Straight bands,
  zigzags and frames are better drawn by their geometry than traced.
- Where a pattern has a rule, draw the rule. The posts' flower is twelve petals in twelve in a ring of twelve curls, and the same again half a step up in the other colours.
- Against the sky, openwork traces itself: the bright parts are the holes.
- Look at each of a set by itself. Four gates that looked alike had two paintings.
- A tracing is made from the photograph, so its licence follows: credit the photographer in `DATA_LICENSES.md`, and mark the sheet CC BY-SA where any source is.

## The building

- **Find what the board says** and read it from the right. It names the thing better than its English name does.
- **The roof is the character.** Build it from its ridge, its eave's level, and its eave's corner, which lifts from a point near the last post as a curve, slowly and then fast.
  Slopes sag (steep at the ridge, easing to the eave). Round tiles are runs from the ridge, or from the hip, down to a boss at the eave; each hip has a ridge of its own that
  ends in a horn. Put a dark sheet under the tiles, since these roofs are mostly seen from below.
- **Brackets** go in sets, evenly spaced, each step carrying an arm across and a beak out. Under deep eaves they are in shade: close rows over a dark sloping core read rightly.
- **Ridge beasts, lions, statues** are in the round (`blob`, `limb` and `lion` in melbourne_cohen_place.py). The male lion has his right paw on a ball and the female her left on a cub.
- **Colour**: glazed gold or terracotta tile, green and blue alternating on brackets and beams, red or green posts. Some gates are warm where their neighbours are cool.
- **Night**: lines of light up the posts, small lamps under the eaves, and light thrown up into the brackets.
