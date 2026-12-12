# Geowiki records

A geowiki edit to a junction is stored as a **record**: one small JSON object that names a junction, sets some of its
numbers, and carries the evidence for them. There are two kinds. A **correction** says the city's bake draws the junction
wrongly and gives the numbers measured on a source. A **proposal** says how the junction could be built instead, with a
title and a reason. Corrections belong in the city's own bake; a proposal is shown as an **alternative bake**: the city's
pinned bake with the records laid over it.

The code: `tools/bake/records.py` (the format, ids, checks, the store), `tools/bake/layered.py` (finding a record's junction
and laying records on it), `tools/bake/overlay.py` (making an alternative bake), `server/src/geowiki/records.ts` (the same
checks and ids on the server, the endpoints, serving a bake), `web/src/engine/bake.ts` (the viewer's `?bake=`).

## A record

```json
{
 "city": "sydney",
 "base": "66bff25d64",
 "kind": "proposal",
 "junction": {
  "name": "Macquarie Road and De Chair Avenue, Springwood",
  "at": [150.573333, -33.702328],
  "osm": {"node": 1834159457, "ways": [53541489, 172613215]},
  "arms": {
   "sw": {"street": "De Chair Avenue", "bearing": 240.5},
   "nw": {"street": "Macquarie Road", "bearing": 336.4}
  }
 },
 "set": {"sw-nw.radius": 6},
 "title": "A tight corner into De Chair Avenue",
 "why": "The 60 m sweep from Macquarie Road lets cars turn into De Chair Avenue without slowing ...",
 "author": "example",
 "licence": null
}
```

| field | |
|---|---|
| `city` | the city's id |
| `base` | the pin (meta.json's `v`) of the bake the record was made on |
| `kind` | `correction` or `proposal` |
| `junction` | which junction: see *Naming the junction* |
| `set` | the numbers, `{parameter: value}`: see *Parameters* |
| `source` | a correction's evidence: `{what, licence, attribution?, url?}` |
| `title`, `why` | a proposal's: what it is, and the reason for it |
| `author` | an opaque string; what it is (an account, a handle) is not settled |
| `licence` | the record's own licence; `null` until the wiki has one |
| `id`, `posted` | added by the store |

A record's **id** is the first twelve hex digits of the SHA-256 of the record without `id` and `posted`, written with its
keys sorted, no spaces, and numbers as JavaScript writes them. The same content posted twice is one record. Python and the
server agree on this byte for byte; `tests/fixtures/records/cases.json` holds the cases both test against. To keep the two
writers of numbers alike, a number in a record is 0 or at least 0.0001 in size, and less than a million.

A record is never changed once posted. A later edit is a later record.

## Naming the junction

A junction is named three ways at once, because OpenStreetMap changes under a record and each way survives different edits:

- `at`, the node's longitude and latitude. The bake works in coordinates, so this is how it looks first.
- `arms`, what each arm name in `set` stood for when the record was made: the street, and the bearing its centreline
  leaves the node on in OpenStreetMap. This is what the numbers are attached to: every number in `set` is about an arm or
  a corner between two arms. The bearing is the map's, not the street's as built, which `set` may give: at Springwood
  the map's De Chair Avenue leaves the node at 240°, along the turning path its mapper drew, and the street runs at 189°.
- `osm`, the node id and the ids of the ways that meet there, for people and for checking. The bake reads the way ids today
  (`JWAYS` in `bake.py`); it does not read node ids, which `osm_extract.py` would have to keep.

The bake finds a record's junction (`layered.find`) so:

1. A junction the bake gives way at (a *priority* junction, the only kind a fit draws) within 5 m of `at`, with an arm of
   each street the record names within 30° of its bearing: the record is laid there (`here`).
2. Otherwise such a junction within 30 m: the node has moved (a mapper redrew the road), and the record follows it
   (`moved`, with the distance). The numbers move with it, since every one is measured from the centrelines.
3. Otherwise the record is `lost`, with the reason: no junction of those streets near, or the junction there has lost an
   arm the record names (a street renamed, closed, or turned more than 30°). A lost record is listed in the bake's manifest
   and changes nothing; the wiki should show it to people to re-anchor, by posting a new record.

Arms are matched by street and bearing, never by name: an arm the record calls `sw` is the arm of De Chair Avenue nearest
240°, whatever the junction calls it now. When the way ids a record names no longer meet at its junction, the manifest says
so (`its ways have changed in OpenStreetMap`) and the record is still laid: a way split or merged keeps its street.

## Parameters

An arm is named by the compass point its centreline leaves toward in OpenStreetMap: one of eight (`n`, `ne`, ... `nw`), or of sixteen (`nne`, ...) where
two arms share one of the eight, with a digit after where two still do. A corner is named by the arms either side of it,
clockwise: at `se-s` the kerb turns from the se arm round to the s arm. These are the names the editor mockup uses for
arms (`e`, `n`); its corner `ne`, between n and e, is `n-e` here, and its `b`, `l`, `r` are `bearing`, `left`, `right`.

| parameter | | metres or degrees |
|---|---|---|
| `<arm>.left`, `<arm>.right` | the kerb's distance from the arm's centreline, left and right looking out along it | 0.5 to 30 |
| `<arm>.bearing` | a side street's bearing from north, as built | 0 to 360 |
| `<arm>.at` | where a side street's axis meets the through road: metres from the node along it, positive toward the through arm on the side street's right | -100 to 100 |
| `<arm>.length` | how far a side street's fitted surface runs out | 1 to 500 |
| `<a>-<b>.radius` | the kerb return's radius at the corner between arms a and b; 0 is a sharp corner | 0 to 100 |
| `<arm>.islandK.from`, `.to` | a raised island along the through road, metres out along that arm | -200 to 200 |
| `<arm>.islandK.width`, `.offset` | its width, and its centre's distance to the arm's left of the centreline | 0.2 to 20, -20 to 20 |

Each number is about a thing a person can point at in a photograph, measured from OpenStreetMap's centrelines, which is
why it survives the map being edited around it. Today's fit files (`tools/bake/traces/<city>/*.json`, `traced.py`) and the
roads spike's pieces are two drawings of the same things:

| record | fit file (`traced.fitted`) | roads spike piece |
|---|---|---|
| `<arm>.left`, `.right` of the through road's arms | `through.left`, `right`, and `left_ahead`, `right_ahead` past a side street's mouth | *straight*: its cross-section's two halves |
| a kerb that differs either side of a mouth | the `_ahead` width, blended over 12 m | *taper*, over 30 m |
| `<arm>.left`, `.right` of a side street | `width` = left + right, and `at` moved where they differ | *stub* and *straight* |
| `<arm>.bearing` | `sides[].bearing` | the direction a street leaves the junction, once straightened (`CLEAR`) |
| `<arm>.at` | `sides[].at`, signed by the fit's own `toward` | none: every arm runs through the node (0) |
| `<a>-<b>.radius` | `sides[].radius.left` (corner from the arm on its left), `.right` | *return*: `KERB_R`, one per corner |
| `<arm>.islandK.*` | `islands[]`, in the through road's stations | none yet (the mockup's refuge) |
| no parameter | | *core*, *bend*: made from the kerb lines |

`layered.Frame` turns a fit into these numbers and back. A fit comes back exactly as it went (`test_records.py`), which is
what lets the Springwood correction below reproduce its tile. Two things in a fit are not parameters yet: a tapering through
road (`left_taper`, `right_taper`), which a fit keeps as it is, and the frame (`toward`), which only orders the fit's
stations. Where a through road has no side street on one side, its two arms' kerbs there are one kerb: a record that gives
them two values is refused.

The mockup's lanes, crossings, kerb extensions and refuges are not parameters of anything the bake draws yet. Each will be
one when a consumer draws it, named the same way (`<arm>.lanes`, `<arm>.crossing`).

## How the layers lie

For each junction, each parameter's value is the last layer's that sets it:

1. **The rules**: what `junctions.py` draws from OpenStreetMap's tags. Not yet expressible as parameters, so a junction
   with no fit takes a record only if the record, with those before it, gives every number a fit needs: the kerbs of every
   arm, and each side street's bearing and `at`. That record makes the junction's first fit.
2. **The fit file**, if the city has one for the junction. It is the city's own, in its bake. A fit file lists in
   `records` the corrections folded into it, and those are not laid again.
3. **The corrections**, in the order they were posted.
4. **The proposals**, in the order the bake names them.

Then the layered numbers are made into a fit and drawn by `traced.fitted`, in place of the city's: the record's surface,
kerb returns and islands, and the bake's own junction giving way inside it, as for any fit.

## An alternative bake

An alternative bake is a base pin and an ordered list of records: every correction posted and not folded into the base, then
one or more proposals. Its id is the first ten hex digits of the SHA-256 of the pin and the records' ids, one per line, in
the order they are laid: the same records over the same city are always the same bake.

`tools/bake/overlay.py` makes one. It loads the bake as `bake.py` does, lays the records (`LIVING_RECORDS`), works out the
ground each changed junction reaches (its old and new surfaces with their 3 m margin, and 25 m more for the footpath casing
and the ends of the cut roads), bakes the ground tiles that ground touches, and keeps those that differ from the base's,
compared as sets of triangles. It writes `web/public/<city>/bakes/<id>/`:

- `g/{x}_{y}.bin.gz`, the changed ground tiles;
- `meta.json`, the base's with `bake: {id, base, records, titles, tiles}`;
- `manifest.json`: the records and what became of each (`here`, `moved`, `lost` and why, `in base`), the fit each made, the
  tiles baked and those kept, and with `--check`, whether the same tiles baked without the records match the base's. When
  they do not, the code or the inputs are not what made the base, and the overlay would carry that difference as well.

The server serves a bake at `bake/<id>/city/...`: its own file where it has one, the base city's otherwise. It serves a
bake only while the city it serves is the one the bake was made over (`manifest.base` is the base's `meta.json` `v`); after
a new pin the bake is made again from the same records, which still apply, since they are measured from the centrelines.
The viewer draws a bake when its address has `?bake=<id>`, and says which proposal it shows.

## Endpoints

- `GET api/records` (`?kind=correction|proposal`): every record of the city, each as `{id, kind, base, posted, junction, at, title, keys}`.
- `GET api/records/<id>`: one record.
- `POST api/records`: a record as JSON, at most 32 KB. 201 with the record as kept, or 400 with `problems`, the sentences
  that say what is wrong. Off unless the server runs with `RECORDS_POST=1`.
- `GET api/bakes`: the alternative bakes served over the city now, with their records.

Records are kept in `data/<city>/records/<city>/<id>.json` (`RECORDS_DIR` to put them elsewhere), the folder `overlay.py`
reads.

## Evidence

A correction carries its `source`: `what` it was measured on, in words a person can find it by; its `licence`; and its
`attribution` and `url` where the licence asks for them. The licence must allow commercial reuse and derivatives: CC0 1.0,
CC BY or CC BY-SA, any version. NC and ND are refused. `own` is the author's own measurement on site, which carries the
record's own licence. A correction that rests on another correction's numbers needs no more than its own source.

A proposal carries its `title`, a few words for the list of bakes, and `why`, the reason a reader weighs it by. It needs no
source: it is a design, not a measurement.

## Springwood

The fit of Macquarie Road and De Chair Avenue in `tools/bake/traces/sydney/` as a correction is
`tests/fixtures/records/springwood-correction.json`; the proposal above tightens its 60 m corner to 6 m. Made with
`overlay.py` on 12 December 2026, over the live pin 66bff25d64:

- The correction (`17127b5e96fb`), laid over a city with the fit file taken out, gives ground tile -59_18 with the same
  triangles as the pin's: its overlay is empty.
- The proposal (`65e9faebe13e`) makes bake `129cbb2682`: one ground tile, -59_18. `--check` found the current code
  reproduces the pin's tile without it, and the eight tiles round it, baked with the proposal, are the pin's.
- Seen in the viewer (`?bake=129cbb2682`), the long sweep from Macquarie Road into De Chair Avenue is a tight corner.
  Because a tighter corner draws less of the fit's through road (it ends 6 m past the last kerb return), the road's width
  now steps where the fit ends, about 30 m north of the junction, a step the 60 m corner kept out of sight.

## Not settled

These are Viveka's to decide; the format leaves room for each without settling it.

- Accounts: what `author` is, and who may post. Posting is off by default.
- Moderation: how a correction is accepted and folded into the city's fit files, and whether a proposal is looked at
  before it is shown. The format records a fold (a fit's `records`) but not an acceptance.
- The wiki's own licence, for the `licence` field and for `own` measurements.
- Whether a lost record is shown to people to re-anchor, or dropped.
- Which proposals the wiki bakes, and when: on each post, on request, or by hand.
