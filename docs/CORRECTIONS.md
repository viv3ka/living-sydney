# Corrections

A draft, on the branch `corrections`. Not deployed, and off unless asked for.

Everything else in a Living City is read from public sources and served read-only. A correction is the one thing a visitor
may write: one person's claim that the baked city has a tree or a building wrong. It is the first kind of contribution to the
geowiki, and it is small on purpose. The server keeps what people said, in the order it arrived, and gives it back. It changes
nothing in the city.

The first thing to write them is *After the Revolution*, an iPhone app that shows the baked city in 3D and lets a person
tap a tree or a building and say what is wrong with it.

## Switching it on

```sh
CORRECTIONS=on npm start
```

With `CORRECTIONS` unset the server is as it was: every request but GET and HEAD gets 405, and `/api/corrections` is 404. Set
it in the environment or in `.env`. Corrections are kept in `data/<id>/corrections.db` (or under `DATA_DIR`), apart from the
history in `living.db`, which is pruned and may be deleted to clear it; corrections are neither.

To build against it with no city behind it (nothing baked, no feed polled, corrections kept in memory):

```sh
npx tsx tools/dev/corrections.ts          # http://127.0.0.1:8799/api/corrections
```

## What a correction says

```jsonc
{ "id": "<uuid>", "author": "<uuid>", "t": 1796656514989, "bake": "acfe1dcf21",
  "thing": "tree", "lat": -33.8731, "lon": 151.2111, "basis": "seen",
  "claim": "species", "value": "Ficus rubiginosa", "was": "Platanus × hispanica" }
```

| Field | |
|---|---|
| `id`, `author` | UUIDs the device made up. An author is a device, not a person. |
| `t` | when it was made, in milliseconds |
| `bake` | the baked city it was made against: `v` in `city/meta.json` |
| `thing` | `tree` or `building` |
| `lat`, `lon` | where the thing stands, as the baked city places it (a tree's trunk, the middle of a building's box) |
| `basis` | how the contributor knows: `seen` (stood there), `measured`, or `record` (a document says so) |
| `claim` | what is wrong, below |
| `value` | what it should be |
| `was` | what the baked city said, where it said anything |

| `claim` | of a | `value` |
|---|---|---|
| `species` | tree | a botanical name: `Ficus rubiginosa`, `Platanus × hispanica`, `Eucalyptus sp.` |
| `height` | tree, building | metres: a tree to 120, a building to 1000 |
| `name` | building | 1 to 80 letters, marks, digits, spaces and the punctuation of names, in any script |
| `absent` | tree, building | none: it is not there |
| `present` | tree | none: a tree stands here and the city shows none |

A thing is named by where it stands, not by its place in a tile, because a tile's order changes from bake to bake. `bake` and
`was` say what the contributor was looking at, so a later bake can tell a correction it has already taken from one that
still stands.

The server checks a correction's shape and that it lies in the city's box (`readCorrection` in
`server/src/core/corrections.ts`), and never whether it is true. Anything in it beyond these fields is dropped. Two people
may disagree about one tree: both are kept.

## The two requests

```
GET  /api/corrections?after=<cursor>
     → { "corrections": [...], "cursor": 17, "more": false }

POST /api/corrections        content-type: application/json
     { "corrections": [ ... 1 to 200 ... ] }
     → { "accepted": 2, "rejected": [{ "id": "…", "why": "value must be a botanical name, such as Ficus rubiginosa" }], "cursor": 19 }
```

- The cursor is the place of the last correction given, starting from 0. Ask again with it to get what came since; `more`
  says a full page (200) was cut short.
- One sent twice is kept once and is not an error, so a client that is unsure may send again.
- A malformed one is refused with its reason and the rest of the request is kept.
- One dated more than 5 minutes ahead of the server's clock, or more than 30 days behind it, is refused.
- Limits: 64 kB a request, 500,000 corrections a city, and for one visitor a POST every two seconds with a burst of 20
  (`corrections` in `LIMITS`, `server/src/main.ts`).
- A POST must say it is JSON. A page on another site cannot send that without a CORS preflight, which this server never
  grants, so no web page can write in a visitor's name.

## Not decided

The draft makes the least commitment it can on each of these. They are Viveka's to settle before it goes anywhere public.

1. **The licence on what people write.** `NATURAL_WORLD_PLAN.md` leaves the wiki's own licence open (its question 9: CC0,
   CC BY 4.0 or CC BY-SA 4.0). A contributor must be told which before their first correction, and the draft tells them
   nothing. Until it is settled, nothing collected can be offered to anyone.
2. **Who may write.** Anyone who can reach the server. An `author` is a UUID a device made up, so anyone can sign with
   anyone's id: there are no accounts, sessions or signatures. Choices: leave it open among friends; an invite code; a key
   the device makes and signs with, so an author's corrections are at least all from one device; or sign-in.
3. **Review, and what a correction changes.** Nothing, yet. Corrections do not reach the bake, the tiles, the web page, the
   store or the stream. Whether one is applied as soon as it is made, after others agree, or after a person reviews it is
   the question that makes this a wiki; so is whether a correction can be withdrawn or answered. Today nothing can be
   withdrawn short of editing `corrections.db`.
4. **Moderation.** A building's name is the only free text, and it is checked for shape, not meaning. A species is held to
   the form of a botanical name, not checked against any list of taxa.
5. **What may be corrected.** Trees and buildings, and of those only species, height, name and presence. Not yet: a tree's
   or a building's place, a building's shape or material, ground, roads, water, lamps, or anything live.
6. **Passing corrections upstream.** A wrong species in the City of Sydney's inventory, or a wrong height in
   OpenStreetMap, is wrong at its source too. Whether the wiki sends corrections back, and under whose name, depends on 1.
7. **Privacy.** A correction says where a device's owner stood and when, if its basis is `seen`. All of them are public to
   anyone who asks. Nothing else about a visitor is kept; the rate limiter's memory is as it was.
