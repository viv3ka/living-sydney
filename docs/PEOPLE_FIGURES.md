# People: prototypes of charming figures with adaptive detail

2 January 2027. The cities still draw the figures of `web/src/engine/figures.ts`, unless asked: `?perf=folk` draws the nearest people on foot, riding and sitting as these.

See them: `npx vite --config web/vite.config.ts`, then `/folk.html`. `?view=cast|far|face|street`, `&who=0` to `32`, `&wire`, `&dark`; the rest is at the top of `web/src/folk-proto.ts`.

## Viveka's direction

- The favourite: [Punk Girl](https://sketchfab.com/3d-models/punk-girl-dd3e90e66b2f42a3b01198b79d7dda21) by Vaporworks. Cartoonish but fairly realistic proportions; character through fashion, eyewear and hairstyle; a simple, expressive face; a pose with anatomy and weight. Out of the uncanny valley.
- Skulls like a human skull, not an egg. Hair in organic chunks, not a dome.
- Eyebrows are wedges, seldom in the worried pose. Mouths are simple lip shapes, mostly neutral, positive or focused.
- Eyewear is modelled, not painted on.
- Noses are tapered rectangular prisms coming down from between the eyebrows, not pyramids.
- Third round: eyes like the favourite's (eye-shaped, whites, hooded lids, pupils); noses less prominent; shoulders seamless and natural; faces simpler, less lumpy, fewer polygons; clothes reworked again; more ways of distributing weight than one; references from low-poly work that matches the favourite, starting with its artist.
- Hair covers more of the forehead.
- Few people in Australia are very pale. Said again the same day of the dealt-out crowd: the model of how people of each background look must reflect Australian sun, not the countries its references come from.
- Cooler clothes (read as more stylish).
- Shorts with little flare, few polygons at the groin.
- Adults' heights vary as Australians' do.

## What the artists do

Models opened in Sketchfab's viewer with the wireframe on; no mesh was downloaded or copied.

| Model | Triangles | What it shows |
|---|---|---|
| Punk Girl, Vaporworks | 3,170 | Flat colour, each with one darker partner for collar, cuff, hem and seam. Head with hair a fifth of the height. Eight-sided limbs with loops at joints and hems only. |
| Scout Girl, micaelsampaio | 1,867 | Hair a separate shell with a parting and hanging locks; face of a few flat shapes. |
| Tell Her, Denys Almaral | 5,650 for three and a bicycle | Cropped garments as shells wider than the limb; poses that lean and carry weight. |
| Little Guy Walking, joshuamenas | 2,257 | Polygons spent on the head and hands, few on the clothes. |
| Bearded man, Agor_2012 | 3,480 | Paired loops at knee and elbow; a walk with hips and shoulders opposed. |

Punk Girl up close: the upper lid is one heavy dark shape, the pupil hangs from it, and the white shows only as slivers beside it. The nose is a shaded tip with no bridge. The upper lip is thin and dark, the lower wide and cut straight. Nothing is lit, so the many small faces of the mesh never show; the outline and the colour edges do all the drawing. The shoulder runs straight from the neck to a corner, then the arm falls.

From there: Vaporworks' [Farewell to an old friend](https://sketchfab.com/3d-models/farewell-to-an-old-friend-2ec080222cf040e1b6ba63d2574e6f36) (cropped jacket open on a tee, full trousers into boots, a hand on the hip), Adventurer Girl and Fred; then, by the artist's own tags (shadeless, low-poly), Undoodle's Space Juice and Eren Özel's Neon Girl (big soft tops over thin legs, poses that read in outline), Denys Almaral's [Low Poly People](https://sketchfab.com/3d-models/low-poly-people-free-sample-pack-f2616c6a06c44841bf1ddf5e9486571e) and chinomaker's Fisher Grandpa (a pocketed work jacket over stripes). Clothes also took open jackets, capri trousers, spots, funnel necks and burgundy from search summaries of 2026 coverage of Australian street style; the articles themselves were not read.

## How these are made

- `web/src/engine/folk/people.ts`: thirty-nine people built as shells of rings, six of them dressed to ride, among them six over 65, people using a stick, a walking frame, a wheelchair pushed by hand and a powered one, and two parents with prams. The skull is six rings of eight, its shape in the outline. A sleeve begins inside the collar and its rings turn as they cross the shoulder, so neck, shoulder and arm are one line. Hair falls in uneven clumps from a parting, with separate wedge-shaped locks.
- `web/src/engine/folk/folk-gl.ts`: movement and paint. Each person's pose is worked out once a frame into a texture (`poses.ts`, `POSE_F`), and a vertex looks up the limb it is on. Legs and arms are solved from where the foot and hand are. The foot lands on its heel, rolls and leaves by the toe. Standing people bear their weight one of ten ways: on one hip; looking down at a telephone; on both legs with the belly forward; ankles crossed; sat back on the rear leg with arms folded; rocking with hands behind; planted wide; hanging off one hip with the other heel up; bent over a telephone in the hand; leaning away from a bag. Walkers differ in how much they roll, bounce and spread their feet, and some walk with a hand in a pocket, on a strap or round a telephone.
- Clothes: twelve outfits for Sydney and twelve darker ones for Melbourne, each a top, a lower half, an accent and shoes chosen together (`OUTFITS`, `OUTFITS_DARK`). Any outfit can fall to any of the cast.
- Skin: eight tones from deep brown to fair, a ramp by individual typology angle, the scale on which dermatology measures how light skin is. `mix.ts` gives each person a natural tone by background, then darkens it by the sun: 23.6 degrees for most, which is the difference measured on fifty adults in Brisbane between the inner arm (50.2) and the outer forearm (26.6) by [Dix and others, 2017](https://www.mdpi.com/2072-6643/9/10/1094). The effect is greater for runners, people in hi-vis and the old, less for children, for darker skin and for red-haired people. Nobody is drawn lighter than 37. The natural tones and those adjustments are judgements; the paper does not give its people's backgrounds, and Brisbane has more sun than Sydney or Melbourne. Before this, many of the lighter people stood at 36 to 53, the colour of skin the sun never reaches, partly because the page's light lifts every colour: `tools/people/skin.mjs` now works out the paint that shows as the colour meant.
- `web/src/engine/folk/simplify.ts`: the levels.

## Who is in the street

`web/src/engine/folk/mix.ts` deals people out for a scene: a city, how central it is, the kind of place (near offices, shops, a park, among homes, or a blend), weekday or weekend, the hour, and how easy the street is to use. `party(scene, hash)` gives one person, or an adult with the children they are minding, hand in hand or with a pram.

**Who lives there** is the Census of 2021 (`docs/people/census-2021.md`): the council area's mix in the centre, the whole city's in the suburbs, a fade between (`centreAt`). Viveka's choice, 2 January 2027.

**Who of them is out** is `out.json`: minutes walked on 15,154 trips in Melbourne's travel survey, VISTA, 2022-23 to 2024-25, including the walks to and from trains, trams and buses (`tools/people/who_is_out.py`; CC BY 4.0, Department of Transport and Planning, Victoria). Of the walking on a weekday, in hundredths:

| | 7-9 am | 9-12 | 12-2 pm | 2-4 | 4-7 |
|---|---|---|---|---|---|
| City of Melbourne: people at work or on the way | 69 | 38 | 46 | 38 | 47 |
| Among homes: children without an adult of their household | 13 | 2 | 3 | 22 | 2 |
| Among homes: people of 65 and over | 15 | 30 | 24 | 16 | 12 |
| Parks: children with an adult, and the adult | 12 | 21 | 14 | 17 | 23 |

On a weekend, people at work are 2 to 5 in a hundred of those walking in the City of Melbourne from 9 am to 7 pm.

**Mobility aids.** 12.9% of people of 65 and over in households use one, and 1.6% of those under 65 (ABS Survey of Disability, Ageing and Carers 2022, [by the AIHW](https://www.aihw.gov.au/reports/disability/people-with-disability-2026/contents/disability-population/use-of-aids); each is the share with a disability times the share of those who use an aid). Under 65 only the wheelchairs are drawn.

Judgements, with no figure behind them:

- From background to natural skin, hair and eyelids (`BACKGROUND`): wide ranges that overlap. The Census asks none of it. Clothes do not follow background, but for the headscarf.
- Grandparents among those minding children: 32% in a park by day in the week, 14% elsewhere by day, 6 to 12% otherwise. The survey links only people of one household, and finds hardly any.
- Access: where a street is easy, people who use an aid are as likely to be out as others of their age; where it is steep or stepped, a quarter as likely.
- Half of those in a centre who are not at work come from the whole city.
- A pram with 28% of parents; a pass on a ribbon on 45% of people in office clothes; how soon people go grey.

Limits: Sydney borrows Melbourne's hours, since its survey publishes no single trips. Visitors from outside Greater Melbourne are not in the survey. Some cells have few walks behind them (`walks` in `out.json`) and lean on the place's whole day.

To use it in a city, each street needs its kind of place, from the buildings, shops, parks and schools the walking model already knows, and its access: slope, steps, kerb ramps, and stations with lifts.

## Adaptive detail

Each person has seven levels, about 2,500 triangles down to 60. Edges are collapsed cheapest first by quadric error (Garland and Heckbert). Each vertex carries its place in the next level and slides there as the person recedes (Hoppe's geomorph; Sander and Mitchell's [progressive buffers](https://cse.hkust.edu.hk/~psander/docs/progbuffer.pdf), 2005), so a level is replaced only when it already has the next one's shape.

Three things make that work on people:

1. The slide happens in the rest pose, and the pose is a function of where a point rests, so a vertex halfway through its slide bends with its limb.
2. Knees and elbows cost more to remove, since their loss shows only in movement. Knees last to the end; some elbows go in the farthest level, past 200 m, where their bend is under two pixels.
3. Collars, cuffs, stripes, straps and faces are painted by position on the resting body, so they do not change as the mesh does.

## Measured

On this Mac, `folk.continuity(n)` and `folk.bench(level)` in the page's console.

- Pixels that change at a hand-over, over 198 of them (thirty-three people, six each, standing still): 0 to 31. Swapping the levels without the slide: 6 to 1,420.
- Hand-overs fall at about 20, 35, 57, 88, 144 and 266 m in a 1,000-pixel-high view.
- 30,000 figures, in milliseconds, with today's walkers timed in the same runs (the Mac was busy with other work, so compare only within a row):

| | People | Today's walkers |
|---|---|---|
| 60 triangles, past about 266 m | 1.30 to 1.43 | 1.56 to 1.61 |
| 110 triangles | 1.50 to 1.52 | 1.26 |
| 110 triangles, before poses were worked out once | 2.44 to 2.52 | 1.26 to 1.28 |

- At about 2,450 triangles each: 9.8 ms, from 18. Viveka is content to spend polygons close up.
- Working poses out once left the picture as it was: 0 to 23 pixels differ by more than 2% in pictures of up to 1.7 million.
- It needs to draw into float textures, four at once (`EXT_color_buffer_float`, or half floats). No phone has been tried.
- Building and simplifying all thirty-three: about 0.7 s when the page opens.

Heights: the Australian Health Survey of 2011-12 measured means of 175.6 cm for men and 161.8 cm for women ([ABS 4364.0.55.001](https://www.abs.gov.au/ausstats/abs@.nsf/lookup/E11CED5FB86D178ACA257AA30014C059)). The spread, 7.4 and 7.0 cm, is worked out from the shortest and tallest tenths in the survey of 2007-08 ([ABS 4841.0](https://abs.gov.au/AUSSTATS/abs@.nsf/7d12b0f6763c78caca257061001cc588/2de541eedf78610fca257a450015a70f!OpenDocument)).

## In a city

On for everybody since 2 January 2027, on Viveka's word; `?perf=-folk` draws the plain figures they replaced. They draw rightly in Safari on a simulated iPhone; how fast a real phone draws them is not known.

`web/src/engine/folk/city.ts` stands in for the near figures of `web/src/engine/people.ts`, on foot and riding, and for the near sitters of `web/src/engine/seats.ts`, as far out as those reach (about 150 m in the centre of Sydney). Where everybody is stays the walking model's to say: `tests/folk-city.test.ts` holds each of them to the place the marks' shader gives. Who they are is dealt by the street and the hour, and kept while they are near.

- A street's kind is guessed from what the page knows of its link: a mall, a path, its class of rhythm, and how near the centre it is (`street`).
- Its access is guessed from its slope, and from a station at its end. Nobody has an aid or a pram on steps. Kerb ramps and lifts are not in it yet.
- Where the walking model counts children off to school apart, its children are drawn and no others are dealt alone.
- A minded child walks beside their adult, one more than the model's count.
- People go at their stream's pace, so a stick or a frame is dealt only where that is 1.3 m a second or less.
- The cast is modelled one a frame as the page opens, about 20 ms each, and the old figures stand in until all are done.

**Riding.** A bicycle is a model apart from its rider (`people.ts` `thing`): a road bicycle, a town one to step through with a basket, and a scooter. Its wheels turn with the street and its cranks with the rider's feet. Of the time ridden on 1,065 trips by bicycle in the survey, 73% was men's and half was by people of 45 and over, and the riders follow that; the tenth that was children's is left out, for want of a child's bicycle. Scooters had 37 trips, too few to say much. Everybody on a bicycle has a helmet; a few on scooters have none. Where riders walk their bicycles, they walk on its left with a hand on the bar.

**Sitting.** Who is at which seat and for how long stays as `seats.ts` has it. People sit with both feet down, legs crossed, or stretched out; with a telephone, arms folded, or hands in the lap, and lean on a table where there is one. Nobody with a pack, which would go through the chair.

**Kaffiyehs.** Viveka asked for them here and there, and most in inner Melbourne. Wound about the neck with the point on the chest, black net on white, and one in five red. Any background and any clothes that leave the neck free. The shares are a guess (`kaffiyehs` in `mix.ts`): about 4 grown people in a hundred within 7 km of the middle of Melbourne, fewer than 1 in its outer suburbs and in Sydney, and more among the young.

**Near and far alike.** Beyond the near figures a person is a mark, a flat shape of three colours, and it is the same person (`deck.ts`). For each kind of street, 512 people are dealt at each quarter of an hour, a deck; a hash of somebody's place picks their card, in the page and in the marks' shader alike. So nobody changes dress as they come near, and the shader reads only the card's colours. Those are measured: each of the cast is looked at from four sides on a coarse grid and what shows of each material counted. Marks are as slight as the people are: with everybody drawn as marks, a crowded mall's picture has the same mean colour to within 0.4 of 255. Two people of one kind of street are the same person one time in 512. A minded child is drawn only near by, since a mark is one person.

**Skin in a city.** A city's midday sun is three times as strong as the prototype page's, and made everybody 15 to 40 of 255 too light and too orange; in shade its tone curve took faces down much further than the pavement under them. So a city has skin paints of its own (`SKIN_CITY`), found by `tools/people/skin-city.mjs`, which stands eight people before the eye and reads their faces back. In the sun about midday all eight are within 3 of 255 of the colours agreed for the page. Early and late sun are warmer. In shade a face is lifted about twice and warmed (`SHADE`), by eye. Marks take the same paint but not the lift.

**What it costs.** Everybody, near and far, riders' bicycles and scarves too, is drawn in one call from one geometry (`models.ts` `together`; WEBGL_multi_draw, or one by one where a browser lacks it, which gives the same picture). Timed on this Mac in the middle of Sydney, old and new by turns on one page, the best of sixty turns and then the sixteenth best, since the Mac was busy with other work:

| | Old, ms a frame | New | People and things drawn |
|---|---|---|---|
| In a crowded mall | 6.4, 8.2 | 7.3, 9.3 | 258 |
| The same from 120 m | 5.4, 6.6 | 5.6, 6.8 | 191 |
| A busy footpath | 5.6, 8.1 | 6.5, 8.8 | 285 |

With the decks, on a quieter Mac the same evening: 4.07 and 4.22, 3.00 and 3.12, 3.13 and 3.60 ms, so 0.1 to 0.5 more (the marks are the new ones in both). Dealing takes about 1.2 ms a frame for some seconds as a city opens and each quarter of an hour.

So 0.2 to 1.1 ms more than the old figures, of which the processor's part is 0.2 to 0.3. Before, it was 2.3 to 3.1 more. Nearly all of that was one thing: poses were worked out in a pass that drew textures, and the next pass could not begin on its vertices until those were done, which held the whole frame up. Leaving out either the pass or the drawing took the whole cost away. Textures of poses repay that wait for thousands of people (see Measured), not for a few hundred, so a city works each pose out where it is drawn and the prototype's page keeps its textures.

Still to do:

- Nobody stands still: the walking model has only walkers, so the ten stances are unused. No child rides or sits.
- Each city's shares of skirts, hats, sleeves and shoes (`docs/melbourne/clothes.md`) do not yet choose among the cast.
- No real phone has been tried.
