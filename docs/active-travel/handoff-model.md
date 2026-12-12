# Workstream M, the model: hand-over

Branch `claude/active-travel-m-model-9ebb9c`, cut from the plan branch at 7df8bfb and brought up to it at bebe8ad,
87ceef7 and 6ab2494. Nothing is pushed, merged or deployed; no key and no `.env*` file was read; no server was started.
The weeks were written into clones in this worktree, never into N's worktree or the main checkout: of N's first bakes
(`web/public/<city>/city`, Melbourne d869a81180, Sydney cc98eb8ec4), of N's second (`.geo/<city>/movement/bake2-city`,
Melbourne 30281ba2ee, Sydney 7eae6431e1) and of N's third (`.geo/<city>/movement/bake3-city`, Melbourne 9a69060edf,
Sydney c2e598723d; again with the review of c82caf4's mends, `bake5-city`, with the second review's walking round,
`bake7-city`, with walking's last round, `bake8-city`, with the walks about a centre, `bake9-city`, with decision 10
and walking's last mends, `bake10-city`, with the round on the words, `bake11-city`, with the review of e749ea1,
`bake12-city`, with the five decisions on aee8348, `bake13a-city` (first written as `bake13-city`), with the review
of aee8348, `bake13-city`, and with the review of 5bce7be, `bake14-city`) and of N's fourth
(`.geo/<city>/movement/bake4-pristine`, Melbourne 49911fc6f6, Sydney 234698183a; with the same code, `bake15-city4`;
with the draw, `bake16-city4` and, on a second seed, `bake16-city4-seed2`; with round eight, `bake17-city4` and
`bake17-city4-seed2`) and of N's fifth (`.geo/<city>/movement/city5-pristine`, Melbourne 336fb7b6ef, Sydney d47993cb3b;
with round eight's code, `bake17-city5`; with round ten's mends, `bake18-city5` and `bake18-city5-seed2`; with the
joins as they stand and the twins by kind, `bake20-city5` and `bake20-city5-seed2`; with round eleven's six items,
`bake21-city5` and `bake21-city5-seed2`; `bake19-city5`, superseded) and of N's seventh
(`.geo/<city>/movement/city7-pristine`, Melbourne 961d66dc70, Sydney e57c8acd7c; with round twelve's code,
`bake22-city7` and `bake22-city7-seed2`) and of N's eighth (`.geo/<city>/movement/city8-pristine`, Melbourne
ea750b0a52, Sydney 9d1556aeba; with round thirteen's code, `bake23-city8`, `bake23-city8-seed2` and
`bake23-city8-fit`) and of N's tenth (`.geo/<city>/movement/city10-pristine`, Melbourne ccf3fb00d6, Sydney
1883280511; with round sixteen's code, `bake24-city10`, `bake24-city10-seed2` and `bake24-city10-fit`) and of N's
twelfth (`.geo/<city>/movement/city12-pristine`, Melbourne 5c488cf714, Sydney db77a01c7a; with 83d9190, `bake25-city12`,
`bake25-city12-seed2` and `bake25-city12-fit`) and of N's fourteenth (`.geo/<city>/movement/city14-pristine`, Melbourne
9524d42afd, Sydney 82dc5813c1; with d899c1c, `bake26-city14`, `bake26-city14-seed2` and `bake26-city14-fit`) and of
N's fifteenth (`.geo/<city>/movement/city15-pristine`, Melbourne 55a0f2fec5, Sydney 1159b7e5e3; with 67544d4,
`bake27-city15`, `bake27-city15-seed2`, `bake27-city15-seed2-first` and `bake27-city15-fit`, superseded) and of N's
sixteenth (`.geo/<city>/movement/city16-pristine`, Melbourne 3a97f8e353, Sydney 5a704689a1; with 67544d4,
`bake28-city16`, `bake28-city16-seed2`, `bake28-city16-seed2-first` and `bake28-city16-fit`). The bakes' results are
67544d4 (round twenty-one) on N's sixteenth network, and the earlier runs' results are kept below for the record.

## In short

`bake28` is the last model round before Viveka's sheets (the orchestrator's freeze, plan 6071a05): 67544d4 (round
twenty-one) written on N's sixteenth network, both seeds afresh in both cities, no code changed. Melbourne keeps 1.6
walks a person (1.6025 on the seeds' mean) and its clause, and its kilometres turn from "twice" to "2.1 times" (2.053);
Sydney keeps 0.8 (0.7915) without its clause, at 1.6 times the survey's kilometres. Every write passes the review's
check. Melbourne's fit improves on `bake26`'s and Sydney's holds; no station's riders move, and the corridors and new
entrances move the doors of 18.4% of Melbourne's walks to trains and 7.6% of Sydney's. Walking in shopping centres'
corridors comes to 15,478 people-km a weekday in Melbourne and 5,197 in Sydney, 478 and 158 an hour at 9 pm. Seven
items go on the after-launch list, among them the written version, which leaves out `corridors.json`.

Round twenty-one is built on the branch; `bake28` writes it. `bake26`'s `parameters.json` keeps Sydney at 0.8. "More" or
"fewer" than the survey and the kilometres' words now take the two seeds' means, the kilometres by a fourth step in a
bake's chain: seed 2 written again from its cached loads, without `--parameters`. A class of its own for a counted site
takes its tidal, daylight and children from the kept class nearest its counted hours, and its weather word too, but for
a site in a park, garden or reserve, which takes recreation's (the orchestrator's amendment) and never shares a class
with a site that is not; a riding site on a drive through ten hectares of parkland is in the park (the orchestrator's
decisions). On `bake26`'s loads every site takes the same base, word and class on both seeds, and every site its class
holds; against `bake26`'s seed 1, 135 of Melbourne's 183 such classes and 76 of Sydney's 114 take another base or word,
60 and 52 another word, and the park rule touches 34 sites in Melbourne and 5 in Sydney; against 5f7fb01 the decisions
change the class of 8 of Melbourne's riding sites, 3 of them the word, and nothing in Sydney. `platform_shape` refuses a
platform it cannot read, naming the station; the middle's reader says only the metropolitan trains' feed gives platform
codes; the report's clause scale is to four places. `parameters.json` differs from `bake26`'s in three source strings.

The rule for an entry holding two feeds (plan 45b5b76) is measured on `bake26`'s loads, nothing built. Melbourne's
riders split by feed, its counts giving each train's mode; Sydney's do not, Transport for NSW counting each shared
station's gates once and the ROAM giving only loads in bands of twenty. Each line's platforms are the ROAM's in Sydney;
in Melbourne Metro's are its timetable's and V/Line's are marked by hand as the platforms no Metro train calls at.
Chatswood's island platforms each serve both feeds, and nine of Melbourne's fifteen entries have no platform apart, so
neither changes. At Martin Place the doors nearer the metro's platforms take 92.8% of the walks on `bake26`, 69.4% with
every rider priced from the trains' platforms and 97.5% from the metro's, and Elizabeth Street between King and Market
Streets, counted at 9,056, carries 17,335, 25,020 and 17,910; Central, Epping, Sydenham and Bankstown are already at the
trains' end. In Melbourne the rule moves no door more than 9.7 points, at Footscray, and the count at Southern Cross
Station from 20,051 to 22,229 against 16,771. Flinders Street's Platform 14 carries `local_ref=1` and is marked as
Platform 1's. No open source gives the purpose of trips into the City of Sydney; at Melbourne's work share, borrowed,
Sydney's figure would read 0.994 walks a person counted once, against 0.794, and 1.372 at the bound.

`bake26` writes d899c1c (round twenty) on N's fourteenth network, both seeds afresh in both cities; every write passes
the review's check, `validate.ts` passes each `movement.json` and each `parameters.json` the runs wrote, and
`city14-pristine` is N's `city14` to the byte. Melbourne's seeds find 1.534 and 1.539 walks a person, and the kept 1.6
stays. Sydney's find 0.794 and 0.782, whose mean, 0.788, lies 0.005 beyond the band of the branch's 0.7: the second seed
writes 0.8, as `bake25`'s did. The clause is judged on the seeds' mean centre scale, Sydney's 1.2014, below ×1.25, so
neither Sydney page says the model lays fewer where fewer are about; both Melbourne pages do. At Flinders Street and
Parliament each door's share is measure 2's to a tenth of a point, and 13,513 walks begin at the underpass's doors
against 10,734 counted at its gates; Melbourne Central's added Swanston Street entrance takes 13.4%. In Sydney the added
doors move the splits most. Martin Place's one entry holds the trains and the metro, and every rider is priced from the
nearest of its platforms, so the metro's entrances at Castlereagh and Hunter Streets take 89% of its walks and Elizabeth
Street between King and Market Streets falls from 26,336 to 17,335 against 9,056 counted; Kings Cross's Darlinghurst
Road entrance takes 28%, raising the model on that road from 8,056 to 11,907 against 21,993; Greenwood Plaza, 245 m
from its platforms, takes 30%. Nothing is laid on a marked link, and no door is left out. In Melbourne the commuters
counted twice are 16.7% of the people present.

Round twenty is built and measured, and `bake26` bakes it. 365b2f3 prices each door at 1.075 times the straight line
from the nearest point of its station's platforms, read from the bake's `stations.json` (`platforms`, lines in the
bake's metres as N's city13 writes them, d0f44ac), and a station without them from its platforms' middle at the same
factor; 73cf59d judges the clause on the seeds' mean centre scale; a0740e1 names each station whose doors lie on
fragments, on `city12` the review's five, and labels the split of Box Hill, which falls back to the nearest nodes, for
what it is. 329 tests pass, and all 28 mutants fail a test (16bcc47), with 7 of d0f44ac's. On `bake25`'s loads, with
stand-in platforms from the map's stop areas and the decay found afresh, Parliament's far door takes 21% of the
station's walks, where it took none, and Collins Place (North) rises from 2,200 to 5,038 against 6,648 counted;
Melbourne Central's La Trobe Street doors fall from 29.5% to 11.5%, taking La Trobe St (North) from 9,539 to 4,503
against 6,936; 13,513 walks begin at Flinders Street's underpass doors against 10,734 counted at its gates. Southern
Cross's Docklands Stadium door keeps 21.7%. 95% of its walks cross the Bourke Street Footbridge, where 17,033 people are
counted, to jobs within 500 m west of it: 27% end in the cell beside Marvel Stadium, with 9,963 jobs. On a clone of
city13 every train station is priced from the platforms it lists. City13 lacks Flinders Street's Platform 14, 3.3 m from
the door under the clocks, which then lies 19.5 m off, and gives an open platform's walked ways, not its outline, so
Central's Elizabeth Street stairs lie 43 m from them against 13 m from the outline: whether those stand for the
platforms is for the orchestrator and N.

`bake25` writes 83d9190 (round nineteen, C2 and item 5) on N's twelfth network, both seeds afresh in both cities; every
write passes the review's check, and `validate.ts` passes each `movement.json` and each `parameters.json` the runs
wrote. Melbourne's seeds find 1.558 and 1.560 walks a person, and the kept 1.6 stays. Sydney's find 0.819 and 0.827,
whose mean, 0.823, lies beyond the kept rule's band: its page now says eight short walks a day about a centre for every
ten, where it said seven, and its centre scale stands either side of ×1.25 on the two seeds, so one page says the model
lays fewer where fewer are about and the other does not. The seeds give every link the same basis. Melbourne's riding is
written as laid, at 1.38 times the survey's kilometres, its fitted work and recreation scales standing at their bounds.
Each station's split among its doors is the C2 measure's within three points: 31% of Flinders Street's riders' walks
begin at the steps under the clocks, and 8,584 begin at the underpass's doors against 10,734 counted at its gates.
Nothing is laid on a marked link, and no door is left out; the 18,154 walks a weekday kept off the paid sides at the
five stations, not trains' riders, go round them or choose other stops and places, from 106 m shorter each at Blacktown
to 54 m longer at Southern Cross, and none is lost. In Melbourne the commuters counted twice are 16.7% of the people
present. Nine of the ten counted sites that moved most since `bake24` move with their trains' riders, by the doors;
Parliament's Ulster Lane door, priced at 233 m from the platforms' middle, takes none of the 38% it took, and the model
at Collins Place falls to a third of its count.

Item 5 is built in 4f48959 and baked in `bake25`: the walking graph leaves out every link inside a station's fare gates
(byte 2's bit 7), for every walk; the model's push gaps open none to riding; a trip end joins no node only they meet and
no piece they cut off from the main piece or a place apart; a station's door left inside or cut off is left out and
named (`doorsLeftOut`), and the report measures the mark (`paidSides`). Tested on a tile written with the bit. With N's
marks matched by place on an older city, every station whose door the rule leaves out is one N lists. 318 tests pass,
and 20 of 21 mutants fail a test, the other changing nothing.

C2 is built in 98b1cdd and baked in `bake25`: each door a station's riders leave by costs the straight line from its
platforms' middle times the detour ratio. The platforms come from PTV's timetable in Melbourne and from the map's named
stop positions in Sydney, where Metro West's stations, being built and drawn bare, are left out; a stop without them,
six V/Line stations and Sydney's wharves, is priced from its point. On `bake24`'s inputs the six stations' splits are
the measure's C2 to the fourth decimal, and the report now gives every station's split among its doors. The decay is
found afresh in the bake, whose root needs Melbourne's timetable. 310 tests pass, and 42 of 43 mutants fail a test, the
other changing nothing.

Round nineteen builds three of the orchestrator's decisions on the review of `bake24`, baked in `bake25`, and measures
the fourth. A train station or a wharf joins the walking network at the doors the bake's `stations.json` lists for it,
each free; on `city10` that is every rail stop but Caroline Springs, and Flinders Street's riders no longer leave by
Town Hall Station's entrance or the Federation Square steps. The network's 32-bit node keys collide, and a key naming
two nodes now names the one nearest the station. A door's price, the straight line from the platforms' middle times the
detour ratio, is measured on `bake24`'s loads and proposed: it sends 31% of Flinders Street's walks out by the main
entrance under the clocks, comes near the counts at the Degraves Street crossing and the underpass's gates, within a
sixth at Swanston Street and short at Elizabeth Street, while Flinders St (South) stays near 50 of 11,514 whatever the
doors cost. `parameters.json` is checked by `validate.ts` before every write and at the start of a run, and the Python
copy is gone. Two tests answer round seventeen's survivors. Each of 34 mutants fails a test.

Round eighteen builds the orchestrator's two decisions on `bake24`, baked in `bake25`. `parameters.json` keeps the
contract again: the stations the model lacks are a choice, null, with the stations and the 400 m reach as its fallback,
read as the contract reads any value. A run that writes checks the file by the contract's rules, read in Python line for
line and held to `validate.ts` on 30 copies, and stops on a breach. The check found one write the contract refuses, a
city's first figure recorded as a null value without `why`, which now waits as a pending value. A fitted scale within a
tenth of its bound stands at it: of the forms `bake24` wrote, only Melbourne's riding changes, written as laid on both
seeds, as on `bake23`. 29 of 33 mutants failed a test at once, and the other four fail one now.

`bake24` writes round sixteen on N's tenth network, both seeds afresh in both cities; every write passes the review's
check and `validate.ts` on its `movement.json`. Melbourne's seeds find 1.585 and 1.588 walks a person, and the kept 1.6
stays (`bake23` wrote 1.5); Sydney's find 0.782 and 0.772, and 0.7 stays, 0.006 inside the kept rule's band. The two
seeds give every link the same basis in both cities and modes. On `city10` the tunnel link at Flinders Street's Swanston
Street corner carries nothing, City Square's steps are again a link no route takes, and the station's 12 doors carry
124,047 walks to and from trains a weekday and 15,690 walks about a centre. Melbourne's riding is now written fitted,
its recreation scale 0.1% inside the bound that kept `bake23`'s as laid, so it rides 2.36 times the survey's kilometres
rather than 1.41. Commuters counted twice are 16.7% of the people present. `parameters.json` has broken the contract
since round fourteen: its `stationsMissing` is a value marked assumed, which `validate.ts` and the page's loader refuse.

Round seventeen builds the orchestrator's three small mends on the review of round sixteen while `bake24` runs. The key
reads VISTA's waves of trips, the files the run reads, and only for Melbourne, so a `.DS_Store` in VISTA's folder no
longer refuses a rerun; each city's key reads the files its run reads, whichever city they belong to, Melbourne's
`counts.json` (the scooters' share) now among Sydney's; and the review's survivors each fail a test, Q10 no longer able to
arise. Round sixteen's table of sites is corrected as the review corrects the formula it took: over every site 35 sites
pass five times their count under round fifteen and 39 under round sixteen.

Round sixteen builds the orchestrator's five items on the review of round fifteen. A person set down is present where
their walk from the stop ends: a stop's people are placed in the cells its walks from the stop reach, in the shares those
walks are laid in, and their walks about a centre start there. On `city8` at `bake23`'s scale the walks about a centre at
Flinders Street's 14 doors fall from 112,374 a weekday to 38,578 (the trains' walks there 126,845), and by the fit's own
rule the model beats round fifteen's at the fit's sites, though two more of them pass five times their count. Of the
people VISTA sets down in the City of Melbourne on a weekday 47.8% are going to work, so 16.6% of the people present are
commuters counted twice; counted once, the rate would read 1.76 rather than 1.46. The pair's key is read first and holds
the joins rule (on by default), the files of `.geo` the run reads by their content, and Python's, NumPy's, SciPy's and the
compiler's versions. The sensors' rule holds 14 walking sites, not 13. The review's six survivors each fail a new test.
`bake24` runs on `city10`.

Round fifteen builds the orchestrator's six mends on the review of round fourteen, unbaked until `city10` is confirmed.
The people a stop sets down begin their walks about a centre at the stop's joins: on `city8` the 32 m join up at Flinders
Street carries 379 of those walks a weekday at scale one, where round fourteen's code laid 28,405, and the tunnel link
none. A station's marks keep their joins at any level, so against `bake23`'s code no station's joins change; tram and
bus stops keep round fourteen's joins to the street. The pair's key is the network, the city, the code read as syntax
trees over the modules the run loads with the C it compiles, and the inputs (the city's frame, its counts, sections,
count lines, classes and totals, and `parameters.json`'s settings): the review's six harmless changes leave it alone and
its ten real ones change it. A write closes the pair, and seed 2 records its figure and its pulls together or neither.
A camera is held out whole, its lines within 100 m of one within the reach: sensor 11219 at Grattan and Swanston
Streets, twelve lines, for Parkville; a line its sensor counted 1.5 km off stands on its own. The review's survivors and
26 mutants of this round's code each fail a test.

Round fourteen builds the orchestrator's five mends on the review of round thirteen, unbaked until N's ninth network is
confirmed. A trip end joins only nodes with a link out of a tunnel: on `city8` 44 of Melbourne's origins of the walks
about a centre change their joins (mass 143,716, as the review counts), Flinders Street's corner and City Square
among them, and 140 of Sydney's (670,189), at Central, Wynyard, Chatswood and its other stations with passages below the
street. Each count's pull, and whether it carries only itself, comes from the mean of the first two seeds' model under
it, recorded in `parameters.json` as the sentence's figure is, so the seeds written take the same pulls; a write stops
without the pair. Seed 1 with `--parameters` only fits, only seed 2's run judges the figure, every other write takes the
kept figure, and the pair is matched by network, city and a digest of the model's code. The review's eight surviving
mutants now fail, a kept section with no link within 2 m stops the run, and the fade's sizes stand in
`parameters.json`. Leaving out the fit's sites within 400 m of Parkville, Arden and Anzac takes 13 walking sites, all by
Parkville and Arden, and moves `bake23`'s mean from 1.4895 to 1.4295, which the kept rule writes as 1.4 over a kept 1.6;
the score on the 123 that stay does not move. On the orchestrator's word those sites stay out by a rule: a site within
400 m of an entrance of a station `parameters.json` lists as missing (Parkville, Arden, Anzac) is held out of the fit
and the knots. C's Southern Cross Bridge count is merged (ef96940). `bake24` waits for `city9`.

Round thirteen builds the orchestrator's four items on the review of round twelve, measures them on `bake22`'s cached
loads and on `city7`, and writes them on N's eighth network as `bake23-city8`, on two seeds in both cities, proved by the
review's check, `validate.ts` and `diff -rq`. A count's pull fades in with the model under it: Craigend Road
and Arden Station's steps now carry only themselves, and Sydney's walking seeds write every link's basis alike. One link
of Sydney's riding still turns on the seed, by a faded pull at a share of a half; a candidate that ties a link by full
pulls alone mends it with no volume changed, and is the orchestrator's to take. Grattan Street's 61216 and Arden's split2
are second counts with no link, and 61215 and split1 take theirs. A kept section's missing way or a stray id stops the
run, and the knots are guarded. From `bake23` the sentence's figure is the mean of the first two seeds', and
`parameters.json` is `bake22`'s (Melbourne 1.6). La Trobe Street East's riding count says why it has no link. Of 88
mutants, the review's and M's, only B4 survives, and it cannot arise. Four things are the orchestrator's (the section's
last list).

On `bake23` Melbourne's seeds find 1.479 and 1.500 walks a person, and their mean, 1.4895, moves the sentence from 1.6
to 1.5. City Square's steps, in the fit for the first time at ×5.5 their count, lower the mean by 0.049: without them
1.6 would stand. Sydney's stays 0.7 (0.7195). Grattan Street's 61215 and Arden's split1 are back on their links; none of
the 18 with no link gains one, and four are now crossed only by the lines `city8` lays down pedestrian areas. 37 labels
turn on the seed, 36 of Melbourne's walking by Arden's steps in the fade band and Sydney's riding footway; the candidate
makes none. The rise in unjoined walks is 2d7ea5d's counting. Leaving out every site within 400 m of the Metro Tunnel's
five stations takes 63 of the walking fit's 136 sites, the city's busiest among them, and brings the figure to 1.106 on
both seeds: 1.1 under the kept rule. Six things are the orchestrator's (`bake23`'s last list).

Round twelve builds the orchestrator's five items on the review of round eleven and writes them on N's seventh network
as `bake22-city7`, on two seeds in both cities, proved by the review's check, `validate.ts` and `diff -rq`. Count lines
take any walking kind, with nine more kept sections from a blind reader's verdicts, so Melbourne's walking counts with
no link are the reader's 18; the knot is read once for each place, at a log-normal's lower quartile; kept sections hold
to their OpenStreetMap way; the last step never crosses water, and the trips of an origin that joins nothing are
counted; and eleven of round eleven's twelve surviving mutants now fail (the twelfth cannot arise). Melbourne's fit takes 135 sites. Seed 1 writes 1.6 walks a person and
moves the kept figure, by 0.020 beyond 1.5's tenth, where the rules on the fifth network give 1.557 and seed 2 gives
1.534; whether 1.6 stands is the orchestrator's. Sydney's words stand. Sydney's seeds write 86 links' basis
differently, tied on one and estimated on the other, by a count the model lays a fraction of a walk on in one seed and
nothing in the other. Seven things are the orchestrator's (the section's last list). On its word, the walks about a
centre now count their origins that join nothing under `unjoined` (2d7ea5d), and three lines on the main piece that no
route takes are measured: in each the ends send nobody that way, and Arden's shows the model has none of the Metro
Tunnel's five stations.

Round eleven writes the orchestrator's six items on the review of round ten as `bake21-city5`, on two seeds in both
cities, proved by the review's check, `validate.ts` and `diff -rq`. The far step never crosses water (Goat Island's
cells keep the island); a car park's entrance and `entrance=no` are not doors, and a cell whose nearest door lies beyond
150 m joins the main piece as a building without doors does (The Glen's cells, sent up to 380 m to one door, now join
the nodes beside them); the review's eight mutants are caught; the sentence keeps its figure unless a bake's own lies
beyond it; and no site is written observed with an hour beyond 40%. A City of Melbourne count line now takes the links
crossing its own line, a survey of a named side anchors on the footway running along its street, and every count those
rules still get wrong is set against the reader's sections, kept by OpenStreetMap way and point: 40 of the reader's 41
are right (21 before), and the one left, Chalmers Street, the reader was unsure of. 32 walking count lines cross no link
and leave the fit and the test, each with its reason; Boyd Park and St James Road are now carried. The counts change
Melbourne's fit set: its knot falls, its scale rises 8.6% (2.5% from the lines that now enter the fit, 6.0% from the 32
leaving it, 0.02% from the water and the doors), and both seeds write 1.6 walks a person and 2.1 times the survey's
kilometres, where `bake20` wrote 1.5 (or 1.4) and twice; whether the moved figure stands is the orchestrator's. Sydney's
words stand, and riding is unchanged in both cities. The rest of this section is the earlier rounds', whose figures
stand where this round does not replace them.

Round ten writes the orchestrator's four mends on the review of round eight, its word on the joins and its choice on
twins, on N's fifth bakes: `bake18-city5` (the mends, the joins off) and `bake20-city5` (the joins as they stand,
`doors-4`, and the twins carried by kind), each on two seeds in both cities, proved by the review's check, `validate.ts`
and `diff -rq`. The week's classes are fitted once and kept, so two seeds give a busy walking link the same class 87% of
the time in Melbourne and 85% in Sydney, against 12% and 5% before; the volumes agree between seeds as before. A piece
off the main walking piece is a place of its own where it holds 25 km of links, or a wharf with the main piece beyond
150 m, a line drawn at a break in a table of every piece: Cockatoo and Scotland Islands, Pittwater's western shore and
the Bellarine among fifteen. A cell or a stop joins a place only where its own nearest node lies on it; every other
point joins the main piece, within 150 m, else within 600 m, else as before. Against `bake18` every walking component
loses as few walks or fewer but walk.amenity (6 and 4 a weekday more), and each stop loses at most what it lost before: RMIT's tram
stop on Swanston Street keeps its 7,260 a weekday. The joins move Melbourne's sites about Flinders Street as round nine
measured, and two of Sydney's by Central Station further from their counts, where an entrance on a 43 m stub gives way
to one on the main piece. Melbourne's sentence now turns on the seed, 1.5 walks a person on one and 1.4 on the other;
Sydney's stands word for word. `bake19-city5` found two faults (Showgrounds Station's walks lost, Cockatoo Island's
cells sent across the harbour) and is superseded. Five things are the orchestrator's (the round's last list). The rest
of this section is the earlier rounds', whose figures stand where this round does not replace them.

Round nine wrote round eight's code (fbade5a) on N's fifth bakes as `bake17-city5`, proved by the review's check,
`validate.ts` and `diff -rq`. Against `bake17-city4` the sentences are word for word, the scales move by under 0.3%, and
one walking site in each city crosses a line by three hundredths; among estimated walking links of 1,000 or more, 98% of
Melbourne's and 97% of Sydney's lie within ×1.1, and every one beyond ×1.5 lies within 300 m of a change of the network
but one chain of five in Sydney, 360 to 465 m off. Every count stays on its street (Melbourne 413 of 413 on the same
links, Sydney 314 of 315, the one a riding gap the fifth network no longer rides). At N's busiest places the walkers
taken off a drive's edge reappear on the path beside, and where N keeps a side they stay on it. Two things for N: 2,366
links in Sydney and 5,538 in Melbourne keep their key while it names another piece, and Cranbourne Station's bus way
loses its walking though N's table reads "not a candidate". The joins rule (6309481: the main piece within reach, a large
building's mapped doors, else the nodes off its lanes) is measured, not baked: by the left-out score it moves two sites
in each city, Melbourne's up and Sydney's down, at the edge of the bound set, and site by site Melbourne's centre moves
more than between two seeds. It waits for the orchestrator's word, with two additions proposed (the stops joined as the
cells are; cells whose main piece lies 150 to 600 m off joined to it), the six counts' screen line, and the islands'
keys for N. The rest of this section is the earlier rounds', whose figures stand where this round does not replace them.

Round eight is built (fbade5a) and both cities are written again in `bake17-city4` (seed 1), the candidate for R's fresh
sheets, and `bake17-city4-seed2`, proved by the review's check and `validate.ts`. A count the whole model at scale one
lays under a fiftieth of, in a band it counted, takes no part in the scale and stays in the left-out score as its miss:
Boyd Park, the Southern Cross Bridge's path and Arden Station's steps in Melbourne on every seed; St James Road and
Craigend Road in Sydney on every seed, and the Harbour Bridge's south end on four seeds of eight, its Sunday at the
fiftieth's edge. Why the model lays next to nothing at each is set down for the joins: two pieces of footway joined to
nothing, the Metro Tunnel's stations missing from the stops, two counts matched beside the path the routes take, and a
rule. The report lists the counts whose share on the way lies within ten points of the half; the clause on fewer where
fewer are about is written only ×1.25 or more from one. Over eight seeds each city writes one sentence: Melbourne 1.5
walks a person with the clause (its scale 2.598 to 2.693), Sydney seven for every ten without it. Whether a link is
counted no longer turns on the draw, and joins at one distance follow the place, which moves at most 0.04% of a
component's links by more than a thousandth. The second seed writes the same sentences, holds the same counted links and
meets the target (nine in ten estimated walking links of 1,000 or more within ×1.104 in both cities). A whole bake took
×1.27 bake15's in Melbourne and ×1.09 in Sydney. The week's classes, made afresh on every bake, move the page's word at
the peak on 5% of busy links between bakes whose volumes agree: one of six things for the orchestrator (Round eight's
last list). The rest of this section is the earlier rounds', whose figures stand where this round does not replace them.

The draw is built (21d9ced). Each origin draws its own routes, every edge's factor keyed to the seed, the draw, the
component's draw group, the origin's place and the edge, so a change to the network moves only the routes that pass near
it; a link's figure is the mean of k draws: the walks to trains 64, to trams 32, to buses 4, from visitors' places 16,
about a centre 8 (each draw balanced on its own), the rest and riding one, each k chosen by laying two seeds against
each other. Both cities are written again from N's fourth bakes in `bake16-city4` (seed 1) and `bake16-city4-seed2`
(seed 2), proved by the review's check and `validate.ts`. The target is met in both: among estimated walking links of
1,000 or more a weekday, nine in ten lie within ×1.10 of the other seed as written (×1.2 asked), and 0.62% in Melbourne
and 0.48% in Sydney beyond ×1.5 (2% asked), where one draw each put one in ten beyond. Walking's loads take ×1.5 to ×1.7
what they did, by the review's measure (round eight times a whole bake). What still moves is mostly the fit's scale
(Melbourne's centre 2.83 on one seed and 2.66 on the other), which turns Melbourne's sentence between 1.6 and 1.5 walks
a person and Sydney's clause on fewer where fewer are about, and one count, Hyde Park's at Park and Elizabeth Streets,
apart on one seed and in the fit on the other. Three things are the orchestrator's (the section's last list); the
figures of eight seeds are in Round eight's addendum. The rest of this section is the earlier rounds', whose figures stand where
this round does not replace them.

N's fourth bakes are written with a797fd7's code and the counts matched again to their network, in `bake15-city4`
(Melbourne `v` 33ee9e34fb, Sydney a4f237c8c3), proved by `write.prove`, the review's check and `validate.ts`; no code
changed. Every count matches the links it matched in bake14 but one riding count in Sydney, at Macquarie and Bent
Streets, which loses the Cahill Expressway's on-ramp to the motorway rule. The records move little: left out with their
neighbours, 80 of 128 walking sites within ×2 in Melbourne (bake14 82) and 77 of 114 in Sydney (80); walking ×2.058 the
survey's kilometres (×2.046) and ×1.602 (×1.594). The Harbour Bridge's cycleway stays at ×2.17 its count: the motorway
rule's links carried 22 people-km of riding a weekday in bake14, 70 riders at most, on the Cahill's on-ramp. The
estimated carriageway links in tunnels walked by 300 or more a weekday fall from 52 to six in Melbourne and from 35 to
20 in Sydney. Most of what moved link by link is not the network's doing: a change anywhere in a block's box draws every
route from that block afresh, so two in three walking links within 1 km of a change move by more than 10%, as many as a
new seed moves. Four things go to N and one decision to the orchestrator (the section's last lists). The rest of this
section is the earlier rounds', whose figures stand where this round does not replace them.

The review of 5bce7be's four follow-ups are built (a797fd7). A link is on the way somewhere only where half or more of
its walking, and a hundred people a weekday or more, are on their way to a stop or a place visitors go; a trail's way
may bring it onto the shore within 100 m and never puts out a link that passes by itself; the paths' sentence reads "The
counts on these paths are kept apart from the model's fit, as a test."; the bake's use of the walked set is tested piece
by piece. Both cities are written again in `bake14-city` (Melbourne `v` 6550772083, Sydney a0877410ca), proved by
`write.prove`, the review's check and `validate.ts`. On the way somewhere falls to 47.7 km in Melbourne and 78.2 km in
Sydney, the forecourts still on it; the Bay Trail at Brighton is walked whole, the Hobsons Bay Coastal Trail gets its
981 m back, and the Bay Trail at Sandringham loses 264 m that lie beyond 100 m of the shore. The fit and the counts
apart are as in bake13. Two things are the orchestrator's (the section's last list). The rest of this section is the
earlier rounds', whose figures stand where this round does not replace them.

The review of aee8348's six additions are built (425c4ed). Sand is the shore only where it touches the water; a
trail's way is on the foreshore whole or not at all; a path on which half or more of the walking is on its way to a
stop or a place visitors go is a street's for its source and its counts; the paths' sentence says only that their
counts are kept apart as a test; the rate's sentence counts jobs, visits and arrivals; the rate is read a second way and
the five untested pieces are tested. Both cities are written again in `bake13-city` (Melbourne `v` 841dd670d5, Sydney
045d297668), proved by `write.prove`, the review's check and `validate.ts`. On the way somewhere leave 407 km of
Melbourne's paths and 424 km of Sydney's, among them the Opera House's concourse, Manly wharf's forecourt and Bradfield
Park's ramp; nine counts leave the paths' test for the fit, which holds 82 of 128 sites within ×2 in Melbourne and 80 of
114 in Sydney; the test keeps 22 counts and four, none sound. The line across Bennelong Point reads 56,227 by the links'
ends, ×1.55 the count. Four things are the orchestrator's (the section's last list). The rest of this section is the
earlier rounds', whose figures stand where this round does not replace them.

The five decisions on aee8348 are built (2199fb1). A trail beyond 25 m of the shore is the foreshore's only where
nothing built stands between it and the water; a count is apart only where more than half its links are paths; a form
with a scale at its bound is not written; within a shopping centre each building is a roof. Both cities are written
again in `bake13a-city` (Melbourne `v` 8cd5c584cf, Sydney 8af0ea7997), proved by `write.prove`, the review's check and
`validate.ts`. Circular Quay's three street counts and Elizabeth Street are back in Sydney's fit, which writes the walks
about a centre alone at 1.03, 78 of 112 sites within ×2 left out with their neighbours; Melbourne writes the centre at
2.72, 77 of 121. Riding is written as laid in both cities, its fits having stood at their bound. The paths lose 153 km
in Melbourne and 109 km in Sydney, and the four named foreshores keep most of theirs but not all, the cause measured
link by link. Highpoint is indoors again under its roofs, Chadstone and Eastland stay indoors, and Rouse Hill's Main
Street and QV's laneways are walked outdoors. Four things are the orchestrator's (the section's last list). The rest of
this section is the earlier rounds', whose figures stand where this round does not replace them.

The review of e749ea1 is done (e7717ad, 38696a9). A visit is laid once; a link is tied where the counts' share of its
correction is half or more; the paths take trails within 100 m of the shore and a street's footpath only on a drive
through parkland; every figure in a sentence is read back from the report, and the bake stops on a fault; the four
mutations each turn a test red; a shopping centre is one place only under one roof. Both cities are written again in
`bake12-city` (Melbourne `v` de30beae94, Sydney f582217eff), proved by `write.prove`, the review's check and
`validate.ts`. Laid once, the Opera House's forecourt falls from 88,204 a weekday to 56,489, and the line across
Bennelong Point at the Circular Quay East count from 62,324 to 40,513, against 36,212 counted; the NGV's footpath falls
from 32,767 to 6,719. Melbourne writes the walks about a centre at 2.76, 77 of 119 sites within ×2 left out with their
neighbours; Sydney now writes the walks between shops beside them, at their limit of four, 77 of 108. Walking's sentence
now gives the walks the model lays a person, 1.6 in Melbourne and seven for every ten in Sydney, where last round it
gave the scale. Five decisions are the orchestrator's (the section's last list), among them three of Sydney's street
counts at Circular Quay that the wider shore puts on the paths. The rest of this section is the earlier rounds', whose
figures stand where this round does not replace them.

The round on the words is done (793bf46): `how` is the sentence a visitor reads and nothing else, the record's terms are
`fit.<mode>.terms`, riding carries no `how` until its round, small numbers are words, and the paths' sentence says how
their figure is made. `movement.json` is written again in `bake11-city` (Melbourne `v` 7d3daa594c, Sydney 8aee41f352),
every tile the same to the byte as B10's. The rest of this section is decision 10's round, whose figures stand.

Decision 10 and the six mends are built, the third bakes are written again, and walking is handed over; riding starts
when walking's review is back. The fitted scale of the walks about a centre now reaches as far as the counts do: it
holds where the people present within 800 m are at or above the lower quartile of the fit's sites' (Melbourne 105,247,
Sydney 54,490), falls to one walk a person present, the stated assumption, at or below the least of them (14,069 and
17,084), and runs in a straight line against the logarithm of the people present between; the knots are read from the
fit's sites alone. Both cities now write the walks about a centre at one scale, the walks between shops folded in:
Melbourne at 2.61 (last round 2.71), Sydney at 1.05 (last round beside the walks between shops). The bakes are proved by
`write.prove` and by the review's check, and `validate.ts` passes both `movement.json` files and `parameters.json`.
Nothing was tuned after the test.

In Melbourne the walks about a centre's kilometres halve, from 156% of VISTA's walking to 80%, and walking stands at
×2.03 the survey's (last round ×2.78); its councils within 20% of the survey's kilometres rise from 1 of 31 to 4,
Greater Dandenong from ×5.09 to ×2.90, Hume from ×3.48 to ×2.00. The estimated links outside the City of Melbourne
called busy at their peak fall from 2,061 to 784 (the reviewer's 367 at a scale of one), and the 30 busiest suburban
links of last round's week from a median 14,122 a weekday to 8,617. Sydney, its scale near one, moves little: ×1.60 the
survey's, 14 councils of 33 within 20%, 2,210 busy links outside the City of Sydney (2,287). Casey's five counts, never
shown, go from a median ×1.56 the count to ×0.69, two within ×2 as before; the State's far counters are unchanged. The
streets' record, left out with their neighbours: Melbourne 82 of 123 within ×2 (67%), Sydney 78 of 111 (70%), each past
the flat guess (53, 44), the line on distance (70, 55) and the whole model at one level (68, 73); the sites are not last
round's, the paths' record by the link (mend 3) having moved 11 of Melbourne's and one of Sydney's apart. In logs the
line on distance still misses by less in both, and in Melbourne the flat guess too. The paths tested apart stay not
sound (6 of 27, 3 of 7). The counts cannot tell the walks about a centre from more walking near shops: the centre's
account of jobs and people set down is a way of laying walkers the counts support, not an established cause (the
reviewer's statement, below).

| The plan asks | Melbourne | Sydney |
|---|---|---|
| Both cities have a typical week | yes: 3,523,637 walking links in 198 classes (48 from the clustering, the rest counted sites' own), 1,533,141 riding links in 55 | yes: 2,020,874 walking links in 162 classes (48 from the clustering, 114 of counted sites' own), 977,090 riding in 24 |
| The ten busiest walking and riding links are places a resident would name | yes (below) | yes; the first is the Opera House's forecourt, by its visitors |
| Each council's walking trips within 20% of its survey total | the components laid from homes, held: 31 of 31 (×0.91 to ×1.08); with the walks from work, the visitors and the walks between shops at their origins: 30 of 31 (×0.94 to ×1.42); with the walks about a centre as well, counted where they start: none (×1.90 to ×10.4) | from homes: 33 of 33 (×0.90 to ×1.01); with the rest but the centre: 31 of 33 (×0.95 to ×1.53); with the centre: none (×1.71 to ×10.5) |
| The Harbour Bridge within ×2 | | walkway 6,330 an average day against the State's 3,562 (×1.78; the model alone 777, ×0.22); cycleway 4,076 against 1,464 (×2.78; the model alone ×2.92) |
| The table of the test in `movement.json` and here | `fit`, each site in the band the page looks its link up in, and below; walking's `how` the sentence a visitor reads, the record's terms in `terms`; the test apart in the paths' own source (`sources[].fit`) and the report (`modes.walk.apart`) | the same |
| Where the model is worst, on a map | each run draws them (`.geo/<city>/movement/model/worst-*.svg`) | the same |
| Only `w`, `r`, `meta.json`'s `v` and `movement` change | yes, by `write.prove` and again by the review's check | yes |

## `bake28-live`: `bake28`'s seed 1 on the live cities' base

Viveka said go live, and the live cities differ from `city16`'s base in more than the walking network: Sydney's bridge
buildings (b and m tiles), the routes on the bridges' decks (`shapes.json`) and the far buildings (l tiles), and
Melbourne's l tiles and `shapes.json`. So the orchestrator laid `city16`'s network into copies of the live pins (Sydney
f586bac4ce, Melbourne b83ba1c6b2), whose p tiles, `stations.json` and `corridors.json` are N's `city16` byte for byte:
`c16live/B-<city>` in the orchestrator's scratch, Melbourne 45da271ac2, Sydney 18b740e0e4. Cloned with `cp -cR` into
`.geo/<city>/movement/c16live-pristine` (0 files differing from the B-folder before and after) and again into
`.geo/<city>/movement/bake28-live`, the folder written.

`bake28-live` is step 3 again (`d47/live47.sh a`): seed 1, `--stage all`, without `--parameters`, from the cached loads,
in a clone of `d46`'s code copy (67544d4), with `parameters.json` as step 3 found it
(`parameters-<city>-bake28-city16-seed2-first.json`). The model keys the seed pair by the city's version (`meta.json`'s
v) as well as the network (`figure_bake`), and a write needs the pulls' pair on that key, so on the new base the run
would stop for want of a pair. On the orchestrator's choice, the pair's city is relabelled in that scratch copy alone
(`d47/py/relabel47.py`), and the repository's `parameters.json` is unchanged:

| City | From | To | Keys |
|---|---|---|---|
| Melbourne | 3a97f8e353 | 45da271ac2 | `model.sentenceFigure.melbourne.seeds.{1,2}.city`, `model.pullUnder.melbourne.seeds.{1,2}.city` |
| Sydney | 5a704689a1 | 18b740e0e4 | `model.sentenceFigure.sydney.seeds.{1,2}.city`, `model.pullUnder.sydney.seeds.{1,2}.city` |

Each run read the network its loads are cached under (adc4923379, b4db286ab4), and its page took the pair's means, as
step 3's did. Written versions: Melbourne 4c0c5a2616, Sydney 66bff25d64. Both pass the review's check (`check_write.py`
against `c16live-pristine` with the run's report: all checks pass). Against `bake28-city16`, p/, `movement.json` and
`movement.json.gz` are identical; what differs is the live base's: Melbourne 124 l tiles, `shapes.json` and `meta.json`
(each with its .gz); Sydney 178 l tiles, 3 b and 3 m tiles, `shapes.json` and `meta.json` (each with its .gz).

## `bake28-city16`: round twenty-one on N's sixteenth network, the last round before the sheets

The orchestrator's freeze (plan 6071a05): no new code, doors priced by the straight line, corridors open at every hour.
Written from a git archive of 67544d4 (round twenty-one; the branch's head, 83cd007, adds only `bake27`'s note) on
`city16-pristine` (N's `city16`, hand-over dd2ea45, baked from 6ab09fa, cloned with `cp -cR`: Melbourne 3a97f8e353,
network adc4923379; Sydney 5a704689a1, network b4db286ab4) by the four-step chain (`d46/chain46.sh`): seed 1 with
`--stage fit --parameters` (`bake28-city16-fit`), seed 2 with `--parameters` (`bake28-city16-seed2-first`), seed 1
(`bake28-city16`) and seed 2 (`bake28-city16-seed2`) again from their cached loads, both seeds afresh, the code copy's
`parameters.json` the branch's at the start. No run stopped and no write failed the check, so no code changed.

What `city16` changes, against `city14` (`net46.py`, which takes in `city15`'s storey rule too): Melbourne 1,926 links
(32.4 km) only in `city14` and 5,921 (110.2 km) only in `city16`, in 330 tiles; Sydney 1,321 (17.4 km) and 6,113
(66.6 km), in 289 tiles. Most are N's corridors, lifts and platform walkways, walked as paths; `corridors.json` names
each corridor's place (Melbourne 247 places, 99 of them shopping centres; Sydney 195, 40). `stations.json` gives each
door's walked metres beside its straight line, which the model does not read, and an entrance replaces the station's own
point at 188 entries in Melbourne and 116 in Sydney (N's PLACE_NOT_ENTRANCE).

**1. The commit, the versions and the parameters.** 67544d4. Written versions: Melbourne 36ac523336 (seed 1) and
8be9d8ee47 (seed 2, both its writes); Sydney 7946b4262e and 5fa553e171. The code copy's `parameters.json` at the end has
sha256 8a1b5c4c…52b8; the whole file is in the notes folder (`model-M-parameters-bake28.json`), and the branch's is
still `bake26`'s with round twenty-one's source strings. The pair each city's words rest on is matched by the code's
content, sha256:ab09c084e09c in both, the inputs', sha256:88742e82a66b (Melbourne) and sha256:93e7ccc46d42 (Sydney),
and the files of `.geo` read, sha256:7b2d7ecdc558 and sha256:ef587d17eccd. The walks to trains keep `bake26`'s decays,
2.378/km and 1.861/km.

**2. The figures, on the two seeds' means.**

| | Melbourne | Sydney |
|---|---|---|
| Walks a person, seeds 1 and 2; their mean | 1.607, 1.598; 1.6025 | 0.787, 0.796; 0.7915 |
| The figure the sentence writes | 1.6, kept | 0.8, kept |
| The clause's scale, seeds 1 and 2; their mean | 2.8057, 2.7904; 2.798: "it lays fewer where fewer are about" | 1.1993, 1.2145; 1.2069: no clause |
| The laid median, seeds 1 and 2; their mean | 0.464, 0.457; 0.4605 | 0.697, 0.689; 0.693 |
| The kilometres to the survey's, seeds 1 and 2; their mean | 2.052, 2.054; 2.053: "2.1 times" | 1.611, 1.612; 1.6115: "1.6 times" |
| `bake26`'s mean figure; scale; kilometres | 1.5365; 2.6824; 2.035 and 2.038, "twice" | 0.788; 1.2014; 1.615 and 1.612, "1.6 times" |

Melbourne's kilometres cross 2.05 on both seeds, so its last sentence reads "2.1 times" where `bake26`'s read "twice".
Melbourne's centre's scale and its figure each rise 4%; Sydney's each rise under 1%.

**3. The counted sites' fit against `bake26`** (seed against seed: `bake26` seeds 1 and 2, then `bake28` seeds 1 and 2).

| | Melbourne | Sydney |
|---|---|---|
| Walking, left out: within ×2 (×3) | 85 (104), 86 (104) → 87 (104), 91 (105) of 121 | 83 (101), 83 (101) of 115 → 82 (101) of 114, 83 (101) of 115 |
| median; rms log | 0.921, 0.935 → 0.951, 0.958; 0.9749, 0.9800 → 0.9638, 0.9669 | 1.127, 1.121 → 1.121, 1.123; 0.8802, 0.8978 → 0.8742, 0.8998 |
| Every walking site the fit was not shown: within ×2 (×3) | 99 (121), 99 (121) → 101 (122), 104 (123) of 154 | 86 (106), 86 (106) → 85 (106) of 123, 86 (106) of 124 |
| rms log | 1.4674, 1.4724 → 1.4595, 1.4662 | 0.9901, 1.0016 → 0.9855, 1.0031 |
| Riding, left out: within ×2 (×3) | 19 (27), 17 (27) of 50, the same | 67 (86), 68 (85) of 110, the same |
| Every riding site the fit was not shown: within ×2 (×3) | 71 (90), 69 (90) of 139, the same | 76 (101) of 145, the same |
| Walking sites moving: none, under 1%, 1–5%, more | 19, 31, 76, 53 of 179 | 4, 69, 49, 5 of 127 |
| Riding sites moving: none, under 1%, 1–5%, more | 106, 20, 0, 0 of 126 | 102, 34, 5, 1 of 142 |

All but four of Melbourne's moving walking sites, which move by the scales alone, and all of Sydney's move by the
loads at them, each within 2 km of a link `city16` changed. In Melbourne the largest moves are in the centre: Swanston
St, path, RHS (counted 17,437) from 5,824 to 10,208 on seed 1, Town Hall (West) (35,699) from 21,946 to 29,132, the
Arts Centre's path (2,041) from 948 to 2,274, and Southern Cross's Bourke Street entrance, north (11,795) from 8,582 to
3,755. In Sydney, George Street between Market and Park Streets (59,966) falls from 40,339 to 35,758, its walks to
trains and about the centre 1,903 and 1,807 fewer at scale one, and George Street between King and Market (56,796) and
Pitt Street Mall (50,835) fall 7% and 6%. The riding site that moves most is Pyrmont Bridge Road at Harris Street (596),
from 43 to 51. One site changes its set on one seed (item 6 below). Every counted site's class of its own
(Melbourne 183, Sydney 114) takes on `bake28`'s loads the base, word and class it takes on `bake26`'s, on both seeds
(`classes46.py`).

**4. The check.** All six writes pass the review's check (`check_write.py`: all checks pass) and `validate.ts` finds a
good movement file in each and a good parameters file in each of the eight copies the chain kept and in the code copy's.
`bake28-city16-fit` differs from `city16-pristine` in no file, and `city16-pristine` from N's `city16` in no file after
the chain, in either city (`d46/proof46.sh`, `proof46-*.out`).

**5. The stations** (`door46.py`). No station's riders move: every station's walks to and from trains are `bake26`'s
within 0.1% on both seeds (216 in Melbourne, 253 in Sydney). The doors' walks move: 214,148 of Melbourne's 1,163,489
walks a weekday change door (18.4%), at 122 stations, and 171,146 of Sydney's 2,238,743 (7.6%), at 100. Where most do:

| City | Station | Walks a weekday | Changing door | Doors | Cause |
|---|---|---:|---:|---|---|
| Melbourne | Parliament | 49,414 | 19,542 (40%) | 6 → 5 | `city16`'s list: n543609278 leaves, n1681676725 joins; 0.94 km of corridors within 400 m |
| Melbourne | Box Hill | 17,232 | 17,232 (100%) | 3 → 1 | `bake26` fell back to three nodes, its one door on a fragment; `city16` lists one door, n679966167, reached by Box Hill Central's corridors |
| Melbourne | Tarneit | 11,450 | 11,075 (97%) | 2, the same | 1.79 km of walking links `city16` adds within 400 m (shared 56, mall 45, path 39); not traced further |
| Melbourne | Glenferrie | 14,146 | 7,186 (51%) | 2 → 2 | `city16`'s list: one door for another |
| Melbourne | Dandenong | 12,614 | 4,760 (38%) | 3 → 3 | `city16`'s list: one door for another |
| Melbourne | Melbourne Central | 74,982 | 3,414 (5%) | 7, the same | the station's and the centre's corridors, 3.61 km within 400 m |
| Sydney | Burwood | 32,942 | 32,942 (100%) | 1 → 2 | `city16`'s list: the station's point gives way to two entrances |
| Sydney | Sutherland | 11,313 | 9,620 (85%) | 2 → 3 | `city16`'s list |
| Sydney | Fairfield | 9,739 | 9,739 (100%) | 2 → 3 | `city16`'s list |
| Sydney | Penrith | 13,058 | 8,361 (64%) | 3 → 2 | PLACE_NOT_ENTRANCE (N names it); Westfield Penrith's corridors, 1.10 km within 400 m |
| Sydney | Hurstville | 36,166 | 5,988 (17%) | 3 → 5 | two doors rejoin the main piece by the station's corridors (N) |
| Sydney | Newtown | 20,709 | 5,305 (26%) | 2 → 2 | `city16`'s list: one door for another |

The median walk to or from a train is 584 m in Melbourne (590 m on `bake26`) and 597 m in Sydney (598.5 m). A door on
a fragment remains at Banksia alone (N's one door with no walk); Box Hill's one and Hurstville's two are reached.

**6. Walking inside shopping centres** (`corridors46.py`, from the written tiles alone). The links `corridors.json`
places in a centre, each in a walking class (utility, commute, a few recreation): their people a weekday times their
length, the two seeds' mean; at 9 pm, times their class's weekday rate as the page reads it:

| | Melbourne | Sydney |
|---|---|---|
| Corridor links in shopping centres | 939, 37.5 km, in 99 centres | 332, 11.0 km, in 40 centres |
| Walking a weekday | 15,478 people-km (0.30% of the city's 5.22 million) | 5,197 people-km (0.07% of 6.98 million) |
| At 9 pm | 478 people-km an hour | 158 people-km an hour |
| The busiest centre: a weekday; at 9 pm | Melbourne Central: 3,644; 113 | Macquarie Centre: 1,049; 33 |

`corridors.json` gives opening hours for 15 of Melbourne's 99 centres and 16 of Sydney's 40. Corridors of every kind
carry Melbourne 31,973 people-km a weekday and 982 an hour at 9 pm, Sydney 13,874 and 420.

**7. The tests**, from a git archive of 83cd007 (`d42/suite.sh`, `d46/tests46.sh`): the model's 343 pass; the bake's
187 pass, 1 skipped; the page's 412 pass, 104 skipped, in 27 files (2 skipped); `tsc` is clean.

The chain's times were not measured alone (N's rebake and the tests ran beside it): Melbourne's steps 3,186 s (33 GB at
the peak), 3,910 s (31 GB), 370 s and 369 s; Sydney's 1,668 s (22 GB), 1,656 s (21 GB), 188 s and 192 s.

**For the after-launch list.**

1. The written version leaves out `corridors.json`. `write.version` hashes the tiles, `trees.json` and `stations.json`;
   N's `codec.py` adds `corridors.json` from 419c63d, and so do N's versions of `city16` (Melbourne's pristine hashes to
   4408df3746 by the model's rule against 3a97f8e353 in its meta). A change to `corridors.json` alone leaves a written
   version as it was. `check_write.py` hashes as the model does, so it passes.
2. Centres shut at night (deferred). Section 6's figures at 9 pm are what that rule would act on, in part: Melbourne
   Central closes at 9 pm on Thursdays and Fridays, 7 pm otherwise.
3. Doors priced by walked metres (deferred). `stations.json` gives them beside the straight line.
4. Box Hill's walks to trains all take one door, the only one `city16` lists for it.
5. Tarneit's doors are the same and 97% of its walks change door; the cause is not traced.
6. One Sydney site's set turns on the seed. Hyde Park, near Park and Elizabeth Streets (counted 3,784), has more than
   half its link walked for its own sake on seed 1 (`onPaths` 1.0) and less on seed 2 (0.0), so seed 1 tests it apart
   and seed 2 left out. Neither set enters the fit; the tallies above differ by that site.
7. Melbourne's centre: Swanston Street, the Arts Centre, Southern Cross and Town Hall move by 30% to 140% (section 3),
   and the centre's scale rises 4%, near the corridors and walkways `city15` and `city16` add at Melbourne Central,
   Southern Cross and Flinders Street; not traced site by site.

## `bake27-city15`: round twenty-one on N's fifteenth network, superseded

`bake28` supersedes it and it will not be reviewed (the orchestrator, plan 6071a05), so its final figures alone. Written
from a git archive of 67544d4 on `city15-pristine` (N's `city15` cloned with `cp -cR`, 0 files differing; network
Melbourne 3964bacf6e, Sydney 5c2c934ff1) by the four-step chain (`d45/chain45.sh`, `d42/chain42.sh` writing under
`d45`), both seeds afresh, `parameters.json` the branch's at the start. Every write passes the review's check
(`check_write.py`: all checks pass, six writes), and `validate.ts` passes each `movement.json` and each
`parameters.json`. Written versions: Melbourne b1d77ea46a (seed 1) and 104aae14b8 (seed 2, both its writes),
Sydney dbd47c3366 and 2186bcd4cf; the code copy's `parameters.json` at the end has sha256 57bc3515…9810.

| | Melbourne | Sydney |
|---|---|---|
| Walks a person, seeds 1 and 2; their mean | 1.535, 1.539; 1.537 | 0.794, 0.782; 0.788 |
| The figure the sentence writes | 1.6, kept | 0.8, kept |
| The clause's scale, the seeds' mean | 2.6834: "it lays fewer where fewer are about" | 1.201: no clause |
| The laid median, the seeds' mean | 0.451 | 0.699 |
| The kilometres to the survey's, the seeds' mean | 2.0365: "twice" | 1.613: "1.6 times" |

Against `bake26` in Melbourne, no station's walks or doors move, no riding site moves, and no walking site moves by more
than 1.1% (Lonsdale St (South), 102 m from a join the storey rule laid again at Melbourne Central); every counted class
is the one 67544d4 gives on `bake26`'s loads. The model, bake and page tests pass from an archive of 67544d4: 343, 187
(1 skipped) and 412 (104 skipped), with `tsc` clean.

## Round twenty-one: `bake26`'s figure kept, the pair's median and kilometres, a counted class's base from its counts

The orchestrator's round twenty-one (11 December 2026, after the review of round twenty and `bake26`, plan 2fc37f2:
the review's findings 6 and 7, with its decisions on the kilometres and the weather word the same day), on the branch
from d554345. Nothing is baked: item 3's measure runs the week from `bake26`'s cached loads and stops before anything is
written. Each change came with its tests, which failed on the commit before it (`d42/red21-*.out`).

**1. `bake26`'s `parameters.json` (d0580ad).** The code copy's file after `bake26`'s chain, so that Sydney's kept figure
is 0.8 (the orchestrator's decision, plan 45b5b76): seed 2's but for `pullUnder`'s `written`, [1, 2] in each city, since
seed 1's write closed the pair. Sydney's 0.8 stands on its seeds' 0.794 and 0.782 (mean 0.788), Melbourne's 1.6 on 1.534
and 1.539; each seed's centre scale is beside its figure. The tests that read the branch's figures now read `bake26`'s.

**2. "More" or "fewer" from the pair (f808f54).** Each seed records its laid form's median ratio at the sites left out
beside its figure and centre scale (`laidMedian`, to three places, as the fit gives it), and the sentence judges "more"
or "fewer" people on foot than the survey on the mean of the first two seeds' (`surveyMedian` in the report, beside
`surveyMedianFrom`), as the figure and the clause are. With one seed, or one recorded without it, the run's own decides:
`bake26`'s seeds were recorded before the median was, so the next bake's pair is the first to have it. On `bake26`
Sydney's seeds found 0.702 and 0.696, Melbourne's 0.45 and 0.452, far from the turn at 1. `FIGURE_SRC` now says what
the seeds hold.

**2, continued: the kilometres from the pair (3a0164d), and the chain's fourth step.** The ratio of the model's walking
kilometres to the survey's is made at the write, after both fits, so the second seed's first write cannot have the first
seed's. Each write now records its own ratio, to three places, on its seed's record of the bake beside its figure
(`kmRatio`, `params.record_km`, only where that record is on the same key), and takes the mean of its own and the other
seed's where that is recorded (`model.km_pair`: the report's `km.sentenceRatio`, beside `sentenceRatioFrom`), else its
own; the words and their check read it (`km_ratio`). On `bake26` Melbourne's seeds found 2.035 and 2.038 ("twice"; the
words turn at 2.05) and Sydney's 1.615 and 1.612 ("1.6 times"), so the mean says what each said; two seeds astride a
turn would now say the same.

On the orchestrator's decision (a), a bake's chain now has four steps a city, and `d42/chain42.sh CODE BAKE PRISTINE
"CITY ..."` runs them in this order, each into a fresh `cp -cR` clone of the city folder:

1. seed 1 `--stage fit --parameters` (BAKE-fit): fits, and records seed 1's figure, scale, median and pulls;
2. seed 2 `--stage all --parameters` (BAKE-seed2-first): judges the kept figure and writes; its page takes its own
   kilometres, and records them;
3. seed 1 `--stage all` without `--parameters` (BAKE), from its cached loads: its page takes the pair's kilometres, and
   records its own;
4. seed 2 `--stage all` without `--parameters` (BAKE-seed2), from its cached loads: its page takes the pair's
   kilometres. This step is new; step 2's page is superseded by it.

Pages 3 and 4 are the pair, identical in their words. Step 4 runs as step 3 does (on `bake26`, seed 1 from its cached
loads took 355 s in Melbourne and 191 s in Sydney). The run names step 4 where it refuses seed 1 with `--parameters`
past the fit.

The councils stay each seed's own. They are the councils of the fit's sites that the scale is fitted to (`fit_councils`
over `fit.in_scale`: the sites in the fit, less those where the whole model at scale one lays under a fiftieth of the
count, `fitNextToNothing`). The fiftieth is judged on each seed's own loads, so a site near it may be in the fit on one
seed and out on the other; a council whose every fit site is such a site would be named on one page and not the other.
On `bake26` both seeds' fits hold the same councils: in Sydney the City of Sydney (109 sites), Inner West (4) and
Woollahra (1), so that Woollahra's one site, or Inner West's four together, falling under the fiftieth on one seed would
turn "two other councils" into "one other council" on that page; in Melbourne the City of Melbourne alone (120 sites).

**3. A counted class's base (dfcb2b9).** A walking or riding class's `weather` is the row of the weather multipliers it
takes (`commute`, `utility` or `recreation`; `parameters.json`'s `weather`), and the browser draws by it
(`web/src/engine/people-plan.ts`): the people on the class's links in rain take the row's multiplier (recreation 0.87,
0.58 and 0.41 from 0.1, 0.5 and 2 mm an hour, commute and utility 0.93, 0.77 and 0.65), and its runners' share is the
row's (commute 0.03, utility 0.02, recreation 0.12). A class kept from the named bake (`week.KEPT`) keeps its word on
every seed. A class of its own for a counted site took its weather, tidal, daylight, children and scooter from its first
link's class on the seed's week, so four of Melbourne's classes and six of Sydney's differed in their word between
`bake26`'s two seeds (`d42/weather42.out`).

On the orchestrator's decision, the base is now the kept class of the mode nearest the site's counted hours, compared
on those hours alone (`observed.counted_distance`, `nearest_class`): on each kind of day with two or more hours
counted, the class's shares of those hours against the count's, weighed four times as the clustering weighs shares;
and on each weekend day counted beside the weekday, the class's weekend over its weekday (its level times its shares of
the hours counted) against the count's, as half the log, as the clustering weighs levels. The lower index wins a tie.
It reads the counts and the kept classes alone, so every seed gives a site the same base, in both cities. A test runs
`observe` on two seeds whose weeks put the site's first link in different kept classes and finds the same base; the
report names each class's base, the site it was found for and how (`observedCheck.ownBases`).

The distance needs two hours counted on one kind of day, or a weekend day beside the weekday, and a count above nought.
On `bake26` no waiting site lacks them: each of Melbourne's 210 counted every hour of every kind of day, and each of
Sydney's 114 counted 18 hours of each (the survey's 111) or all 24 (the three hourly counters). For a site that did
lack them I would use, and the code now uses, the kept class nearest most often among the counted sites of its mode
and source, the lower index on a tie, else the mode's first: it too reads only the counts and the kept classes.

**Measured on `bake26`** (`d42/measure42.sh`, `d42/py/base42.py`, read by `base42report.py` and `base42table.py`): the
week from `bake26`'s cached loads, in a measure root of its own (a git archive of dfcb2b9, its `.geo` set up as
`bake26`'s code copy was, the model folder cloned from it), with the code digest set to `bake26`'s so that the run takes
`bake26`'s pair, stopped at `place_own` before anything is written; 184 s a seed in Sydney, 345 s in Melbourne. The
base each class took on `bake26`'s seed 1 page is the kept class whose tidal, daylight, weather, children and scooter
it carries, one for every class; the measure's old rule gives the same base wherever a site's name tells its class
(173 of Melbourne's 183 classes, all 114 of Sydney's), so the measure is `bake26`'s seed 1.

- **Sydney:** 75 of 114 classes of their own take another base, and 51 another word: utility to commute 35, commute
  to utility 14, recreation to commute 2. On both seeds each of the 114 sites takes the same base (by the old rule,
  98 did), and so each class the same word.
- **Melbourne:** 131 of 183 (152 walking, 31 riding) take another base, and 51 another word: utility to commute 29,
  commute to utility 10, recreation to utility 7, recreation to commute 3, commute to recreation 2; seven of the 51 are
  riding classes. On both seeds each of the 210 waiting sites takes the same base (by the old rule, 186 did), and each
  of the 183 classes the same word.

What a visitor's browser then reads, by the word: walking's commute and utility take the same rain multipliers (0.93,
0.77, 0.65), so the 85 walking classes moving between them change only the runners' share (61 from 0.02 to 0.03, 24 from
0.03 to 0.02); the nine leaving recreation take 0.93, 0.77 and 0.65 for 0.87, 0.58 and 0.41, and 0.03 or 0.02 runners
for 0.12; the one entering it the reverse. Riding's rain is the same in every row (0.79 light, 0.54 heavy); its word
changes its wind (commute and utility 0.79 to 0.89, recreation 0.71 to 0.84) and holiday multipliers (commute 0.25,
recreation 1.37). Every class that takes another base takes that base's tidal, daylight and children (walking) or
scooter (riding), whether its word changes or not. These are the nearest class's words; the amendment below gives a site
in a park recreation's.

These are far more than the ten classes whose word differed between the seeds: the old rule's base was the class the
model's week put the first link in, and the new one is the class the counts look like, which in Sydney is decided mostly
by the weekend (its commute and utility classes differ chiefly in their weekend levels: `walk.commute.08`, a
commute-shaped weekday with a weekend level near one, is now the base of 31 Sydney sites).

**3, amended (ef5702a): a counted site in a park takes recreation's weather row.** The orchestrator's amendment (plan
8ff0846): the nearest class gave Royal Park East and West, the Legacy Garden of Appreciation and Rozelle Bay's path at
Jubilee Park commute or utility, and their runners fell from 0.12 to 0.02; runners come early and after work, as
commuters do, so the week's shape cannot tell a park's path from a street. A waiting site with half or more of its links
(`PARK_SHARE`) in a park takes recreation's weather row, its rain multipliers and runners; every other site takes the
nearest class's word; every site keeps the nearest class's tidal, daylight, children and scooter.

A link is in a park by the park rule of the paths walked for their own sake (`leisure.py`, rule 1;
`model.sites_in_parks`), which the bake already carries: N's areas in `layers.pkl` of class `park` (OpenStreetMap's
leisure=park, garden and dog_park, landuse=recreation_ground and village_green), `reserve` (leisure=nature_reserve) and
`beach` (natural=beach, sand and shingle). A link is the park's when it is a way of its own that walking may use (a
path, shared path, cycleway, track, steps or mall) whose middle lies in such an area, or a street's footpath along a
drive through ten hectares of parkland or more; a street along a park's edge or through a small park is a street (the
review of e749ea1). Beaches come with the rule; no counted site is in a park by a beach alone. The rule reads the
network and the layers, never a seed's loads, so it is seed-free; nothing was asked of N or written into the tiles. The
report gives each class's park and word (`observedCheck.ownBases`) and lists a site in a park that a kept class holds,
which keeps that class's word (`observedCheck.parksKept`): Melbourne's "Birrarung Marr East - Batman Ave Bridge Entry"
(one of two sites of that name), in `walk.recreation.03` already. A test runs the rule on two seeds.

Measured on `bake26`'s loads as before (`d42/measure43.sh`, `d42/py/base43.py`, read by `base43report.py`, at ef5702a;
190 s a seed in Sydney, 375 s in Melbourne): 33 of Melbourne's 217 counted sites with hours are in a park (32 waiting)
and 5 of Sydney's 114. On both seeds every counted site is in a park or not alike (217 in Melbourne, 114 in Sydney),
every waiting site takes the same word (210, 114), and every class of its own the same base, word and park (183, 114).

Two cases the rule did not settle, which the orchestrator decided (plan f1841c9), since riding's holiday multipliers
make them matter (a commute class 0.25 on a public holiday, a recreation class 1.37):

- **A group joining a park and a street.** Melbourne's classes are used up, so sites whose counts are alike share a
  class, which takes its first waiting member's base and word. Two groups joined a riding site in a park with one that
  was not: Royal Park's three count lines with one of Exhibition Street's two sites of three count lines (the one on two
  cycleways), and Princes Walk's path with Yarra Promenade West's; the first member was the park's, so the street's site
  took recreation. Decided: a counted site in a park never shares a class with one that is not.
- **A riding site on a drive through a park.** Boathouse Drive's two riding sites lie on the drive's carriageway in
  Alexandra Gardens, links that only riding uses, which the rule never took; the one with two count lines left
  recreation for commute. Decided: a riding site on a drive through ten hectares of parkland or more is in a park, by
  walking's drive test applied to the riding link on the carriageway.

**3, decided (0b5a81e, a3574d6).** `groups_of` joins the closest pairs of one mode and one kind, in a park or not
(0b5a81e). `leisure.ride_drives` applies the drive test to the riding links on the carriageway, a street or a lane not
in a tunnel: the link's middle and both ends in one parkland of ten hectares or more (the parks with the gaps between
them closed), and the nearest carriageway within 25 m of its middle in that parkland too; `model.sites_in_parks` adds
those links for riding, from the bake's layers through `leisure.drives`, cached (a3574d6). Walking's drive test moved
into `leisure.on_drives` and `leisure.parklands`, which both modes use; walking's park mask is the same link for link as
5f7fb01's code gives and as `bake26`'s cache holds, 101,307 links in Melbourne and 62,779 in Sydney (`d44/drives44.out`,
`d44/py/drives44.py`). 10,179 riding links (467 km) lie on such drives in Melbourne, through Royal Park, Albert Park,
the Dandenong Ranges and others, and 7,211 (417 km) in Sydney, through Lane Cove National Park, Callan Park, Centennial
Park and others; they count only where a counted site lies, at Boathouse Drive's two sites; Sydney's counts are of
people on foot alone.

Measured on `bake26`'s loads as before (`d44/measure44.sh`, `d44/py/base44.py`, read by `d44/py/base44report.py`, at
a3574d6, against the records of 5f7fb01; 380 and 346 s a seed in Melbourne, 196 and 180 s in Sydney, with other work
running). The classes hold every site: Melbourne's 210 waiting sites take its 183 classes of their own, the room, and
none is tied, as at 5f7fb01; Sydney's 114 take 114, as before. The two groups split, and two other pairs join instead,
each the next closest whose class holds both. Against 5f7fb01 the decisions change the class of 8 of Melbourne's riding
sites and the word of 3, alike on both seeds, and nothing in Sydney; every one of the 8 takes its other fields from
`ride.commute.05`, before and now. Boathouse Drive's site of three count lines comes into the park with recreation
already its word. On both seeds every site takes the same park, word, base and class (210 in Melbourne, 114 in Sydney).

| site (Melbourne, riding) | in a park | 5f7fb01: word, shared with | now: word, shared with |
|---|---|---|---|
| Boathouse Dr, 2 count lines (road, path) | yes, by the drive (was no) | commute, alone | recreation, alone |
| Royal Park, 3 count lines (path, path, path) | yes | recreation, with Exhibition St (cycleways) | recreation, alone |
| Exhibition St, 3 count lines (cycle lane, road, cycle lane), on two cycleways | no | recreation, with Royal Park | commute, alone |
| Princes Walk, path | yes | recreation, with Yarra Promenade West | recreation, alone |
| Yarra Promenade West, Path | no | recreation, with Princes Walk | commute, with Southbank Promenade |
| Southbank Promenade | no | commute, alone | commute, with Yarra Promenade West |
| Exhibition St, 3 count lines (cycle lane, road, cycle lane), on two lanes | no | commute, alone | commute, with Rathdowne St |
| Rathdowne St, 6 count lines (path, cycle lane, road, road, cycle lane, path) | no | commute, alone | commute, with Exhibition St (lanes) |

For the three whose word changes the browser reads riding's rows: Boathouse Drive's two count lines take recreation's
wind (0.71, 0.84 for 0.79, 0.89) and holidays (1.37 for 0.25), and Exhibition Street's site on the cycleways and Yarra
Promenade West take commute's in turn; riding's rain multipliers are the same in every row, and runners are walking's
alone.

Every counted site the park rule touches as decided (a3574d6; `d44/base44-parks.md`), with the park its links lie in
(the area's name in N's layers; "park" where the area has none), its share of links in a park, the nearest class and its
word, the word it now takes, and its word on `bake26`'s seed 1:

*Melbourne* (34 sites; the nearest class is not recreation at 27)

| site | mode | park | share of links | nearest class (word) | word now | bake26 seed 1 |
|---|---|---|---|---|---|---|
| Boathouse Dr, 2 count lines (road, path) | ride | Alexandra Gardens | 1.00 | ride.commute.05 (commute) | recreation | recreation |
| Boathouse Dr, 3 count lines (road, path, road) | ride | Alexandra Gardens | 1.00 | ride.recreation.16 (recreation) | recreation | recreation |
| ICR Trail, 4 count lines (path, path, path, path) | ride | Princes Park | 0.50 | ride.commute.05 (commute) | recreation | commute |
| Princes Walk, path | ride | Birrarung Marr | 1.00 | ride.commute.05 (commute) | recreation | commute |
| Royal Park, 3 count lines (path, path, path) | ride | Royal Park | 1.00 | ride.commute.05 (commute) | recreation | commute |
| Birrarung Marr - COM - Pole 1109 | walk | Birrarung Marr | 1.00 | walk.commute.16 (commute) | recreation | utility |
| Birrarung Marr East - Batman Ave Bridge Entry | walk | Birrarung Marr | 1.00 | walk.utility.25 (utility) | recreation | utility |
| Boathouse Dr, path | walk | Alexandra Gardens | 1.00 | walk.recreation.48 (recreation) | recreation | commute |
| Boathouse Dr, path | walk | Alexandra Gardens | 1.00 | walk.utility.09 (utility) | recreation | recreation |
| COM Pole 1120 - Towards the City, Near Federation Square Bridge | walk | Birrarung Marr | 1.00 | walk.utility.25 (utility) | recreation | utility |
| COM Pole 2837 - Boyd Park | walk | Boyd Community Park | 1.00 | walk.utility.25 (utility) | recreation | utility |
| Docklands, path | walk | Docklands Park | 1.00 | walk.commute.34 (commute) | recreation | utility |
| Garden Courtyard, path, LHS | walk | park | 1.00 | walk.utility.12 (utility) | recreation | utility |
| Garden Courtyard, path, north | walk | park | 1.00 | walk.utility.14 (utility) | recreation | utility |
| Garden Courtyard, path, northwest | walk | park | 1.00 | walk.utility.12 (utility) | recreation | utility |
| ICR Trail, path, north, arm | walk | Princes Park | 1.00 | walk.recreation.03 (recreation) | recreation | recreation |
| ICR Trail, path, south, arm | walk | Princes Park | 1.00 | walk.recreation.03 (recreation) | recreation | recreation |
| Legacy Garden Of Aprecciation, path, LHS | walk | park | 1.00 | walk.utility.12 (utility) | recreation | utility |
| Legacy Garden Of Aprecciation, path, RHS | walk | park | 1.00 | walk.utility.02 (utility) | recreation | utility |
| Legacy Garden Of Aprecciation, path, northeast | walk | park | 1.00 | walk.utility.02 (utility) | recreation | recreation |
| Legacy Garden Of Aprecciation, path, northwest | walk | park | 1.00 | walk.utility.02 (utility) | recreation | recreation |
| Man With The Donkey, path, entrance | walk | park | 1.00 | walk.utility.14 (utility) | recreation | utility |
| Man With The Donkey, path, north | walk | park | 1.00 | walk.utility.09 (utility) | recreation | utility |
| Princes Walk, path | walk | Birrarung Marr | 1.00 | walk.utility.40 (utility) | recreation | utility |
| Royal Parade, path, LHS | walk | Princes Park | 1.00 | walk.recreation.03 (recreation) | recreation | recreation |
| Royal Parade, path, RHS | walk | Princes Park | 1.00 | walk.recreation.03 (recreation) | recreation | recreation |
| Royal Park, East | walk | Royal Park | 1.00 | walk.utility.02 (utility) | recreation | recreation |
| Royal Park, West | walk | Royal Park | 1.00 | walk.utility.09 (utility) | recreation | recreation |
| Royal Park, path, 1 | walk | Royal Park | 1.00 | walk.commute.32 (commute) | recreation | commute |
| Royal Park, path, 2and4 | walk | Royal Park | 1.00 | walk.commute.33 (commute) | recreation | commute |
| Royal Park, path, 3 | walk | Royal Park | 1.00 | walk.recreation.42 (recreation) | recreation | recreation |
| Shrine Of Remembrance, path, LHS | walk | park | 1.00 | walk.utility.02 (utility) | recreation | recreation |
| Shrine Of Remembrance, path, south | walk | park | 1.00 | walk.utility.14 (utility) | recreation | utility |
| Shrine Of Remembrance, path, southwest | walk | park | 1.00 | walk.utility.09 (utility) | recreation | recreation |

*Sydney* (5 sites; the nearest class is not recreation at 4)

| site | mode | park | share of links | nearest class (word) | word now | bake26 seed 1 |
|---|---|---|---|---|---|---|
| Glebe Foreshore Walk, East side, opposite Griffith Place | walk | Blackwattle Bay Park | 1.00 | walk.commute.32 (commute) | recreation | utility |
| Hyde Park, Near corner of Park Street and Elizabeth Street | walk | Hyde Park | 1.00 | walk.utility.25 (utility) | recreation | utility |
| Prince Alfred Park, Along main pedestrian path by tennis courts | walk | Prince Alfred Park | 1.00 | walk.commute.29 (commute) | recreation | commute |
| Rozelle Bay, Walking path at Jubilee Park | walk | Bicentennial Park | 1.00 | walk.commute.16 (commute) | recreation | recreation |
| Sydney Park, Sydney Park | walk | Sydney Park | 1.00 | walk.recreation.12 (recreation) | recreation | recreation |

Every waiting site that leaves recreation, its word on `bake26`'s seed 1, without being in a park:

*Melbourne* (5)

| site | mode | bake26 seed 1 base (word) | nearest class (word) | word now | links in a park area |
|---|---|---|---|---|---|
| Macaulay St, 2 count lines (cycle lane, road) | ride | ride.recreation.10 (recreation) | ride.commute.05 (commute) | commute | 0 of 2: – |
| Spencer St, 2 count lines (road, road) | ride | ride.recreation.16 (recreation) | ride.commute.08 (commute) | commute | 0 of 2: – |
| Swanston St, 2 count lines (road, cycle lane) | ride | ride.recreation.22 (recreation) | ride.commute.05 (commute) | commute | 0 of 2: – |
| QVM-Franklin St (North) | walk | walk.recreation.48 (recreation) | walk.utility.40 (utility) | utility | 0 of 1: – |
| Swanston St, crossing, bot | walk | walk.recreation.03 (recreation) | walk.utility.02 (utility) | utility | 0 of 1: – |

*Sydney* (1)

| site | mode | bake26 seed 1 base (word) | nearest class (word) | word now | links in a park area |
|---|---|---|---|---|---|
| Princess Highway, Between Goodsell and May Street | walk | walk.recreation.12 (recreation) | walk.commute.08 (commute) | commute | 0 of 2: – |

Against `bake26`'s seed 1, with the park rule as decided, 135 of Melbourne's 183 classes of their own take another base
or word, 60 another word (walking: utility to commute 24, utility to recreation 12, commute to utility 10, commute to
recreation 3, recreation to utility 2; riding: commute to recreation 4, utility to commute 3, recreation to commute 2),
and 76 of Sydney's 114, 52 another word (utility to commute 34, commute to utility 14, utility to recreation 2, commute
to recreation 1, recreation to commute 1). What a visitor's browser then reads, over both cities: 82 walking classes
move between commute and utility, and change only their runners' share (58 from 0.02 to 0.03, 24 from 0.03 to 0.02); 18
take recreation's rain multipliers (0.87, 0.58, 0.41 for 0.93, 0.77, 0.65) and runners (0.12 for 0.02 or 0.03); 3 leave
it. The table that closes this section gives every class that takes another base or word.

**4. The middle's reader says what it reads (ae8199e).** The timetable's regional feed (folder 1 of `ptv-gtfs.zip`) has
no `platform_code` column, so every platform's middle in Melbourne is the metropolitan trains' (750 coded stops of
2,873), and a station only V/Line serves has none. The reader is unchanged; its words, and the price's source in
`parameters.json` (`model.doorPrice.src`), now say so:

- old: (ptv-gtfs, the regional and metropolitan trains' platforms by their codes; CC BY 4.0)
- new: (ptv-gtfs, the platforms by their codes, which only its metropolitan trains' feed gives, so that a station only
  V/Line serves has none; CC BY 4.0)

**5. `platform_shape` refuses, naming the station (f154e0f).** A platform it cannot read as [east, north] pairs (an odd
count of numbers, a point of one number or of three), a number that is not finite (NaN, infinity, a null read as NaN),
or an outline that crosses itself (a closed list whose ring is not simple) stops the run with the station's name and
the stop's id, and which of its platforms. Every platform list of `city14`, 497 at 215 stations in Melbourne and 424 at
200 in Sydney, reads to the same geometry as before, byte for byte (`d42/shapes42.out`).

**6. The report's `clauseScale` to four places (4ad491a).** The pair's mean, and a seed's own where it has no pair, as
each seed's scale is recorded: `bake26`'s Sydney would read 1.2014, not 1.2013500000000001.

**`parameters.json` against `bake26`'s.** Three strings differ, and nothing else: `model.doorPrice.src` (item 4, as
above) and `model.sentenceFigure.{melbourne,sydney}.src`, whose last clause now reads "seeds holds each seed's own
figure on the latest network, with its centre scale (from round twenty), its laid form's median and, once it is written,
its walking kilometres over the survey's (from round twenty-one), on whose means the clause, "more" or "fewer" than the
survey and the kilometres' words are judged; lastBake the figure that last judged the kept one". No seed's record has a
`kmRatio` yet: the next bake's steps 2 to 4 write them. The pair's key reads the file's settings, which are the same
(digest ace653cfef28 on both): the branch's inputs digests are those `bake26`'s seeds recorded (Melbourne 88742e82a66b,
Sydney 93e7ccc46d42). `validate.ts` passes the file.

**The tests.** 343 pass from a `git archive` of a3574d6, the last code commit (`d42/suite-dec2.out`), and 342 from
0b5a81e (`d42/suite-dec1.out`): the fourteen of `RoundTwentyOne` are new, and the pins that read the branch's figures
now read `bake26`'s. Each item's tests failed on the commit before it: item 1's pins on d554345 (`red21-1.out`), item
5's on d0580ad (`red21-5.out`), item 6's on f154e0f (`red21-6.out`), item 4's on 4ad491a (`red21-4.out`), the median's
on ae8199e (`red21-2m.out`), item 3's and the kilometres' on f808f54 (`red21-3.out`, `red21-2km.out`), the park rule's
on d1593f7 (`red21-park.out`), and the decisions' two on 5f7fb01 (`red21-park2.out`), each running two seeds. Item 3
gave two older tests of `observe` a Table's sites, which it now reads for each site's source and name.

**The classes that take another base or word** (item 3 as amended and decided; `d44/base44-table.md`, from
`d44/py/base44table.py`; the rain multipliers and the runners' share by `bake26`'s word, then by the word each now takes
where they differ; runners are walking's alone; a class whose site is in a park takes recreation's row). A class is
matched to `bake26`'s by the waiting site it was found for: keeping parks apart moves the keys `ride.counted.170` to
`ride.counted.180`, and the key `bake26` gave that site's class follows where it differs.

**Melbourne.** 135 of 183 classes of their own take another base or word; the weather word commute → recreation 7;
commute → utility 10; recreation → commute 2; recreation → utility 2; utility → commute 27; utility → recreation 12;
unchanged in 75.

| class | counted site | base, bake26 seed 1 | base, new | rain multipliers (walking: 0.1–0.5, 0.5–2, over 2 mm an hour; riding: light, heavy) | runners |
|---|---|---|---|---|---|
| walk.counted.02 | Victoria Point | walk.commute.10 | walk.commute.16 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.05 | La Trobe St- William St (South) | walk.commute.10 | walk.commute.15 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.06 | Docklands Waterfront City Building Side | walk.utility.12 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.07 | 114 Flinders Street Car Park Footpath | walk.utility.37 | walk.commute.16 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.08 | New Quay | walk.utility.02 | walk.utility.12 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.09 | Birrarung Marr East - Batman Ave Bridge Entry | walk.utility.12 | walk.utility.25 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.10 | I-Hub 892 Bourke Street | walk.utility.37 | walk.commute.34 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.11 | I-Hub Corner of King Street and Flinders Street (2-6 King) | walk.utility.02 | walk.commute.16 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.12 | I-Hub Corner of King Street and Latrobe Street (317-335 King) | walk.utility.12 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.13 | I-Hub Southern Cross Station - Lonsdale Street Entrance - South | walk.utility.37 | walk.commute.16 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.14 | I-Hub Southern Cross Station - Bourke Street Entrance - North | walk.utility.02 | walk.commute.16 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.15 | I-Hub Southern Cross Station - Bourke Street Entrance - South | walk.utility.02 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.16 | COM Pole 1120 - Towards the City, Near Federation Square Bridge | walk.utility.09 | walk.utility.25 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.17 | COM Pole 2353 - Towards the city, NAB Building | walk.utility.04 | walk.commute.32 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.18 | COM Pole 1647 - Sandridge Bridge Signal Box | walk.utility.25 | walk.commute.10 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.20 | COM Pole 2837 - Boyd Park | walk.utility.12 | walk.utility.25 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.21 | Awning of Nationwide Parking 474 Flinders Street | walk.utility.01 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.22 | Hamer Hall Entrance (COM Pole 1584) | walk.utility.12 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.24 | Birrarung Marr - COM - Pole 1109 | walk.utility.25 | walk.commute.16 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.26 | I-Hub 526 La Trobe Street (Footpath) | walk.commute.18 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.27 | 475 Spencer Street | walk.utility.02 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.28 | 484 Spencer Street | walk.utility.02 | walk.utility.12 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.29 | I-Hub 526 La Trobe Street (Crossing) | walk.utility.02 | walk.commute.16 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.30 | Collins Place (South) | walk.commute.32 | walk.commute.29 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.32 | Pumping Station No.2, 330 Macaulay Road | walk.utility.01 | walk.commute.18 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.33 | 368 Elizabeth Street | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.34 | 163 King Street | walk.utility.02 | walk.commute.16 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.35 | 124 Elizabeth Street | walk.utility.37 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.36 | 197 Elizabeth Street | walk.utility.37 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.37 | RMIT Building 22 - 330 Swanston Street | walk.commute.10 | walk.utility.04 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.38 | RMIT Building 51 - 80-92 Victoria Street | walk.commute.29 | walk.commute.27 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.40 | Bourke Street Mall (South) | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.41 | Chinatown-Lt Bourke St (South) | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.42 | Flinders Underpass - Walkway | walk.utility.12 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.43 | 155-161 Russell Street | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.46 | Melbourne Convention Exhibition Centre | walk.utility.25 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.47 | QV Market-Peel St | walk.utility.02 | walk.utility.09 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.49 | Melbourne Central | walk.utility.37 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.50 | Lonsdale St (South) | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.51 | Lygon St (West) | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.52 | Southbank Promenade | walk.utility.14 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.53 | Queen St (West) | walk.utility.37 | walk.commute.16 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.55 | Alfred Place | walk.utility.04 | walk.commute.29 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.56 | Town Hall (West) | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.58 | Flinders La-Swanston St (West) | walk.commute.10 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.59 | Grattan St-Swanston St (West) | walk.commute.38 | walk.utility.04 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.61 | Little Collins St-Swanston St (East) | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.63 | QVM-Queen St (East) | walk.utility.02 | walk.utility.09 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.64 | Princes Bridge | walk.utility.37 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.65 | Faraday St-Lygon St (West) | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.66 | QVM-Franklin St (North) | walk.recreation.48 | walk.utility.40 | 0.87, 0.58, 0.41 → 0.93, 0.77, 0.65 | 0.12 → 0.02 |
| walk.counted.67 | Elizabeth St-Lonsdale St (South) | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.69 | Lincoln-Swanston (West) | walk.commute.43 | walk.utility.04 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.70 | Lonsdale St - Elizabeth St (North) | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.72 | Building 80 RMIT | walk.commute.10 | walk.utility.04 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.74 | 231 Bourke St | walk.utility.02 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.75 | QV2 Apartments, 300 Swanston Street | walk.utility.37 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.76 | Flinders Ln -Degraves St (Crossing) | walk.utility.37 | walk.utility.12 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.77 | Errol Street (East) | walk.utility.02 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.78 | Westwood Place | walk.utility.04 | walk.commute.38 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.80 | Spring St- Flinders st (West) | walk.commute.10 | walk.utility.01 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.81 | Macaulay Rd- Bellair St | walk.utility.01 | walk.utility.46 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.82 | Harbour Esplanade (West) - Pedestrian path | walk.utility.46 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.83 | Webb Bridge | walk.utility.14 | walk.utility.25 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.84 | Queensberry St - Errol St (South) | walk.utility.40 | walk.utility.12 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.85 | Errol St (West) | walk.utility.02 | walk.utility.12 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.87 | Southbank Promenade | walk.utility.14 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.89 | Royal Park, East | walk.recreation.03 | walk.utility.02 (in a park: recreation) | 0.87, 0.58, 0.41 | 0.12 |
| walk.counted.90 | Royal Park, West | walk.recreation.48 | walk.utility.09 (in a park: recreation) | 0.87, 0.58, 0.41 | 0.12 |
| walk.counted.91 | Queens Bridge St, Path | walk.utility.02 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.92 | Royal Park, path, 1 | walk.commute.38 | walk.commute.32 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.03 → 0.12 |
| walk.counted.93 | Royal Park, path, 3 | walk.recreation.03 | walk.recreation.42 (in a park: recreation) | 0.87, 0.58, 0.41 | 0.12 |
| walk.counted.94 | Royal Park, path, 2and4 | walk.commute.34 | walk.commute.33 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.03 → 0.12 |
| walk.counted.95 | William St, Crossing | walk.commute.33 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.96 | ICR Trail, path, north, arm | walk.recreation.48 | walk.recreation.03 (in a park: recreation) | 0.87, 0.58, 0.41 | 0.12 |
| walk.counted.97 | Vic Harbour Promenade, path | walk.utility.12 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.99 | Yarra Promenade East, Path | walk.utility.02 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.100 | Grattan St, path | walk.commute.29 | walk.commute.27 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.101 | Boathouse Dr, path | walk.commute.34 | walk.recreation.48 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.03 → 0.12 |
| walk.counted.102 | Boathouse Dr, path | walk.recreation.03 | walk.utility.09 (in a park: recreation) | 0.87, 0.58, 0.41 | 0.12 |
| walk.counted.103 | Docklands, path | walk.utility.04 | walk.commute.34 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.104 | Swanston St, path, LHS | walk.utility.37 | walk.commute.10 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.105 | Swanston St, path, steps | walk.utility.01 | walk.commute.15 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.106 | Swanston St, path, RHS | walk.utility.04 | walk.commute.15 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.107 | Arden Station, path, split1 | walk.commute.10 | walk.commute.33 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.108 | Arden Station, path, steps | walk.utility.01 | walk.commute.10 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.109 | Royal Parade, path, LHS | walk.recreation.48 | walk.recreation.03 (in a park: recreation) | 0.87, 0.58, 0.41 | 0.12 |
| walk.counted.110 | Royal Parade, path, RHS | walk.recreation.48 | walk.recreation.03 (in a park: recreation) | 0.87, 0.58, 0.41 | 0.12 |
| walk.counted.111 | Albert St, corssing, west | walk.utility.02 | walk.utility.01 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.112 | Claredon St, crossing, north | walk.utility.04 | walk.commute.33 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.113 | Albert St, corssing, west | walk.utility.04 | walk.commute.43 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.114 | Swanston St, crossing, bot | walk.recreation.03 | walk.utility.02 | 0.87, 0.58, 0.41 → 0.93, 0.77, 0.65 | 0.12 → 0.02 |
| walk.counted.115 | Flinders St, crossing, LHS | walk.utility.12 | walk.utility.25 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.116 | Swanston St, crossing, top | walk.utility.02 | walk.utility.25 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.117 | Flinders St, crossing, RHS | walk.utility.37 | walk.utility.01 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.118 | Grattan St, crossing, LHS | walk.commute.38 | walk.commute.29 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.121 | Collins St, path | walk.utility.37 | walk.utility.26 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.123 | Arts Centre, path | walk.utility.40 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.124 | Swanston St, crossing, south | walk.utility.26 | walk.utility.04 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.125 | Franklin St, crossing, west | walk.utility.37 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.126 | Man With The Donkey, path, north | walk.utility.12 | walk.utility.09 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.127 | Garden Courtyard, path, LHS | walk.utility.25 | walk.utility.12 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.128 | Garden Courtyard, path, northwest | walk.utility.01 | walk.utility.12 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.129 | Garden Courtyard, path, north | walk.utility.25 | walk.utility.14 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.130 | Legacy Garden Of Aprecciation, path, northwest | walk.recreation.03 | walk.utility.02 (in a park: recreation) | 0.87, 0.58, 0.41 | 0.12 |
| walk.counted.131 | Legacy Garden Of Aprecciation, path, northeast | walk.recreation.03 | walk.utility.02 (in a park: recreation) | 0.87, 0.58, 0.41 | 0.12 |
| walk.counted.132 | Legacy Garden Of Aprecciation, path, LHS | walk.utility.25 | walk.utility.12 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.133 | Shrine Of Remembrance, path, south | walk.utility.14 | walk.utility.14 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.134 | Man With The Donkey, path, entrance | walk.utility.01 | walk.utility.14 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.136 | Rathdowne St, path, LHS, bn003 1 | walk.commute.29 | walk.utility.05 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.137 | Rathdowne St, path, RHS | walk.utility.12 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.138 | Victoria St, crossing | walk.utility.37 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.140 | St Kilda Rd, path, north | walk.utility.40 | walk.commute.34 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.141 | St Kilda Rd, path, south | walk.utility.40 | walk.commute.43 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.142 | Flinders Ln, crossing | walk.utility.37 | walk.utility.12 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.143 | Flinders Ln | walk.utility.37 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.144 | Leveson St, crossing | walk.utility.12 | walk.commute.45 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.145 | Leveson St, path, RHS | walk.utility.37 | walk.utility.01 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.146 | Grattan St, path | walk.utility.04 | walk.commute.27 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.148 | Berwick Village, West End of Blackburne Square: West End of Blackburne Square | walk.commute.45 | walk.utility.14 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.150 | Berwick Village, Middle section of High Street North (Westpac Bank): Middle section of High Street (North) | walk.utility.37 | walk.utility.40 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.151 | Berwick Village, Middle of High Street North (Comm Bank): Middle of High Street North | walk.utility.37 | walk.commute.34 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.152 | Narre Warren Village, Rebound Ct South Side: People moving from Rebound Ct toward Webb street | walk.utility.05 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.02 |
| ride.counted.155 | Queens Bridge St, 3 count lines (road, cycle lane, path) | ride.utility.24 | ride.commute.05 | 0.79, 0.54 | – |
| ride.counted.156 | Royal Park, 3 count lines (path, path, path) | ride.commute.05 | ride.commute.05 (in a park: recreation) | 0.79, 0.54 | – |
| ride.counted.157 | ICR Trail, 4 count lines (path, path, path, path) | ride.commute.05 | ride.commute.05 (in a park: recreation) | 0.79, 0.54 | – |
| ride.counted.158 | Princes Walk, path | ride.commute.05 | ride.commute.05 (in a park: recreation) | 0.79, 0.54 | – |
| ride.counted.160 | Boathouse Dr, 2 count lines (road, path) | ride.recreation.02 | ride.commute.05 (in a park: recreation) | 0.79, 0.54 | – |
| ride.counted.161 | Boathouse Dr, 3 count lines (road, path, road) | ride.recreation.02 | ride.recreation.16 (in a park: recreation) | 0.79, 0.54 | – |
| ride.counted.166 | Spencer St, 2 count lines (road, road) | ride.recreation.16 | ride.commute.08 | 0.79, 0.54 | – |
| ride.counted.168 | Macaulay St, 2 count lines (cycle lane, road) | ride.recreation.10 | ride.commute.05 | 0.79, 0.54 | – |
| ride.counted.169 | Stubbs St, road | ride.utility.03 | ride.commute.05 | 0.79, 0.54 | – |
| ride.counted.173 (bake26: ride.counted.172) | Elizabeth St, 2 count lines (path, road) | ride.utility.19 | ride.commute.05 | 0.79, 0.54 | – |
| ride.counted.179 (bake26: ride.counted.178) | Cycle Ln | ride.commute.08 | ride.recreation.18 | 0.79, 0.54 | – |
| ride.counted.180 (bake26: ride.counted.179) | Domain Rd, 2 count lines (path, road) | ride.recreation.16 | ride.recreation.15 | 0.79, 0.54 | – |

**Sydney.** 76 of 114 classes of their own take another base or word; the weather word commute → recreation 1; commute →
utility 14; recreation → commute 1; utility → commute 34; utility → recreation 2; unchanged in 24.

| class | counted site | base, bake26 seed 1 | base, new | rain multipliers (walking: 0.1–0.5, 0.5–2, over 2 mm an hour; riding: light, heavy) | runners |
|---|---|---|---|---|---|
| walk.counted.01 | Harris Street, Between Allen Street and Fig Street | walk.utility.11 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.02 | O'Riordan Street, Between Johnson Street and Botany Road | walk.utility.02 | walk.commute.28 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.03 | George Street, Between Market Street and Park Street | walk.commute.08 | walk.utility.39 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.05 | George Street, Intersection of George Street and Wynyard Street | walk.commute.17 | walk.commute.30 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.07 | Martin Place, Between Castlereagh Street and Pitt Street | walk.commute.17 | walk.commute.48 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.08 | Cowper Wharf Road, Between Bourke Street and Dowling Street | walk.utility.39 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.09 | Bent Street, South side, between Macquarie Street and Phillip Street | walk.commute.17 | walk.commute.35 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.10 | Harris Street, Between John Street and Miller Street | walk.utility.24 | walk.commute.30 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.11 | St James Road, North side, between Hospital Road and Macquarie Street | walk.commute.30 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.12 | Elizabeth Street, West side, between Redfern Street and Phillip Street | walk.utility.18 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.13 | Craigend Road, South side, between Nimrod Street and Surry Street | walk.utility.06 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.14 | Sydney Park, Sydney Park | walk.recreation.10 | walk.recreation.12 (in a park: recreation) | 0.87, 0.58, 0.41 | 0.12 |
| walk.counted.15 | Hyde Park, Near corner of Park Street and Elizabeth Street | walk.utility.27 | walk.utility.25 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.18 | Margaret Street, Between George Street and Carrington Street | walk.commute.21 | walk.commute.17 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.19 | Redfern Street, Between Pitt Street and Chalmers Street | walk.utility.06 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.21 | York Street, Between Barrack Street and King Street | walk.commute.17 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.23 | Redfern Street, Between Renwick Street and Cope Street | walk.commute.30 | walk.utility.27 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.24 | Redfern Street, Between George Street and Pitt Street | walk.utility.27 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.25 | Cleveland Street, Between Bourke Street and South Dowling Street | walk.utility.39 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.26 | Prince Alfred Park, Along main pedestrian path by tennis courts | walk.commute.29 | walk.commute.29 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.03 → 0.12 |
| walk.counted.27 | Cleveland Street, Between Wilton Street and Riley Street | walk.utility.25 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.30 | Botany Road, Between Bourke Street and Hansard Street | walk.commute.30 | walk.commute.28 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.32 | Darlinghust Road, Between Baroda Street and Barncleuth Square | walk.utility.47 | walk.utility.01 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.33 | Victoria Street, Between Challis Avenue and Hughes Street | walk.commute.35 | walk.utility.03 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.35 | Burton Street, Between Darley Street and Forbes Street | walk.utility.25 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.36 | Victoria Street, Between Craigend Street and Surrey Street | walk.utility.06 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.37 | Darlinghurst Road, Between Farrell Avenue and Tewkesbury Avenue | walk.utility.39 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.43 | George Street, Between Martin Place and King Street | walk.utility.27 | walk.utility.44 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.46 | King Street, Between George Street and Pitt Street Mall | walk.utility.27 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.49 | George Street, Between King Street and Market Street | walk.utility.27 | walk.utility.39 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.51 | William Street, Between Crown Street and Palmer Street | walk.commute.30 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.52 | Druitt Street, Between Clarence Street and York Street | walk.commute.29 | walk.commute.30 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.56 | George Street, Between Barlow Street and Hay Street | walk.commute.08 | walk.utility.27 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.57 | Hay Street, Between Parker Lane and Parker Street | walk.utility.11 | walk.utility.27 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.58 | Pitt Street Mall, Between King Street and Market Street | walk.utility.27 | walk.utility.44 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.59 | Elizabeth Street, Between King Street and Market Street | walk.commute.17 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.60 | City Road, Between Carillon Avenue and Forbes Street | walk.utility.02 | walk.commute.30 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.61 | Park Street, Between Castlereagh Street and Elizabeth Street | walk.commute.30 | walk.utility.27 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.62 | Elizabeth Street, Between Liverpool Street and Bathurst Street | walk.commute.29 | walk.commute.30 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.63 | Glebe Point Road, Between Wigram Road and Hereford Street | walk.utility.47 | walk.utility.39 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.68 | City Road, Between Broadway and Myrtle Street | walk.commute.35 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.69 | Harbour Bridge, South end, pedestrian path | walk.commute.46 | walk.utility.38 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.70 | Broadway, Between Buckland Street and Abercrombie Street | walk.utility.02 | walk.utility.44 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.72 | George Street, Between Wells Street and Redfern Street | walk.utility.06 | walk.commute.30 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.73 | George Street, Between Albert Street and Phillip Street | walk.utility.06 | walk.commute.16 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.74 | Bourke Street, Between Elizabeth Street and George Street | walk.utility.06 | walk.commute.30 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.75 | Baptist Street, Between Cleveland Street and Boronia Lane | walk.utility.11 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.78 | Oxford Street, Between Flinders Street and Darlinghurst Road | walk.utility.25 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.79 | Oxford Street, Between College Street and Brisbane Street | walk.utility.27 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.82 | William Street, Between College Street and Yurong Street | walk.utility.06 | walk.commute.30 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.83 | William Street, Between Forbes Street and Dowling Street | walk.utility.27 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.84 | Kings Cross Road, Between Ward Avenue and Victoria Street | walk.commute.46 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.85 | Moore Park Road, Between Cook Road and Lang Road | walk.utility.47 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.88 | Harris Street, Between Miller Street and Pyrmont Bridge Road | walk.utility.06 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.89 | Miller Street, Between Miller Lane and Jones Street | walk.utility.02 | walk.utility.06 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.90 | Quarry Street, Between Harris Street and Kirk Street | walk.commute.46 | walk.utility.24 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.91 | Harris Street, Between Macarthur Street and Mary Ann Street | walk.commute.17 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.92 | Pyrmont Bridge Road, Between Harwood Street and Murray Street | walk.utility.24 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.93 | St Johns Road, Between Broughton Street and Colbourne Avenue | walk.utility.47 | walk.commute.16 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.94 | St Johns Road, Between Ross Street and Short Street | walk.utility.18 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.95 | Broadway, Between Mountain Street and Bay Street | walk.utility.27 | walk.utility.44 | 0.93, 0.77, 0.65 | 0.02 |
| walk.counted.96 | Druitt Street, Between Sussex Street and Kent Street | walk.commute.37 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.97 | Elizabeth Street, Between Park Street and Bathurst Street | walk.commute.29 | walk.commute.30 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.98 | Bayswater Road, Between Mclachlan Avenue and Neild Avenue | walk.utility.39 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.100 | Princess Highway, Between Goodsell and May Street | walk.recreation.12 | walk.commute.08 | 0.87, 0.58, 0.41 → 0.93, 0.77, 0.65 | 0.12 → 0.03 |
| walk.counted.101 | Harris Street, Between Quarry Street and William Henry Street | walk.utility.47 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.102 | King Street, Between Bray Street and Concord Street | walk.utility.18 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.104 | Bourke Street, Between Portman Street and Botany Road | walk.utility.11 | walk.commute.30 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.105 | Arundel Street, Between Derwent Street and Seamer Street | walk.commute.46 | walk.utility.02 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |
| walk.counted.106 | Rozelle Bay, Walking path at Jubilee Park | walk.recreation.12 | walk.commute.16 (in a park: recreation) | 0.87, 0.58, 0.41 | 0.12 |
| walk.counted.107 | Glebe Foreshore Walk, East side, opposite Griffith Place | walk.utility.18 | walk.commute.32 (in a park: recreation) | 0.93, 0.77, 0.65 → 0.87, 0.58, 0.41 | 0.02 → 0.12 |
| walk.counted.108 | South Dowling Street, Between Crescent Street and Maddison Street | walk.utility.09 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.109 | South Downling Street, Between Nobbs Street and Arthur Street | walk.utility.18 | walk.commute.08 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.110 | Moore Park Road, Between Greens Road and Driver Avenue | walk.commute.46 | walk.commute.28 | 0.93, 0.77, 0.65 | 0.03 |
| walk.counted.111 | Moore Park Road, Between Regent Street and Poate Road | walk.utility.23 | walk.commute.28 | 0.93, 0.77, 0.65 | 0.02 → 0.03 |
| walk.counted.113 | Elizabeth Street, Between Market Street and Park Street | walk.commute.29 | walk.utility.06 | 0.93, 0.77, 0.65 | 0.03 → 0.02 |

## An entry holding two feeds: the rule measured on `bake26`'s loads (plan 45b5b76)

The orchestrator's decision of 11 December (plan 45b5b76): where one entry holds more than one feed, its walks split by
the feed they arrive by, and each feed's riders are priced from that feed's platforms; where the platforms cannot be
told apart, from all of them, as now. Measured before anything is built, on `bake26`'s loads: `city14`, seed 1,
`bake26`'s decays held (Melbourne 2.378, Sydney 1.861 a km), in a measure root (scratch `d41`: `mroot`, a git archive of
d899c1c with its model folder cloned, and `city14-m41-<city>`, `city14-pristine` cloned). The scripts are
`d41/py/melfeeds41.py`, `plat41.py`, `osmplat41.py`, `roam41.py`, `measure41.py` and `rate41.py`; the branch's code is
unchanged.

**The entries.** Six of Sydney's hold the trains and the metro: Bankstown, Central, Chatswood, Epping, Martin Place and
Sydenham. Fifteen of Melbourne's hold V/Line and Metro Trains: Berwick, Broadmeadows, Caulfield, Clayton, Craigieburn,
Dandenong, Essendon, Flinders Street, Footscray, North Melbourne, Richmond, Southern Cross, Sunshine, Watergardens and
Werribee.

**Whether the riders split by feed.** Melbourne's do. S's station figures come from the Train Service Passenger Counts
(2024-25), which give every train's mode, so each entry's weekday boardings and alightings split by feed. A change
between V/Line and Metro Trains is counted on both trains, as the station's figure counts it before S's street share.

| entry | V/Line a weekday | Metro Trains a weekday | V/Line's share | Metro's trains call at |
|---|---:|---:|---:|---|
| Southern Cross | 53,057 | 133,731 | 28.4% | 9, 10, 11, 12, 13, 14 |
| Sunshine | 2,956 | 8,518 | 25.8% | 1, 2 |
| Footscray | 7,398 | 25,163 | 22.7% | 1, 2, 5, 6 |
| Broadmeadows | 423 | 5,370 | 7.3% | 1, 2 |
| Dandenong | 521 | 13,238 | 3.8% | 1, 2, 3 |
| Clayton | 195 | 9,896 | 1.9% | 1, 2 |
| North Melbourne | 314 | 28,167 | 1.1% | 1, 2, 3, 4, 5, 6 |
| Craigieburn | 56 | 9,417 | 0.6% | 1, 2 |
| Essendon | 51 | 8,474 | 0.6% | 2, 3 |
| Caulfield | 151 | 25,312 | 0.6% | 1, 2, 3, 4 |
| Watergardens | 43 | 8,892 | 0.5% | 1, 2, 3 |
| Richmond | 349 | 72,308 | 0.5% | 1, 2, 3, 4, 7, 8, 9, 10 |
| Berwick | 23 | 6,826 | 0.3% | 1, 2 |
| Flinders Street | 896 | 306,145 | 0.3% | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13 |
| Werribee | 0 | 6,936 | 0.0% | 1, 2, 3 |

Sydney's do not. S's figure for each of the six is Transport for NSW's entries and exits, which list each as one station
of the type "Metro Shared". Opal Patronage counts the metro's taps under "Train", by region. The Opal sample weeks of
2020 give no metro of their own. The Rail Opal Assignment Model's open file (ROAM) gives each trip's load at each
platform, by card type, in bands of twenty, and nobody on or off. Its documentation says that the assignment models are
"the only way we can split Metro and Train trips" (Transport for NSW, ROAM documentation, 2024). Read for each line's
changes in load at the station over 23 to 27 November 2026, the ROAM gives the metro 47% of Martin Place's exchange if a
load is the load on departure and 57% if on arrival, and 54% or 73% of Epping's. Each card type's band adds at least
ten, so a trip carries 160 to 365 on average at its first and last stops, and neither reading holds. The changes would
also count the people changing between lines inside the gates, who never reach the street. What would split them: the
Opal journeys the models assign to services, counted at each station by the line of the leg that begins or ends there
(Transport for NSW makes them; the open file gives loads only), or entries and exits by gate line where a feed has gates
of its own, as Martin Place's metro has.

**Each feed's platforms.** Each line of `city14`'s `platforms` was paired with the map's platform by N's readers (the
way or relation of the station's own stop area within 0.2 m, `plat41.py`, imported with bytecode off over N's extract);
Footscray's two lines and Werribee's three that no stop area holds, by the map's platform ways at 0.1 m
(`osmplat41.py`).

In Sydney each line's platforms are the ROAM's (`ACT_STOP_NODE` by `SERVICE_LINE`, 24 November 2026), matched to the
map's `ref`:

| entry | the trains' platforms (their lines in `platforms`) | the metro's |
|---|---|---|
| Martin Place | 1;2 (line 2) | 3 (line 1), 4 (line 0), level -5 |
| Central | 1 to 14 and 16 to 25 (the other 19 lines) | 26;27 (line 10) |
| Epping | 1;2 (line 0), 3 (line 1) | 5 (line 2), 6 (line 3) |
| Sydenham | 3 (line 1), 4;5 (line 0), 6 (line 2) | 1 (line 3), 2 (line 4) |
| Bankstown | 1 (line 0), 2 (line 1) | 3 (line 3), 4 (line 2) |
| Chatswood | 1 and 4 | 2 and 3 |

Chatswood's two island platforms each hold a face of each feed (1;2 is line 1, 3;4 line 0), so its platforms cannot be
told apart and its riders stay priced from both.

In Melbourne, Metro Trains' platforms are those its timetable's trips call at (December 2026, S's unpacked timetable,
folder 2). V/Line's trips call at each station's own stop, which names no platform, so V/Line's are marked by hand: the
station's platforms no Metro train calls at, and where there are none, Metro's, the two sharing them. Six entries have
platforms no Metro train calls at:

| entry | Metro's (lines) | V/Line's, by hand (lines) |
|---|---|---|
| Southern Cross | 9 to 14 (lines 0, 11, 6, 10, 1, 9) | 1 to 8, 8S, 15 and 16 (lines 2, 3, 5, 7, 4, 8) |
| Footscray | 1, 2, 5, 6 (lines 2, 4, 5, 0) | 3, 4 (lines 1, 3) |
| Sunshine | 1, 2 (lines 1, 3) | 3, 4 (lines 0, 2) |
| Broadmeadows | 1, 2 (lines 0, 1) | 3 (line 2) |
| Essendon | 2, 3 (lines 0, 2) | 1 (line 1) |
| Richmond | 1 to 4 and 7 to 10 (lines 0, 9, 1, 8, 3, 5, 2, 6) | 5, 6 (lines 7, 4) |

At the other nine Metro's trains call at every platform `city14` lists, and nothing changes. Flinders Street's timetable
names Platforms 1 to 10, 12 and 13; the map's Platform 14 (w292444942, the platform city14 added) carries `local_ref=1`,
so it is marked as Platform 1's. Whether it is Platform 1's east end is N's question: were it a platform of its own that
no Metro train calls at, the rule would price Metro's riders without it, and the door under the clocks would lie 19.5 m
from the platforms, not 3.3 m. At Broadmeadows the Seymour line's V/Line trains may stop on Metro's platforms 1 and 2;
the mark gives all its V/Line riders Platform 3, which moves 415 walks.

**How it was laid.** The walks to and from trains (walk.rail) were laid three times over the entries whose feeds'
platforms differ, every other stop's riders set to none: R0 priced as `bake26` prices them, from every platform; R1 the
first feed's riders (the trains', or Metro's) priced from that feed's platforms; R2 the second feed's (the metro's, or
V/Line's) from its own. Each entry's walks owe nothing to another's: R0 gives `bake26`'s share at every door of the
eleven entries, and the sites read `bake26`'s cached load as its report does, within 0.5 walks in Sydney and 2.9 in
Melbourne. In Melbourne R1 lays Metro's share of each entry's riders and R2 V/Line's, so R1 and R2 together are the
rule. Sydney's riders cannot be split, so R1 lays all of each entry's riders as the trains' and R2 all as the metro's:
the rule lies between them, each door's share and each site's model moving in proportion to the metro's share of the
riders. At each count within 600 m of an entry's point the model under the rule is `bake26`'s less R0's riders plus the
new riders, walk.rail's scale being one in every band; the walks to and from trains are in brackets. The decays are
held: laid under the rule, the mean walk from Sydney's five entries rises from 0.695 km in R0 to 0.710 km in R1 and
0.750 km in R2 (the load's first column), and a bake would find the decay afresh.

**What moves.** At Martin Place, `bake26` sends 92.8% of the walks out by the doors nearer the metro's platforms than
the trains': the metro's three added entrances, Elizabeth Street's exit 6 and the Martin Place door. Priced all from the
trains' platforms, those doors take 69.4%, and Elizabeth Street's exits 5 and 6 take 31.2%; priced all from the metro's,
they take 97.5%. Elizabeth Street between King and Market Streets, counted at 9,056, carries 17,335 on `bake26`, 25,020
at the trains' end and 17,910 at the metro's; Martin Place between Castlereagh and Pitt Streets, counted at 62,960,
carries 27,297, 30,800 and 27,377. At Central, Epping and Sydenham every door lies nearer the trains' platforms, so
`bake26` is the trains' end, as it is at Bankstown within a fifth of a point; the metro's riders priced from Central's
Platforms 26 and 27 move from the Elizabeth Street stairs (21.8% to 1.7%) and Pitt Street (10.9% to 0.9%) to the
Elizabeth Street ramp (1.3% to 18.1%) and the Eddy Avenue lift (0.1% to 5.8%), and Bankstown's from the City Plaza path
(53.7% to 25.9%) and the door 16 m from the trains' platforms (46.1% to 0.2%) to the door 21 m from the metro's (0.2% to
73.8%). Epping and Sydenham move by less than four points at any door, and no count lies within 600 m of either, of
Bankstown, or of Melbourne's entries but Southern Cross. In Melbourne the rule moves Southern Cross's Collins Street
door from 13.9% to 16.2% and the footbridge door from 2.1% to 3.9%, Metro's platforms 9 to 14 lying south of V/Line's 1
to 8, towards Collins Street; the count at Southern Cross Station (16,771) goes from 20,051 to 22,229, and the Southern
Cross Bridge path (17,033) from 34,205 to 33,912. Footscray's Irving Street doors move by up to 9.7 points, and the rest
by under four.

### Sydney: each door's share and the counts within 600 m, at the rule's two ends

**Martin Place Station** (200030), 74,189 walks a weekday on `bake26`: trains 1;2 (line 2); metro 3 (line 1), 4 (line
0).

| door | node key | metres from every platform | from the trains' | from the metro's | bake26 | R0 | all priced from the trains' | all from the metro's |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Castlereagh Street South (added in city14) | 606570409 | 14 m | 71 m | 14 m | 48.3% | 48.3% | 28.1% | 48.8% |
| Hunter Street (added in city14) | 1275921255 | 8 m | 156 m | 8 m | 29.8% | 29.8% | 19.1% | 30.0% |
| Elizabeth St stairs exit 5 | 1226217457 | 0 m | 0 m | 37 m | 0.8% | 0.8% | 17.0% | 0.0% |
| Elizabeth St stairs exit 6 | 466087977 | 14 m | 37 m | 14 m | 3.8% | 3.8% | 14.2% | 6.8% |
| Hunter Street (added in city14) | 484651037 | 8 m | 146 m | 8 m | 11.0% | 11.0% | 2.5% | 11.2% |
| Macquarie St stairs exit 1 | 1035427871 | 6 m | 6 m | 102 m | 5.6% | 5.6% | 7.6% | 2.1% |
| Martin Place | 273917248 | 19 m | 65 m | 19 m | 0.0% | 0.0% | 5.4% | 0.8% |
| Phillip St lift exit 4 | 541647686 | 1 m | 1 m | 85 m | 0.5% | 0.5% | 4.8% | 0.4% |
| Phillip St stairs exit 2 | 1879301156 | 6 m | 6 m | 87 m | 0.2% | 0.2% | 1.1% | 0.0% |

| count within 600 m | metres | count | bake26 (the walks to and from trains) | all priced from the trains' | all from the metro's |
|---|---:|---:|---:|---:|---:|
| Martin Place, Between Castlereagh Street and Pitt Street | 127 | 62,960 | 27,297 (10,598) | 30,800 (14,101) | 27,377 (10,678) |
| Elizabeth Street, Between King Street and Market Street | 208 | 9,056 | 17,335 (7,189) | 25,020 (14,874) | 17,910 (7,764) |
| Martin Place, Between Pitt Street and George Street | 259 | 52,864 | 40,762 (14,527) | 44,028 (17,793) | 40,555 (14,320) |
| Bent Street, South side, between Macquarie Street and Phillip Street | 284 | 6,070 | 6,859 (1,961) | 6,859 (1,961) | 6,859 (1,961) |
| King Street, Between George Street and Pitt Street Mall | 309 | 25,686 | 43,353 (13,652) | 43,257 (13,556) | 43,383 (13,682) |
| George Street, Intersection of George Street and Wynyard Street | 325 | 34,284 | 60,785 (20,736) | 63,784 (23,735) | 60,778 (20,729) |
| George Street, Between Martin Place and King Street | 329 | 55,592 | 49,441 (14,529) | 49,476 (14,564) | 49,274 (14,362) |
| Pitt Street Mall, Between King Street and Market Street | 345 | 50,835 | 38,509 (18,796) | 38,509 (18,796) | 37,967 (18,254) |
| George Street, Between Martin Place and Hunter Street | 354 | 64,353 | 42,131 (13,934) | 42,275 (14,078) | 42,131 (13,934) |
| St James Road, North side, between Hospital Road and Macquarie Street | 380 | 6,045 | 1,928 (824) | 1,953 (849) | 1,911 (807) |
| George Street, Between King Street and Market Street | 398 | 56,796 | 53,726 (18,823) | 53,738 (18,835) | 53,544 (18,641) |
| York Street, Between Barrack Street and King Street | 428 | 14,046 | 33,106 (21,429) | 33,106 (21,429) | 32,962 (21,285) |
| George Street, Between Bond Street and Curtin Place | 433 | 49,142 | 48,227 (19,895) | 47,965 (19,633) | 48,247 (19,915) |
| Market Street, Between George Street and Pitt Street | 437 | 48,760 | 29,720 (6,124) | 29,857 (6,261) | 29,750 (6,154) |
| Margaret Street, Between George Street and Carrington Street | 446 | 22,569 | 27,785 (11,603) | 25,749 (9,567) | 27,822 (11,640) |
| Elizabeth Street, Between Market Street and Park Street | 463 | 9,298 | 4,791 (2,524) | 5,402 (3,135) | 4,913 (2,646) |
| Bridge Street, Between Loftus Street and Pitt Street | 469 | 8,122 | 6,538 (914) | 6,538 (914) | 6,538 (914) |
| Bridge Street, Between George Street and Pitt Street | 499 | 12,538 | 27,917 (11,122) | 27,917 (11,122) | 27,917 (11,122) |
| Market Street, Between York Street and George Street | 502 | 30,761 | 11,511 (2,361) | 11,566 (2,416) | 11,516 (2,366) |
| Erskine Street, Between Clarence Street and Kent Street | 552 | 10,647 | 41,837 (15,946) | 44,217 (18,326) | 41,860 (15,969) |
| George Street, Between Market Street and Park Street | 554 | 59,966 | 40,339 (19,169) | 40,342 (19,172) | 40,136 (18,966) |
| Hyde Park, Near corner of Park Street and Elizabeth Street | 577 | 3,784 | 910 (189) | 910 (189) | 911 (190) |
| Young Street, Between Alfred Street and Bridge Street | 579 | 16,846 | 27,793 (20,403) | 27,785 (20,395) | 27,794 (20,404) |

**Central Station** (200060), 173,101 walks a weekday on `bake26`: metro 26;27 (line 10); trains 1-14, 16-25 (the other
19 lines).

| door | node key | metres from every platform | from the trains' | from the metro's | bake26 | R0 | all priced from the trains' | all from the metro's |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lee St path exit 7 | 1589477097 | 38 m | 38 m | 164 m | 24.4% | 24.4% | 24.4% | 23.8% |
| Elizabeth St stairs | 1372576870 | 13 m | 13 m | 126 m | 21.8% | 21.8% | 21.8% | 1.7% |
| Eddy Ave escalators | 2027908001 | 53 m | 53 m | 182 m | 19.4% | 19.4% | 19.4% | 18.9% |
| Elizabeth St ramp exit 4 | 1308767310 | 36 m | 36 m | 122 m | 1.3% | 1.3% | 1.3% | 18.1% |
| Chalmers St stairs exit 6 | 1849780952 | 22 m | 22 m | 106 m | 12.6% | 12.6% | 12.6% | 13.8% |
| Eddy Ave stairs | 1172166746 | 60 m | 60 m | 189 m | 7.6% | 7.6% | 7.6% | 11.3% |
| Pitt St path exit 1 | 1596664069 | 21 m | 21 m | 165 m | 10.9% | 10.9% | 10.9% | 0.9% |
| Eddy Ave lift exit 3 | 1819933154 | 8 m | 8 m | 38 m | 0.1% | 0.1% | 0.1% | 5.8% |
| (unnamed) | 2071327673 | 15 m | 15 m | 114 m | 0.9% | 0.9% | 0.9% | 2.9% |
| Eddy Ave escalators exit 3 | 537554147 | 29 m | 29 m | 68 m | 0.0% | 0.0% | 0.0% | 1.9% |
| (unnamed) | 1022358031 | 14 m | 14 m | 113 m | 0.9% | 0.9% | 0.9% | 0.9% |
| Eddy Ave stairs exit 3 | 222725031 | 40 m | 40 m | 85 m | 0.0% | 0.0% | 0.0% | 0.0% |

| count within 600 m | metres | count | bake26 (the walks to and from trains) | all priced from the trains' | all from the metro's |
|---|---:|---:|---:|---:|---:|
| Chalmers Street, Intersection of Chalmers Street and  Devonshire Street | 224 | 13,245 | 19,020 (11,796) | 19,020 (11,796) | 20,123 (12,899) |
| Railway Square, Between Quay Street and Harris Street | 254 | 46,996 | 42,631 (21,761) | 42,631 (21,761) | 42,229 (21,359) |
| Foveaux Street, Between Terry Street and Elizabeth Street | 264 | 22,050 | 27,269 (12,009) | 27,272 (12,012) | 28,018 (12,758) |
| George Street, Between Barlow Street and Hay Street | 425 | 39,009 | 47,920 (27,146) | 47,920 (27,146) | 46,054 (25,280) |
| Hay Street, Between Parker Lane and Parker Street | 448 | 12,495 | 12,121 (16) | 12,121 (16) | 12,121 (16) |
| Prince Alfred Park, Along main pedestrian path by tennis courts | 461 | 4,608 | 7,429 (5,836) | 7,429 (5,836) | 7,949 (6,356) |
| George Street, Between Goulburn Street and Campbell Street | 574 | 50,958 | 50,472 (18,750) | 50,457 (18,735) | 50,149 (18,427) |

**Epping Station** (212110), 28,622 walks a weekday on `bake26`: trains 1;2 (line 0), 3 (line 1); metro 5 (line 2), 6
(line 3).

| door | node key | metres from every platform | from the trains' | from the metro's | bake26 | R0 | all priced from the trains' | all from the metro's |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Langston Pl path | 1966943741 | 12 m | 12 m | 30 m | 53.9% | 53.9% | 53.9% | 53.4% |
| Beecroft Rd lift | 1071699872 | 31 m | 31 m | 41 m | 25.5% | 25.5% | 25.5% | 29.1% |
| Beecroft Rd stairs | 656044660 | 31 m | 31 m | 32 m | 13.4% | 13.4% | 13.4% | 14.2% |
| Beecroft Rd lift | 1512721705 | 8 m | 8 m | 30 m | 5.9% | 5.9% | 5.9% | 2.0% |
| Beecroft Rd stairs | 1139356795 | 0 m | 0 m | 2 m | 1.3% | 1.3% | 1.3% | 1.3% |

No count within 600 m.

**Sydenham Station** (204420), 32,451 walks a weekday on `bake26`: trains 4;5 (line 0), 3 (line 1), 6 (line 2); metro 1
(line 3), 2 (line 4).

| door | node key | metres from every platform | from the trains' | from the metro's | bake26 | R0 | all priced from the trains' | all from the metro's |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gleeson Ave path | 1311958743 | 4 m | 4 m | 11 m | 68.7% | 68.7% | 68.7% | 71.2% |
| (unnamed) | 2078025935 | 2 m | 2 m | 45 m | 31.3% | 31.3% | 31.3% | 28.8% |

No count within 600 m.

**Bankstown Station** (220010), 7,752 walks a weekday on `bake26`: trains 1 (line 0), 2 (line 1); metro 4 (line 2), 3
(line 3).

| door | node key | metres from every platform | from the trains' | from the metro's | bake26 | R0 | all priced from the trains' | all from the metro's |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| (unnamed) | 936472697 | 21 m | 33 m | 21 m | 0.2% | 0.2% | 0.0% | 73.8% |
| Bankstown City Plza path | 1240198012 | 9 m | 9 m | 167 m | 53.7% | 53.7% | 53.7% | 25.9% |
| (unnamed) | 1504228380 | 16 m | 16 m | 38 m | 46.1% | 46.1% | 46.2% | 0.2% |

No count within 600 m.

### Melbourne: each door's share and the counts within 600 m, under the rule

**Southern Cross Station** (vic:rail:SSS), 97,576 walks a weekday on `bake26`: Metro 9-14 (lines 0, 11, 6, 10, 1, 9);
V/Line 1-8, 8S, 15-16 (lines 2, 3, 5, 7, 4, 8).

| door | node key | metres from every platform | from Metro's | from V/Line's | bake26 | R0 | Metro's riders (69,860) | V/Line's (27,716) | the rule |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Spencer St | 1613259870 | 52 m | 106 m | 52 m | 27.0% | 27.0% | 27.2% | 27.1% | 27.2% |
| Docklands Stadium | 1087145958 | 7 m | 46 m | 7 m | 21.7% | 21.7% | 21.2% | 21.8% | 21.4% |
| Collins St | 1284721096 | 25 m | 25 m | 30 m | 13.9% | 13.9% | 17.3% | 13.5% | 16.2% |
| Bourke St | 2077957592 | 61 m | 151 m | 61 m | 12.9% | 12.9% | 11.5% | 12.9% | 11.9% |
| Spencer St | 1216753914 | 35 m | 121 m | 35 m | 7.5% | 7.5% | 6.6% | 7.5% | 6.8% |
| Bourke St | 947718032 | 57 m | 143 m | 57 m | 6.1% | 6.1% | 5.8% | 6.1% | 5.9% |
| Bourke Street Footbridge (added in city14) | 1486614007 | 1 m | 40 m | 1 m | 2.1% | 2.1% | 4.7% | 2.1% | 3.9% |
| Spencer St | 430967682 | 41 m | 126 m | 41 m | 2.7% | 2.7% | 0.1% | 2.7% | 0.9% |
| Spencer St | 1893005198 | 56 m | 141 m | 56 m | 2.4% | 2.4% | 2.3% | 2.4% | 2.3% |
| Spencer St | 1293541928 | 46 m | 132 m | 46 m | 2.4% | 2.4% | 2.2% | 2.4% | 2.3% |
| Collins St | 1629974719 | 14 m | 18 m | 14 m | 1.2% | 1.2% | 1.0% | 1.5% | 1.2% |

| count within 600 m | metres | count | bake26 (the walks to and from trains) | the rule |
|---|---:|---:|---:|---:|
| Spencer St-Collins St (North) | 153 | 25,339 | 17,359 (11,582) | 17,567 (11,790) |
| I-Hub Southern Cross Station - Bourke Street Entrance - South | 157 | 11,287 | 9,710 (592) | 9,710 (592) |
| Spencer St-Collins St (South) | 161 | 9,928 | 14,623 (7,244) | 14,604 (7,225) |
| I-Hub Southern Cross Station - Bourke Street Entrance - North | 192 | 11,795 | 8,582 (563) | 8,582 (563) |
| Southern Cross Station | 201 | 16,771 | 20,051 (12,514) | 22,229 (14,692) |
| Bourke St - Spencer St (North) | 212 | 16,366 | 10,220 (6,007) | 10,044 (5,831) |
| Southern Cross Bridge, path | 237 | 17,033 | 34,205 (20,728) | 33,912 (20,435) |
| 163 King Street | 357 | 7,338 | 4,833 (259) | 4,833 (259) |
| I-Hub Southern Cross Station - Lonsdale Street Entrance - South | 375 | 16,075 | 8,023 (3,554) | 7,820 (3,351) |
| Mounted on Toilet - Spencer Street, Batman Park | 420 | 7,307 | 9,152 (2,607) | 9,134 (2,589) |
| I-Hub Corner of King Street and Flinders Street (2-6 King) | 452 | 3,536 | 7,338 (801) | 7,336 (799) |
| Victoria Point | 499 | 2,491 | 5,872 (2,006) | 5,790 (1,924) |
| Awning of Nationwide Parking 474 Flinders Street | 512 | 4,581 | 6,603 (4,104) | 6,602 (4,103) |
| COM Pole 2353 - Towards the city, NAB Building | 587 | 2,307 | 8,320 (1,732) | 8,266 (1,678) |
| Docklands, path | 591 | 292 | 577 (0) | 601 (24) |

**Footscray Station** (vic:rail:FSY), 28,590 walks a weekday on `bake26`: Metro 1 (line 2), 2 (4), 5 (5), 6 (0); V/Line
3 (line 1), 4 (line 3).

| door | node key | metres from every platform | from Metro's | from V/Line's | bake26 | R0 | Metro's riders (22,094) | V/Line's (6,496) | the rule |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Irving St | 125700268 | 28 m | 28 m | 36 m | 18.7% | 18.7% | 34.9% | 6.3% | 28.4% |
| Irving St | 22759177 | 12 m | 12 m | 33 m | 29.4% | 29.4% | 29.5% | 29.0% | 29.4% |
| Irving St | 1662029564 | 34 m | 60 m | 34 m | 13.6% | 13.6% | 0.0% | 27.3% | 6.2% |
| McNab Ave | 659130797 | 7 m | 23 m | 7 m | 12.0% | 12.0% | 9.2% | 13.2% | 10.1% |
| Hyde St | 256672332 | 31 m | 31 m | 72 m | 10.8% | 10.8% | 10.9% | 11.9% | 11.1% |
| Hyde St | 1628591846 | 5 m | 5 m | 50 m | 9.0% | 9.0% | 9.0% | 6.0% | 8.3% |
| Irving St | 1451939772 | 17 m | 17 m | 35 m | 4.2% | 4.2% | 4.2% | 3.9% | 4.1% |
| McNab Ave | 1368081168 | 3 m | 15 m | 3 m | 1.0% | 1.0% | 1.0% | 1.0% | 1.0% |
| Hyde St | 1880459242 | 9 m | 9 m | 45 m | 1.0% | 1.0% | 1.0% | 1.0% | 1.0% |
| Irving St | 1752964897 | 18 m | 18 m | 35 m | 0.3% | 0.3% | 0.3% | 0.4% | 0.4% |

No count within 600 m.

**Sunshine Station** (vic:rail:SUN), 10,113 walks a weekday on `bake26`: Metro 1 (line 1), 2 (3); V/Line 3 (line 0), 4
(line 2).

| door | node key | metres from every platform | from Metro's | from V/Line's | bake26 | R0 | Metro's riders (7,508) | V/Line's (2,605) | the rule |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| City Pl | 1597363556 | 14 m | 20 m | 14 m | 36.8% | 36.8% | 36.3% | 38.8% | 36.9% |
| Station Pl | 1805198405 | 22 m | 22 m | 40 m | 36.0% | 36.0% | 36.4% | 34.5% | 35.9% |
| Station Pl | 1466866843 | 27 m | 27 m | 45 m | 15.4% | 15.4% | 15.5% | 15.1% | 15.4% |
| Station Pl | 669816126 | 34 m | 34 m | 52 m | 11.3% | 11.3% | 11.4% | 11.1% | 11.3% |
| City Pl | 2045360401 | 5 m | 24 m | 5 m | 0.3% | 0.3% | 0.3% | 0.3% | 0.3% |
| Station Pl | 190472229 | 30 m | 30 m | 48 m | 0.2% | 0.2% | 0.2% | 0.2% | 0.2% |

No count within 600 m.

**Broadmeadows Station** (vic:rail:BMS), 5,684 walks a weekday on `bake26`: Metro 1 (line 0), 2 (1); V/Line 3 (line 2).

| door | node key | metres from every platform | from Metro's | from V/Line's | bake26 | R0 | Metro's riders (5,269) | V/Line's (415) | the rule |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Railway Cres | 1073958406 | 5 m | 20 m | 5 m | 29.7% | 29.7% | 25.5% | 31.0% | 25.9% |
| Railway Cres | 48311859 | 19 m | 19 m | 32 m | 27.0% | 27.0% | 30.8% | 28.7% | 30.6% |
| Pascoe Vale Rd | 897647194 | 32 m | 32 m | 60 m | 20.7% | 20.7% | 21.0% | 21.5% | 21.0% |
| Pascoe Vale Rd | 1393630789 | 15 m | 15 m | 49 m | 18.8% | 18.8% | 19.0% | 15.3% | 18.7% |
| Pascoe Vale Rd | 1935832320 | 32 m | 32 m | 60 m | 3.7% | 3.7% | 3.8% | 3.5% | 3.7% |

No count within 600 m.

**Essendon Station** (vic:rail:ESD), 8,465 walks a weekday on `bake26`: Metro 2 (line 0), 3 (2); V/Line 1 (line 1).

| door | node key | metres from every platform | from Metro's | from V/Line's | bake26 | R0 | Metro's riders (8,415) | V/Line's (50) | the rule |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Russell St | 1618763868 | 3 m | 18 m | 3 m | 26.9% | 26.9% | 25.0% | 44.9% | 25.1% |
| Rose St | 541771651 | 12 m | 12 m | 36 m | 30.7% | 30.7% | 32.7% | 12.6% | 32.6% |
| Russell St | 1135654163 | 10 m | 25 m | 10 m | 25.4% | 25.4% | 24.8% | 26.2% | 24.8% |
| Rose St | 767329407 | 11 m | 11 m | 35 m | 17.0% | 17.0% | 17.5% | 16.2% | 17.5% |

No count within 600 m.

**Richmond Station** (vic:rail:RMD), 24,792 walks a weekday on `bake26`: Metro 1-4, 7-10 (lines 0, 9, 1, 8, 3, 5, 2, 6);
V/Line 5 (line 7), 6 (line 4).

| door | node key | metres from every platform | from Metro's | from V/Line's | bake26 | R0 | Metro's riders (24,672) | V/Line's (119) | the rule |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Swan St | 582240729 | 73 m | 73 m | 87 m | 41.8% | 41.8% | 41.8% | 40.3% | 41.7% |
| Stewart St | 1730014036 | 12 m | 12 m | 35 m | 36.8% | 36.8% | 36.8% | 20.4% | 36.7% |
| Stewart St | 216150893 | 45 m | 45 m | 55 m | 5.3% | 5.3% | 5.3% | 23.4% | 5.4% |
| Swan St | 1796513576 | 50 m | 50 m | 72 m | 16.2% | 16.2% | 16.2% | 15.9% | 16.2% |

No count within 600 m.

### Sydney's commuters counted twice

No open source gives the purpose of the people set down in the City of Sydney. The Household Travel Survey's published
tables (2020/21 to 2024/25) give journeys by purpose for the residents of Greater Sydney, of each LGA and of each SA3,
by any mode, and its unit records are not open. Where Sydney's scale holds in full on `bake26` (1,540 cells), 1,768,662
people are present on a weekday: jobs 576,681 (33%), people set down 744,740 (42%) and visits 447,241 (25%), and the
figure reads 0.794 walks a person (0.782 on seed 2). Were every person set down already a job or a visit, the bound, it
would read 1.372 (1.350). At Melbourne's share, VISTA's 47.8% of the people set down in the City of Melbourne going to
work, borrowed and not Sydney's, 355,765 would be counted twice, 20.1% of those present, and the figure would read 0.994
(0.979) (`d41/rate41.out`).

## `bake26-city14`: round twenty on N's fourteenth network

Written from a git archive of d899c1c (round twenty: the price from the nearest platform, the clause on the seeds' mean,
the stations on fragments, the platforms in the bake's metres) on `city14-pristine` (N's `city14` cloned with `cp -cR`:
Melbourne 9524d42afd, network 0ad7ced4a4; Sydney 82dc5813c1, network f35fbd748a) in new folders, in `bake25`'s order
(`d40/c14/chain40.sh`): seed 1 with `--stage fit --parameters` (`bake26-city14-fit`, which it leaves as it found it),
seed 2 with `--parameters` (`bake26-city14-seed2`), then seed 1 again without `--parameters` from its cached loads
(`bake26-city14`), so that its words take the mean. Both seeds began afresh: the network and the code are new, so seed 1
opens a new pair. The code copy holds Melbourne's timetable (`.geo/melbourne/misc/ptv-gtfs.zip`), which round twenty
still reads for a station without platforms; on `city14` none needs it. The earlier bake folders are as they were. The
measures ran after the chain, in a clone of the code copy (`d40/mroot`). The bake's whole `parameters.json` is in the
notes folder (`model-M-parameters-bake26.json`); the branch's is `bake22`'s.

What `city14` changes from `city13` (N's round 28, 4a4ed05): the platforms as the map draws them, so a closed outline is
the rule; Flinders Street's Platform 14 and Martin Place's metro platform 3 are in; 25 doors are added, 20 at 11 Sydney
stations and 5 at Melbourne Central and Southern Cross; Metro West's platforms are gone from Wynyard and Olympic Park.
Sydney's walking tiles are `city13`'s byte for byte; Melbourne's differ in two, where Southern Cross's added door
1486614007 is marked a station's entrance.

**1. The proofs** (`d40/c14/proof40.sh`, `check-*.out`, `proof40.out`). All four writes pass the review's check
(`check_write.py`: all checks pass), and `validate.ts` finds a good movement file in each `movement.json` and a good
parameters file in each of the four `parameters.json` the runs with `--parameters` wrote and in the code copy's at the
end. `bake26-city14-fit` differs from `city14-pristine` in no file, and `diff -rq` finds 0 files differing between
`city14-pristine` and N's `city14` in either city after the chain. The written versions: Melbourne b6af4f806b (seed 1)
and 5323dae5a7 (seed 2), Sydney 1cff327e7b and 1d699b3466. The code copy's file at the end is seed 2's but for
`pullUnder`'s `written`, [1, 2] in each city: seed 1's write closes the pair.

| Melbourne | `bake25-city12`, seeds 1 and 2 | `bake26-city14`, seeds 1 and 2 |
|---|---|---|
| The centre's scale | 2.7223, 2.7256 | 2.6782, 2.6866 |
| Walks a person, each seed's own | 1.558, 1.560 | 1.534, 1.539 |
| The figure found; written | 1.559, the mean of the two; 1.6, kept | 1.5365, the mean of the two; 1.6, kept |
| The knot (sites, places) | 107,306 and 107,303 (121, 96) | 107,173 and 107,169 (121, 96) |
| Cells where the scale holds in full | 531 | 532 |
| Walking, left out: within ×2 (×3) | 84 (103), 85 (103) of 121 | 85 (104), 86 (104) of 121 |
| median, rms log | 0.923, 0.9782; 0.919, 0.9831 | 0.921, 0.9749; 0.935, 0.9800 |
| Near a station the model lacks: within ×2 (×3); rms log | 5 (7) of 14 on both; 2.3998, 2.3960 | 5 (7) of 14 on both; 2.4078, 2.4037 |
| Every walking site the fit was not shown: within ×2 (×3) | 98 (120), 98 (120) of 154 | 99 (121), 99 (121) of 154 |
| rms log | 1.4677, 1.4725 | 1.4674, 1.4724 |
| Walking sites apart from the fit; counts with no link | 25; 20 | 25; 20 |
| The model's km to the survey's | ×2.025, ×2.028 | ×2.035, ×2.038 |
| Walking links written observed; tied | 196; 37,009 on both | 196; 37,009 on both |
| Walking people-km a weekday | 5,146,540, 5,154,248 | 5,170,951, 5,179,621 |
| Riding's form | as laid, on both | as laid, on both |
| Riding, left out: within ×2 (×3); rms log | 19 (27), 17 (27) of 50; 1.9194, 1.9234 | the same |
| Riding, every site the fit was not shown: within ×2 (×3) | 71 (90), 69 (90) of 139 | the same |
| Riding's km to the survey's | ×1.380 on both | ×1.380 on both |
| Riding links written observed; tied | 68; 9,071 | 68; 9,071 |
| Riding people-km a weekday | 1,176,275, 1,176,201 | 1,176,275, 1,176,201 |
| Riding counts with no link | 22 | 22 |
| The walks to trains: the decay; mean walk | 2.594/km; 0.699 km | 2.378/km; 0.686 km |
| The walks to trains' people-km a weekday, seed 1 | 682,414 | 727,397 |

| Sydney | `bake25-city12`, seeds 1 and 2 | `bake26-city14`, seeds 1 and 2 |
|---|---|---|
| The centre's scale | 1.2471, 1.2610 | 1.2108, 1.1919 |
| Walks a person, each seed's own | 0.819, 0.827 | 0.794, 0.782 |
| The figure found; written | 0.823, the mean of the two; 0.8, beyond the band | 0.788, the mean of the two; 0.8, beyond the band |
| The knot (sites, places) | 68,629 (114, 112) and 69,365 (115, 113) | 69,608 and 69,611 (115, 113) |
| Cells where the scale holds in full | 1,571 and 1,548 | 1,540 |
| Walking, left out: within ×2 (×3) | 80 (101) of 114, 83 (101) of 115 | 83 (101), 83 (101) of 115 |
| median, rms log | 1.100, 0.8723; 1.085, 0.8973 | 1.127, 0.8802; 1.121, 0.8978 |
| Every walking site the fit was not shown: within ×2 (×3) | 83 (106) of 123, 86 (106) of 124 | 86 (106), 86 (106) of 124 |
| rms log | 0.9798, 0.9961 | 0.9901, 1.0016 |
| Walking sites apart from the fit; counts with no link | 4 and 3; 1 | 3; 1 |
| The model's km to the survey's | ×1.599, ×1.601 | ×1.615, ×1.612 |
| Walking links written observed; tied | 241; 46,715 on both | 241; 46,715 on both |
| Walking people-km a weekday | 6,926,944, 6,934,491 | 6,995,153, 6,983,839 |
| Riding's form | as laid, on both | as laid, on both |
| Riding, left out: within ×2 (×3) of 110 | 67 (86), 68 (85) | 67 (86), 68 (85) |
| Riding links written observed; tied | 0; 29,972 on both | 0; 29,972 on both |
| Riding people-km a weekday | 737,142, 737,085 | 737,142, 737,085 |
| The walks to trains: the decay; mean walk | 2.089/km; 0.720 km | 1.861/km; 0.704 km |
| The walks to trains' people-km a weekday, seed 1 | 1,327,568 | 1,423,916 |

(`d40/rep27-b26.out`, round thirteen's `rep27.py` on the four reports and pages; `d40/rep40x.out`;
`d40/cmp/cmp40-*.out`; the decays from the fit's logs, `d40/c14/*-B26c14-fit.log`.) The decay of the walks to trains is
found afresh and falls in both cities, Melbourne's to 2.378 a km, the decay measure 2 found on stand-in platforms (a
mean walk of 686 m against the survey's 695), and Sydney's to 1.861 (704 m against 712). The walk the decay is held to
counts each door's price, and the doors now cost less, so more of each walk lies on the streets: the walks to trains'
people-km rise by 6.6% in Melbourne and 7.3% in Sydney. Riding is `bake25`'s in both cities, every riding input being
the same.

**2. The figure and the clause.** Melbourne's seeds find 1.534 and 1.539 walks a person. Their mean, 1.5365, lies 0.064
below the kept 1.6, inside the band of half a tenth and a third of a tenth (0.0833): the second seed keeps 1.6. Sydney's
seeds find 0.794 and 0.782. The kept figure the chain began from is the branch's, 0.7 (`bake25`'s 0.8 was written only
in its code copy), and their mean, 0.788, lies 0.088 above it, 0.005 beyond the band's edge (0.7833): the second seed
writes 0.8 and keeps it (`sentenceFigure.sydney.value` 0.8, `lastBake` 0.788 with both seeds). From `bake25`'s 0.8 the
mean would lie 0.012 below, inside the band, so either way the figure is 0.8.

The clause is judged on the mean of the two seeds' centre scales (`centreRate.clauseScale`, `clauseFrom` "the mean of
the first two seeds' centre scales"). Melbourne's seeds find 2.6782 and 2.6866, judged on 2.6824; Sydney's 1.2108 and
1.1919, judged on 1.2014, below the line at ×1.25, where `bake25`'s two seeds stood either side of it. Both seeds' pages
say the same in each city. Melbourne's page:

> The model is fitted to walking counted on streets in the City of Melbourne. Where as many people are about as on most
> of those streets, the counts find more people on foot than Victoria's household travel survey records, and the model
> lays 1.6 short walks a day about a centre for every job there, every visit to a shop or place to eat and every arrival
> by public transport; it lays fewer where fewer are about, and where fewer are about than on any street it was fitted
> to, the rate is an assumption. Over the whole city the model walks twice the kilometres the survey records.

Sydney's page:

> The model is fitted to walking counted on streets in the City of Sydney and two other councils. Where as many people
> are about as on most of those streets, the counts find more people on foot than the New South Wales Household Travel
> Survey records, and the model lays eight short walks a day about a centre for every ten jobs, visits to shops and
> places to eat, and arrivals by public transport there; where fewer are about than on any street it was fitted to, the
> rate is an assumption. Over the whole city the model walks 1.6 times the kilometres the survey records.

Melbourne's is `bake25`'s word for word. Sydney's is `bake25`'s seed 1 page; its seed 2 page had the clause. Riding's
`fit.ride.how` is absent on every page, as on `bake25`.

**3. The tied counts.** The two seeds give every link the same basis in both cities and both modes
(`d40/cmp/cmp40-*.out`): Melbourne's walking ties 37,009 links on both, its riding 9,071; Sydney's walking 46,715, its
riding 29,972, each `bake25`'s. Of the estimated walking links of 1,000 or more a weekday, 81.6% and 97.1% lie within
×1.1 and ×1.25 of each other between the seeds in Melbourne (`bake25` 81.4%, 97.1%), 82.7% and 98.0% in Sydney (82.4%,
97.9%). The counts carrying only themselves are `bake25`'s: Melbourne's Swanston Street steps, Arden's steps (0.0053 of
a walk at scale one), Garden Courtyard's northwest path and Man With The Donkey's entrance, Moreland Street and Edge for
riding; Sydney's Craigend Road (0.177, from 0.155), George and Margaret Streets' junction and the Falcon Street bridge
for riding. No walking count lies in the fade's band; Sydney's riding keeps its three with `bake25`'s pulls (Missenden
Road 0.102, the M4 Cycleway at Holroyd 0.994, the Captain Cook Bridge 0.765). Sydney's Hyde Park, near the corner of
Park and Elizabeth Streets (3,784 counted), stays in the fit on both seeds, its share of walking on its way 0.523 and
0.548 (`bake25` 0.494, apart, and 0.522), so both seeds fit 115 sites. Melbourne's 25 sites apart are `bake25`'s; Yarra
Promenade West's path, apart, now lists in `nearTheHalf` (0.432 and 0.430).

**4. Melbourne's riding is written as laid**, on both seeds. Its riding loads are `bake25`'s, and so is every riding
scale: the fitted form puts work at ×0.2517 and recreation at ×3.9962 (seed 2 ×0.2618, ×3.9295), each within a tenth of
its bound, so each stands at it and the form is not written. Every fitted scale, with its distance from its bound (the
factor to a quarter or to four times its laid level, the nearer; under ×1.1 it stands at the bound):

| City, mode: form | Scale | Seed 1 | Seed 2 |
|---|---|---|---|
| Melbourne walk: level | walk.amenity | 4 (at its bound) | 4 (at its bound) |
| Melbourne walk: centre (written) | walk.centre | 2.6782 (×1.494) | 2.6866 (×1.489) |
| Melbourne walk: beside | walk.amenity; walk.centre | 4 (at its bound); 2.6152 (×1.530) | 4 (at its bound); 2.6235 (×1.525) |
| Melbourne ride: level | all three | 0.8498 (×3.399) | 0.8556 (×3.422) |
| Melbourne ride: fit | work; errands; recreation | 0.2517 (×1.007); 1.1998 (×3.334); 3.9962 (×1.001) | 0.2618 (×1.047); 1.2012 (×3.330); 3.9295 (×1.018) |
| Sydney walk: level | walk.amenity | 4 (at its bound) | 4 (at its bound) |
| Sydney walk: centre (written) | walk.centre | 1.2108 (×3.304) | 1.1919 (×3.356) |
| Sydney walk: beside | walk.amenity; walk.centre | 4 (at its bound); 1.1741 (×3.407) | 4 (at its bound); 1.1553 (×3.462) |
| Sydney ride: level | all three | 1.3007 (×3.075) | 1.3030 (×3.070) |
| Sydney ride: fit | work; errands; recreation | 0.5733 (×2.293); 2.6308 (×1.520); 4 (at its bound) | 0.5999 (×2.400); 2.5563 (×1.565); 4 (at its bound) |

Both cities write walking's centre form and riding as laid on both seeds; no written scale lies within a tenth of its
bound.

**5. The doors** (`d40/py/doors40.py`, `doors40.out`). Each station's walks to and from trains a weekday split among the
doors they begin at, from the report's `doors`: `bake25` (priced from the platforms' middle, on `city12`) beside
`bake26` (from the nearest platform, on `city14`). A door is its node key, the same on both networks. Its metres are the
report's, which gives them only for a door some walk begins at, so a door that took none shows "–". Each station's walks
are the same on both bakes and both seeds. Doors under 1% on all four are summed in the rest.

Flinders Street, 126,052 walks:

| Door (S's entrance within 30 m) | Node | From the nearest platform | From the platforms' middle (`bake25`) | `bake25`, seeds 1 and 2 | `bake26`, seeds 1 and 2 |
|---|---:|---:|---:|---:|---:|
| Elizabeth St | 1534711515 | 9 m | 141 m | 35.5%, 35.8% | 44.2%, 43.7% |
| Flinders St, the steps under the clocks | 368780258 | 3 m | 82 m | 31.2%, 31.5% | 28.9%, 29.1% |
| Swanston St | 1589426241 | 0 m | 70 m | 10.5%, 10.6% | 8.3%, 8.3% |
| Yarra River, the underpass's door | 1822154002 | 6 m | 165 m | 5.0%, 5.0% | 9.6%, 9.5% |
| Campbell Arcade's stair in Degraves Street | 101319034 | 85 m | 144 m | 6.3%, 6.5% | 4.6%, 4.5% |
| Campbell Arcade | 1185270925 | – | 112 m | 4.5%, 4.0% | 0%, 0% |
| Swanston St | 186799121 | 3 m | 71 m | 2.3%, 2.1% | 1.1%, 1.0% |
| Campbell Arcade | 910867991 | 38 m | 94 m | 2.0%, 2.0% | 1.6%, 1.6% |
| Yarra River | 2020072906 | 2 m | 131 m | 1.8%, 1.7% | 0.0%, 0.0% |
| Elizabeth St | 876486434 | 7 m | – | 0%, 0% | 1.1%, 1.6% |
| the rest | | | | 0.8%, 0.8% | 0.7%, 0.7% |

Southern Cross, 97,576 walks:

| Door | Node | From the nearest platform | From the platforms' middle (`bake25`) | `bake25`, seeds 1 and 2 | `bake26`, seeds 1 and 2 |
|---|---:|---:|---:|---:|---:|
| Spencer St | 1613259870 | 52 m | 209 m | 21.1%, 21.1% | 27.0%, 27.0% |
| Docklands Stadium | 1087145958 | 7 m | 104 m | 24.9%, 24.8% | 21.7%, 21.6% |
| Collins St | 1284721096 | 25 m | 183 m | 11.9%, 12.0% | 13.9%, 14.1% |
| Bourke St | 2077957592 | 61 m | 148 m | 12.9%, 13.1% | 12.9%, 13.0% |
| Bourke St | 947718032 | 56 m | 138 m | 9.6%, 9.3% | 6.1%, 6.0% |
| Spencer St | 1216753914 | 35 m | 153 m | 8.1%, 8.1% | 7.5%, 7.4% |
| Spencer St | 1893005198 | 56 m | 135 m | 4.8%, 4.7% | 2.4%, 2.4% |
| Spencer St | 430967682 | 41 m | 142 m | 3.1%, 3.1% | 2.7%, 2.7% |
| Spencer St | 1293541928 | 46 m | 135 m | 2.8%, 2.8% | 2.4%, 2.4% |
| added: Bourke Street Footbridge | 1486614007 | 1 m | – | 0%, 0% | 2.1%, 2.1% |
| Collins St | 1629974719 | 14 m | 175 m | 0.9%, 0.9% | 1.2%, 1.0% |
| the rest | | | | 0.0%, 0.0% | 0.0%, 0.1% |

Melbourne Central, 74,982 walks:

| Door | Node | From the nearest platform | From the platforms' middle (`bake25`) | `bake25`, seeds 1 and 2 | `bake26`, seeds 1 and 2 |
|---|---:|---:|---:|---:|---:|
| Elizabeth St | 1566200787 | 38 m | 106 m | 25.3%, 25.8% | 42.5%, 42.6% |
| Swanston St | 397407134 | 61 m | 128 m | 31.3%, 31.1% | 32.1%, 31.9% |
| La Trobe St | 1207791620 | 9 m | 20 m | 17.3%, 16.6% | 7.0%, 7.0% |
| added: Swanston Street | 998939529 | 30 m | – | 0%, 0% | 13.4%, 13.5% |
| La Trobe St | 1937125282 | 6 m | 28 m | 12.2%, 13.0% | 1.4%, 1.4% |
| Baskerville La | 1986567870 | 17 m | 37 m | 12.5%, 12.4% | 3.0%, 3.0% |
| Menzies Alley | 1343941368 | 42 m | 72 m | 1.4%, 1.1% | 0.6%, 0.6% |

Parliament, 49,414 walks:

| Door | Node | From the nearest platform | From the platforms' middle (`bake25`) | `bake25`, seeds 1 and 2 | `bake26`, seeds 1 and 2 |
|---|---:|---:|---:|---:|---:|
| Bourke St | 1128383762 | 7 m | 65 m | 52.8%, 52.8% | 29.8%, 30.2% |
| Spring St | 543609278 | 71 m | 157 m | 30.4%, 30.1% | 29.8%, 29.1% |
| Ulster Lane | 268524440 | 129 m | – | 0%, 0% | 21.0%, 20.6% |
| Spring St | 1283938038 | 63 m | 150 m | 7.3%, 7.6% | 9.3%, 10.0% |
| Nicholson St | 488543604 | 87 m | 174 m | 7.1%, 7.1% | 7.8%, 7.8% |
| Macarthur St | 1919575179 | 81 m | 155 m | 2.4%, 2.4% | 2.4%, 2.4% |

At Flinders Street and Parliament each door's share is measure 2's to a tenth of a point: `city14` lists Platform 14, 3
m from the steps under the clocks, as the stand-ins did. At Southern Cross the added footbridge door takes 2.1%, which
Bourke Street's door 947718032 gave up (8.2% under measure 2); every other door is measure 2's. At Melbourne Central the
added Swanston Street entrance takes 13.4%, most of it from Baskerville Lane (9.2% under measure 2, now 3.0%) and the La
Trobe Street door 1937125282 (4.4%, now 1.4%).

The doors round 28 added in Melbourne (N's names), each station's split on `bake26`:

| Station | Entrance | Node | From the nearest platform | Share, seeds 1 and 2 | Walks a weekday, seeds 1 and 2 |
|---|---|---:|---:|---:|---:|
| Melbourne Central | Swanston Street | 998939529 | 30 m | 13.4%, 13.5% | 10,033, 10,085 |
| Southern Cross | Bourke Street Footbridge (15.8 m along it) | 1486614007 | 1.2 m | 2.1%, 2.1% | 2,088, 2,088 |
| Southern Cross | Bourke Street Footbridge | 549300650 | 0.0 m | none | none |
| Southern Cross | Collins Street | 1470756514 | 0.2 m | none | none |
| Southern Cross | Spencer Street | 1919042697 | 9.1 m | none | none |

The three that take none are joined, outside the gates and on the main piece (`d40/py/zero40.py`, `reach40.py`,
`win40.py`). The footbridge's node 549300650 ends a 7.5 m stub whose only way on passes the added door 1486614007, 7.7 m
off. Collins Street's and Spencer Street's are the cheapest way out, price and walk together, for 31 and 28 of the
11,762 walking nodes within 1.5 km, those about themselves; every walk the model lays ends where another door is
cheaper. Their metres here are measured from `city14`'s platforms as the model prices.

Town Hall, 145,000 walks:

| Door | Node | From the nearest platform | From the platforms' middle (`bake25`) | `bake25`, seeds 1 and 2 | `bake26`, seeds 1 and 2 |
|---|---:|---:|---:|---:|---:|
| George St stairs exit 2 | 835478853 | 6 m | 43 m | 28.7%, 27.2% | 12.3%, 14.0% |
| George St stairs exit 5 | 1710249996 | 14 m | 60 m | 5.0%, 6.1% | 23.3%, 23.1% |
| (unnamed) | 1880379078 | 26 m | 85 m | 13.1%, 14.5% | 22.0%, 21.6% |
| (unnamed) | 1948588398 | 43 m | 113 m | 14.0%, 14.1% | 15.3%, 15.4% |
| George St stairs exit 5 | 1370303071 | – | 36 m | 14.5%, 14.7% | 0%, 0% |
| George St stairs exit 4 | 1077752338 | 2 m | 77 m | 8.1%, 8.2% | 11.8%, 12.1% |
| George St stairs exit 5 | 1916718289 | 10 m | 22 m | 9.7%, 8.3% | 0.1%, 0.1% |
| added: (ref 1, level −1) | 248705504 | 1 m | – | 0%, 0% | 7.3%, 6.2% |
| 3 | 1351351893 | 84 m | 169 m | 0.3%, 0.3% | 5.1%, 4.8% |
| George St stairs exit 2 | 1454211138 | – | 46 m | 2.9%, 2.8% | 0%, 0% |
| George St stairs exit 2 | 1093952189 | 6 m | 16 m | 2.9%, 2.9% | 2.3%, 2.3% |
| added: Town Hall (ref 2) | 1388084949 | 6 m | – | 0%, 0% | 0.0%, 0.0% |
| the rest | | | | 0.8%, 0.8% | 0.6%, 0.6% |

Wynyard, 105,495 walks:

| Door | Node | From the nearest platform | From the platforms' middle (`bake25`) | `bake25`, seeds 1 and 2 | `bake26`, seeds 1 and 2 |
|---|---:|---:|---:|---:|---:|
| Carrington St path exit 1 | 302029189 | 31 m | 48 m | 28.7%, 28.3% | 10.4%, 10.3% |
| York St path exit 3 | 1254786147 | 5 m | 41 m | 13.3%, 13.7% | 23.9%, 22.1% |
| 3 | 1373936634 | 29 m | 56 m | 13.3%, 13.7% | 14.0%, 16.0% |
| 2 | 1256237090 | 112 m | 126 m | 15.1%, 15.1% | 11.2%, 11.1% |
| Jamison St path | 1673473649 | 93 m | 175 m | 5.0%, 5.0% | 10.8%, 10.8% |
| 3 | 555332476 | 72 m | 105 m | 7.9%, 7.7% | 7.9%, 7.9% |
| Clarence St path exit 4 | 1604513947 | – | 78 m | 7.4%, 6.9% | 0%, 0% |
| added: MetCentre | 379210223 | 68 m | – | 0%, 0% | 6.1%, 5.8% |
| added: MetCentre | 184140554 | 118 m | – | 0%, 0% | 5.3%, 5.3% |
| Napoleon St path | 1734200786 | 161 m | 198 m | 4.8%, 4.8% | 4.9%, 4.9% |
| Wynyard | 639363226 | 117 m | 138 m | 4.0%, 4.1% | 1.9%, 1.9% |
| added: MetCentre | 87356782 | 128 m | – | 0%, 0% | 3.1%, 3.6% |
| the rest | | | | 0.5%, 0.7% | 0.4%, 0.3% |

Martin Place, 74,189 walks:

| Door | Node | From the nearest platform | From the platforms' middle (`bake25`) | `bake25`, seeds 1 and 2 | `bake26`, seeds 1 and 2 |
|---|---:|---:|---:|---:|---:|
| added: Castlereagh Street South | 606570409 | 14 m | – | 0%, 0% | 48.3%, 48.3% |
| added: Hunter Street | 1275921255 | 8 m | – | 0%, 0% | 29.8%, 29.5% |
| added: Hunter Street | 484651037 | 8 m | – | 0%, 0% | 11.0%, 11.2% |
| Elizabeth St stairs exit 6 | 466087977 | 14 m | 73 m | 34.2%, 34.3% | 3.8%, 3.8% |
| Elizabeth St stairs exit 5 | 1226217457 | 0 m | 27 m | 25.0%, 25.1% | 0.8%, 0.8% |
| Martin Place | 273917248 | – | 45 m | 21.8%, 22.1% | 0%, 0% |
| Hunter Street-Martin Place Tunnel (not open; off `city13`'s list and `city14`'s) | 1470076646 | – | 156 m | 13.1%, 12.5% | 0%, 0% |
| Macquarie St stairs exit 1 | 1035427871 | 6 m | 92 m | 5.0%, 4.9% | 5.6%, 5.6% |
| Phillip St lift exit 4 | 541647686 | 1 m | 68 m | 0.9%, 1.1% | 0.5%, 0.5% |
| the rest | | | | 0.0%, 0.1% | 0.2%, 0.3% |

Central, 173,101 walks:

| Door | Node | From the nearest platform | From the platforms' middle (`bake25`) | `bake25`, seeds 1 and 2 | `bake26`, seeds 1 and 2 |
|---|---:|---:|---:|---:|---:|
| Lee St path exit 7 | 1589477097 | 38 m | 218 m | 21.8%, 21.8% | 24.4%, 24.4% |
| Elizabeth St stairs | 1372576870 | 13 m | 139 m | 4.8%, 4.9% | 21.8%, 20.6% |
| Eddy Ave escalators | 2027908001 | 53 m | 176 m | 20.5%, 20.5% | 19.4%, 19.5% |
| Elizabeth St ramp exit 4 | 1308767310 | 36 m | 130 m | 16.5%, 16.4% | 1.3%, 2.8% |
| Chalmers St stairs exit 6 | 1849780952 | 22 m | 199 m | 10.3%, 10.3% | 12.6%, 12.6% |
| Eddy Ave lift exit 3 | 1819933154 | 8 m | 35 m | 11.6%, 11.7% | 0.1%, 0.1% |
| Pitt St path exit 1 | 1596664069 | 20 m | 160 m | 1.0%, 1.4% | 10.9%, 11.1% |
| Eddy Ave stairs | 1172166746 | 60 m | 184 m | 11.0%, 10.6% | 7.6%, 7.3% |
| (unnamed) | 2071327673 | 15 m | 148 m | 1.4%, 1.3% | 0.9%, 0.7% |
| (unnamed) | 1022358031 | 14 m | 145 m | 1.1%, 1.1% | 0.9%, 0.9% |
| added: Exit 2: Eddy Ave | 537554147 | 29 m | – | 0%, 0% | 0.0%, 0.0% |
| the rest | | | | 0.0%, 0.0% | 0.0%, 0.1% |

St James, 14,057 walks:

| Door | Node | From the nearest platform | From the platforms' middle (`bake25`) | `bake25`, seeds 1 and 2 | `bake26`, seeds 1 and 2 |
|---|---:|---:|---:|---:|---:|
| St James | 1721928780 | 55 m | 138 m | 40.2%, 40.3% | 42.7%, 42.7% |
| Elizabeth St lift | 1795411136 | 113 m | 127 m | 27.6%, 25.3% | 24.6%, 22.2% |
| James Rd stairs | 835362353 | 24 m | 106 m | 17.0%, 17.0% | 19.8%, 19.8% |
| Elizabeth St stairs | 201318986 | 119 m | 132 m | 15.2%, 17.4% | 12.9%, 15.2% |

Kings Cross, 24,753 walks:

| Door | Node | From the nearest platform | From the platforms' middle (`bake25`) | `bake25`, seeds 1 and 2 | `bake26`, seeds 1 and 2 |
|---|---:|---:|---:|---:|---:|
| Victoria St lift | 1510178407 | 15 m | 36 m | 78.2%, 78.7% | 67.8%, 67.9% |
| added: Darlinghurst Road | 135982286 | 43 m | – | 0%, 0% | 28.2%, 28.5% |
| Victoria St stairs | 1437429576 | 50 m | 59 m | 21.8%, 21.3% | 3.9%, 3.6% |

In Sydney the added doors move the splits more than the price does. At Martin Place, whose one entry holds the trains
and the metro (S's `feeds`, `tfnsw-trains` and `tfnsw-metro`, both 200030), the metro's three entrances at Castlereagh
and Hunter Streets take 89% of the walks: every rider is priced from the nearest of all its platforms, and `city14`
lists the metro's platform 3 beside platform 4. Elizabeth Street's exits 5 and 6, 0 m and 14 m from the platforms, fall
from 59% to 4.6%, and the door the stand-ins favoured, the Hunter Street-Martin Place Tunnel, is off the list, not open.
At Wynyard the three MetCentre entrances take 14.5%, most of it from Carrington Street's exit 1 (19.6% under measure 2,
now 10.4%). At Kings Cross the Darlinghurst Road entrance takes 28%, most of it from Victoria Street's stairs. At Town
Hall the entrance taken from Gadigal (248705504) takes 7.3%, from George Street's exit 2 and "3" (16.0% and 7.4% under
measure 2, now 12.3% and 5.1%). Central's split is measure 2's within half a point: the Elizabeth Street stairs lie 13 m
from `city14`'s platforms, as from the stand-ins' outline (43 m from `city13`'s walked ways).

The doors round 28 added in Sydney (N's names), each station's split on `bake26`:

| Station | Entrance | Node | From the nearest platform | Share, seeds 1 and 2 | Walks a weekday, seeds 1 and 2 | The station's walks |
|---|---|---:|---:|---:|---:|---:|
| Martin Place | Castlereagh Street South | 606570409 | 14 m | 48.3%, 48.3% | 35,841, 35,855 | 74,189 |
| Martin Place | Hunter Street | 1275921255 | 8 m | 29.8%, 29.5% | 22,071, 21,908 | 74,189 |
| Martin Place | Hunter Street | 484651037 | 8 m | 11.0%, 11.2% | 8,139, 8,279 | 74,189 |
| Barangaroo | Hickson Road | 916982723 | 16 m | 9.1%, 9.2% | 1,307, 1,318 | 14,342 |
| Central | Exit 2: Eddy Ave | 537554147 | 29 m | 0.0%, 0.0% | 52, 52 | 173,101 |
| Town Hall | Town Hall (ref 2) | 1388084949 | 6 m | 0.0%, 0.0% | 58, 14 | 145,000 |
| Town Hall | (ref 1, level −1) | 248705504 | 1 m | 7.3%, 6.2% | 10,541, 8,961 | 145,000 |
| Wynyard | MetCentre | 379210223 | 68 m | 6.1%, 5.8% | 6,446, 6,108 | 105,495 |
| Wynyard | MetCentre | 184140554 | 118 m | 5.3%, 5.3% | 5,633, 5,633 | 105,495 |
| Wynyard | MetCentre | 87356782 | 128 m | 3.1%, 3.6% | 3,281, 3,777 | 105,495 |
| Kings Cross | Darlinghurst Road | 135982286 | 43 m | 28.2%, 28.5% | 6,993, 7,047 | 24,753 |
| Domestic Airport | Parking (P1) | 782127235 | 3 m | 65.3%, 65.3% | 10,498, 10,507 | 16,081 |
| Domestic Airport | Terminal 3 | 373736309 | 91 m | 16.0%, 16.0% | 2,575, 2,571 | 16,081 |
| North Sydney | (no name) | 1698374806 | 23 m | 23.0%, 22.5% | 4,520, 4,413 | 19,642 |
| North Sydney | Greenwood Plaza | 2004528286 | 245 m | 30.0%, 30.2% | 5,891, 5,938 | 19,642 |
| Victoria Cross | Miller Street North Entrance | 1766974314 | 77 m | 23.6%, 23.6% | 6,937, 6,937 | 29,345 |
| Victoria Cross | Miller St (South) entrance | 1518073863 | 85 m | 46.2%, 46.2% | 13,546, 13,546 | 29,345 |
| Victoria Cross | Dension St Entrance | 809481006 | 106 m | 30.2%, 30.2% | 8,862, 8,862 | 29,345 |
| Parramatta | Exit 4: Darcy Street | 1783762921 | 24.6 m | none | none | 80,373 |
| Tallawong | (no name) | 383249322 | 11 m | 20.5%, 20.6% | 3,280, 3,297 | 15,998 |

Victoria Cross's three take every walk: `city12` listed one door for it, 113.5 m from its platforms' middle, which takes
none now. North Sydney's Greenwood Plaza, 245 m from its platforms (N flags it as nearer Victoria Cross's), costs 263 m
and still takes 30% of the station's walks. Parramatta's Exit 4 is the cheapest way out for 20 of the 7,232 walking
nodes within 1.5 km, those about itself: a walk from it past its neighbour 313413829, 29.5 m along the links, costs 3.7
m more than one from that door, which takes 16%. Central's Exit 2 and Town Hall's ref 2 entrance are the cheapest way
out for 80 of 18,032 and 26 of 17,283 walking nodes within 1.5 km, and take 52 and 58 walks.

**6. The counts beside the doors**, a weekday, with each report's model at the site and its trains' riders at scale one
in brackets (measure 2's sites):

| Site | Count | `bake25`, seed 1 | `bake26`, seed 1 | `bake26`, seed 2 |
|---|---:|---:|---:|---:|
| Collins Place (North) | 6,648 | 2,200 (449) | 5,028 (3,287) | 4,536 (2,973) |
| La Trobe St (North) | 6,936 | 9,539 (5,623) | 4,494 (712) | 4,422 (662) |
| Flinders La-Swanston St (West) | 34,986 | 40,630 (30,639) | 37,201 (27,544) | 34,922 (25,974) |
| Flinders Ln -Degraves St (Crossing) | 6,111 | 7,233 (3,795) | 6,207 (2,917) | 6,268 (2,833) |
| Flinders St (South) | 11,514 | 6,535 (54) | 6,347 (67) | 6,350 (61) |
| Elizabeth St - Flinders St (East) - New footpath | 27,067 | 19,100 (10,938) | 20,987 (13,014) | 20,409 (12,819) |
| Flinders St- ACMI | 6,904 | 9,709 (3,085) | 8,258 (1,732) | 7,916 (1,592) |
| Southern Cross Bridge, path | 17,033 | 37,276 (23,468) | 34,205 (20,728) | 34,229 (20,693) |
| I-Hub Southern Cross Station - Bourke Street Entrance - North | 11,795 | 8,669 (475) | 8,582 (563) | 8,041 (532) |
| I-Hub Southern Cross Station - Bourke Street Entrance - South | 11,287 | 9,813 (481) | 9,710 (592) | 10,268 (582) |
| Swanston St, crossing, south | 5,634 | 4,587 (837) | 4,721 (989) | 5,025 (1,025) |
| The underpass's gates (Flinders Underpass - Myki Barriers): the walks beginning at the underpass's doors | 10,734 | 8,584 | 13,513 | 13,992 |
| George Street, Between Martin Place and Hunter Street | 64,353 | 42,688 (13,971) | 42,131 (13,934) | 41,375 (13,816) |
| Druitt Street, Between Clarence Street and York Street | 31,710 | 47,400 (26,109) | 52,658 (31,770) | 52,898 (32,565) |
| Elizabeth Street, Between King Street and Market Street | 9,056 | 26,336 (16,084) | 17,335 (7,189) | 16,963 (7,324) |
| Margaret Street, Between Clarence Street and Kent Street | 13,610 | 26,903 (11,765) | 30,436 (15,511) | 30,275 (15,446) |
| Darlinghurst Road, Between Farrell Avenue and Tewkesbury Avenue | 5,355 | 6,843 (2,098) | 6,874 (2,201) | 6,810 (2,269) |

Each of Melbourne's twelve is measure 2's within 3.5% (the underpass's 13,513 to the walk), so its price on stand-in
platforms foretold the bake. Of Sydney's five, Elizabeth Street falls by a third, nearer its count, Martin Place's
riders leaving by the metro's entrances (item 10); Druitt and Margaret Streets stay near measure 2's, further from their
counts.

**7. The paid sides and the doors in the report.** `paidSides` is `bake25`'s: Melbourne 706 walking links, 6.19 km, 463
nodes only they meet, 102 nodes in pieces they cut off (0.37 km of links); Sydney 2,235 links, 18.52 km, 1,466 inside
and 435 cut off (2.22 km); the same on both seeds. `doorsLeftOut` is empty in both cities. `doorsOnFragments`: Box Hill,
its one door off the main piece, falls back to the nearest nodes (`fellBack`); Banksia passes over 1 of its 4 doors and
Hurstville 2 of 6, each joining its others. On `city12` round twenty's measure also named Dandenong and Flemington
Racecourse, whose doors `city14` joins. Joined by the 400 m rule (`withoutDoors`): Caroline Springs, whose entry the
bake lists no doors for; none in Sydney. Priced from the platforms' middle (`fromMiddle`): none in either city. Priced
from their point (`fromPoint`): none in Melbourne, where `bake25` priced six V/Line stations so and `city14` lists their
platforms; in Sydney the 53 wharf stops, under 39 names. The splits' sources: Melbourne 214 stations from their
platforms, Box Hill from the nearest nodes, Caroline Springs by the rule; Sydney 200 from their platforms and the 53
wharves from their point.

**8. Nothing is laid on a marked link** (`d40/py/paid40.py`, `paid40-*.out`; `d40/cmp/paidbytes40.py`,
`paidbytes40.out`). `bake26`'s cached loads of seed 1, every walking component at the report's scales, lay 0.000 people
a weekday on Melbourne's 706 marked links and on Sydney's 2,235, and each component's people-km are the report's. In the
written tiles every marked link has a walking and a riding volume byte of 0 on both seeds in both cities (the first of
the week's four bytes, volume, class, tide and basis; each marked link's tide byte is 128, the even tide).

**9. The share of commuters among the people present** (`d40/py/rate40.py`, round sixteen's measure on `city14` with
`bake26`'s knots, scale and decays). The scale holds in full in 532 cells, where 780,402 people are present on a
weekday: jobs 366,329 (47%), people set down 272,092 (35%) and visits 141,981 (18%). VISTA puts 47.8% of the people set
down in the City of Melbourne on a weekday on their way to work, so 129,979, 16.7% of those present, are commuters
counted twice. Counted once, the rate would read 1.8411 walks a person rather than 1.5345 (seed 2 1.8467 rather than
1.5391); were every person set down a job or a visit already, 2.3559. Both reproduce the report's cells and people
present.

**10. The counted sites that moved most since `bake25`** (`d40/py/rep40x.py`, `reasons40.py`; seed 1 against seed 1, by
the ratio of the report's model at each site; the five that moved most in each city). Riding moves nowhere: every riding
site is `bake25`'s in both cities.

| Site | Count | `bake25` | `bake26` | Trains' riders at scale one |
|---|---:|---:|---:|---|
| Melbourne: Collins Place (North) | 6,648 | 2,200 | 5,028 | 449 to 3,287 |
| La Trobe St (North) | 6,936 | 9,539 | 4,494 | 5,623 to 712 |
| Sandridge Bridge | 7,468 | 10,322 | 13,872 | 8,659 to 12,216 |
| Spencer St-Collins St (North) | 25,339 | 13,620 | 17,359 | 7,784 to 11,582 |
| Collins Place (South) | 12,179 | 9,225 | 10,937 | 2,245 to 3,949 |
| Sydney: Elizabeth Street, Between King Street and Market Street | 9,056 | 26,336 | 17,335 | 16,084 to 7,189 |
| Darlinghurst Road, Between Bayswater Road and Roselyn Street | 21,993 | 8,056 | 11,907 | 120 to 4,043 |
| York Street, Between Barrack Street and King Street | 14,046 | 25,178 | 33,106 | 13,309 to 21,429 |
| Park Street, Between Pitt Street and Castlereagh Street | 41,154 | 36,154 | 45,875 | 17,077 to 27,272 |
| Elizabeth Street, Between Liverpool Street and Bathurst Street | 11,829 | 8,282 | 6,781 | 3,107 to 1,678 |

Why, each from the doors within 600 m on both bakes:

- **Collins Place (North) and (South).** Parliament's Ulster Lane door, 85 m and 98 m from the two counts and 129 m from
  the nearest platform, takes 21% of the station's walks (none on `bake25`, priced from the platforms' middle). Both
  counts come nearer: the North's from a third of its count to three quarters, as measure 2 found.
- **La Trobe St (North).** Melbourne Central's two La Trobe Street doors, 45 m and 55 m from the count, fall from 17.3%
  and 12.2% to 7.0% and 1.4%, and Baskerville Lane's, 61 m off, from 12.5% to 3.0%; Elizabeth Street's, 84 m off, rises
  from 25.3% to 42.5%, and the added Swanston Street entrance takes 13.4%. The count goes from 1.4 times its count to
  0.65, as measure 2 found.
- **Sandridge Bridge.** Flinders Street's underpass door at the Yarra, 223 m from the bridge and 6 m from the nearest
  platform, takes 9.6% (5.0%), 12,114 walks, and the bridge carries those bound across the river. It goes from 1.4 times
  its count to 1.9.
- **Spencer St-Collins St (North).** Southern Cross's Spencer Street door 58 m from the count, 52 m from the nearest
  platform (209 m from the middle), takes 27.0% (21.1%). The count comes from half its count to two thirds.
- **Elizabeth Street, between King and Market Streets.** Martin Place's Elizabeth Street exits 6 and 5, 163 m and 214 m
  from the count, fall from 34.2% and 25.0% to 3.8% and 0.8%; the metro's added entrances take the walks, Castlereagh
  Street South (171 m from the count) 48.3% and Hunter Street 40.8%. The model comes from 2.9 times its count to 1.9.
- **Darlinghurst Road, between Bayswater Road and Roselyn Street.** Kings Cross's added Darlinghurst Road entrance, 38 m
  from the count, takes 28.2%; Victoria Street's stairs, 70 m off, fall from 21.8% to 3.9%. The model comes from 0.37 of
  its count to 0.54.
- **York Street, between Barrack and King Streets.** Wynyard's York Street path exit 3, 275 m from the count and 5 m
  from the nearest platform, takes 23.9% (13.3%); Carrington Street's exit 1, 260 m off, falls from 28.7% to 10.4%. The
  model goes from 1.8 times its count to 2.4.
- **Park Street, between Pitt and Castlereagh Streets.** Gadigal's door 18 m from the count takes 65.2% of the station's
  35,972 walks (32.6%): `city14` lists two doors for Gadigal where `city12` listed nine, five of the seven it drops
  being on Town Hall's list. The model goes from 0.88 of its count to 1.11.
- **Elizabeth Street, between Liverpool and Bathurst Streets.** For the same reason Gadigal's doors 95 m and 133 m from
  the count, 11% of its walks on `bake25`, are Gadigal's no more; its two lie 155 m and 300 m off. The model falls from
  0.70 of its count to 0.57.

Six of the ten come nearer their counts. In Melbourne all five move by the price from the nearest platform, as measure 2
foretold. In Sydney four move by the doors `city14` adds or drops (Martin Place's and Kings Cross's added, Gadigal's
dropped, at two sites), and York Street by Wynyard's price and its MetCentre doors together.

**Times** (`d40/c14/chain40.out`; not measured alone: the load average stood at 16.65 when the chain began, before its
own processes started, and between 4.5 and 16.7 through it; my own work beside it was writing scripts). Melbourne: the
fit 2,773 s, seed 2 3,003 s, seed 1 written again from its loads 355 s; the peak memory of the run's processes 33, 31
and 7 GB. Sydney: 1,581, 1,706 and 191 s; 23, 21 and 5 GB. `bake25`'s: 2,926, 3,122 and 373 s; 1,673, 1,757 and 199 s.

### For the orchestrator, after `bake26`

1. **Sydney's figure is 0.8 and its page loses the clause.** The seeds' mean, 0.788, lies 0.005 beyond the band of the
   branch's 0.7, so the second seed wrote 0.8 again. The mean of Sydney's centre scales, 1.2014, lies below ×1.25, so
   neither page says "it lays fewer where fewer are about"; `bake25`'s seed 2 page did. The branch's `parameters.json`
   still holds `bake22`'s 0.7; bringing a bake's file to the branch would make 0.8 the kept figure.
2. **Martin Place prices the trains' riders from the metro's platforms.** Its one entry holds both, and the price runs
   from the nearest point of all its platforms, so the metro's entrances take 89% of the walks and Elizabeth Street's
   exits 4.6% (59% on `bake25`). Pricing each rider from its own line's platforms would change the decision's words
   ("the nearest point of the station's platforms"); yours.
3. **North Sydney's Greenwood Plaza takes 30% from 245 m.** N flags it as nearer Victoria Cross's platforms than North
   Sydney's; at the decided factor it costs 263 m and still takes 30% of the station's walks. Whether it is North
   Sydney's door is N's list to change.

## Round twenty: the price from the nearest platform, the clause on the seeds' mean, the stations on fragments

The orchestrator's decisions on the review of `bake25` (11 December 2026, the plan at 2157286). Built in 365b2f3 (the
price), 73cf59d (the clause), a0740e1 (the stations on fragments), 16bcc47 (the tests for the mutants that survived) and
d0f44ac (the platforms read in the bake's metres, as city13 writes them); nothing is baked. 329 tests pass, and each
commit's new tests fail on the code before it (`d38/red20-price.out`, `red20-clause.out`, `red20-frag.out`,
`d39/red20-metres.out`). Nothing was pushed.

### The price

Each door the bake lists for a station costs the straight line from the nearest point of the station's platforms to the
door times 1.075 (`loads.DOOR_FACTOR`, 1 + NOISE / 2, held by a test to half way along `reach.betweenness.detour`): a
street's metre on an average draw, so that the walk inside a station is neither dearer nor cheaper than the street
beside it. The platforms are read from the bake's `stations.json`, each entry's `platforms` (`PLATFORMS_FIELD`): a list
of lines, each a list of [east, north] in the bake's metres, the frame of the network's nodes, to a tenth of a metre, as
N's city13 writes them (N's round 27, ba5c632; read so since d0f44ac). A closed list of four or more points is an
outline, and a door within it costs nothing; two or more points are a line; one is a point. They are taken as they are
and joined into one shape (`platform_shape`). A station whose entry lists none is priced from its platforms' middle as
before, at the same 1.075, and named in the load's record (`fromMiddle`); the middles' sources, Melbourne's timetable
and Sydney's extract, are read only when some station needs them. A station with neither is priced from its point
(`fromPoint`), and the joins of the 400 m rule stay free. The key (`joins_key`) carries the tag `priced2`, the factor
and each station's platforms or middle, each to a tenth of a metre, so the loads, the people a station sets down and the
decay are laid and found afresh.

N's lines are, for an open platform, the walked ways on it, one line a seed link; for any other, the map's drawing of
it, an outline closed or a line; and the map's multipolygon platforms as drawn. N's hand-over suggests measuring a door
within an outline to the outline's edge. I keep the area, as the decision words it, the nearest point of the platforms:
on city13 25 doors in Melbourne and 25 in Sydney lie within an outline, their edges at most 6.9 m and 5.8 m away (median
1.8 and 2.0 m), so the choice moves a door's price by 7.4 m at most. The edge instead is mutant A4, one line of
`platform_shape`.

The report's split (`doors`) says what each station is priced from: `platforms`, `middle`, `point`, `rule` (the 400 m
rule's joins) or `nodes` (below), and each door's metres from it. `parameters.json` records the rule as
`model.doorPrice`: null, assumed, its fallback the factor and what a door is measured from, its sources the decision,
the bake's `stations.json`, the timetable (CC BY 4.0) and the extract (ODbL 1.0), and in `why` the two misses it mends.

### The clause

"It lays fewer where fewer are about" is judged on the mean of the two seeds' centre scales, as the figure is. Each seed
records its written form's centre scale beside its figure (`sentenceFigure.seeds`, `centreScale`, to four places); the
report's `centreRate` gives the scale the clause is judged on (`clauseScale`) and where it comes from (`clauseFrom`),
and the page's words read it, for the clause and for which way it runs. With one seed recorded for the bake, or a seed
recorded before its scale was, the run's own scale decides. On `bake25`'s scales, 1.2471 and 1.2610, the mean is 1.254
and both pages carry the clause. `bake25`'s `parameters.json` holds no scales, so `bake26` is the first to judge on the
mean.

### Stations whose doors lie on fragments

With the joins rule on, a door off the main piece and the stop's place apart is passed over, and a station left with
none joins the nearest nodes of those within 60 m, as a cell does; that fall-back is kept. The joins now record each
station's doors passed over and whether it fell back, and the load names each such station (`doorsOnFragments`, among
the report's keys, and logged): its doors outside the gates (`listed`), how many were passed over (`lost`), their keys,
and whether it fell back (`fellBack`). The split of a station that fell back says `nodes`, each node's metres from the
stop's point. On `city12` the measure below names the review's five: Box Hill, 1 of 1, fell back; Dandenong 3 of 6,
Flemington Racecourse 1 of 2, Hurstville 2 of 6 and Banksia 1 of 4, each joining its other doors.

### On `city13`

The reader on a clone of N's city13 (cp -cR into `d39/mroot`, d0f44ac's code; `d39/py/check39.py` and `match39.py`,
`d39/check39-<city>.out` and `match39.out`; 31 s and 17 s), before bake26. Every train station is priced from the
platforms city13 lists, 215 in Melbourne and 200 in Sydney; none from the middle; Sydney's 53 wharves from their point.

At Melbourne's four stations each door's metres are the stand-ins' to a tenth of a metre but one: the door under the
clocks at Flinders Street lies 19.5 m from city13's platforms against 3.3 m from the stand-ins'. City13 lists 12 of the
station's 13 platforms and lacks Platform 14 (the map's way 292444942, `train=yes`, `ref=FSS`), whose outline lies 3.3 m
from the door; under the stand-ins the door took 28.9% of the station's walks.

In Sydney the lines differ more. City13 lists Wynyard's platforms the stop area lacked, so a door 112 m from the
stand-ins lies 25 m from city13's. Where a platform is open, city13 gives the walked ways on it, not its outline: at
Central, 20 short lines lie within the outline of Platforms 24 and 25 and 37 within that of 26 and 27, and the Elizabeth
Street stairs (22% of the station's walks under the stand-ins) lie 43 m from the nearest of them against 13 m from the
outline; at Martin Place 17 lie within the trains' platform. City13 also lacks Martin Place's metro platform 3 while
giving platform 4's outline, so a door 19 m from platform 3 lies 66 m from city13's lines, and Martin Place's tunnel
door to Hunter Street, 36% of its walks under the stand-ins, is no door of city13's. Measure 2's splits stand for the
stand-ins; bake26 gives city13's.

For the orchestrator: on an open platform the price is measured to the nearest walked way on it, up to 30 m beyond the
platform's edge at Central. The decision says the nearest point of the platforms; whether the walked ways stand for an
open platform, and whether Flinders Street's Platform 14 and Martin Place's metro platform 3 belong in the lists, are
N's form to change, not the reader's.

### Mutants

28 mutants (`d38/mut/mutate20.py`), each alone on a copy of the tools, the whole suite run on each. 24 failed a test at
first. The four that survived each found a gap in the tests, now closed in 16bcc47: a platform's outline read as its
edge (a door within an outline now costs nothing in a test); a station found by its feeds losing its entry's platforms;
the clause turning the way the form's own scale says, where the pair's says the other; and the seed's scale recorded
unrounded. Each of the four now fails a test (`d38/mut/mutate20s.out`), so all 28 do. For d0f44ac, 7 more
(`d39/mut/mutate20m.py`): east and north swapped, north flipped as the tiles' third coordinate, the points read as
degrees, the key to the metre, an outline's closing point dropped, and A4 and A5 again; each fails a test
(`d39/mut/mutate20m.out`).

### Measure 2: the new price on `bake25`'s loads

In the measure root `d38/mroot` (a0740e1's code) on `city12-plat`: `city12-pristine` cloned, its `stations.json` given
stand-in platforms for the ten stations asked about (`d38/py/plat38.py`, `plat38w.py`). They are each station's stop
area on the map: the members of role `platform` of the relation `public_transport=stop_area`, ways whatever their tags
and multipolygons' outer rings, any for trams, buses or light rail dropped. The map's stop areas carry a few traps:
Parliament's is named "Parliment (Train)", and the nearest stop area by name is Spring Street's tram stop; Town Hall's
platforms are four untagged lines; Central's platforms 4, 6, 8, 10, 14 and 16 to 23 are multipolygons; Martin Place's
holds the metro's platforms 3 and 4 beside the trains' 1 and 2. Melbourne's four stations have 33 platforms, Sydney's
six 31. Every other station is priced from its middle at 1.075. The walks to and from trains are laid whole with the
decay found afresh, as a bake finds it, and each count beside a door is `bake25`'s model with its trains' riders at
scale one replaced by the new ones (walk.rail's scale is one in every band). Reading `bake25`'s own cached load the same
way gives the report's riders at every site to the walk. 111 s for Melbourne and 65 s for Sydney (`d38/py/measure38.py`,
`d38/measure38-<city>.out`).

The decay: Melbourne's falls from 2.594 to 2.378 a km (a mean walk of 706 m against the survey's 695), the doors being
cheaper; Sydney's from 2.089 to 2.000 (708 m against 712, its first try within 2%).

Each station's split among its doors, a weekday, `bake25`'s beside the new price's (doors under 1% in both summed):

Flinders Street Station, 126,052 walks a weekday:

| door (S's entrance within 30 m) | metres from the nearest platform | from the platforms' middle | `bake25` | the new price |
|---|---:|---:|---:|---:|
| Elizabeth St | 9 | 141 | 35.5% | 44.2% |
| Flinders St | 3 | 82 | 31.2% | 28.9% |
| Swanston St | 0 | 70 | 10.5% | 8.3% |
| Yarra River | 6 | 165 | 5.0% | 9.6% |
| Campbell Arcade | 85 | 144 | 6.3% | 4.6% |
| Campbell Arcade | – | 112 | 4.5% | 0.0% |
| Swanston St | 3 | 71 | 2.3% | 1.1% |
| Campbell Arcade | 38 | 94 | 2.0% | 1.5% |
| Yarra River | 1 | 131 | 1.8% | 0.0% |
| Elizabeth St | 7 | – | 0.0% | 1.1% |
| the rest | | | 0.8% | 0.7% |

Southern Cross Station, 97,576 walks a weekday:

| door (S's entrance within 30 m) | metres from the nearest platform | from the platforms' middle | `bake25` | the new price |
|---|---:|---:|---:|---:|
| Spencer St | 52 | 209 | 21.1% | 27.0% |
| Docklands Stadium | 6 | 104 | 24.9% | 21.7% |
| Collins St | 25 | 183 | 11.9% | 13.9% |
| Bourke St | 61 | 148 | 12.9% | 12.9% |
| Bourke St | 56 | 138 | 9.6% | 8.2% |
| Spencer St | 36 | 153 | 8.1% | 7.5% |
| Spencer St | 56 | 135 | 4.8% | 2.4% |
| Spencer St | 41 | 142 | 3.1% | 2.7% |
| Spencer St | 46 | 135 | 2.8% | 2.4% |
| Collins St | 14 | 175 | 0.9% | 1.2% |

Melbourne Central Station, 74,982 walks a weekday:

| door (S's entrance within 30 m) | metres from the nearest platform | from the platforms' middle | `bake25` | the new price |
|---|---:|---:|---:|---:|
| Elizabeth St | 38 | 106 | 25.3% | 43.9% |
| Swanston St | 61 | 128 | 31.3% | 34.7% |
| La Trobe St | 9 | 20 | 17.3% | 7.1% |
| Baskerville La | 17 | 37 | 12.5% | 9.2% |
| La Trobe St | 6 | 28 | 12.2% | 4.4% |
| Menzies Alley | 42 | 72 | 1.4% | 0.6% |

Parliament Station, 49,414 walks a weekday:

| door (S's entrance within 30 m) | metres from the nearest platform | from the platforms' middle | `bake25` | the new price |
|---|---:|---:|---:|---:|
| Bourke St | 7 | 65 | 52.8% | 29.8% |
| Spring St | 71 | 157 | 30.4% | 29.8% |
| Ulster Lane | 129 | – | 0.0% | 21.0% |
| Spring St | 63 | 150 | 7.3% | 9.3% |
| Nicholson St | 87 | 174 | 7.1% | 7.8% |
| Macarthur St | 81 | 155 | 2.4% | 2.4% |

Town Hall Station, 145,000 walks a weekday:

| door (S's entrance within 30 m) | metres from the nearest platform | from the platforms' middle | `bake25` | the new price |
|---|---:|---:|---:|---:|
| George St stairs exit 2 | 13 | 43 | 28.7% | 16.0% |
| (unnamed) | 26 | 85 | 13.1% | 24.7% |
| George St stairs exit 5 | 22 | 60 | 5.0% | 23.7% |
| (unnamed) | 43 | 113 | 14.0% | 15.5% |
| George St stairs exit 5 | – | 36 | 14.5% | 0.0% |
| George St stairs exit 5 | 17 | 22 | 9.7% | 0.1% |
| George St stairs exit 4 | 10 | 77 | 8.1% | 9.5% |
| 3 | 84 | 169 | 0.3% | 7.4% |
| George St stairs exit 2 | – | 46 | 2.9% | 0.0% |
| George St stairs exit 2 | 13 | 16 | 2.9% | 2.5% |
| the rest | | | 0.8% | 0.6% |

Wynyard Station, 105,495 walks a weekday:

| door (S's entrance within 30 m) | metres from the nearest platform | from the platforms' middle | `bake25` | the new price |
|---|---:|---:|---:|---:|
| Carrington St path exit 1 | 31 | 48 | 28.7% | 19.6% |
| York St path exit 3 | 5 | 41 | 13.3% | 23.4% |
| 2 | 112 | 126 | 15.1% | 14.6% |
| 3 | 29 | 56 | 13.3% | 14.2% |
| Jamison St path | 93 | 175 | 5.0% | 12.5% |
| 3 | 72 | 105 | 7.9% | 8.2% |
| Clarence St path exit 4 | – | 78 | 7.4% | 0.0% |
| Napoleon St path | 161 | 198 | 4.8% | 5.0% |
| Wynyard | 117 | 138 | 4.0% | 2.1% |
| the rest | | | 0.5% | 0.3% |

Martin Place Station, 74,189 walks a weekday:

| door (S's entrance within 30 m) | metres from the nearest platform | from the platforms' middle | `bake25` | the new price |
|---|---:|---:|---:|---:|
| Hunter Street-Martin Place Tunnel | 39 | 156 | 13.1% | 36.1% |
| Elizabeth St stairs exit 6 | 14 | 73 | 34.2% | 33.9% |
| Elizabeth St stairs exit 5 | 0 | 27 | 25.0% | 19.5% |
| Martin Place | 19 | 45 | 21.8% | 0.5% |
| Macquarie St stairs exit 1 | 6 | 92 | 5.0% | 6.0% |
| Phillip St lift exit 4 | 1 | 68 | 0.9% | 3.7% |
| the rest | | | 0.0% | 0.3% |

Central Station, 173,101 walks a weekday:

| door (S's entrance within 30 m) | metres from the nearest platform | from the platforms' middle | `bake25` | the new price |
|---|---:|---:|---:|---:|
| Lee St path exit 7 | 38 | 218 | 21.8% | 24.8% |
| Elizabeth St stairs | 13 | 139 | 4.8% | 22.2% |
| Eddy Ave escalators | 53 | 176 | 20.5% | 18.9% |
| Elizabeth St ramp exit 4 | 36 | 130 | 16.5% | 1.3% |
| Chalmers St stairs exit 6 | 22 | 199 | 10.3% | 12.5% |
| Eddy Ave lift exit 3 | 8 | 35 | 11.6% | 0.1% |
| Eddy Ave stairs | 60 | 184 | 11.0% | 7.4% |
| Pitt St path exit 1 | 20 | 160 | 1.0% | 10.8% |
| (unnamed) | 15 | 148 | 1.4% | 0.9% |
| (unnamed) | 14 | 145 | 1.1% | 1.0% |

St James Station, 14,057 walks a weekday:

| door (S's entrance within 30 m) | metres from the nearest platform | from the platforms' middle | `bake25` | the new price |
|---|---:|---:|---:|---:|
| St James | 55 | 138 | 40.2% | 42.9% |
| Elizabeth St lift | 113 | 127 | 27.6% | 24.7% |
| James Rd stairs | 24 | 106 | 17.0% | 19.7% |
| Elizabeth St stairs | 119 | 132 | 15.2% | 12.8% |

Kings Cross Station, 24,753 walks a weekday:

| door (S's entrance within 30 m) | metres from the nearest platform | from the platforms' middle | `bake25` | the new price |
|---|---:|---:|---:|---:|
| Victoria St lift | 15 | 36 | 78.2% | 83.7% |
| Victoria St stairs | 50 | 59 | 21.8% | 16.3% |

The counts beside the doors, a weekday, with each model's trains' riders in brackets:

| Site | Count | `bake25` | The new price |
|---|---:|---:|---:|
| Collins Place (North) | 6,648 | 2,200 (449) | 5,038 (3,287) |
| La Trobe St (North) | 6,936 | 9,539 (5,623) | 4,503 (587) |
| Flinders La-Swanston St (West) | 34,986 | 40,630 (30,639) | 37,546 (27,555) |
| Flinders Ln -Degraves St (Crossing) | 6,111 | 7,233 (3,795) | 6,355 (2,917) |
| Flinders St (South) | 11,514 | 6,535 (54) | 6,549 (68) |
| Elizabeth St - Flinders St (East) - New footpath | 27,067 | 19,100 (10,938) | 21,185 (13,023) |
| Flinders St- ACMI | 6,904 | 9,709 (3,085) | 8,356 (1,732) |
| Southern Cross Bridge, path | 17,033 | 37,276 (23,468) | 34,657 (20,849) |
| I-Hub Southern Cross Station - Bourke Street Entrance - North | 11,795 | 8,669 (475) | 8,756 (562) |
| I-Hub Southern Cross Station - Bourke Street Entrance - South | 11,287 | 9,813 (481) | 9,906 (574) |
| Swanston St, crossing, south | 5,634 | 4,587 (837) | 4,575 (825) |
| the underpass's gates (Flinders Underpass - Myki Barriers): the walks beginning at the underpass's doors | 10,734 | 8,584 | 13,513 |
| George Street, Between Martin Place and Hunter Street | 64,353 | 42,688 (13,971) | 42,301 (13,584) |
| Druitt Street, Between Clarence Street and York Street | 31,710 | 47,400 (26,109) | 52,799 (31,508) |
| Elizabeth Street, Between King Street and Market Street | 9,056 | 26,336 (16,084) | 26,573 (16,321) |
| Margaret Street, Between Clarence Street and Kent Street | 13,610 | 26,903 (11,765) | 30,175 (15,037) |
| Darlinghurst Road, Between Farrell Avenue and Tewkesbury Avenue | 5,355 | 6,843 (2,098) | 6,913 (2,168) |

What it does. Parliament's far door, which S's entrances call Ulster Lane and the map "Collins St and Spring St", takes
21% of the station's walks, where it took none; Collins Place (North) rises from a third of its count to three quarters.
Melbourne Central's La Trobe Street doors fall from 29.5% to 11.5% and Elizabeth Street rises to 44%, as the review's
indication had it; La Trobe St (North) goes from 1.4 times its count to 0.65. At Flinders Street, Elizabeth Street's
door at street level takes 44% and the underpass's doors 13,513 against 10,734 counted at its gates, where `bake25` had
8,584; four of the five counts round the station come nearer their counts, and Flinders St (South) stays near half its
count. Southern Cross's Docklands Stadium door keeps 21.7%, and the Bridge path stays at twice its count. In Sydney the
price moves a door's share by up to 23 points (Martin Place's tunnel to Hunter Street takes 36%, the metro's platforms
lying beside it), and of the five counts three move by 1% or less, Druitt and Margaret Streets by 11% and 12%, further
from their counts.

### Measure 5: where the Docklands Stadium door's walks go

On `bake25` (seed 1, `city12`, its decay), the model's own laying of the walks to and from trains, caught as the load
makes it and laid again for Southern Cross alone with a tracing block that keeps each walk's first node
(`d38/py/dock38.py`, `selblock38.py`, `d38/dock38.out`; 87 s). It gives the station's split to the hundredth of a point:
the door, on the station's west side, takes 24,256 of its 97,576 walks a weekday.

Where they end. 92% end in cells west of the door and the other 8% in two cells east of it and west of the stop's point,
none east of the station; 89% within 500 m of the door in a straight line and 40% within 250 m; 91% go to jobs and 9% to
homes, by the weights of the cells they end in. Three cells take 56% and eight 80%:

| Walks a weekday | Share | Metres from the door | Jobs in the cell | Named places within 80 m |
|---:|---:|---:|---:|---|
| 6,630 | 27% | 282 | 9,963 | Marvel Stadium |
| 4,138 | 17% | 100 | 5,532 | the Victoria Building Authority, a Travelodge |
| 2,724 | 11% | 157 | 2,764 | |
| 2,053 | 8% | 269 | 2,809 | Quest Docklands |
| 1,124 | 5% | 93 | 1,056 | Cladding Safety Victoria |
| 993 | 4% | 191 | 1,669 | |
| 906 | 4% | 385 | 3,107 | |
| 876 | 4% | 366 | 1,527 | |

The next 22 take 2.5% or less each, every one west of the door, and the thirty 97%.

The path. The count stands on the Bourke Street Footbridge, which carries the door's way west over Wurundjeri Way, 30 m
from the door (the map's `highway=path` way 1507406217, 10 m off). 23,130 of the door's walks cross it, 95%; Southern
Cross's other doors send none across, and the trains' riders the model lays there, 23,468, are the door's but 338. Its
count, 17,033 people a weekday, is less than the door's riders alone. Beside them the model lays the walks about a
centre, 4,033 at scale one times the fitted 2.72, so 10,979; trams' riders 443; and the held components 2,194 (work 861,
lunch 719, errands 574, the rest 40). Together 37,092, near the report's 37,276, the bands' scales differing.

Within 400 m of the door only Victoria Point, 332 m off, also takes the door's walks: 1,840 of its 5,879 against 2,491
counted. The station's other counts there, on Spencer, Bourke, Lonsdale and Collins Streets, take none of them.

So the door's quarter is the jobs just across the bridge: the eleven cells within 300 m west of it hold 25,783 jobs, the
largest 9,963 beside the stadium, and the door is the way to them: the station's next door lies 224 m east of it. Under
the two prices measured here it holds 24.9% (C2) and 21.7% (the new one).

## `bake25-city12`: C2 and item 5 on N's twelfth network

Written from a git archive of 83d9190 (round nineteen, C2 and item 5) on `city12-pristine` (N's `city12` cloned with `cp
-cR`: Melbourne 5c488cf714, network 084c4eac03; Sydney db77a01c7a, network c960e0eb38) in new folders, in the agreed
order (`d37/c12/chain37.sh`): seed 1 with `--stage fit --parameters` (`bake25-city12-fit`, which it leaves as it found
it), seed 2 with `--parameters` (`bake25-city12-seed2`), then seed 1 again without `--parameters` from its cached loads
(`bake25-city12`), so that its words take the mean. Both seeds began afresh. The code copy holds Melbourne's timetable
(`.geo/melbourne/misc/ptv-gtfs.zip`, the same bytes as N's) for C2's platforms. The earlier bake folders are as they
were. The measures ran after the chain, in a clone of the code copy (`d37/mroot`), so that nothing they read or cached
touched the bake's folders. The bake's whole `parameters.json` is in the notes folder
(`model-M-parameters-bake25.json`); the branch's is `bake22`'s.

**1. The proofs** (`d37/c12/proof37.sh`, `check-*.out`, `proof37.out`). All four writes pass the review's check
(`check_write.py`: all checks pass), and `validate.ts` finds a good movement file in each `movement.json` and a good
parameters file in each of the four `parameters.json` the runs with `--parameters` wrote and in the code copy's at the
end. `bake25-city12-fit` differs from `city12-pristine` in no file, and `diff -rq` finds 0 files differing between
`city12-pristine` and N's `city12` in either city after the chain. The written versions: Melbourne c114e83dfa (seed 1)
and 5046028453 (seed 2), Sydney a5520d266d and 6bb66860d7.

| Melbourne | `bake24-city10`, seeds 1 and 2 | `bake25-city12`, seeds 1 and 2 |
|---|---|---|
| The centre's scale | 2.7640, 2.7704 | 2.7223, 2.7256 |
| Walks a person, each seed's own | 1.585, 1.588 | 1.558, 1.560 |
| The figure found; written | 1.5865, the mean of the two; 1.6, kept | 1.559, the mean of the two; 1.6, kept |
| The knot (sites, places) | 107,961 and 107,957 (122, 97) | 107,306 and 107,303 (121, 96) |
| Cells where the scale holds in full | 527 | 531 |
| Walking, left out: within ×2 (×3) | 82 (105), 80 (104) of 122 | 84 (103), 85 (103) of 121 |
| median, rms log | 0.952, 1.0065; 0.954, 1.0121 | 0.923, 0.9782; 0.919, 0.9831 |
| Near a station the model lacks: within ×2 (×3); rms log | 5 (7) of 14 on both; 2.4063, 2.4027 | 5 (7) of 14 on both; 2.3998, 2.3960 |
| Every walking site the fit was not shown: within ×2 (×3) | 96 (122), 93 (121) of 155 | 98 (120), 98 (120) of 154 |
| rms log | 1.4814, 1.4873 | 1.4677, 1.4725 |
| Walking sites apart from the fit; counts with no link | 24; 20 | 25; 20 |
| The model's km to the survey's | ×2.061, ×2.060 | ×2.025, ×2.028 |
| Walking links written observed; tied | 196; 37,320 on both | 196; 37,009 on both |
| Walking people-km a weekday | 5,236,183, 5,235,937 | 5,146,540, 5,154,248 |
| Riding's form | fitted, on both | as laid, on both |
| Riding, left out: within ×2 (×3); rms log | 20 (26), 19 (26) of 50; 1.8695, 1.8766 | 19 (27), 17 (27) of 50; 1.9194, 1.9234 |
| Riding, every site the fit was not shown: within ×2 (×3) | 66 (84), 65 (84) of 139 | 71 (90), 69 (90) of 139 |
| Riding's km to the survey's | ×2.335, ×2.313 | ×1.380 on both |
| Riding links written observed; tied | 68; 9,071 | 68; 9,071 |
| Riding people-km a weekday | 1,989,840, 1,970,986 | 1,176,275, 1,176,201 |
| Riding counts with no link | 22 | 22 |
| The walks to trains: the decay; mean walk | 2.181/km; 0.703 km | 2.594/km; 0.699 km |

| Sydney | `bake24-city10`, seeds 1 and 2 | `bake25-city12`, seeds 1 and 2 |
|---|---|---|
| The centre's scale | 1.1936, 1.1774 | 1.2471, 1.2610 |
| Walks a person, each seed's own | 0.782, 0.772 | 0.819, 0.827 |
| The figure found; written | 0.777, the mean of the two; 0.7, kept | 0.823, the mean of the two; 0.8, beyond the band |
| The knot (sites, places) | 69,558 and 69,562 (115, 113) | 68,629 (114, 112) and 69,365 (115, 113) |
| Cells where the scale holds in full | 1,532 | 1,571 and 1,548 |
| Walking, left out: within ×2 (×3) | 82 (101), 83 (100) of 115 | 80 (101) of 114, 83 (101) of 115 |
| median, rms log | 1.097, 0.8752; 1.076, 0.8947 | 1.100, 0.8723; 1.085, 0.8973 |
| Every walking site the fit was not shown: within ×2 (×3) | 85 (106), 86 (105) of 124 | 83 (106) of 123, 86 (106) of 124 |
| Walking sites apart from the fit; counts with no link | 3; 1 | 4 and 3; 1 |
| The model's km to the survey's | ×1.622, ×1.619 | ×1.599, ×1.601 |
| Walking links written observed; tied | 241; 46,984 on both | 241; 46,715 on both |
| Walking people-km a weekday | 7,026,690, 7,016,665 | 6,926,944, 6,934,491 |
| Riding's form | as laid, on both | as laid, on both |
| Riding, left out: within ×2 (×3) of 110 | 67 (86), 68 (85) | 67 (86), 68 (85) |
| Riding links written observed; tied | 0; 29,972 on both | 0; 29,972 on both |
| Riding people-km a weekday | 737,135, 737,074 | 737,142, 737,085 |
| The walks to trains: the decay; mean walk | 1.732/km; 0.722 km | 2.089/km; 0.720 km |

(`d37/rep27-b25.out`, round thirteen's `rep27.py` on the four reports and pages; `d37/rep37x.out`;
`d37/cmp/cmp37-*.out`.) The walks to trains' decay is found afresh, as C2 asks: each door now costs the walk from the
platforms, so the decay rises until the mean walk is the survey's again (0.70 and 0.72 km), and the trips and the walks
lost are `bake24`'s.

**2. The figure and the kept rule.** Melbourne's seeds find 1.558 and 1.560 walks a person. Their mean, 1.559, lies
0.041 below the kept 1.6, inside the band of half a tenth and a third of a tenth (0.0833): the second seed keeps 1.6,
and both pages say "1.6 short walks a day about a centre for every job there". Sydney's seeds find 0.819 and 0.827.
Their mean, 0.823, lies 0.123 above the kept 0.7, 0.040 beyond the band's edge (0.7833): the second seed writes 0.8 and
keeps it (`sentenceFigure.sydney.value` 0.8, `lastBake` 0.823 with both seeds), and both pages say "eight short walks a
day about a centre for every ten jobs, visits to shops and places to eat, and arrivals by public transport there".
Sydney's centre scale stands either side of the clause's line (`CLEAR_OF_ONE`, ×1.25: round eight's decision 3): 1.2471
on seed 1, whose page lacks "it lays fewer where fewer are about", and 1.2610 on seed 2, whose page has it; `bake24`'s
1.19 had none. Melbourne's 2.72 has it on both. What moved Sydney's figure is not decomposed. At the 114 sites of its
fit the trains' riders at scale one fall from 688,248 to 611,241 a weekday (−11%), where the walks about a centre stay
(451,023 and 456,075), and the scale that carries those walks rises from 1.19 to 1.25 (item 9 gives the sites). In
Melbourne the riders at the fit's sites fall by 16% (337,481 to 284,636) and the scale falls a little (2.76 to 2.72), so
the riders alone do not explain the figure.

**3. The tied counts.** The two seeds give every link the same basis in both cities and both modes
(`d37/cmp/cmp37-*.out`): Melbourne's walking ties 37,009 links on both (`bake24` 37,320), its riding 9,071; Sydney's
walking 46,715 (46,984), its riding 29,972. Of the estimated walking links of 1,000 or more a weekday, 81.4% and 97.1%
lie within ×1.1 and ×1.25 of each other between the seeds in Melbourne (`bake24` 81.2%, 97.2%), 82.4% and 97.9% in
Sydney (82.8%, 97.9%). The counts carrying only themselves are `bake24`'s: Melbourne's Swanston Street steps, Arden's
steps (0.005 of a walk at scale one), Garden Courtyard's northwest path and Man With The Donkey's entrance, Moreland
Street and Edge for riding; Sydney's Craigend Road (0.155, from 0.189), George and Margaret Streets' junction and the
Falcon Street bridge for riding. No walking count lies in the fade's band; Sydney's riding keeps its three with
`bake24`'s pulls (Missenden Road 0.102, the M4 Cycleway at Holroyd 0.994, the Captain Cook Bridge 0.765). One count
moves between the fit and the paths' test with the seed, as round eight's decision 2 foresaw: Sydney's Hyde Park, near
the corner of Park and Elizabeth Streets (3,784 counted), whose share of walking on its way is 0.494 on seed 1 (apart)
and 0.522 on seed 2 (in the fit), listed in `nearTheHalf` on both; on `bake24` it was 0.533. Hence Sydney's 114 and 115
sites. Melbourne's Hamer Hall entrance (10,246 counted) leaves the fit for the paths' test on both seeds, its trains'
riders falling from 699 to 18 (item 9).

**4. Melbourne's riding is written as laid**, on both seeds. The fitted form puts work at ×0.2517 and recreation at
×3.9962 (seed 2 ×0.2618, ×3.9295), each within a tenth of its bound, so each stands at it (`BOUND_EPS`, round eighteen)
and the form is not written. Melbourne rides 1.38 times the survey's kilometres (`bake24` 2.34), 1.18 million people-km
a weekday (1.99), and at the 139 riding sites the fit was not shown the written model scores 71 (90) and 69 (90) within
×2 (×3) where `bake24`'s scored 66 (84) and 65 (84). Every fitted scale, with its distance from its bound (the factor to
a quarter or to four times its laid level, the nearer; under ×1.1 it stands at the bound):

| City, mode: form | Scale | Seed 1 | Seed 2 |
|---|---|---|---|
| Melbourne walk: level | walk.amenity | 4 (at its bound) | 4 (at its bound) |
| Melbourne walk: centre (written) | walk.centre | 2.7223 (×1.469) | 2.7256 (×1.468) |
| Melbourne walk: beside | walk.amenity; walk.centre | 4 (at its bound); 2.6601 (×1.504) | 4 (at its bound); 2.6635 (×1.502) |
| Melbourne ride: level | all three | 0.8498 (×3.399) | 0.8556 (×3.422) |
| Melbourne ride: fit | work; errands; recreation | 0.2517 (×1.007); 1.1998 (×3.334); 3.9962 (×1.001) | 0.2618 (×1.047); 1.2012 (×3.330); 3.9295 (×1.018) |
| Sydney walk: level | walk.amenity | 4 (at its bound) | 4 (at its bound) |
| Sydney walk: centre (written) | walk.centre | 1.2471 (×3.207) | 1.2610 (×3.172) |
| Sydney walk: beside | walk.amenity; walk.centre | 4 (at its bound); 1.2102 (×3.305) | 4 (at its bound); 1.2241 (×3.268) |
| Sydney ride: level | all three | 1.3007 (×3.075) | 1.3030 (×3.070) |
| Sydney ride: fit | work; errands; recreation | 0.5733 (×2.293); 2.6308 (×1.520); 4 (at its bound) | 0.5999 (×2.400); 2.5563 (×1.565); 4 (at its bound) |

Both cities write walking's centre form and riding as laid on both seeds; no written scale lies within a tenth of its
bound.

**5. The doors** (`d37/py/doors37.py`, `doors37.out`). Each station's walks to and from trains a weekday split among the
doors they begin at: `bake24` as run (round nineteen's measure A on `city10`), the C2 measure (round nineteen,
`bake24`'s loads with each door priced from the platforms' middle) and `bake25`'s two seeds (the report's `doors`). A
door is one place: `city10`'s nodes and `city12`'s are matched within 2 m. A node `bake24`'s 400 m rule joined that the
bake's `stations.json` does not list for the station is "not one of the station's doors": round nineteen's item 1 leaves
it. Three listed doors take no walks on `bake25`, each beside a door the walks take instead (Wynyard's entrance 2 has
two nodes 12 m apart). No station's door nodes changed from `city10` to `city12` at these six, nor at Parliament, Kings
Cross, St James and Martin Place (item 9): N's moved doors are elsewhere. The walks are the same in all four (`bake25`'s
from the platforms).

Flinders Street, 126,052 walks:

| Door | From the platforms' middle | `bake24` | C2 measure | `bake25`, seeds 1 and 2 |
|---|---:|---:|---:|---:|
| Campbell Arcade's stair in Degraves Street | 144 m | 38% | 5% | 6%, 6% |
| Elizabeth Street, at street level | 141 m | 0% | 37% | 36%, 36% |
| Town Hall Station's Swanston Street entrance (not one of the station's doors) | 159 m | 34% | 0% | 0% |
| the main entrance, the steps under the clocks | 82 m | 0% | 31% | 31%, 31% |
| the Swanston Street concourse | 70 m | 10% | 10% | 11%, 11% |
| Campbell Arcade's stair west of Degraves Street | 112 m | 10% | 5% | 5%, 4% |
| the underpass's Yarra River door | 165 m | 0% | 5% | 5%, 5% |
| the Federation Square steps (not one of the station's doors) | 129 m | 5% | 0% | 0% |
| the rest | | 4% | 6% | 7%, 7% |

The counts beside Flinders Street's doors, a weekday, with each report's model at the site and its trains' riders at
scale one in brackets:

| Site | Count | `bake24`, seed 1 | `bake25`, seed 1 | `bake25`, seed 2 |
|---|---:|---:|---:|---:|
| Flinders La-Swanston St (West) | 34,986 | 51,687 (42,302) | 40,630 (30,639) | 38,100 (28,878) |
| Flinders Ln -Degraves St (Crossing) | 6,111 | 14,854 (11,666) | 7,233 (3,795) | 7,483 (3,877) |
| Flinders St (South) | 11,514 | 4,649 (74) | 6,535 (54) | 6,528 (50) |
| Elizabeth St - Flinders St (East) - New footpath | 27,067 | 10,465 (2,113) | 19,100 (10,938) | 17,896 (10,146) |
| The underpass's gates (Flinders Underpass - Myki Barriers): the walks beginning at the underpass's doors | 10,734 | 0 | 8,584 | 8,483 |

The C2 measure gave the underpass's doors 10,041. Flinders St (South) stays far under its count whatever the doors
cost, as round nineteen found: its 6,535 are walks about a centre and the held walks, not riders.

Southern Cross, 97,576 walks:

| Door | From the platforms' middle | `bake24` | C2 measure | `bake25`, seeds 1 and 2 |
|---|---:|---:|---:|---:|
| Spencer St (2032340) | 209 m | 31% | 22% | 21%, 21% |
| Docklands Stadium | 104 m | 0% | 25% | 25%, 25% |
| Spencer St (935209, 21 m from 2384821; no walks on `bake25`) | 133 m | 24% | 0% | 0% |
| Collins St | 183 m | 18% | 12% | 12%, 12% |
| Bourke St (2618775) | 148 m | 0% | 14% | 13%, 13% |
| a node 90 m from Spencer St (not one of the station's doors) | 51 m | 13% | 0% | 0% |
| Bourke St (1194272) | 138 m | 0% | 9% | 10%, 9% |
| Spencer St (1533000) | 153 m | 8% | 8% | 8%, 8% |
| Spencer St (2384821) | 135 m | 0% | 5% | 5%, 5% |
| Spencer St (543026) | 142 m | 3% | 3% | 3%, 3% |
| the rest | | 4% | 3% | 4%, 4% |

Melbourne Central, 74,982 walks:

| Door | From the platforms' middle | `bake24` | C2 measure | `bake25`, seeds 1 and 2 |
|---|---:|---:|---:|---:|
| Elizabeth St | 106 m | 37% | 28% | 25%, 26% |
| Swanston St | 128 m | 33% | 32% | 31%, 31% |
| La Trobe St (1521776) | 20 m | 6% | 15% | 17%, 17% |
| a node 242 m from Baskerville La (not one of the station's doors) | 277 m | 15% | 0% | 0% |
| La Trobe St (2440706) | 28 m | 1% | 12% | 12%, 13% |
| Baskerville La | 37 m | 0% | 12% | 12%, 12% |
| a node 246 m from Baskerville La (not one of the station's doors) | 282 m | 5% | 0% | 0% |
| a node 78 m from Baskerville La (not one of the station's doors) | 109 m | 4% | 0% | 0% |
| the rest | | 1% | 1% | 1%, 1% |

Town Hall, 145,000 walks:

| Door | From the platforms' middle | `bake24` | C2 measure | `bake25`, seeds 1 and 2 |
|---|---:|---:|---:|---:|
| (unnamed, 1448154) | 85 m | 39% | 13% | 13%, 15% |
| George St stairs exit 2 (643903) | 43 m | 1% | 29% | 29%, 27% |
| Kent St path exit 5 | 108 m | 18% | 0% | 0% |
| George St stairs exit 5 (1055205) | 36 m | 0% | 15% | 15%, 15% |
| (unnamed, 1500527) | 113 m | 0% | 14% | 14%, 14% |
| George St stairs exit 4 | 77 m | 12% | 8% | 8%, 8% |
| George St stairs exit 2 (1069059, not one of the station's doors) | 62 m | 11% | 0% | 0% |
| George St stairs exit 5 (1475916) | 22 m | 0% | 9% | 10%, 8% |
| George St stairs exit 5 (1317013) | 60 m | 8% | 5% | 5%, 6% |
| 3 (78246) | 90 m | 7% | 0% | 0% |
| the rest | | 4% | 5% | 6%, 6% |

Central, 173,101 walks:

| Door | From the platforms' middle | `bake24` | C2 measure | `bake25`, seeds 1 and 2 |
|---|---:|---:|---:|---:|
| Eddy Ave escalators | 176 m | 39% | 21% | 21%, 20% |
| Lee St path exit 7 | 218 m | 26% | 21% | 22%, 22% |
| Elizabeth St ramp exit 4 | 130 m | 0% | 15% | 17%, 16% |
| (unnamed, 1595247) | 148 m | 16% | 1% | 1%, 1% |
| Eddy Ave lift exit 3 | 35 m | 0% | 13% | 12%, 12% |
| Eddy Ave stairs | 184 m | 0% | 11% | 11%, 11% |
| Chalmers St stairs exit 6 | 199 m | 0% | 11% | 10%, 10% |
| Eddy Ave stairs exit 3 (171716; no walks on `bake25`) | 80 m | 9% | 0% | 0% |
| (unnamed, 712781, not one of the station's doors) | 141 m | 8% | 0% | 0% |
| Elizabeth St stairs | 139 m | 0% | 4% | 5%, 5% |
| the rest | | 2% | 2% | 2%, 2% |

Wynyard, 105,495 walks:

| Door | From the platforms' middle | `bake24` | C2 measure | `bake25`, seeds 1 and 2 |
|---|---:|---:|---:|---:|
| 2 (770150, 12 m from 967744; no walks on `bake25`) | 126 m | 39% | 0% | 0% |
| Carrington St path exit 1 | 48 m | 3% | 26% | 29%, 28% |
| Clarence St path exit 4 | 78 m | 21% | 8% | 7%, 7% |
| York St path exit 3 | 41 m | 7% | 16% | 13%, 14% |
| 3 (427452) | 105 m | 16% | 7% | 8%, 8% |
| 2 (967744) | 126 m | 0% | 15% | 15%, 15% |
| 3 (1058050) | 56 m | 2% | 15% | 13%, 14% |
| a node 69 m from Carrington St stairs exit 1 (not one of the station's doors) | 127 m | 12% | 0% | 0% |
| Jamison St path | 175 m | 0% | 5% | 5%, 5% |
| Napoleon St path | 198 m | 0% | 5% | 5%, 5% |
| Wynyard (492331) | 138 m | 0% | 4% | 4%, 4% |
| the rest | | 1% | 0% | 1%, 1% |

At all six, `bake25`'s split is the C2 measure's to within three points; the measure ran on `city10` with `bake24`'s
decay, `bake25` on `city12` with its own.

**6. The paid sides in the report.** `paidSides`: Melbourne 706 walking links, 6.19 km (N's notes give 6.17 km), 463
nodes only they meet, 102 nodes in pieces they cut off (0.37 km of links); Sydney 2,235 links, 18.52 km (N's 18.30),
1,466 nodes inside and 435 cut off (2.22 km). The same on both seeds. `doorsLeftOut` is empty in both cities: N moved
every door the mark left inside or cut off. Joined by the 400 m rule
(`withoutDoors`): Caroline Springs, whose entry the bake lists no doors for; none in Sydney. Priced from their point
(`fromPoint`), their source listing no platforms: six V/Line stations, Ardeer, Cobblebank, Deer Park, Rockbank, Tarneit
and Wyndham Vale; in Sydney the 39 wharves.

**7. The walks kept off the paid sides** (`d37/py/paid37.py`, `paid37-*.out`; `names37.py`, `names37-*.out`).
**Nothing is laid on a marked link.** `bake25`'s cached loads of seed 1, every walking component at the report's scales,
lay 0.000 people a weekday on Melbourne's 706 marked links and on Sydney's 2,235, and their people-km are the report's;
in the written tiles every marked link has a walking and a riding volume byte of 0 on both seeds in both cities
(`d37/cmp/paidbytes37.out`). No walk is on a marked link, a station's riders' included: theirs begin at its doors,
outside the gates.

**What the walks kept off do now.** At each of the five stations every walking component, but for the stroll along the
paths after a walk for its own sake, was laid again for the origins within its reach, twice on the same draws: on a
graph with that station's marks lifted and every other kept, tracing each walk across its marked links once; and on
`bake25`'s graph, for the origins with a walk across. An origin with no walk across lays the same on both, so the
difference is what the walks across do now: the metres they add, a destination chosen anew where the paid side made
another nearer among them. The walks that are not trains' riders, a weekday:

| Station | Marked links | Walks across | Their heaviest marked link | A walk, marks lifted | Now | People-km | Not made now | Where they go now |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Parramatta | 61, 496 m | 5,803 | 5,802 | 441 m | +38 m | +219.5 | 0 | round the station, through Centenary Square and by the T-way's shared path (up to 1,889 more) and the bus stands (1,297) |
| Blacktown | 70, 433 m | 5,701 | 5,701 | 544 m | −106 m | −602.0 | 0 | by a footway beside the marked ones (up to 4,510 more), to other stops and places |
| West Ryde | 19, 114 m | 2,262 | 2,262 | 548 m | +4 m | +9.7 | 0 | over the footway and steps beside the station (up to 1,738 more) and by Anthony Road and Anthony Lane (about 510) |
| Southern Cross | 169, 1,061 m | 1,337 | 1,114 | 458 m | +54 m | +72.6 | 0 | over the Bourke Street Footbridge (up to 1,076 more) |
| Flinders Street | 92, 758 m | 3,051 | 2,276 | 640 m | +8 m | +24.8 | 0 | through the Elizabeth Street Subway's public part and its Elizabeth Street entrance (2,227 more), and down Degraves Street (567) |

The review's `bake24` figures for the heaviest marked link (`r17/paidcount17.py`) were Parramatta 8,367 (walks to buses
7,670), Blacktown 5,268, West Ryde 2,329, Southern Cross 1,357 and Flinders Street's Elizabeth Street Subway 4,608;
`bake25`'s, the table's fourth column, are 5,802, 5,701, 2,262, 1,114 and 2,276, on other doors and decays. Parramatta's
walks across are mostly walks to buses (5,120 of 5,803), and they now go round the station by the bus stands, 38 m
further each. Blacktown's are walks to buses and about the centre (5,590 of 5,701); none is lost, and they now choose
other stops and places, 106 m nearer each: with the marks lifted, the way through the station had brought those beyond
it nearer. Most of the walks across in Melbourne are walks about a centre (1,166 of 1,337 at Southern Cross, 2,131 of
3,051 at Flinders Street). The trains' riders whose walks crossed their station's marked links with the marks lifted (29
at West Ryde, 87 at Southern Cross, 137 at Flinders Street, fewer than one at Parramatta and Blacktown) now walk 62 m,
38 m and 21 m less each: they leave by another door.

**8. The share of commuters among the people present** (`d37/py/rate37.py`, round sixteen's measure on `city12` with
`bake25`'s knots, scale and decays). The scale holds in full in 531 cells, where 780,596 people are present on a
weekday: jobs 365,877 (47%), people set down 272,798 (35%) and visits 141,921 (18%). VISTA puts 47.8% of the people set
down in the City of Melbourne on a weekday on their way to work, so 130,316, 16.7% of those present, are commuters
counted twice, as on `city10`. Counted once, the rate would read 1.8708 walks a person rather than 1.5585 (seed 2 1.8727
rather than 1.5600); were every person set down a job or a visit already, 2.3957. Both reproduce the report's cells and
people present.

**9. The counted sites that moved most since `bake24`** (`d37/py/rep37x.py`, `reasons37.py`, `measure37x.py`; seed 1
against seed 1, by the ratio of the report's model at each site). Riding moves only by Melbourne's form: every riding
site's loads at scale one are `bake24`'s, so Melbourne's move by the scales alone (Vic Harbour Promenade's 155 counted,
98 to 280, the most) and Sydney's not at all.

| Site | Count | `bake24` | `bake25` | Trains' riders at scale one |
|---|---:|---:|---:|---|
| Melbourne: Flinders Underpass - Walkway (apart) | 15,785 | 108 | 1,041 | 0 and 0 |
| I-Hub Southern Cross Station - Bourke Street Entrance - South | 11,287 | 33,440 | 9,813 | 24,046 to 481 |
| Collins Place (North) | 6,648 | 6,779 | 2,200 | 4,992 to 449 |
| Swanston St, crossing, south | 5,634 | 12,492 | 4,587 | 8,609 to 837 |
| Sandridge Bridge | 7,468 | 3,798 | 10,322 | 2,035 to 8,659 |
| Sydney: George Street, Between Martin Place and Hunter Street | 64,353 | 65,693 | 42,688 | 37,828 to 13,971 |
| Druitt Street, Between Clarence Street and York Street | 31,710 | 31,414 | 47,400 | 10,722 to 26,109 |
| Elizabeth Street, Between King Street and Market Street | 9,056 | 18,118 | 26,336 | 7,985 to 16,084 |
| Darlinghurst Road, Between Bayswater Road and Roselyn Street | 21,993 | 11,654 | 8,056 | 3,893 to 120 |
| Margaret Street, Between Clarence Street and Kent Street | 13,610 | 35,615 | 26,903 | 20,917 to 11,765 |

Why, each from the doors within 600 m on both bakes (`bake24`'s split at Parliament, Martin Place, St James and Kings
Cross from round nineteen's measure A run for them, `measure37x.py`):

- **Flinders Underpass - Walkway.** Its link gains 874 a weekday from the walks kept off Flinders Street's paid side
  (item 7), which now pass through the Elizabeth Street Subway's public part and the underpass; the rest of its rise of
  933 is the walks about a centre and the held walks. Its count stays ×15 its model, apart from the fit.
- **Southern Cross's Bourke Street entrance.** On `bake24` a quarter of Southern Cross's riders (23,391) began at a
  Spencer Street door 20 m from the count, their walks crossing it; on `bake25` that door takes none, and the walks
  begin at its neighbour 21 m away, 1 m from the count (5%), and at the Bourke Street doors 31 m and 49 m off (23%), 481
  of them crossing the count. Docklands Stadium's door, 104 m from the platforms, takes a quarter of the station's walks
  under C2.
- **Collins Place (North).** On `bake24` 38% of Parliament's riders (18,777) left by Ulster Lane, 85 m from the count.
  Priced from the platforms' middle, Ulster Lane's door costs 233 m against Bourke Street's 75 m, and takes none; Bourke
  Street, 207 m from the count, takes 53% (12% on `bake24`).
- **Swanston St, crossing, south.** On `bake24` 20% of Melbourne Central's riders (14,671) began at two nodes 29 m and
  34 m from the crossing, 277 m and 282 m from the platforms, which the bake does not list as the station's doors;
  `bake25` begins them at the listed doors, the nearest 222 m from the crossing.
- **Sandridge Bridge.** The underpass's two Yarra River doors, 223 m and 257 m from the bridge, take 7% of Flinders
  Street's riders (8,584 a weekday; none on `bake24`), and the bridge carries those bound across the river.
- **George Street, between Martin Place and Hunter Street.** On `bake24` 39% of Wynyard's riders (40,764) began at
  entrance 2's node 50 m north of the count; on `bake25` 15% begin at the entrance's other node, 12 m from it, the
  entrance costing 126 m from the platforms, and 29% at Carrington Street's path exit 1 (48 m from the platforms, 102 m
  from the count). At Martin Place `bake24` began 40% of the riders at three nodes by the Hunter Street tunnel's
  entrance, two of them not among the station's doors, 271 m to 308 m east of the count; `bake25` begins 13% at the
  entrance's door, 156 m from the platforms.
- **Druitt Street, between Clarence and York Streets.** On `bake24` 18% of Town Hall's riders (25,505) began at Kent
  Street's path exit 5, 108 m from the platforms and 82 m south of the count; on `bake25` it takes 0.4%, and the George
  Street stairs, east of the count beyond York Street and 22 m to 77 m from the platforms, take 67% (32% on `bake24`).
  The count lies between them and the streets to the west.
- **Elizabeth Street, between King and Market Streets.** On `bake24` 49% of Martin Place's riders (36,353) began at a
  node 48 m from Elizabeth Street's exit 7, 171 m from the count, which the bake does not list as the station's doors;
  on `bake25` Elizabeth Street's exits 6 and 5 take 34% and 25% (4% and at most 1% on `bake24`), 163 m and 214 m from
  the count. St James's split moves less (its St James door 53% to 40%, 114 m from the count).
- **Darlinghurst Road.** On `bake24` 40% of Kings Cross's riders (9,901) began at a node 38 m from the count, 45 m from
  Victoria Street's stairs, which the bake does not list as the station's doors; on `bake25` they begin at Victoria
  Street's lift (78%) and stairs (22%), 96 m and 70 m from the count.
- **Margaret Street, between Clarence and Kent Streets.** On `bake24` Wynyard's doors 41 m and 70 m from the count took
  16% and 21% of its riders (Clarence Street's path exit 4 the second, 78 m from the platforms); on `bake25` 8% and 7%,
  the walks going to Carrington and York Streets' exits nearer the platforms.

Nine of the ten move with their trains' riders, by the doors: the nodes `bake24`'s 400 m rule joined that the bake
does not list (round nineteen's item 1) and each door's price from the platforms (C2). The walkway moves by the paid
side. None moves by N's door moves, which are elsewhere.

**Times** (`d37/c12/chain37.out`; nothing of mine ran beside the chain; the load average, its own ten processes with it,
6 to 18 on 20 cores). Melbourne: the fit 2,926 s, seed 2 3,122 s, seed 1 written again from its loads 373 s; the peak
memory of the run's processes 33, 32 and 7 GB. Sydney: 1,673, 1,757 and 199 s; 21, 21 and 5 GB. `bake24`'s, beside other
runs: 3,430, 4,126 and 370 s; 1,921, 1,946 and 197 s.

### For the orchestrator, after `bake25`

1. **Sydney's figure is 0.8.** The mean of its seeds, 0.823, lies 0.040 beyond the kept rule's band, so the second seed
   wrote 0.8 and both pages read "eight short walks a day about a centre for every ten jobs, visits to shops and places
   to eat, and arrivals by public transport there". `bake24` lay 0.006 inside the band. The sentence a visitor reads
   changes from seven to eight for every ten; yours, and hers with the sentence sheet.
2. **Sydney's clause turns on the seed.** The centre's scale is 1.2471 on seed 1 and 1.2610 on seed 2, either side of
   `CLEAR_OF_ONE` (×1.25), so the written page (seed 1) lacks "it lays fewer where fewer are about" and seed 2's has it.
   The figure is judged on the two seeds' mean, the clause on the written seed's own scale; judged on the mean (1.254),
   both pages would have it. Yours.
3. **Parliament's Ulster Lane door.** By C2's price, the straight line from the platforms' middle times 1.15, Ulster
   Lane costs 233 m and Little Collins Street 168 m against Bourke Street's 75 m, and neither takes any of Parliament's
   49,414 walks; Ulster Lane took 38% on `bake24`. Collins Place (North), 85 m from it, falls from 6,779 to 2,200
   against 6,648 counted. Whether the price stands where a door lies far from the platforms' middle is yours.
4. **Nothing is pinned or uploaded.** The writes are in this worktree (`.geo/<city>/movement/bake25-city12`, `-seed2`,
   `-fit`); the bake's `parameters.json` is in the notes folder.

## Item 5: no routed walk crosses a station's paid side

The orchestrator's decision of 11 December 2026 (plan 36f3504) on N's round 25 (bed9fc6): byte 2's bit 7 says a link
lies inside a station's fare gates, and a routed walk crosses no such link. Built in 4f48959, with fe9bdd0 for the
mutants that survived; nothing is baked, and city12, which carries the bit, is not yet baked. 318 tests pass at
fe9bdd0, and the eight new tests fail on ca324ca (`d36/red5.out`). Nothing was pushed.

### What the model does with the bit

- **The bit.** `network.PAID` (128) on byte 2, read as `Net.paid` from the attribute bytes, as the model reads every
  other bit. The tile's reader (`ptile`) has no name for it yet; N is adding `paid` there. A reader that ignores the
  bit sees a walking link as before, and the network's version, which names every cache, changes with it.
- **The walking graph** (`assign.Graph`, mode walk) leaves every marked link out, for every walk, riders' among them.
  Its main piece and its places apart are found without them, and so are the counts' links: the run matches counts
  against the graph's links, so a count is never set against a marked link.
- **The push gaps** (`assign.push_gaps`, the model's rule for bakes made before byte 1's bit 7) open no marked link to
  riding, and walk none between two riding links. On a bake that marks its pushes the bake's rule holds, and N's
  `push_gaps` opens no marked link either (the rule for city12). The riding graph is otherwise unchanged: riding links
  never carry the bit.
- **Trip ends.** A node that only marked links meet is on the walking graph nowhere (`Graph.inside`). A node the mark
  cuts off (`Graph.cut`: on the main piece or a place apart with the marked links, on neither without them) joins no
  trip end: it is out of `ends`, from which every pool is drawn, and out of a station's marks at any level
  (`attach_marked`). A piece apart before the mark is not one it cuts off, and is joined as before. `assign.JOINS`,
  in every load's key and the report's draws, says so.
- **A station's doors.** The bake places each door outside the mark. Any door that still meets only marked links, or
  lies in a piece they cut off, is left out of the station's doors (`loads.station_doors`) and named in the load's
  record of the walks to and from trains, `doorsLeftOut`: `{stop id: {name, doors: [[node key, 'inside' or 'cut
  off'], ...]}}`, among the report's components' keys. A station left with none joins by the 400 m rule, whose marks
  are drawn from the same pool, and is named in `withoutDoors` as well. A bus, tram or wharf stop's marks are drawn from
  that pool too, so none joins a marked node.
- **The report** measures the mark on the walking graph (`paidSides`): the walking links left out and their km, the
  nodes only they meet, and the nodes the mark cuts off with the km of links between two of them.
- **`parameters.json`** records the rule as `model.paidSides` (assumed; the source the orchestrator's decision and the
  contract's amendment; the why with bake24's crossings at Parramatta and the Elizabeth Street Subway). A file carrying
  it passes `validate.ts`.

### The test tile

`paid_tile` in `test_model.py` writes a p tile as the bake writes one (`ptile.sections`, `codec.write`) and sets the bit
in its attribute bytes. Two streets 200 m apart, joined at both ends; a platform between them whose two links are
marked and whose ends meet the streets by unmarked gate links; a footbridge's landing joined to the rest only by marked
steps from the platform's middle; two pairs of cycleways with 10 m of footpath between, one marked. On it:

- the walk from the street at one gate to the street at the other goes 600 m round, where it went 400 m across the
  platform;
- the platform's middle is on the walking graph nowhere, and the landing is cut off; a point beside the landing joins
  the street 35 m off at every pool, where with the bit clear it joined the landing 5 m off;
- riders push across the unmarked footpath between cycleways and never the marked one;
- a station listing doors at a street node, the platform's middle and the landing keeps the street node alone and names
  the other two; a station listing only the platform's middle joins by the 400 m rule at the two street marks.

### Checked at full scale, with N's marks matched by place

The city in N's worktree is older than city11 (byte 2's bit 6 is on no link). N's round-25 rows (`n24/pd-<city>-*.pkl`,
read only) list each marked link by tile and id from N's box builds, which number links apart from the bake, so none
match by id. Matched by their middle vertex, kind, tunnel flag and length (`d36/py/paidcheck.py`,
`d36/paidcheck-<city>.out`), 1,744 of Sydney's 2,228 and 470 of Melbourne's 708 are found; those that allow riding
(17 and 14 on this city) are left unmarked. In memory, with the bit set on them:

| | Sydney | Melbourne |
|---|---:|---:|
| marked walking links left out | 1,716 (15.14 km) | 455 (4.60 km) |
| nodes only they meet | 920 | 278 |
| nodes cut off (km between them) | 470 (2.36) | 95 (0.49) |
| N's box measure, nodes cut off (km) | 425 (2.19) | 102 (0.37) |
| stations.json doors inside / cut off | 15 / 13 | 1 / 1 |
| N's box measure, inside / cut off | 18 / 22 | 4 / 2 |
| the walking graph built, marked / unmarked | 10 s / 8 s | 21 s / 18 s |

Every entry whose door the rule leaves out is one N lists, inside or cut off (Sydney's 217426 is inside on N's measure
and cut off here, where 11 of its 16 marked links went unmatched). Of the entries N lists and the rule does not find,
six stand at stations whose marks were matched in part (Dulwich Hill, Beverly Hills and Marrickville, 1 or 2 of 9 to
11; State Library's tram stop, none of 22; Ginifer, 2 of 6; Flagstaff's tram stop, 3 of 4). Two stand at stations
matched whole:
- **Hawkstowe**: N's door meets two paths of 4.5 m on this city. N lists one of them, by its last vertex, which is the
  door itself; the other, unmarked, is in none of N's lists, so the door is not inside here (`d36/py/hws.py`).
- **Seven Hills**: its door is cut off from its box's largest piece on N's measure and is not cut off here, the rule
  judging the whole city's main piece and places.

On city12 the bake moves each door outside the mark, so `doorsLeftOut` should be empty; any entry there is a door the
bake's rule missed.

### Mutants

`d36/mutate5.py` applies each of 21 mutants alone to a clone of the worktree's tools and shared at 4f48959 and runs the
whole suite, four clones at a time: two of the bit, eleven of the walking graph, the push gaps, the cut and the record,
one of the joins' words, four of the doors left out, two of the report and one of the choice. 18 failed a test
(`d36/mutate5.out`). Two of the three that passed fail one at fe9bdd0 (`mutate5s.out`): the cut judged on the main
piece alone, never a place apart, and the joins' words kept from before. The third, the record's length taken over
links with either end cut off rather than both, changes nothing: an unmarked link's two ends lie in one piece with or
without the mark, so they are cut off together.

### For the orchestrator, after item 5

1. **Bake25 is ready to run on city12** once you confirm it: rounds seventeen to nineteen and item 5, both seeds. Its
   root needs Melbourne's timetable, as C2's hand-over says. Expect the walks to and from trains' decays, the counts'
   fits and every load to move, the marked links carrying no routed walk.
2. **A platform's week.** A marked link is still a walking link to the week's writer, and it carries no routed walk,
   so its week is the model's zero. The riders walking between train and gates are not laid. Whoever draws the
   platforms (R) should read the bit before a marked link reaches a visitor, as for byte 1's bit 7.
3. **The tile's reader.** When N adds `paid` to `ptile`, a test can hold the model's `PAID` to it.
4. **Holding** for city12 and bake25.

## Round nineteen, C2: a door costs the walk from the platforms

The orchestrator's decision on round nineteen's measure (11 December 2026): build C2, record the two misses, give each
station's split in the report. Built in 98b1cdd, with 1671b34 for the mutants that survived; nothing is baked. 310
tests pass at 1671b34, and 98b1cdd's eight new tests fail on 2843683 (`d35/red19-c2.out`), round nineteen's nine
passing there with the fixtures they now share. Nothing was pushed.

### The price

Each door the bake lists for a station costs the straight line from its platforms' middle to the door times the detour
ratio, 1.15 (`loads.door_price`, `DOOR_DETOUR`, held to `reach.betweenness.detour` by a test), in metres of level walking
as any join is. A station whose platforms the source lacks is priced from its point and named in the load's record
(`fromPoint`, logged as the load is laid). The joins of the 400 m rule, for a station the bake lists without doors, stay
free, as a tram's or a bus's do. The price is in `joins_key` with the doors (the tag `priced1`, the ratio and each
station's middle to a tenth of a metre), so the loads, the people a station sets down and the decay are laid and found
afresh in the bake.

The platforms (`modellib/platforms.py`):

- Melbourne: Transport Victoria's GTFS schedule, `.geo/melbourne/misc/ptv-gtfs.zip` (CC BY 4.0). The regional and
  metropolitan trains' feeds (folders 1 and 2): each stop of location type 0 with a platform code, a replacement bus's
  left out, one row an id; a station's are those whose id or parent station its feeds in S's `stations.json` list. 527
  platforms; 209 of the 215 stations with doors have them. The other six, Ardeer, Cobblebank, Deer Park, Rockbank,
  Tarneit and Wyndham Vale, are served by V/Line alone, whose rows carry no platform code, and are priced from their
  point.
- Sydney: the map's stop positions, `.geo/sydney/osm/city.osm.pbf` (ODbL 1.0), which the run reads already. Each node
  tagged `railway=stop` for a train or a metro that a stop area lists in the role `stop`, named or with a ref; a stop
  area's stops belong to the station nearest their mean within 400 m, a wharf never. 211 stop areas; 200 of the 253
  rail stops have platforms, and the other 53, every one a wharf (39 names), are priced from their point.
- The name or ref: the map draws Sydney Metro West's stations, being built, with stop positions bare of both. On the
  extract they are the only ones so among the 579 within reach of a station: Hunter Street's two, whose stop area lies
  217 m from Wynyard and moved its middle 72 m, and North Strathfield's metro.
- Each source's platforms are cached in the model folder by the file's size, its time to the nanosecond and the rule's
  tag; a missing file stops the run where a station has doors (`no …/ptv-gtfs.zip: a station's platforms are read
  from it`). The pair's key reads Melbourne's timetable by its content (`geo_version`); Sydney's extract it read before.

`parameters.json` records the choice as `model.doorPrice`: null, assumed, its fallback the ratio and what it is measured
from, its source the orchestrator's decision with both sources and their licences, and in `why` the two misses, kept
and not tuned: Flinders St (South) near 50 of 11,514 a weekday whatever a door costs, and the split moving with a few
metres. A file carrying it passes `validate.ts`.

### The split in the report

`assign.run(firsts=True)` keeps each origin's trips by the node its join leads to (the nodes whose parent in the search
is the origin; their sums are the trips that leave by them). The walks to and from trains ask for it, and the load
records each station's walks a weekday and their split (`doors`): `{stop id: {name, walks, from, doors: [[node key,
metres from the middle, share], ...]}}`, most first, `from` being `platforms`, `point` or `rule`. The report's
components carry it with `fromPoint` and `withoutDoors` (`model.LOAD_KEYS`), every rail stop laid: 216 in Melbourne,
253 in Sydney.

### Checked on `bake24`'s inputs

The worktree's code at 98b1cdd on `bake24`'s root (M's scratch `d35/root`: `d33`'s, with the timetable cloned in) lays
the walks to and from trains at `bake24`'s decays (`d35/py/check19.py`, `check19-*.out`). The six stations' middles are
the measure's to the centimetre, and every door's share at Flinders Street, Southern Cross, Melbourne Central, Town
Hall, Central and Wynyard is the measure's C2 to the fourth decimal. The measure priced the other stations from their
points, and the built code prices them from their platforms. With every station priced so, a weekday's mean walk to
and from trains at `bake24`'s decays is 771 m in Melbourne and 780 m in Sydney; the bake finds each decay afresh, to the
surveys' 695 m and 712 m. Melbourne's lay took 24 s and Sydney's 23 s, beside other runs; each source is read in a
second.

### Mutants

`d35/mutate19c.py` applies each of 43 mutants alone to a clone of the worktree's tools and shared at 98b1cdd and runs
the whole suite, four clones at a time: nineteen of the platforms' reading, fifteen of the price, the split and their
record, four of the lay's firsts, three of the key and the report, and two of the choice. 39 failed a test
(`d35/mutate19c.out`). Three of the four that passed fail one at 1671b34 (`mutate19cs.out`): a platform read as a stop
(the test's had no name, which the name-or-ref rule dropped first; it is named now), a join the pool gives beside a
station's doors priced as a door, and the platforms read again on every call. The fourth, round nineteen's tag kept
for the joins, changes nothing: the key's form changed with the price, so a cache of item 1's can never meet it.

### For the orchestrator, after C2

1. **The bake root needs Melbourne's timetable.** `.geo/melbourne/misc/ptv-gtfs.zip` is in S's and N's worktrees, not
   in M's; `bake25`'s root takes a clone of it (`cp -c`). Without it the run stops and says so.
2. **Stops priced from their point**: Melbourne's six V/Line stations, whose timetable rows carry no platform code, and
   Sydney's wharves, which the map's train and metro stops never reach.
3. **The name-or-ref rule** keeps Metro West's stations out by how the map draws them today. Once they open and the map
   names them, their stop areas go to the nearest of S's stations, as any stop area does.
4. **Holding** for N's mark of the paid sides (item 5) and `bake25`.

## Round nineteen

The orchestrator's round nineteen on the review of `bake24` and round eighteen (11 December 2026). Item 1 is built in
f849db3 and mended in 849b600, item 3 in e8c6536, item 4 in caf6ec1; item 2 is measured on `bake24`'s loads and
proposed, unbuilt; item 5 waits for N's mark. Nothing is baked. 302 tests pass at 849b600, and each change's tests
failed on the commit before it (`d32/red19-item3.out`, `red19-item1.out`, `red19-mend.out`). Nothing was pushed.

### 1. A station's riders leave by its own doors (f849db3, 849b600)

`loads.stop_joins` joins a train station or a wharf at the nodes the bake's `city/stations.json` lists for its entry
(`station_doors`), whatever their distance or level, each door free. A stop's entry is the one of its id, else the one
whose feeds in S's `shared/movement/<city>/stations.json` list it, as Sydney's wharves are the timetable's stops; where
two entries claim one stop, neither is taken. A stop without an entry, or whose entry's nodes the walking network
lacks, joins by the 400 m rule as before, and the load's record names it (`withoutDoors`, logged as the load is laid).
On `city10` 215 of Melbourne's 216 rail stops have their doors, and Caroline Springs, which has no entrances, joins by
the rule; all 253 of Sydney's have them. Flinders Street has 11 doors, Southern Cross 13, Melbourne Central 6, Town Hall
12, Central 14 and Wynyard 14.

The doors key what rests on them: the stops' loads, the people a station sets down and the decay a stops component is
fitted to (`loads.joins_key`: a tag and each rail stop's door keys). S's `stations.json` joins the pair's files, since
the run now reads it. `_stop_attach` takes the stops' indices, so the model's three callers (the decay, the people set
down and the load) always name the stops; `stop_joins` still takes points, with the indices where a station's own doors
apply.

The network's node keys are 32 bits, and on `city10` 1,688 of Melbourne's and 657 of Sydney's each name two nodes, a
median 28 km apart. f849db3 took every node a door's key names, which gave four stations a stray door: Ginifer 62.5 km
off, Bell 11.4 km, Lapstone 51 km and Guildford 30 km. The measure for item 2 found it: a priced door that far widens
every block's search (`assign.run` adds the largest join cost to the reach), and the lay stalled. 849b600 takes, for a
key naming several nodes, the one nearest the stop; in each of the four that is the node the bake marks as an
entrance, 3 to 202 m from the station. Every station's farthest door is then within 246 m of its point (Windsor).

### 2. A door's price, measured on `bake24` (proposed, unbuilt)

The proposal: each door costs the straight line from the station's platforms' middle to the door times the detour
ratio, 1.15 (`reach.betweenness.detour`, standing F), in metres of level walking as any join is. The straight line
rather than the station's own ways, because the ways inside the gates leave the walking network once N marks the paid
sides (item 5), and the insides are mapped unevenly. The platforms' middle is the mean of a station's platforms. PTV's
timetable lists each platform as a stop with its code (CC BY 4.0). Transport for NSW's train timetable is not among the
downloads here, and the map's stop positions in each station's stop area (ODbL 1.0) stand in for it. For the six
stations the middle lies 1 to 120 m from the station's point: Southern Cross 120 m, Central 78 m, Flinders Street 21 m,
Melbourne Central 8 m, Town Hall 5 m, Wynyard 1 m.

The measure lays the walks to and from trains whole on `bake24`'s code (9c4337a), `city10`, seed 1 and `bake24`'s
decays, with the model's own block (the reviewer's copy, which also keeps the node each walk begins at), four times:

- A, `bake24` as run, which reproduces its report at the twelve counted sites round Flinders Street;
- B, item 1's own doors, each free;
- C1, each door priced from the station's point;
- C2, each door priced from the platforms' middle, the proposal.

The scripts and their output are in M's scratch `d33` (`measure19.py`, `report19.py`, `tables19.py`, `tables19.md`).

Flinders Street, 126,052 walks a weekday:

| door | m from the platforms' middle | A | B | C1 | C2 |
|---|---:|---:|---:|---:|---:|
| Elizabeth Street, at street level (1933081) | 141 | 0% | 43% | 16% | 37% |
| Campbell Arcade's stair in Degraves Street (128031) | 144 | 38% | 8% | 11% | 5% |
| Town Hall Station's Swanston Street entrance (not its own) (1632676) | 159 | 34% | 0% | 0% | 0% |
| the main entrance: the steps under the clocks (464453) | 82 | 0% | 28% | 33% | 31% |
| Campbell Arcade's stair west of Degraves Street (1493647) | 112 | 10% | 0% | 11% | 5% |
| the Swanston Street concourse (2002348) | 70 | 10% | 8% | 11% | 10% |
| the underpass's Yarra River door (2295551) | 165 | 0% | 10% | 6% | 5% |
| the Degraves Street entrance (1011321) | 75 | 2% | 0% | 5% | 0% |
| the Federation Square steps (not its own) (1268181) | 129 | 5% | 0% | 0% | 0% |
| the main entrance's gate line (235448) | 71 | 0% | 1% | 3% | 2% |
| the rest | | 2% | 3% | 3% | 4% |

The counts beside its doors against the trains' riders, a weekday (`walk.rail` at scale one, read as the report reads a
component at a site). `bake24`'s other walks at each site stand beside them; in a bake they would move too, since the
people a station sets down are placed from its doors.

| site | count | A | B | C1 | C2 | `bake24`'s other walks |
|---|---:|---:|---:|---:|---:|---:|
| Flinders La-Swanston St (West) | 34,986 | 42,302 | 26,989 | 33,288 | 31,167 | 9,385 |
| Flinders Ln-Degraves St (Crossing) | 6,111 | 11,666 | 4,611 | 5,822 | 3,227 | 3,188 |
| Flinders St (South) | 11,514 | 74 | 73 | 55 | 53 | 4,575 |
| Elizabeth St-Flinders St (East) | 27,067 | 2,113 | 10,855 | 12,415 | 10,972 | 8,352 |
| the underpass's gates (Flinders Underpass - Myki Barriers) | 10,734 | 0 | 14,210 | 9,195 | 10,041 | |

The gates stand in the underpass 7 m from its Yarra River door. Riders begin at the doors, outside the gates, so the
gates' link carries none of them (3, 695, 643 and 677 walks pass along it); their row gives the walks beginning at the
underpass's three doors, its two Yarra River doors and its Elizabeth Street end.

What the measure shows:

- With its own doors the main entrance under the clocks carries 28 to 33% of the station's walks, and Town Hall
  Station's entrance and the Federation Square steps carry none.
- Priced from the platforms' middle, the trains' riders and `bake24`'s other walks come to 40,552 at Swanston Street
  against 34,986 counted, 6,415 at the Degraves Street crossing against 6,111, and 19,324 at Elizabeth Street against
  27,067. The walks beginning at the underpass's doors come to 10,041 against the gates' 10,734.
- Flinders St (South), the station's front, stays at about 50 in every variant. A rider leaves by the door nearest their
  destination, so none walks the front from one door past another, and the count is mostly that walk. A price on the
  door cannot make it; where each platform's stairs come up might.
- The split hangs on a few metres. C1 and C2 differ at Flinders Street by 21 m in the point priced from, and 25,000 walks
  (20%) move between Elizabeth Street and the other doors, since many destinations are nearly as near through two doors
  185 m apart. Elsewhere the price draws walks to the doors nearest the platforms: Melbourne Central's La Trobe Street
  and Baskerville Lane doors from 10% to 39%, Town Hall's George Street stairs, Wynyard's Carrington and York Street
  exits.
- The price lengthens every walk. At `bake24`'s decays a weekday's mean walk to and from trains goes from 702 to 771 m
  in Melbourne and from 712 to 778 m in Sydney. The decay is keyed by the doors and found afresh, and it would steepen
  to bring the mean back to the surveys' 695 m and 712 m.
- `assign.run` widens every block's search by the largest join cost, at most 283 m with the mend (Windsor's farthest
  door). The priced lays took no longer than the free ones: Melbourne's 25 to 36 s, Sydney's 15 to 18 s, beside other
  runs.

The other five stations:

Southern Cross Station: 97,576 walks a weekday; 13 doors on city10

| door | m from the platforms' middle | A | B | C1 | C2 |
|---|---:|---:|---:|---:|---:|
| Spencer St (2032340) | 209 | 31% | 28% | 31% | 22% |
| Docklands Stadium (1369378) | 104 | 0% | 20% | 16% | 25% |
| Spencer St (935209) | 133 | 24% | 0% | 0% | 0% |
| Collins St (1618947) | 183 | 18% | 14% | 17% | 12% |
| Bourke St (2618775) | 148 | 0% | 14% | 7% | 14% |
| a node 90 m from Spencer St (not its own) (778371) | 51 | 13% | 0% | 0% | 0% |
| Bourke St (1194272) | 138 | 0% | 8% | 7% | 9% |
| Spencer St (1533000) | 153 | 8% | 6% | 5% | 8% |
| Spencer St (2384821) | 135 | 0% | 4% | 7% | 5% |
| Spencer St (543026) | 142 | 3% | 3% | 5% | 3% |
| Spencer St (242934) | 167 | 0% | 0% | 4% | 0% |
| the rest | | 4% | 3% | 2% | 3% |

Melbourne Central Station: 74,982 walks a weekday; 6 doors on city10

| door | m from the platforms' middle | A | B | C1 | C2 |
|---|---:|---:|---:|---:|---:|
| Elizabeth St (1973130) | 106 | 37% | 45% | 25% | 28% |
| Swanston St (500833) | 128 | 33% | 44% | 33% | 32% |
| La Trobe St (1521776) | 20 | 6% | 6% | 16% | 15% |
| a node 242 m from Baskerville La (not its own) (207564) | 277 | 15% | 0% | 0% | 0% |
| La Trobe St (2440706) | 28 | 1% | 1% | 12% | 12% |
| Baskerville La (2503119) | 37 | 0% | 3% | 11% | 12% |
| a node 246 m from Baskerville La (not its own) (2578035) | 282 | 5% | 0% | 0% | 0% |
| a node 78 m from Baskerville La (not its own) (1258718) | 109 | 4% | 0% | 0% | 0% |
| the rest | | 1% | 1% | 3% | 1% |

Town Hall Station: 145,000 walks a weekday; 12 doors on city10

| door | m from the platforms' middle | A | B | C1 | C2 |
|---|---:|---:|---:|---:|---:|
| (unnamed) (1448154) | 85 | 39% | 39% | 14% | 13% |
| George St stairs exit 2 (643903) | 43 | 1% | 1% | 28% | 29% |
| 3 (1040463) | 169 | 0% | 18% | 0% | 0% |
| Kent St path exit 5 (1346727) | 107 | 18% | 17% | 0% | 0% |
| George St stairs exit 5 (1055205) | 36 | 0% | 0% | 12% | 15% |
| (unnamed) (1500527) | 113 | 0% | 11% | 14% | 14% |
| George St stairs exit 5 (1475916) | 22 | 0% | 0% | 14% | 9% |
| George St stairs exit 4 (830043) | 77 | 12% | 4% | 9% | 8% |
| George St stairs exit 2 (not its own) (1069059) | 62 | 11% | 0% | 0% | 0% |
| George St stairs exit 5 (1317013) | 59 | 8% | 8% | 4% | 5% |
| 3 (78246) | 90 | 7% | 0% | 0% | 0% |
| the rest | | 4% | 2% | 5% | 5% |

Central Station: 173,101 walks a weekday; 14 doors on city10

| door | m from the platforms' middle | A | B | C1 | C2 |
|---|---:|---:|---:|---:|---:|
| Eddy Ave escalators (1561660) | 176 | 39% | 21% | 19% | 21% |
| Lee St path exit 7 (1223734) | 218 | 26% | 23% | 28% | 21% |
| Eddy Ave stairs (902753) | 183 | 0% | 19% | 6% | 11% |
| Elizabeth St ramp exit 4 (1007879) | 130 | 0% | 18% | 13% | 15% |
| (unnamed) (1595247) | 148 | 16% | 1% | 3% | 1% |
| Eddy Ave lift exit 3 (1401293) | 35 | 0% | 0% | 0% | 13% |
| Chalmers St stairs exit 6 (1424554) | 199 | 0% | 12% | 11% | 11% |
| Eddy Ave stairs exit 3 (171716) | 80 | 9% | 0% | 9% | 0% |
| Pitt St path exit 1 (1229266) | 160 | 2% | 1% | 8% | 1% |
| (unnamed) (not its own) (712781) | 141 | 8% | 0% | 0% | 0% |
| Elizabeth St stairs (1057026) | 139 | 0% | 3% | 1% | 4% |
| the rest | | 0% | 1% | 1% | 1% |

Wynyard Station: 105,495 walks a weekday; 14 doors on city10

| door | m from the platforms' middle | A | B | C1 | C2 |
|---|---:|---:|---:|---:|---:|
| 2 (967744) | 127 | 0% | 44% | 15% | 15% |
| 2 (770150) | 126 | 39% | 0% | 0% | 0% |
| Carrington St path exit 1 (232894) | 48 | 3% | 4% | 25% | 26% |
| Clarence St path exit 4 (1235249) | 78 | 21% | 4% | 7% | 8% |
| Wynyard (492331) | 137 | 0% | 18% | 3% | 4% |
| York St path exit 3 (966678) | 41 | 7% | 0% | 16% | 16% |
| 3 (427452) | 105 | 16% | 2% | 8% | 7% |
| 3 (1058050) | 57 | 2% | 1% | 15% | 15% |
| Jamison St path (1288567) | 175 | 0% | 13% | 5% | 5% |
| Napoleon St path (1335297) | 198 | 0% | 12% | 5% | 5% |
| a node 69 m from Carrington St stairs exit 1 (not its own) (291791) | 127 | 12% | 0% | 0% | 0% |
| the rest | | 1% | 0% | 0% | 0% |

### 3. `parameters.json` is checked by the contract's own checker (e8c6536)

The Python copy of `checkParameters` is gone. `params._write` writes the file with `allow_nan` off to a temporary file
beside `parameters.json`, has `tools/movement/validate.ts --kind parameters` read it (node with the repository's tsx,
0.2 s), and puts it in place with the file's mode only if it passes; a refused write leaves the file as it was and no
temporary file. A run that writes checks `parameters.json` the same way before it reads anything else. Where node is
not on the path or tsx is missing, the run stops and says which. Of the reviewer's inputs on which the copy and the
contract disagreed, the tests hold five the contract refuses (weather an object or a string, a rhythm's days null,
rhythms a string, a `src` that is a byte-order mark) and one it keeps (a `src` that is U+0085). `record_seed` with an
infinite figure, which wrote `"figure": Infinity`, now stops: a number JSON cannot carry is never written. The suite
takes about 20 s longer for the checker's runs.

### 4. Round seventeen's two survivors (caf6ec1)

V7: Sydney's walks to stops take their targets from its survey's mean leg whatever VISTA's folder holds, and
Melbourne's take VISTA's; the test reads both through `legs.targets` with VISTA's reader replaced. E5: the inputs' key
is pinned to its recipe, each file of `shared/movement` digested under its city and name (`melbourne/counts.json`
beside `sydney/counts.json`).

### 5. Paid sides

Not built: it waits for N's mark of the links on a gated station's paid side.

### Mutants

`d34/mutate19.py` applies each of 34 mutants alone to a clone of the worktree's tools and shared at 849b600 and runs
the whole suite, four clones at a time: twenty of the doors and the keys (item 1 and its mend), twelve of the
contract's check (item 3), and round seventeen's survivors V7 and E5. Each fails a test (`d34/mutate19.out`).

### For the orchestrator, after round nineteen

1. The door's price. I propose C2, the straight line from the platforms' middle times 1.15. B, every door free, comes
   nearer at Swanston Street; C2 at the Degraves Street crossing and the underpass's gates. Four counts, with the other
   walks moving too in a bake, are thin ground between them. The split hangs on a few metres whichever point is
   priced from.
2. Where the platforms' middle comes from. PTV's timetable lists Melbourne's platforms with their codes. For Sydney, the
   map's stop positions in each stop area serve here, or S could read the platforms from Transport for NSW's train
   timetable through its adapter. A field in S's `stations.json` (the middle and its source) would carry it for both
   cities: a contract amendment for S. Until then the model could price from the station's point, C1.
3. Whether the walk from the platforms to the door belongs to the walk the decay is fitted to. If it does, the decay
   steepens to bring the mean walk back from 771 to 695 m in Melbourne and from 778 to 712 m in Sydney; if it does not,
   the price moves riders between doors and leaves every walk's length as the survey's.
4. For N: the network's node keys collide, 1,688 in Melbourne and 657 in Sydney on `city10`, and four stations' entries
   name one. The model takes the node nearest the station; a wider key, or each entry naming its node's tile, would
   settle it for every reader of the keys.
5. Flinders St (South), the station's front, carries about 50 of the trains' riders in every variant, and 4,575 walks
   besides, against 11,514 counted. Where each platform's stairs come up may put riders there, and the paid sides'
   mark (item 5) may send round by the street walks that now cross the concourse.

## Round eighteen

The orchestrator's two decisions on `bake24` (10 December 2026), built in e7a2529, 81c65ad and 0b47c98, with fab7de1
for the mutants that survived; nothing is baked. 294 tests pass at fab7de1, and each change's tests failed on the commit
before it (`d31/red18a.out`, `red18b.out`, `red18c.out`, `red18d.out`). City Square's steps, Flinders Street's corner
and the doors are left as they are, for the reader and N. Nothing was pushed.

### 1. `parameters.json` keeps the contract (e7a2529, 81c65ad)

`model.stationsMissing.melbourne` is a choice, as the file's other choices are: the value null, the rule and its
sources in `why` (the timetable's entrances, CC BY 4.0; the entrance nodes of the stop areas, relations 19852950,
19855968 and 19855916, ODbL 1.0), and the stations with the 400 m reach as the fallback `{stations, reach}`.
`params.stations_missing` reads it as the contract's `use` does, the value or else the fallback, so the run holds out
the same three stations' sites at the same reach. `validate.ts` passes the branch's file. The entry moves the inputs'
key, as round seventeen's mends do.

`params.breaches` is `checkParameters` read in Python line for line. It keeps TypeScript's undefined apart from null (a
leaf without a value is not a null one) and its falsy values (an empty object is truthy). A test runs `validate.ts` once
on 30 copies of the branch's file and holds `breaches` to the same lines on each. 24 copies are each broken in one rule;
the other six keep the rules as the contract reads them: the file as it is, a leaf standing F without a value, a
pending value as the contract asks, a null value with a null fallback (which TypeScript counts as defined), an empty
section, and a standings table, which is not a value.

Every write to `parameters.json` goes through `params._write`, which now checks what it would write and stops the run
on a breach, leaving the file as it was. A run that writes (`--parameters`, the write stage or all) checks the file
before it reads anything else, and stops there too. A fit or a week alone goes on.

The check found one write the contract refuses. In a city without a kept figure (both cities have one), the first
seed's `--parameters` run recorded `sentenceFigure` as computed with a null value and neither `why` nor `fallback`;
round fourteen's test of such a city ran into the check. The figure now waits for the second seed
as the contract's pending value: null, its `why` saying that the mean of the first two seeds' figures is kept once the
second judges it, its `fitBy` naming the second seed's run. The second seed's run keeps the figure, computed, as
before. Readers take only the value.

### 2. A scale within a tenth of its bound stands at it (0b47c98)

`fit.BOUND_EPS` is log 1.1, 0.0953. A fitted scale under 1.1 quarters (0.275) or over four divided by 1.1 (3.636)
stands at its bound, and its form is not written. `fitEarnsItsPlace` records the tenth in the code and in
`parameters.json`.

Before the change, every fitted scale of the forms `bake24` compared (`d31/bounds31.py`; in brackets each scale's
distance from its bound in logs; a form's components left out or held at one are not fitted):

| City, mode, seed | Written | level | centre (walking) or fit (riding) | beside | Under the tenth |
|---|---|---|---|---|---|
| Melbourne walking, 1 | centre | amenity ×4 (0) | centre ×2.764 (0.370) | amenity ×4 (0), centre ×2.702 (0.393) | centre |
| Melbourne walking, 2 | centre | ×4 (0) | ×2.770 (0.367) | ×4 (0), ×2.707 (0.390) | centre |
| Melbourne riding, 1 | fit | all ×0.850 (1.224) | work ×0.2517 (0.007), errands ×1.200 (1.204), recreation ×3.996 (0.001) | | **laid** |
| Melbourne riding, 2 | fit | all ×0.856 (1.230) | work ×0.2618 (0.046), errands ×1.201 (1.203), recreation ×3.930 (0.018) | | **laid** |
| Sydney walking, 1 | centre | amenity ×4 (0) | centre ×1.194 (1.209) | amenity ×4 (0), centre ×1.157 (1.241) | centre |
| Sydney walking, 2 | centre | ×4 (0) | ×1.177 (1.223) | ×4 (0), ×1.141 (1.255) | centre |
| Sydney riding, 1 | laid | all ×1.301 (1.123) | work ×0.573 (0.830), errands ×2.631 (0.419), recreation ×4 (0) | | laid |
| Sydney riding, 2 | laid | all ×1.303 (1.122) | work ×0.600 (0.875), errands ×2.556 (0.448), recreation ×4 (0) | | laid |

Only Melbourne's riding changes. Its work and recreation scales lie within the tenth on both seeds, so the fit is
passed over; the level form's misses in logs are larger than the model's as laid on both seeds, and riding is written
as laid, as on `bake23`, at about 1.41 times the survey's kilometres rather than 2.36. Every other written form stays.
The nearest scale the tenth leaves alone is Melbourne's walks about a centre on seed 2, 0.367 in logs from four, nearly
four times the tenth. The scales at four in walking's level and beside forms and in Sydney's riding fit stood at their
bound already.

### 3. Mutants

`d31/mutate18.py` applies each of 33 mutants alone to a clone of the worktree and runs the whole suite, four clones at
a time: four of the stations' reading, fifteen of the contract's rules, six of the run's check, four of the first
figure and four of the tenth. 29 failed a test at 0b47c98 (`d31/mutate18-first.out`). The four that passed each fail
one at fab7de1 (`mutate18s.out`): the contract's `use` reading the fallback first, which a file keeping the contract
cannot tell apart, now tried on a file with both; a pending value without `fitBy`; a value beside a null fallback;
and a rhythm whose sum is 0.005 from one.

### For the orchestrator, after round eighteen

1. **A city's first figure is pending.** The run's check stopped a write made only in a city without a kept figure
   (item 1; both cities have one), and I mended it within the contract rather than stop: there, `sentenceFigure` is
   now the contract's pending value until the second seed keeps a figure. It is in 81c65ad with the check; yours to
   keep.
2. **`bake25`** waits for `city11` to be confirmed and merged and for the reviewer's findings on `bake24`. It writes
   rounds seventeen and eighteen. Melbourne's riding will be laid unless `city11` moves its scales more than a tenth
   inside their bounds.

## `bake24-city10`: round sixteen on N's tenth network

Written from a git archive of 9c4337a (the joins rule on by default) on `city10-pristine` (N's `city10` cloned with
`cp -cR`: Melbourne ccf3fb00d6, network 545095a453; Sydney 1883280511, network 81e7643fab) in new folders, in the agreed
order (`d28/c10/chain28.sh`): seed 1 with `--stage fit --parameters` (`bake24-city10-fit`, which it leaves as it found
it), seed 2 with `--parameters` (`bake24-city10-seed2`), then seed 1 again without `--parameters` from its cached loads
(`bake24-city10`), so that its words take the mean. Both seeds began afresh under round sixteen's key. The earlier bake
folders are as they were. Both writes in each city pass the review's check (`check_write.py`: all checks pass) and
`validate.ts` on their `movement.json` (a good movement file each); `bake24-city10-fit` differs from `city10-pristine` in
no file, and `diff -rq` finds 0 files differing between `city10-pristine` and N's `city10` in either city after the chain
(`d28/c10/proof28.sh`, `check-*.out`). `validate.ts` refuses the `parameters.json` each run wrote, as it refuses the
branch's since 352158e (item 1 below). The bake's whole `parameters.json` is in the notes folder
(`model-M-parameters-bake24.json`); the branch's is `bake22`'s.

| Melbourne | `bake23-city8`, seeds 1 and 2 | `bake24-city10`, seeds 1 and 2 |
|---|---|---|
| The centre's scale | 2.5399, 2.5773 | 2.7640, 2.7704 |
| Walks a person, each seed's own | 1.479, 1.500 | 1.585, 1.588 |
| The figure found; written | 1.4895, the mean of the two; 1.5 | 1.5865, the mean of the two; 1.6, kept |
| The knot (sites, places) | 95,210 (136, 104) on both | 107,961 and 107,957 (122, 97) |
| Cells where the scale holds in full | 549 | 527 |
| Walking, left out: within ×2 (×3) | 88 (109), 87 (110) of 136 | 82 (105), 80 (104) of 122 |
| median, rms log | 0.911, 0.9967; 0.943, 1.0086 | 0.952, 1.0065; 0.954, 1.0121 |
| Near a station the model lacks: within ×2 (×3); rms log | (in the fit) | 5 (7) of 14 on both; 2.4063, 2.4027 |
| Every walking site the fit was not shown: within ×2 (×3) | 96 (119), 95 (120) of 155 | 96 (122), 93 (121) of 155 |
| rms log | 1.3241, 1.3350 | 1.4814, 1.4873 |
| Walking sites apart from the fit; counts with no link | 24; 20 | 24; 20 |
| The model's km to the survey's | ×2.029, ×2.033 | ×2.061, ×2.060 |
| Walking links written observed; tied | 196; 37,560 and 37,524 | 196; 37,320 on both |
| Walking people-km a weekday | 5,157,000, 5,165,686 | 5,236,183, 5,235,937 |
| Riding's form | as laid, on both | fitted, on both |
| Riding, left out: within ×2 (×3); rms log | 23 (31), 21 (31) of 56; 1.8677, 1.8662 | 20 (26), 19 (26) of 50; 1.8695, 1.8766 |
| Riding links written observed; tied | 68; 9,075 | 68; 9,071 |
| Riding people-km a weekday | 1,176,800, 1,176,658 | 1,989,840, 1,970,986 |
| Riding counts with no link | 23 | 22 |

| Sydney | `bake23-city8`, seeds 1 and 2 | `bake24-city10`, seeds 1 and 2 |
|---|---|---|
| The centre's scale | 1.0828, 1.0814 | 1.1936, 1.1774 |
| Walks a person, each seed's own | 0.720, 0.719 | 0.782, 0.772 |
| The figure found; written | 0.7195, the mean of the two; 0.7 | 0.777, the mean of the two; 0.7, kept |
| The knot (sites, places) | 66,693 (115, 113) | 69,558 and 69,562 (115, 113) |
| Cells where the scale holds in full | 1,356 | 1,532 |
| Walking, left out: within ×2 (×3) of 115 | 80 (101), 80 (101) | 82 (101), 83 (100) |
| median, rms log | 1.140, 0.8762; 1.131, 0.8944 | 1.097, 0.8752; 1.076, 0.8947 |
| Every walking site the fit was not shown: within ×2 (×3) of 124 | 83 (106), 83 (106) | 85 (106), 86 (105) |
| Walking counts with no link | 1 | 1 |
| The model's km to the survey's | ×1.590, ×1.591 | ×1.622, ×1.619 |
| Walking links written observed; tied | 241; 47,316 on both | 241; 46,984 on both |
| Walking people-km a weekday | 6,890,395, 6,892,145 | 7,026,690, 7,016,665 |
| Riding, left out: within ×2 (×3) of 110 | 67 (86), 68 (85) | 67 (86), 68 (85) |
| Riding links written observed; tied | 0; 30,047 and 30,048 | 0; 29,972 on both |

(`d30/rep30.out`, round thirteen's `rep27.py` on the four reports and pages.) Melbourne's fit takes 122 walking sites
where `bake23`'s took 136: round fourteen's rule holds the 14 within 400 m of Parkville's, Arden's and Anzac's entrances
out of the fit and the knots and tests them as their own set, and six riding sites with them.

**The figure and the kept rule.** Melbourne's seeds find 1.585 and 1.588. Their mean, 1.5865, lies 0.0135 from the kept
1.6, inside the band of half a tenth and a third of a tenth (0.0833): the second seed keeps 1.6, and both pages say "1.6
short walks a day". The figure the run judged against is the branch's, `bake22`'s 1.6; `bake23`'s 1.5 is in the notes
folder alone. Judged against 1.5, the mean lies 0.0865 off, beyond the band, and the words would read 1.6 all the same.
Sydney's seeds find 0.782 and 0.772. Their mean, 0.777, lies 0.077 above the kept 0.7, 0.0063 inside the band's edge
(0.7833), so 0.7 stays; a mean of 0.784 would have written 0.8. Sydney's scale rises from 1.08 to 1.19 and the cells
where it holds in full from 1,356 to 1,532. What moved either figure is not decomposed on `bake24`'s loads. Melbourne's
rises by 0.097 from `bake23`'s mean, and three pieces of it are known from measures on `city8`, none on `city10`: holding
out the sites near the three stations lowered the mean by 0.060 (round fourteen's item 5, 1.4895 to 1.4295); the
placing of the people set down lowered the rate by 0.014 at `bake23`'s scale (round sixteen's item 1); City Square's
steps, in `bake23`'s fit at ×5.5 their count, lowered its mean by 0.049, and on `bake24` they have nothing laid under
them and carry only themselves (below). The rest is `city10` and rounds fourteen to sixteen's other changes.

**The tied counts.** The seeds give every link the same basis in both cities and both modes (`d30/cmp/cmp30.py`,
`cmp30-*.out`): Melbourne's walking ties 37,320 links on both (`bake23` 37,560 and 37,524, 36 differing), its riding
9,071; Sydney's walking 46,984, its riding 29,972 (`bake23` 30,047 and 30,048). No walking count lies in the fade's
band. Arden's steps, whose pull was 0.658 and 0.306 on `bake23`'s seeds, now have 0.0056 of a walk a weekday under them
at scale one and carry only themselves, as do City Square's steps, Garden Courtyard's northwest path and Man With The
Donkey's entrance (nothing laid), and Sydney's Craigend Road's south side (0.189 on both seeds). Sydney's riding keeps
`bake22`'s three in the band, now with one pull on both seeds: Missenden Road and King Street's junction 0.102, the M4
Cycleway at Holroyd 0.994, the Captain Cook Bridge cycleway 0.765. Of the estimated walking links of 1,000 or more a
weekday, 81.2% and 97.2% lie within ×1.1 and ×1.25 of each other between the seeds in Melbourne (`bake23` 79.1%,
96.4%), 82.8% and 97.9% in Sydney (80.6%, 97.2%).

**Melbourne's riding is written fitted.** On `bake23` the fit put riding's recreation at four times its laid level, its
bound, and a form with a scale at its bound is not written (`fit.at_bound`, the orchestrator's decision of 8 December),
so the model stood as laid. On `bake24` the fit finds nearly the same scales, work ×0.252, errands ×1.200 and recreation
×3.996 (seed 2: ×0.262, ×1.201, ×3.930), recreation 0.1% inside the bound. The fitted form beats the laid one at the 44
sites left out (20 (26) within ×2 (×3), rms log 1.434, against 19 (27), 1.507; seed 2 19 (26), 1.445 against 17 (27),
1.513), so it is written on both seeds. At the 82 sites held out of riding's fit it scores 46 (58) against the laid
model's 52 (63), rms log 1.329 against 1.196. Melbourne's riding goes from 1.41 to 2.36 times the survey's kilometres,
and its people-km a weekday from 1.18 to 1.99 million. Whether the six sites held out or `city10` moved recreation off
the bound is not measured. Sydney's riding is `bake23`'s.

**Flinders Street's corner and City Square** (`d30/fss30.py` from the written tiles; `d30/sites30.py` from the reports).
The watched links, the people a weekday written on each:

| Link | `bake23`, seeds 1 and 2 | `bake24`, seeds 1 and 2 |
|---|---|---|
| The 6 m tunnel link at the station's Swanston Street corner (`0_-1:1324514198`) | 51,164, 25,581 | 0, 0 |
| The 32 m join up at Flinders Street (`0_-1:702010686`) | 48,692, 25,581 | not on `city10` |
| The 45 m link across the gate line (`0_-1:1612950120`) | 19,007, 41,971 | not on `city10` |
| The 28.5 m join up at Town Hall (`0_-1:421502104`) | 9,985, 9,985 | 0, 0 |
| City Square's steps (`0_-1:610413085`), written at their count | 1,948 | 1,948 |

The counted sites about them, each with its count and the model the report gives it:

| Site | Count | From the corner | `bake23`, seeds 1 and 2 | `bake24`, seeds 1 and 2 |
|---|---|---|---|---|
| Swanston St, path, steps (City Square) | 1,901 | | 10,468, 10,534 | 0, 0 |
| Princes Bridge | 23,825 | 67 m | 29,960, 30,236 | 24,955, 25,066 |
| Flinders St (South) | 11,514 | 109 m | 12,423, 12,450 | 4,649, 4,632 |
| Swanston St, road, crossing (58091) | 10,891 | 134 m | 8,991, 5,960 | 6,765, 6,450 |
| Swanston St, crossing, south | 5,634 | | 13,293, 13,283 | 12,492, 12,478 |
| Flinders La-Swanston St (West) | 34,986 | | 66,187, 64,208 | 51,687, 51,009 |
| Flinders St- ACMI | 6,904 | | 17,459, 19,104 | 11,324, 11,113 |
| Flinders Underpass, walkway (apart) | 15,785 | | 45, 27 | 108, 59 |

Walking in a tunnel within 400 m of the station falls from 5.08 and 5.02 million people-metres a weekday on 290 links
(2,642 m) to 3.56 million on 344 links (3,036 m). The busiest tunnel link there is the underpass's walkway, written at its
count (15,592). On `city10` the tunnel link at the corner and the join up at Town Hall carry nothing, and City Square's
steps are again a link no route takes, as on `bake22`: they carry their count alone. Which routes reach the steps is for
N and the reader.

**The doors** (`d30/doors30.py`: 9c4337a's joins on `city10`, `bake24`'s seed 1 loads, the walks about a centre's fitted
part at its scale, 2.764, and the other at one). Flinders Street Station joins 12 nodes on `city10` (14 on `city8`). The
people a weekday on the walking links meeting each:

| Node | Where | Links (in a tunnel) | Trains | Walks about a centre |
|---|---|---|---|---|
| 128031 | -37.81736, 144.96584 | 3 (0) | 47,960 | 521 |
| 1632676 | -37.81701, 144.96705 | 2 (0) | 42,375 | 3,729 |
| 1493647 | -37.81784, 144.96574 | 2 (1) | 12,839 | 0 |
| 2002348 | -37.81844, 144.96757 | 2 (0) | 12,270 | 7 |
| 1268181 | -37.81761, 144.96782 | 2 (0) | 5,689 | 0 |
| 1011321 | -37.81799, 144.96612 | 2 (0) | 1,973 | 1,194 |
| 282002 | -37.81837, 144.96754 | 2 (0) | 551 | 1,502 |
| 276230 | -37.81778, 144.96792 | 2 (0) | 275 | 0 |
| 1757789 | -37.81772, 144.96703 | 2 (0) | 114 | 8,737 |
| the other three | | 4 (1) | 0 | 0 |
| all 12 | | | 124,047 | 15,690 |

The walks about a centre at the doors are 13% of the trains' walks there; on `city8` at `bake23`'s scale they were 30%
under round sixteen's placing (38,578 against 126,845) and 196% under `bake23`'s.

**The eleven stops that join the street at a distance, on `city10`** (`d28/c10/joins16.py`, 9c4337a's joins, the rule
on). None joins a node below the street:

| Stop | A weekday | Joins | The nearest (on `city8`) | The nearest node below the street |
|---|---|---|---|---|
| QVB, York St, Stand E | 5,567 | 4 | 47.7 m (48 m) | 6 m |
| Wynyard Station, York St, Stand L | 1,646 | 4 | 8.4 m (6 m) | 3 m |
| Chatswood Station, Stand A | 1,627 | 4 | 3.4 m (3 m) | 2 m |
| Leichhardt North light rail | 601 | 4 | 14.6 m (15 m) | 3 m |
| Prairiewood, Liverpool-Parramatta Twy (2176261) | 512 | 4 | 19.0 m (19 m) | 14 m |
| Prairiewood, Liverpool-Parramatta Twy (2176262) | 450 | 4 | 15.5 m (15 m) | 6 m |
| Mascot Station, Bourke St, Stand D | 166 | 4 | 5.8 m (1 m) | 1 m |
| Wynyard Station, York St, Stand K | 72 | 1 | at the stop (6 m) | 3 m |
| Macarthur Square, Kellicar Rd, Stand 4 | 34 | 1 | at the stop (16 m) | 3 m |
| Miller St after McLaren St | 1 | 1 | at the stop (4 m) | 4 m |
| Redfern Station, Gibbons St, Stand A | 0 | 4 | 9.5 m (9 m) | 3 m |

**The share of commuters among the people present** (`d30/rate30.py`: round sixteen's measure on `city10` with
`bake24`'s knots, scale and decays). The scale holds in full in 527 cells, where 776,449 people are present on a weekday:
jobs 364,026 (47%), people set down 270,679 (35%) and visits 141,743 (18%), as on `city8`. VISTA puts 47.8% of the people
set down in the City of Melbourne on a weekday on their way to work, so 129,304, 16.7% of those present, are commuters
counted twice. Counted once, the rate would read 1.9013 walks a person rather than 1.5846 (seed 2 1.9054 rather than
1.5881); were every person set down a job or a visit already, 2.4327. Both reproduce the report's cells and people
present.

**The five sites outside the fit the placing moved most** (round sixteen's measure on `city8` at `bake23`'s knots and
scale, the review's corrected formula, `d28/compare16d.py`; beside it the model `bake24` writes, at its own scale and
knots, from its reports). Of the 69 sites with a count outside the fit, 27 lie past five times it under 6205609 and 29
under 8d25daa; with the fit's 8 and 10, every site's 35 becomes 39.

| Site | Count | Why outside the fit | `bake23` | 6205609 | 8d25daa | `bake24`, seeds 1 and 2 |
|---|---|---|---|---|---|---|
| Royal Parade, path, RHS (58096) | 1,781 | apart: on the paths walked for their own sake, tested apart | 521 | 579 | 223 | 224, 226 |
| Flinders Underpass, walkway (209) | 15,785 | apart, as above | 46 | 93 | 53 | 108, 59 |
| Royal Parade, path, LHS (58095) | 1,277 | apart, as above | 49 | 83 | 49 | 49, 68 |
| Berwick Village, West End of Blackburne Square | 627 | far from a centre: Casey, never shown to the fit | 9 | 15 | 9 | 9, 9 |
| Swanston St, elevator Entrance (58897) | 630 | kept out: a count of a doorway, a lift, a barrier, a forecourt or a car park's crossing | 13,357 | 19,424 | 13,330 | (kept out of the report) |

Royal Parade's right-hand path passes five times its count under 8d25daa, its walks about a centre falling from 359 to 2
at `bake23`'s scale, and so does Powlett Park's path2 (137 counted; 624 → 709; kept out as sharing its link with another
count). The other four were past it already, the elevator entrance above its count, the rest below.

**Times** (`chain28.out`; beside other runs, the load 9 to 21, so not measured alone). Melbourne: the fit 3,430 s, seed 2
4,126 s, seed 1 written again from its loads 370 s; the peak memory of the run's processes 34, 32 and 7 GB. Sydney: 1,921,
1,946 and 197 s; 23, 21 and 5 GB.

### For the orchestrator, after `bake24`

1. **`parameters.json` breaks the contract since round fourteen.** 352158e wrote `model.stationsMissing.melbourne` as a
   value whose standing is `assumed`; the contract (`shared/movement/parameters.ts`, `checkParameters`) allows an assumed
   value only as null, with `why` and a `fallback`. `validate.ts` refuses the branch's file and every file `bake24`
   wrote ("a value whose standing is assumed must be null"); `bake23`'s passed. `web/src/engine/people.ts` reads the file
   through `parameters()`, which throws on it, so wherever a city offers the walking and riding layers they would fail
   to start, with a warning in the console, once the branch is merged. The rounds since checked the writes and the
   movement files, not the parameters file. The mend that fits the file's other choices (`correctionPull`, `tiedAt`):
   the value null, the rule and its sources in `why`, the stations and the reach as the `fallback`, and
   `params.stations_missing` reading the fallback, with a test that the branch's file keeps `checkParameters`' rules. It
   moves the inputs' key, as round seventeen's mends do already. Nothing was changed; yours to order.
2. **Melbourne's riding rides on a 0.1% margin.** The fitted form is written because recreation's scale lies 0.1% inside
   the bound (`BOUND_EPS` is a millionth in logs); at the bound, as on `bake23`, the model stands as laid at 1.41 times the
   survey's kilometres, not 2.36. Whether a scale so near its bound stands at it is yours.
3. **City Square's steps and Flinders Street's corner on `city10`.** No route takes the steps, the tunnel link at the
   corner carries nothing, and Flinders Street's south side falls from 12,423 to 4,649 a weekday against 11,514 counted.
   For N and the reader, with the doors' table above.
4. **Sydney's figure lies 0.006 inside the kept rule's band.** 0.7 stays on `bake24`; a later bake whose mean passes 0.783
   writes 0.8.
5. **The kept figure on the branch.** `bake24` judged Melbourne's figure against `bake22`'s 1.6, the branch's, since
   `bake23`'s parameters were kept in the notes folder; judged against `bake23`'s 1.5 it writes 1.6 too. Which bake's
   `parameters.json` the branch should carry is yours.

## Round seventeen

The orchestrator's three small mends on the review of round sixteen (10 December 2026), built in 59882bd, 3302cde and
e30c716 while `bake24` runs from its archive of 9c4337a, which they do not touch. 287 tests pass at e30c716. The
mends' tests failed on 9c4337a (`d29/red17.out`). Nothing was pushed.

### 1. VISTA's waves of trips are keyed, for Melbourne alone (59882bd)

The key read VISTA's folder whole, so a `.DS_Store` the Finder writes, a note or `urls.txt` refused a rerun. `legs.vista_files`
lists the files `vista_access` reads, each recent wave's `trips_vista_YYYY_YYYY.csv`, and the key reads those, by their
content, for the cities whose runs read them (`legs.VISTA_CITIES`: Melbourne, whose stops' walks take their targets from
them; Sydney's take theirs from its survey's mean leg). The councils' outlines stay in both cities' keys. A folder is no
longer digested whole. The test fills VISTA's folder: a `.DS_Store`, a note, `urls.txt`, the 2012-2020 file and the
persons' and households' files leave both keys; a wave's trips changed, or a new wave, moves Melbourne's and leaves
Sydney's.

### 2. Each city keys what it reads, whichever city it belongs to (3302cde)

Sydney's riding classes take their share on scooters from Melbourne's `counts.json` (`scooter_shares`), which Sydney's
key did not read. `pair_files(city)` gives a city's own `PAIR_FILES` and `EVERY_CITY_READS`, the files of
`shared/movement` every city's run reads: Melbourne's `totals.json` (VISTA's rhythms and purposes) and `counts.json`. The
test triples Melbourne's scooters (the share more than doubles) and both keys move; Melbourne's `count-lines.json` or
`visitors.json` moves Melbourne's alone, Sydney's `counts.json` Sydney's alone. Sydney's report reads Melbourne's latest
fit for its carried-over score, which the key leaves out: it is a result of Melbourne's run, written between Sydney's
seeds in the bakes' order, and it moves the report's score alone. `CC` naming the same compiler another way still moves
the key, as the orchestrator leaves it.

### 3. Tests for the survivors (e30c716)

| Survivor | Test |
|---|---|
| S13: the placing's cache takes no notice of the people set down | a stop setting down twice the people is placed afresh, the difference the stop's own placing |
| S14: the placing is kept whatever the decays become | on the same inputs another decay places the people as inputs read anew would |
| S17: a destination's cell numbered with the grid's height for its width | on a frame twelve cells wide and ten high each stop's people lie where `assign.run` lays its walks |
| S20: the placing's walks without the margin load cuts the network by | each draw runs at `MARGIN_SPEED`'s least cost a metre, the graph given back as it was |
| Q9: a file read by its size | one byte changed in place, the size the same, moves the key (the trip ends, the stops, the layers, a wave) |
| Q10: a folder read without its files' names | cannot arise: a folder is no longer digested (mend 1); the test of mend 1 holds `file_digest` of a folder to nothing |
| Q16: .geo's key lists Melbourne's trip ends for every city | each city's key moves with its own trip ends, a file changed or one more, and stands when the other's change |

`d29/mutate17.py` applies each mutant alone to a clone of the worktree and runs the whole suite: the six survivors that
can arise and nine of mends 1 and 2 (VISTA keyed for every city, or for none, every csv of the folder, the folder keyed
whole, Sydney reading VISTA; every city's key without Melbourne's counts or totals, with both cities' files, with
Melbourne's of every name), 15 in all. Each fails a test (`d29/mutate17-first.out`, `mutate17q.out`). Q16 passed the first draft of its test, whose two cities' trip
ends had the same names, the mutant listing Melbourne's folder and reading the city's own files; the test now adds a
file to one city alone.

## Round sixteen

The orchestrator's five items on the review of round fifteen (10 December 2026), built in 8d25daa, 10fb124 and 9c4337a,
measured on `city8-pristine` from `d28`. 279 tests pass at 9c4337a. Each change's tests failed on the code before it
(`d28/red16a.out`, `d28/red16b.out`). `bake24` runs on N's tenth network (`city10-pristine`, cloned from N's
`web/public/<city>/city10`: Sydney 1883280511, Melbourne ccf3fb00d6, no file differing) with 9c4337a, as the orchestrator
ordered once the measure below was in. Nothing was pushed.

### 1. A stop's people are present where their walks from the stop end (8d25daa)

Under round fifteen's mend 1 a person set down at a stop left by its doors twice: on the walk from the stop, and again
from the stop's joins on the walks about a centre. Now the people a stop sets down are placed among the people present in
the cells where its walks from the stop end, in the shares those walks are laid in, and their walks about a centre begin
there, from the cells' joins, as the cells' jobs and visits do. `loads.walks_from_stops` takes each stop in the grid with
alightings. A stop in the run's cells is spread by `stop_shares`: each draw of its class's walks laid from the stop's
joins as a matrix (`assign.run(matrix=True)`) to the destinations within the class's reach, weighted by their jobs and
residents and the class's fitted decay, in proportion over all the stop reaches, a k-th on each draw. A stop outside the run's
cells, or whose walks reach nothing, keeps its people in its own cell. The decays are the stops' calibration, so the run
finds the stop classes' decays before it places anyone (`inp.stop_walks`). The shares are cached by the inputs, the
component, the decay, the noise, the margin speed, the joins, the draws and the stop (`loads/<component>.setdown-<key>.npz`).
The report's `setDown` gives each class's stops, the people set down and those kept at the stop. The walks about a
centre's key names the rule, so they are laid afresh; round fifteen's start at a stop's joins (`centre_origins`) is gone.
The tests set four stops in a small city: their people lie where `assign.run` lays each stop's walks, a stop joining
nothing keeps its own, a stop outside the run's cells keeps its own, the shares are cached and found again by what they
rest on, and the walks about a centre start from cells alone.

On `city8`, with `bake23`'s decays (bus 4.0, rail 2.181, tram 4.362), knots and scale (2.5399)
(`d28/centre16.py`), the stops place 315,205 people a weekday from 17,023 bus stops (10 kept at the stop), 579,114 from
216 stations and 450,924 from 1,607 tram stops. The walks about a centre start from 198,910 cells. Placing took 316 s,
545 s and 152 s and the walks about a centre 1,064 s and 1,819 s, 3,910 s in all, on a machine at a load of 23 to 40 (not
alone): placing adds about 17 minutes to each Melbourne seed's run.

The review's table of sites (`d28/compare16d.py`: the whole model of `bake23`'s week stage, the walks about a centre's
fitted part exchanged for each code's at `bake23`'s scale and its part at scale one as it is; the ×5 test floors the
model at one walk a weekday). Corrected in round seventeen: as handed over, the table took `sites15.py`'s formula, which
scales both parts by the fitted scale, and read 6205609's fit 111, 0.953 and 1.017, and 8d25daa's 110, 11, 1.006 and,
over every site, 139, 40 and 1.726; the review of round sixteen found the formula's fault and gives the table below.

| | within ×2 | within ×3 | over ×5 | median model/count | rms log |
|---|---|---|---|---|---|
| the fit's 136 sites, `bake23` (7bf1f07) | 88 | 110 | 8 | 0.920 | 1.014 |
| the fit's, 6205609 (0437907) | 84 | 110 | 8 | 0.960 | 1.020 |
| the fit's, 8d25daa | 87 | 111 | 10 | 0.921 | 1.012 |
| every site (205), `bake23` | 107 | 140 | 35 | 0.750 | 1.669 |
| every site, 6205609 | 104 | 139 | 35 | 0.758 | 1.654 |
| every site, 8d25daa | 107 | 140 | 39 | 0.754 | 1.663 |

By the fit's own rule (`fit.beats`: more sites within two and a smaller rms log) 8d25daa beats 6205609 at the fit's sites,
so it is not worse in the fit. Two more of the fit's sites pass five times their count, and two more outside it
(Royal Parade's right-hand path and Powlett Park's path2).

| Site | Count | `bake23` | 6205609 | 8d25daa |
|---|---|---|---|---|
| Flinders Ln-Degraves St (Crossing) | 6,111 | 20,876 | 26,131 | 15,154 |
| Flinders Ln-Degraves St (North) | 8,063 | 19,376 | 24,803 | 20,669 |
| Swanston St, elevator Entrance | 630 | 13,357 | 19,424 | 13,330 |
| Swanston St, crossing, south | 5,634 | 13,282 | 17,729 | 12,972 |
| William St, Crossing | 5,314 | 8,379 | 11,125 | 7,639 |
| Collins Place (North) | 6,648 | 7,098 | 12,925 | 6,587 |
| La Trobe St (North) | 6,936 | 24,645 | 3,721 | 4,409 |
| Town Hall (West) | 35,699 | 25,899 | 33,985 | 25,608 |
| Spencer St-Collins St (North) | 25,339 | 18,831 | 23,547 | 19,110 |
| Flinders La-Swanston St (West) | 34,986 | 66,017 | 77,647 | 53,311 |
| Melbourne Central | 27,698 | 29,075 | 28,396 | 18,107 |
| I-Hub Southern Cross Station, Bourke Street | 11,287 | 42,305 | 50,910 | 33,279 |

The rate, `bake23`'s scale times the walks laid over the people present where the scale holds in full: `bake23` 1.4787
(549 cells, 791,411 present), 6205609 1.4804, 8d25daa 1.4643 (580 cells, 790,643 present, 455,811 laid at scale one).

The doors (the review's `doors15.pkl`, Flinders Street's 14 joins): the people a weekday on the walking links meeting
them, of the walks to and from trains (`bake23`'s walk.rail) and of the walks about a centre (at `bake23`'s scale).

| Node | Trains | Walks about a centre, `bake23` | 6205609 | 8d25daa |
|---|---|---|---|---|
| 129823 | 48,246 | 0 | 29,413 | 1,220 |
| 1655480 | 42,422 | 17,310 | 43,431 | 14,570 |
| 1514730 | 13,074 | 442 | 4,671 | 634 |
| 2030314 | 12,835 | 165,811 | 9,461 | 5,538 |
| 1286064 | 5,757 | 552 | 8,597 | 964 |
| 1163933 | 1,797 | 0 | 187 | 419 |
| 1025458 | 1,793 | 350 | 3,637 | 2,301 |
| 286014 | 513 | 0 | 1,151 | 0 |
| 280141 | 278 | 10,083 | 3,546 | 3,450 |
| 1782397 | 131 | 54,419 | 8,280 | 9,482 |
| the other four | 0 | 0 | 0 | 0 |
| all 14 | 126,845 | 248,967 | 112,374 | 38,578 |

The walks about a centre at the doors fall from 89% of the trains' walks there to 30%. On the watched links at scale one:
the 32 m join up at Flinders Street 558 (6205609 379), the tunnel link none, the steps at City Square 2,211 (1,362), the
28.5 m join up at Town Hall 2,978 (1,808), the 45 m link across the gate line 534 (514).

### 2. What "a person" is in the walking sentence (a measure)

A commuter set down in the centre counts twice among the people present: once as an alighting where their walk from the
stop ends, once as a job. VISTA's trips of 2022-23 to 2024-25 (`.geo/dl/ends/vista`, CC BY 4.0, each weighted by
`trippoststratweight`; `d28/purpose16.py`) give the weekday trips by train, tram or public bus that end in the City of
Melbourne: 813 records, 719,387 trips a weekday. Of those people 47.8% are going to work (by the place, 45.9% to a place
of work); the three waves give 49.5%, 49.7% and 44.8%. The rest go home (14.2%), to study (11.0%), to see people (11.0%),
to shop (6.5%) and on personal business (5.2%). Some change vehicles on the way (1.16 legs a trip),
and the work trips' share of the legs is 47.3%. Sydney's open tables give no purpose at the destination, so Melbourne's
share stands for both.

On `city8` at `bake23`'s knots and scale (`d28/rate16.py`) the people present where the scale holds in full are 47% jobs,
35% people set down and 18% visits, under 8d25daa's placing as under `bake23`'s. Of the 274,563 set down, 47.8%, or
131,160, are counted among the jobs too: 16.6% of the 790,643 present. Counted once, the rate would read 1.7555 walks a
person rather than 1.4643 (under `bake23`'s placing 1.7768 rather than 1.4787); were every person set down counted among
the jobs or the visits already, 2.2433. The figure stays as defined. "A person" in the sentence is a person present in
the centre on a weekday as a job, a visit or a person set down, so a commuter who arrives by train, tram or bus is two of
them.

### 3. The pair's key is read first and holds the joins rule, the files of `.geo` and the environment (10fb124)

The joins rule is on unless `--no-ends-at-doors` turns it off (`run`'s default and argparse's `BooleanOptionalAction`;
`--ends-at-doors` still reads), since every bake runs with it, and the key records it (`endsAtDoors`): a seed fitted with
the rule no longer pairs with one run without it, and seed 2 with `--parameters` and the rule off after seed 1 with it
stops before it fits, `parameters.json` as it was (order15's case 14). `run` reads the key (`pair_key`) before it reads
the trip ends, the network or the counts and records that key, so a file changed during a run no longer gives the record
the changed file's key (late15.py). `geo_version` adds every file of `.geo` a run reads beside the network, each by its
content: `grid.json` and every `.npy`, `.npz` and `.csv` of the trip ends' folder (the arrays, the journeys and
`stops.npz`, whose manifests hold no hashes), the bake's `layers.pkl`, the extract and Overture's water, and the
councils' outlines and VISTA's records under `.geo/dl`, which the run reads too. A file touched, a cache in `model/` and a
file the run does not read leave it standing; a digest is kept for the process by the file's path, size and times.
`environment()` gives Python's, NumPy's and SciPy's versions and the first line of the C compiler's `--version` (`CC`,
else `cc`; "no compiler" where it does not run, the sums then numpy's). The key is the network, the city, the code, the
inputs, the files of `.geo`, the environment and the rule; `pair_words` names them all, and the figure's source in
`parameters.json` says so. The key takes 0.8 s to read on Sydney's first reading.


### 4. The sensors' rule holds 14 walking sites

The review is right: the rule also holds 59441's walking line, Abbotsford Street's east crossing, 405.3 m from Arden,
with its sensor's riding line 59435 at 397.7 m, a row of `bake23`'s fit (counted 437, modelled 832). `sm15.py` counted
over round fourteen's measure's rows, which lack it and its riding twin. The fit loses 14 walking and 6 riding sites under
both round fifteen's rules; both sentences above are corrected. Round fourteen's rule, by each line's own point, held 13.


### 5. Tests for the survivors (9c4337a)

| Survivor | Test |
|---|---|
| L2: a tram or bus stop's mark joins at any level | a tram stop and a bus stop beside a station's mark on a passage in a tunnel join the street, the station joins the mark |
| K5: the key takes no notice of Python's version | the environment's words change with Python's version (`sys.version_info` patched) and the key with them |
| K14: Sydney's inputs leave Melbourne's totals out | Sydney's key moves when Melbourne's `totals.json` changes |
| K16: a module's text of a `*_SRC` name moves the key | a `*_SRC` and a `*_UNIT` string rewritten leave the code's digest standing; a `*_NONE` string moves it |
| W6: a write marks a pair of another key | a write with a pair of another key in `parameters.json` stops and leaves the file as it was |
| H8: a held line takes the farthest of the sensor's lines within 100 m | a line within 100 m of two held lines takes the nearer's station |

`d28/mutate16.py` applies each mutant alone to a clone of the worktree and runs the whole suite: the review's six
survivors and 21 of this round's items 1 and 3, 27 in all. Each fails a test; L2, K5, K14, K16, W6 and H8 each fail
only their new test.


### For the orchestrator, after round sixteen

1. **`bake24` on `city10`** runs with 9c4337a, both seeds afresh under the new key: Melbourne's seed 1 began fitting at
   20:17. Its figure, both seeds, the kept rule's verdict, the tied counts, the loads at Flinders Street's corner and City
   Square, the doors and the share of commuters follow when it is written and checked.
2. **The sites past five times their count.** By the fit's rule round sixteen beats round fifteen at the fit's sites, but
   two more pass five times their count there, and two more outside it. `bake24`'s fit refits the scale and the
   knots on the new placing; the table above holds `bake23`'s.
3. **The stops that join the street at a distance, on `city10`** (`d28/c10/joins16.py`, 9c4337a's joins, the rule on).
   None of round fifteen's eleven joins a node below the street. QVB's York Street Stand E (5,567 a weekday) joins four
   street nodes, the nearest 47.7 m off (48 m on `city8`), with a node below the street 6 m from it. Leichhardt North's
   light rail 14.6 m, Prairiewood's two stands 19.0 and 15.5 m, Wynyard's Stand L 8.4 m (6 m on `city8`), Chatswood's
   Stand A 3.4 m, Mascot's Stand D 5.8 m (1 m), Redfern's Stand A 9.5 m. Three now join one node at the stop itself:
   Wynyard's Stand K (6 m on `city8`), Macarthur Square's Stand 4 (16 m) and Miller Street after McLaren Street (4 m).

## Round fifteen

The orchestrator's six mends on the review of round fourteen (10 December 2026), built in 6205609, cbabc0e, 207105a,
194e56e, 201ed7a and 0437907, measured on `city8-pristine` from `d27/r15`. 268 tests pass at 0437907. Each change's
tests failed on the code before it. No network was baked: `bake24` runs on N's tenth network and waits for the
orchestrator's word on `city10`. Nothing was pushed.

### 1. A stop's riders start at the stop (6205609)

The walks about a centre take their people from the cells and the stops apart. A cell sends its jobs and its shops' and
places to eat's visits from its centre, joined as before (`Inputs.centre_cells`); each stop in an inner cell sends its
alightings from the stop's joins, as the walks to and from that stop join it (`stop_joins`: a station's marks, a tram or
bus stop's join, `loads.centre_origins`). The walks' destinations do not change. The rate counts a cell and its stops
once (`cell_of`). The loads' cache key names the change (`stopsAtTheirJoins`), so the walks about a centre are laid
afresh. The test sets a station's mark in a cell of jobs: the station's people leave from the mark, the cell's from the
cell's joins.

On `city8` Melbourne's walks about a centre now start from 48,292 cells and 18,846 stops. The trace of round fourteen's
review at Flinders Street (`d27/r15/trace15.py`, the walks about a centre alone, eight draws, a weekday at scale one and
at `bake23`'s fitted scale, 2.5399):

| Link | 7cde91d | cbabc0e | cbabc0e at 2.5399 |
|---|---|---|---|
| the 32 m join up at Flinders Street (0_-1:702010686) | 28,405 | 379 | 964 |
| the tunnel link (0_-1:1324514198) | 0 | 0 | 0 |
| a link a fare gate stands on | 33,781 | 3,000 | 7,619 |
| the 45 m link the bake laid across the gate line (0_-1:1612950120) | 4,244 | 514 | 1,305 |
| a link on Flinders Street's paid side | 6,287 | 4,611 | 11,711 |
| the steps at City Square (0_-1:610413085) | 2,565 | 1,362 | 3,458 |
| the 28.5 m join up at Town Hall (0_-1:421502104) | 3,311 | 1,808 | 4,591 |

At `bake23`'s scale the cell at the Flinders Street corner put 71,973 on the 32 m join under 7cde91d and puts 526 now;
the station's people put 170 there, 2,898 on the gate's link and 7,821 on the paid side.

### 2. A station's marks keep their joins at any level (cbabc0e)

A station's or a wharf's marks join wherever they lie, in a tunnel or not (`attach_marked(any_level=True)`); tram and
bus stops and every other trip end keep mend 1 of round fourteen. `assign.JOINS` says so, and every load's key with it.
The test sets a station's mark on a passage in a tunnel: it is joined, and a tram stop's mark there is passed by.

The stops whose joins change after both mends, on `city8` with the joins rule on (`d27/r15/compare15.py`, every stop in
`compare15-CITY.out`), with their boardings and alightings a weekday:

- **Against `bake23`'s code (7bf1f07).** No station or wharf. Melbourne: 2 tram stops, RMIT University/Swanston St
  (2,795; its one join, below the street, gives way to four, the nearest 3 m off) and Flagstaff Station/La Trobe St
  (352), and 1 bus stop, Watsonia Station (42). Sydney: 8 tram stops (53,258: Central Chalmers Street 28,312, Town Hall
  17,426, Pyrmont Bay 2,819, John Street Square 1,529, Dulwich Hill 1,001, Bank Street 949, Dulwich Grove 622,
  Leichhardt North 601) and 21 bus stops (21,101: Parramatta Station Stand B3 9,338, QVB York St Stand E 5,567, Wynyard
  York St Stand L 1,646, Chatswood Stand A 1,627, Pyrmont Bay Murray St 1,069, the rest under 520). Eleven of Sydney's
  joined a node below the street at the stop and now join the street, the nearest 1 to 48 m off: QVB's Stand E 48 m,
  Leichhardt North 15 m, Prairiewood's two 15 and 19 m, Macarthur Square 16 m.
- **Against round fourteen's code (7cde91d).** Only stations, each a mark below the street joined again. Melbourne: 10
  (93,322: Parliament 49,414, Glenferrie 14,145, Blackburn 7,836, Jolimont-MCG 6,451, Ginifer 3,940, Auburn 3,624,
  Boronia 3,034, Bell 2,490, Middle Gorge 1,440, Chatham 947). Sydney: 18 (756,851: Central 173,101, Town Hall 145,000,
  Wynyard 105,495, Martin Place 74,189, Chatswood 67,660, Strathfield 44,919, Circular Quay 44,396, Victoria Cross
  29,345, North Sydney 19,642, Rhodes 17,651, Eastwood 13,166, Edmondson Park 8,400, Lewisham 4,258, Wollstonecraft
  3,602, Beverly Hills 3,206, Beecroft 2,284, Mount Kuring-gai 400, Lapstone 137).

Every stop with riders joins at least one node in both cities.

### 3. The pair's key reads the inputs, not the text (194e56e)

The key is the network, the city, the code and the inputs (`figure_bake`), read once a run and recorded with each
seed's figure and pulls.

- **The code** (`code_version`): `model.py` and every module it imports at any depth, under `tools/movement` and
  `tools/bake` (modellib, endslib, `ptile.py` and `codec.py`), with `modellib/_accum.c`; a file no module imports is
  left out (`code_files`, sorted by path). A module is read as its syntax tree without docstrings and without the words
  of a `parameters.json` line (`assumed`'s why, src, unit and note, a dict's string under those keys, the `*_SRC` and
  `*_UNIT` texts); the C without comments and blank lines (`code_text`). The Python version's major and minor go in, as
  a syntax tree's form is its version's.
- **The inputs** (`inputs_version`): the city's frame (`shared/cities/CITY.json`'s centre and bounds), the city's
  counts, kept sections, count lines, kept classes, totals, visitors and the trip ends' two manifests, with Melbourne's
  totals, each parsed, and `parameters.json` but for the model section's records (`params.settings`: every other
  section, and `stationsMissing`, which is kept by hand).

The review's six changes that cannot change a result leave the key alone; a change of content in each of its ten
changes it, as does one in `model.py` and in a modellib module; the records the pair writes do not. The review's
stand-ins for the ten (a trailing newline or a comment) change no content and leave the key alone
(`d27/r15/digest15.py`). `FIGURE_SRC` and `parameters.json`'s two sentence figures say the key is read by content from
round fifteen. A `parameters.json` record written by 7bf1f07 carries no `inputs`, so `bake24`'s seed 2 needs seed 1 run
afresh with `--parameters`, as the order is anyway.

### 4. A pair is closed once it is written (201ed7a)

- A write (stage `write` or `all`, not a box) marks the pair it takes, `pullUnder.<city>.written`, before its tiles are
  laid (`params.mark_written`). Seed 2 with `--parameters` on a written pair stops before it fits. To judge again both
  seeds run afresh: seed 1's `--parameters` run writes the record anew, without the mark.
- A run's records come after its fit loop, the figure and the pulls together (`sentence_figure(record=False)`). Seed
  2's are made only where seed 1's model under the counts is recorded with this key for these very counts
  (`params.under_seed`); else it stops with `parameters.json` as it was, at any stage.

The tests run `model.run` through order14's cases 6 and 10. Case 6: the pair written by both seeds; seed 2 again with
`--parameters` stops at `all` and at `fit`, the file unchanged; every write holds the kept figure and the recorded pulls;
seed 1 afresh opens the pair. Case 10: seed 2 on another list of counts stops at `fit` and `all`, the file unchanged; on
the same list it judges.

### 5. A camera is held out whole (207105a)

`count-lines.json` gives each count line of Melbourne's transport activity counts its sensor (`sensors`, the archive's
SensorId as C downloaded it, CC BY 4.0: 219 lines, 58 sensors, one SensorId a line in every row), and `counts.load` sets
it on the sites. `fit.near_missing` measures each line as loaded, by its point and its count line, before matching joins
lines into sections, and holds a sensor out whole where any of its lines lies within the reach, each site marked with the
station of the sensor's nearest line; a site of no sensor stands alone. `fit.hold_sections` holds a section where any of
its lines is held. The report's rows add the sensor. Sensor 11219, Grattan Street East at Swanston Street, holds twelve
lines, 59658 to 59669, counted as 15 sites; 12 lie within the reach (366 to 399.94 m), and 59669's walking line
(400.05 m), 59668 (400.22 m) and 59669's riding line (402.1 m) beyond it, and all twelve lines are held for Parkville. On
Melbourne's counts the rule now holds 113 lines as loaded, which match as the measure's 74 sites and two more, the fit
losing 14 walking and 6 riding sites: the measure's 13 and 59441's walking line, Abbotsford Street's east crossing, 405.3 m
from Arden (corrected in round sixteen: `sm15.py` counted over round fourteen's measure's rows, which lack the line and
its riding twin, as the review of round fifteen found). Two sensors reach past 400 m: 11218 takes Abbotsford Street's
east crossing (405 and 407 m) for Arden, and 10720, Grattan Street's paths, takes count line 55532, "Countline 1", at
-37.82594, 144.95728, 1,533 and 1,541 m from Parkville: it counted seven weekdays of August 2026 under the SensorId the
Grattan Street lines counted under from August to November. `bake23` kept 55532 out as counted on too few days, so the
fit, the knots and the test do not change.

### 6. Tests for the survivors (0437907)

| Survivor | Test |
|---|---|
| J2: a node is the street's by a link of any mode | a node whose walking links all run in a tunnel and whose one link out of it is for riding: not walking's, riding's |
| J6: the pool of no piece asked hands back every node | the same grid joined with no piece asked takes the node beside the point, not the pool's fifth |
| U6, G10: a second seed's pulls or figure join a first of another key | mend 3's test (a key of other inputs keeps seed 2 alone) |
| U13: two counts of one id recorded | the record stops and the file is unchanged |
| N8: the reach read as 400 | a reach of 250 in `parameters.json` is read |
| N9: the mark's station name | mend 5's test (the second station's name) |
| G5, G6, G7, G12: the digest | mend 3's tests (`model.py`, a modellib module, content, order) |
| S4, this round's: the walks about a centre's cache key without `stopsAtTheirJoins` | the key carries it for the walks about a centre, not for another component |

`d27/r15/mutate15.py` applies each mutant alone to a clone of the worktree and runs the whole suite: the review's
survivors as the code now reads (J2, J6, G10, U6, U13, N8, N9) and 26 of this round's mends 1 to 5, 33 in all. Each
fails a test, S4 since 0437907.

### For the orchestrator, after round fifteen

1. **`bake24` on `city10`.** Seed 1 `--parameters --stage fit`, seed 2 `--parameters`, then seed 1 written; it waits for
   your word on N's tenth network.
2. **A SensorId at two places.** Sensor 10720 counted Grattan Street and a line 1.5 km away in one month, and the rule
   holds both. Nothing moves today; whether a sensor is held whole only within some distance of its held line is yours.
   Settled below: within 100 m.
3. **The stops that join the street at a distance.** QVB's York Street Stand E (5,567 a weekday) joined a node below the
   street at the stop and now joins the street 48 m off; Leichhardt North's light rail, Prairiewood's two stands and
   Macarthur Square's Stand 4 lie 15 to 19 m off. N's tunnel flag on every link below the street may move them.

### After the orchestrator's word on round fifteen (10 December 2026)

The orchestrator's answers: a sensor moved 1.5 km is another site; the stops that join the street at a distance are
reported again on `city10`, QVB York St Stand E's joins with them; `bake24` runs on `city10` once confirmed.

**A sensor's lines within 100 m of a held line (d5e446a).** A count line within the reach of a station the model lacks is
held, as before; another line of its sensor is held with it only within 100 m of it (`fit.SENSOR_M`), measured between
their points and count lines, and takes that line's station (`heldWith` in the report's rows). A line held only with
another holds none, and a line farther off is judged on its own place. `parameters.json`'s choices gain
`heldSensorWithin` (100 m, "the orchestrator's choice, 10 December 2026"), written with the others at the next
`--parameters` run, and the report's `stationsMissing` gives `sensorWithin`. The test counts one sensor at two places:
its line 90 m from a held line is held, one 101 m off and one 1.5 km off are not, one whose count line reaches exactly
100 m is, a line 80 m from a line held only with another is not, and a line held with another takes that line's station
though another station's entrance lies nearer it.

On Melbourne's counts (`d27/r15/sm15.py`) the rule holds 111 lines: 106 within the reach and 5 with a line within it
(sensor 11219's three beyond 400 m with 59667, and Abbotsford Street's east crossing, 405 and 407 m, with 59435 for
Arden). Of
the 22 sensors held, one line stands alone: 55532, Countline 1, judged on its own place, 1.5 km from Parkville, and not
held. The fit loses 14 walking and 6 riding sites: the measure's 13, and 59441's walking line, 405.3 m from Arden, held
with its sensor's riding line 59435 at 397.7 m (corrected in round sixteen, as the review of round fifteen found; in `bake23`'s
fit set it was counted 437 against a model of 832). 269 tests
pass. Seven mutants of the rule (`d27/r15/mutate15b.py`), among them a sensor held whole again and the 100 m exclusive,
each fail a test.

## Round fourteen

The orchestrator's five mends on the review of round thirteen (10 December 2026), built in a231e23, 807f164, ff81d26 and
7cde91d, with the Parkville, Arden and Anzac measure from `d27`. 247 tests pass at 7cde91d. Each change's tests failed
on the code before it, and each mutant's test on its mutant. No network was baked: `bake24` waits for N's ninth network
and the orchestrator's word. Nothing was pushed.

### 1. Trip ends join the street (a231e23)

A cell, a stop or any trip end joins the six nearest nodes with at least one link out of a tunnel (`Graph.street`); a
node every link of which is in a tunnel is joined by none. A station's entrance nodes lie at the street already. The
passages still carry the walks that pass through them. `assign.JOINS` names the rule, and every load's cache key holds
it, so every load is laid afresh. The test sets a cell 2 m from a passage in a tunnel: it joins the footpath 32 m off,
as a door beside the passage does, and a stop's marked node in the tunnel is passed over.

The count, on `city8-pristine` with the joins rule on as the bakes run it (`d27/j14.py`, `j14cmp.py`): each component's
origins and destination cells joined under 7bf1f07 and under a231e23, the same points.

| Component | Melbourne: origins that change (mass) | Sydney: origins that change (mass) |
|---|---|---|
| walks about a centre | 44 of 57,715 (143,716 of 5,147,181) | 140 of 61,490 (670,189 of 6,907,937) |
| to school, errands, work | 40 | 145 |
| lunch; amenity; recreation; visitors | 37; 30; 19; 3 | 116; 110; 50; 12 |
| walks to rail, tram, bus (stops) | 10 of 216; 2 of 1,617; 1 of 17,151 | 18 of 253; 8 of 58; 21 of 25,548 |
| riding | 9 or 10 | 7 |

The destination cells that change number 53 in Melbourne's walking and 159 in Sydney's (70 and 75 riding). No trip end
joins nothing that joined before. Melbourne's 44 and 143,716 are the review's count. Its heaviest is Flinders Street's
corner (64,108, at -37.81856, 144.96707); City Square's cell (5,024) is among them. Sydney's heaviest lie at
-33.88368, 151.20552 (87,073, Central), -33.86564, 151.20552 (71,305, Wynyard), -33.79713, 151.18066 (36,690,
Chatswood), -33.87196, 151.09420 (23,393, Strathfield) and -33.89269, 151.19795 (21,130, Redfern), then Gadigal,
Victoria Cross, Mascot, Epping, Macquarie Park and Hornsby (`d27/j14top.out`): stations whose concourses and platform
passages `city8` lays below the street.

### 2. One set of pulls for both written seeds (807f164)

Each seed's `--parameters` run records the model under every count of both modes (its links' whole weekday at scale
one, `site_day_one`) in `parameters.json`'s `model.pullUnder`, with its network, city and code, as the sentence's
figure is recorded; the first seed begins the record afresh. Every week takes each count's pull, and whether it
carries only itself, from the mean of the two seeds' figures (`params.under_pair`), read only for the counts they were
recorded for (their number and a digest of their ids in order). A count is listed only below twice the full pull's
size, 4, which a count not listed reaches: the mean is then full pull whatever the other seed's. Seed 2's week reads
the record after writing its figures into it, so both seeds' writes read the same numbers. A write stops before the
week without the pair; a week that writes nothing takes its seed's figures, and the report says which
(`pullFading.modelUnder`), the seed's figure for each count beside the pair's (`thisSeed`). The fade stays as it was; the
candidate tie rule is not committed; `correct` returns the share, as it did, and no module global is set.

What can still turn a label on the seed: a count one seed lays nothing on over the hours it counted, while the pair's
mean is a walk or more, carries itself in that seed and pulls in the other. On `bake23` each count a seed laid nothing
on over its hours had nothing under it at scale one in that seed either, and its mean lies under one walk.

### 3. Words always take the kept figure (ff81d26)

- Seed 1 with `--parameters` refuses every stage but `fit`.
- Only seed 2's `--parameters` run judges and moves the kept figure (`centreRate.judged`); seed 1 begins the pair
  afresh, so only seed 2's run can complete it.
- Every other run's words take the kept figure; a week stops before it is made where the city has none.
- The pair is matched by network, city and the model's code. A bake runs from a `git archive`, which keeps no record
  of its commit, so the code is a digest of `model.py` and `modellib`'s modules (`code_version`, `sha256:` and twelve
  hex digits), which one commit always gives. The second seed stops unless the first is recorded with all three.
  The digest is the pair's key, for the sentence's figure (`sentenceFigure.<city>.seeds`, `lastBake`) and for the
  pulls (`pullUnder.<city>.seeds`) alike: the orchestrator's word after round fourteen, since it names what ran even
  from an archive.

With mend 2 the order of runs is enforced: seed 1 `--parameters --stage fit`; seed 2 `--parameters`, which judges the
figure and completes the pulls' pair; then seed 1 written without `--parameters`. Seed 1 written before seed 2's run
stops for want of the pair.

### 4. The review's surviving mutants and its two gaps (7cde91d)

| Mutant | Test |
|---|---|
| P7: a day lent by another day's counts takes no pull | the weekend's factor is the weekday's, for pulls of 1, 0.5 and 0 |
| P13: the model under a count read on a Saturday | a component whose Saturday is twice its weekday gives the weekday's |
| P20, P21: the pull and the counts that carry only themselves read from the model over the hours counted | a count of twelve hours on a link of 1.5 a weekday takes half its pull and is not alone |
| R5, R7: a crossing in a tunnel, or a link of any kind, taken as the nearest crossing | the reason names the walked crossing out of the tunnel, and a footpath gives none |
| F3: the second seed asks the first's network, not its city | mend 3's test (a first seed of another city stops the second) |
| X4: the balanced loads' cache key without the mark of the unjoined count | the key holds it for a balanced component, not for another |

`sections_or_stop` now stops, naming the section, where a kept section's way is found but no walking link along it lies
within 2 m of its point. `parameters.json`'s `correctionPull` holds the fade's two sizes (one walk, two walks a weekday
at scale one), src "the orchestrator's choice, 10 December 2026", beside the correction's other sizes. `d27/mut14.py`
applies each mutant alone, written against today's code: the review's eight (P20 and P21 each in two forms), the two
gaps undone and eleven of mends 1 to 3, 23 in all, and each fails a test.

### 5. Parkville, Arden and Anzac

`d27/fitrun28.py`'s rule `newthree`, as the Metro Tunnel measure ran: the fit stage alone of 7bf1f07 on `bake23`'s
cached loads and `city8-pristine`, in scratch roots, with no `--parameters`. A site leaves when its point or any end of
its count line lies within 400 m of an entrance of Parkville, Arden or Anzac. The walks about a centre's knots move with
the fit's sites, so each seed laid eight loads afresh: 4,063 s and 4,059 s, the two seeds at once with nine processes
each while other sessions held the load average at 50 to 60.

Walking: 13 of the fit's 136 sites leave, Parkville's 10 (Grattan Street's three paths, its two crossings, its path by
the entrance, Grattan St–Swanston St (West), Gratton St's west path, Pelham St (South) and Swanston St's crossing) and
Arden's 3 (Arden Station's split1 and steps, Abbotsford St's north crossing). Anzac's 25 walking sites within 400 m,
the Shrine's and Kings Domain's paths, lie outside the fit as built: 14 are the block of Kings Domain and St Kilda Road
held out before fitting, 5 were counted on too few days and 6 have no link. Riding: 6 of 50 leave, Arden's 3 and
Parkville's 3.

| Seed | Scale | Figure | As built |
|---|---|---|---|
| 1 | 2.4543 | 1.420 | 2.5399, 1.479 |
| 2 | 2.4871 | 1.439 | 2.5773, 1.500 |
| Mean | | 1.4295 | 1.4895 |

Over the kept 1.6 the kept rule writes 1.4 (as built 1.5); over 1.5 it keeps 1.5. The left-out score on the 123 that
stay: 84 (103) and 84 (104) within ×2 (×3), rms log 0.7315 and 0.7405, against 84 (103), 83 (104), 0.7318 and 0.7411
as built. The 13 that leave scored 4 (6) as built, their median model over count 0.373 and 0.386: the review's sites
near Parkville or Arden with no station of the model near. Riding on the 44 that stay: 19 (27) both ways on seed 1,
19 (26) against 17 (27) on seed 2. These are 7bf1f07's joins; mend 1 moves the joins under City Square's steps, which
lowered `bake23`'s mean by 0.049.

### For the orchestrator, after round fourteen

1. **`bake24` on N's ninth network.** It runs in the order of item 3 and waits for your word on `city9`.
2. **The code's commit is a digest.** A `git archive` carries no commit; `code_version` stands for it.
3. **The three new stations.** Leaving out their 13 walking sites moves the figure to 1.43 and the score on the rest by
   nothing.
4. C's Southern Cross Bridge, which you send.

Items 2 to 4 are settled in the next section.

### After the orchestrator's word on round fourteen (10 December 2026)

The orchestrator's answers: `city9` is being rebaked and checked, and `bake24` waits for it; the code's digest is the
pair's key (item 3 above); the three new stations' sites stay out of the fit, by a rule; and C's table goes into `bake24`.

**Sites near a station the model lacks (352158e, 2af88df).** `parameters.json`'s `model.stationsMissing.melbourne`
names Parkville, Arden and Anzac, each with the reason "opened 30 November 2025; no open patronage per station yet (S,
10 December 2026)" and its entrances: the timetable's (Transport Victoria's GTFS schedule, `ptv-gtfs`, each station's
children of location type 2; CC BY 4.0) and the entrance nodes of its OpenStreetMap stop area (ODbL 1.0), 18, 3 and 17
of them, those of `d27/tunnel/entrances.json`. The reach, 400 m, stands beside them. Town Hall and State Library are not
listed: their riders were at Flinders Street and Melbourne Central before the tunnel, which the model has. Right after
matching, before the knots are read, `run` marks each site whose point or any point of its count line lies within the
reach of an entrance (`fit.near_missing`, in the model's grid), and `fit.held_out` gives it "near a station the model
lacks" after every reason chosen before it. It is out of the fit and the knots, tested as its own set, and corrects the
week as any count does, so the page keeps the counts at Grattan Street and Arden. (The measure had kept those sites out
of the test and the correction as well; the fit, the knots, the scale and the figure are the same either way.) The
report lists every site within reach (`stationsMissing`), and a bake's record of `parameters.json` keeps the list.

On Melbourne's counts the rule takes the measure's sites, read as matching leaves them (a section of several count
lines keeps its first line's point), but one: count line 59669 on Grattan Street East's path, 399.2 m from the entrance
in the measure's spherical metres and 400.05 m in the model's ellipsoidal grid. It is kept out already as counted on too
few days, so the fit loses the same 13 walking and 6 riding sites (`d27/sm14.py`).
Seven mutants of the rule, among them an exclusive reach and the mark read before the held-out sets chosen before it,
each fail a test (`d27/mut14.py`, S1 to S7).

**C's Southern Cross Bridge (06568be).** C's ef96940 is merged, not copied: it is the one commit C's branch holds beyond
this branch's history, and it merges cleanly. It brings `counts.json`, where count line 49131's `on` is now path from
the City's own line name, and the fix to `counts_melbourne.py` with its tests. Its riding count is no longer kept out
as riders on a crossing and may enter the riding fit in `bake24`. 252 tests pass at 2af88df.

## Round thirteen

The orchestrator's four items on the review of round twelve (10 December 2026), built in 55c6461, 217f5a9, 705b022 and
1f12a83, with La Trobe Street East's reason (8064aba), the tests of the mutants that survived (8411f1a, 6379b39) and the
model under a count to four figures (6e6a15f). 236 tests pass at 6379b39. Each change's tests failed on the code before
it, and each mutant's test on its mutant. The fade is measured on `bake22`'s cached loads; the withdrawn sections and La
Trobe Street East's reason on `city7`. `bake23-city8` writes the round on N's eighth network (below), and the Metro
Tunnel measure follows it. Nothing was tuned after the test; nothing was pushed.

### 1. A count's pull fades in with the model under it (55c6461)

The model under a count (`model.site_day_one`) is its links' whole weekday at scale one (every fitted scale one, the sum
form), weighed as the count weighs its links: the quantity the review measured. `week.pull_weight` turns it into the
count's pull: none under one walk a weekday (`PULL_FROM`), rising in a straight line to full at two (`PULL_FULL`). The
pull multiplies the strength with which a count corrects the links round it; its own links it carries in full. A count
under one walk carries only itself: it gives no ratio, and `W.lay` lays its count on its links, as where the model laid
nothing. The report's `countOnly` gives why (`under 1 a weekday of the model at scale one`, or `the model laid nothing
over the hours it counted`) and the model under it (`modelAtScaleOne`); `pullFading` lists every count whose pull is
under one, with its model at scale one and its pull. The view with a count withheld takes the same pull. The model
under a count is reported to four significant figures (6e6a15f): Arden Station's steps lay 0.00003 on `bake22`'s first
seed and read 0. The test (a line of 81 links: counts over 0.4, 1.5 and 100 walks at scale one) failed on 11ca25e, where
the links round the first were pulled.

**Measured on `bake22`'s cached loads** (`d26/weekrun26.py`: the week stage of 55c6461 on `city7-pristine` with
11ca25e's `loads.py`, so that every load is read from `bake22`'s cache and none is laid afresh; `d26/compare26.py`
against the review's own week stages of 11ca25e on the same loads, `r12/week-<city>-seed<s>.pkl`). The stage took 177 s
a seed in Sydney and 414 s and 398 s in Melbourne, beside other work.

| City, mode | Seed | Basis changed against 11ca25e | Volume bytes changed | Tied (11ca25e) | Observed |
|---|---|---|---|---|---|
| Sydney, walking | 1 | 86, tied to estimated | 1,437 | 46,321 (46,407) | 240 |
| Sydney, walking | 2 | 0 | 0 | 46,321 (46,321) | 240 |
| Sydney, riding | 1 | 11, tied to estimated | 96 | 29,796 (29,807) | 0 |
| Sydney, riding | 2 | 10, tied to estimated | 80 | 29,797 (29,807) | 0 |
| Melbourne, walking | 1 | 381, tied to estimated | 2,021 | 35,828 (36,209) | 194 |
| Melbourne, walking | 2 | 381, tied to estimated | 1,995 | 35,828 (36,209) | 194 |
| Melbourne, riding | 1 and 2 | 0 | 0 | 8,899 (8,899) | 68 |

A link's source changes only where its basis does, and no observed link changes.

*Counts that carry only themselves.* Sydney's walking: Craigend Road's south side, under one on seed 1 (0.378) and
nothing laid on seed 2, so the 86 links round it are estimated on both seeds, as on seed 2 before. Melbourne's walking:
Arden Station's steps, under one on both seeds (0.00003 and 0.011; its count 2,861), so the 381 links round it are
estimated; and, as before, four counts the model lays nothing under (Swanston Street's steps, Garden Courtyard, the
Shrine's south path, Man With The Donkey's entrance). Riding: George and Margaret Streets' junction and the Falcon Street
bridge in Sydney, Moreland Street and Edge's two lines in Melbourne, all with nothing laid, as before.

*Counts in the fade band* (one to two walks at scale one on either seed): none of walking's in either city, none of
Melbourne's riding, and Sydney's riding three that correct the week, the three the review found:

| Count | At scale one, seeds 1 and 2 | Pull |
|---|---|---|
| Missenden Road and King Street (junction) | 1.022, 1.182 | 0.022, 0.182 |
| Captain Cook Bridge cycleway | 1.764, 1.765 | 0.764, 0.765 |
| M4 Cycleway, Holroyd | 1.998, 1.994 | 0.998, 0.994 |

Two bike sheds lie in the band too, Ashfield (1.73) and Ingleburn (1.04 and 0.76), and correct nothing. The nearest
others: Rozelle Bay's path at Jubilee Park (walking, 3.73 and 2.66), Ultimo Road and Thomas Street (riding, 3.12 and
2.32), Boathouse Drive (walking, 3.85 and 4.07).

*Between the seeds*: Sydney's walking now writes every link's basis alike (86 differed under 11ca25e), and Melbourne's
walking and riding do, as before. **Sydney's riding does not: one link's basis turns on the seed under the fade**,
where it turned on neither under 11ca25e. It is footway `-3_-3:164083700` (4.0 m, by Missenden Road, no rider laid on
it on either seed), estimated on seed 1 and tied on seed 2 (`d26/flip26.py`, `d26/spy26.py`). Nine counts reach it;
Missenden Road and John Hopkins Drive's junction, 211 m off, gives it a = 0.430, and seven more counts at full pull
bring the share to just under a half. Missenden Road and King Street's junction, 233 m off and in the fade band,
adds a = 0.0432 x exp(-233/250) x its pull: 0.0004 on seed 1 (pull 0.022), share 0.4997, estimated; 0.0031 on seed 2
(pull 0.182), share 0.5004, tied. Under 11ca25e its full pull tied the link on both seeds. Any count in the band can do
the same to a link whose share lies within its faded pull of a half, since the model under a count turns on the seed.
That breaks the orchestrator's rule that no link's basis may differ between seeds; nothing was changed for it (below,
"For the orchestrator", item 1).

**A candidate, measured and not committed** (`d26/root16`, `d26/weekrun27.py`, `d26/compare27.py`): a link is tied
by the counts whose pull is full alone, its share their w over one plus their w, while the factor takes every pull as
built. That share is never more than every count's share, so no label is raised; and it turns on the seed only where a
count crosses two walks, or one, between the seeds. On `bake22`'s loads it writes every link's basis alike between the
seeds in both cities and modes. Against the fade as built it changes one link, the footway above on seed 2, from tied
to estimated, and no volume byte anywhere (the factor is untouched); its stages took 187 to 417 s.

### 2. Grattan Street's path 61216 and Arden's split2 withdrawn (217f5a9)

`count-sections.json` gains `secondCounts`: a count named there is a second count of a stream that another count (its
`of`) takes on the same link. `counts.seconds` keeps it out with no link and the reason `SECOND_WHY`, "a second count of
the stream another count takes on this link", which the report's `unmatched` gives. 61216 is a second count of 61215,
and split2 (57971) of split1 (57969); each entry records the review's reason and is judged "withdrawn by the orchestrator
on the review of round twelve, 10 December 2026". The other seven of the nine kept sections of 10 December stand word for
word.

On `city7` (`d26/sec26.py`, every count matched as `run` matches them, at 55c6461 and at 1f12a83): four of Melbourne's
436 counts change and none of Sydney's 322. 61215 takes `-1_1:1096437854` and split1 `-2_1:1490628118`, as before, and
neither is kept out any longer; 61216 and split2 have no link, and `unmatched` gives each the new reason. Melbourne's
counts with a link fall from 395 to 393 and its unmatched rise from 41 to 43.

### 3. A missing way stops the run; the knots guarded; the review's survivors (705b022)

- `counts.sections_or_stop`: `run` stops, before anything is written, where the extract (`.geo/<city>/osm/layers.pkl`)
  is not on disk or lacks the way of a kept section, and names the sections and their ways.
- `counts.load` stops where `count-sections.json` names a count matching none in `counts.json`: a kept section's id, a
  second count's or the count it names.
- `loads.centre_share` stops where the log-normal's quartile does not lie above the least, or the least above nought.
- Tests for the review's thirteen survivors. S9, L10, L8 and L9 are caught through `model.main` with its arguments; L7
  by a ring of footpaths with a spur; S4 and S14 on the ladder; S12 and S15 by the ways' cache; X5, X6 and X8 by the
  unjoined trips by column, in `load`'s record and in the log. B4 cannot arise: a City of Sydney survey's candidates
  come from `WALK_ON[None]`, which holds no crossing, so the clause it removes never acts.

**The mutants rerun** (`d26/mut13/mutate13.py`: the review's `mutate12.py` and `mutate8.py` copied, run in M's scratch
on an archive of the tip, with M's Python, which has the same NumPy and SciPy). F6's text moved with the two-seed
record; it is written again at its new place (F6'). After the review's 57, M's own 31 of this round's code: the fade
(P1 to P13), the second counts and the stops (Q1 to Q6), the two seeds (F7 to F13) and the walked crossings (R1 to R5).

At 1f12a83, 74 of 83 were caught. Survivors: L7, whose test used a ring of paths, and a path is a connector the bake
laid, which a count line passes over anyway (the ring is now of footpaths); F6', whose test's mean rounded to the kept
figure (now 1.67, which keeps 1.6 and rounds to 1.7); B4; and six of M's: P5 (one whole walk exactly), P6 and P7 (the
model under a count at the fitted scales, or unweighted), P10 and P11 (the withheld view without the pull), F13 (a pair
of seeds read across networks). 8411f1a's tests catch all of them but B4. At 8411f1a, 84 of 88: R2, R3 and R5 of the
walked crossings passed, and 6379b39's tests catch them. **At 6379b39, 87 of 88 are caught; B4 alone survives**, and cannot arise.

### 4. The sentence's figure from two seeds (1f12a83)

From `bake23`, `--parameters` runs on seeds 1 and 2 (`PARAMETER_SEEDS`). The first records its own figure
(`sentenceFigure.<city>.seeds`), the decays, the knots and the choices, and moves no figure. The second stops at once
unless the first is recorded on its network and city; it records its own and completes the two, and their mean (the
figure found) judges the kept figure by the tenth and its third of a tenth, as before. `lastBake` holds the mean and the
seeds it is the mean of. A first seed run again begins its seeds afresh. The report's `centreRate` gives the figure found
(`found`) and what it was found from (`foundFrom`: "the mean of the first two seeds' own figures", or "this seed's own
figure" before the second has run).

So a bake runs in this order: seed 1 with `--parameters`, seed 2 with `--parameters`, then seed 1's write again without
`--parameters`, so that the first seed's words take the figure judged on the mean (its first write judged its own
figure alone). The test runs that order on a copy of `parameters.json`.

The branch's `parameters.json` is `bake22`'s: its first seed's decays, knots and figures (Melbourne 1.6, `lastBake`
1.603 on `11ae3c4f66`; Sydney 0.7, 0.71 on `9754e163d5`). The sentence figure's `src` says the mean of two applies from
`bake23`, and that until `bake22` the first seed's own figure judged.

### Not changed, as the orchestrator said

- **La Trobe Street East's riding count** keeps no link. The report now says why (8064aba, `counts.walked_crossings`):
  a riding count on a crossing left with no link, where the crossing nearest its point within reach is not ridden, has
  the reason "the crossing it counts is walked, not ridden" in `unmatched`. No link is taken or given. On `city7`
  (`d26/sec26.py`, at 1f12a83 and with the rule) seven of Melbourne's riding counts gain the reason, none of them with a
  link before and all kept out of the fit as riders on a crossing: William Street's crossing, La Trobe Street's east and
  west crossings, Swanston Street's road crossing, St Kilda Road's, Flinders Lane's, and the Southern Cross Bridge
  count whose record says crossing (its nearest crossing 11.3 m off). La Trobe Street East's nearest is footway crossing
  `-1_0:749535976`, 1.1 m from its point; the nearest riding link lies 41.8 m off, beyond the 40 m reach.
  None of Sydney's riding counts stands on a crossing. The test failed on 1f12a83.
- **A riding count allowed the walking links marked for riders walking their bicycles** (`d26/match26.py`: every
  riding count matched on `city7` as it stands, and again with `on_routes` taking riding's through-routes over links
  ridden or pushed): none gains a link in either city, and none changes or loses one (Melbourne 186 of 209 with a link,
  Sydney 182 of 189, both ways). The seven crossings above are walked and not marked: of the 73 crossing links within
  60 m of their points, 15 are marked for riders walking their bicycles, and all 15 are riding links already.
- **Memory** is riding's loads, laid afresh because `city7`'s ids changed, as the orchestrator found; nothing was
  changed for it.

### For the orchestrator

1. **One link's basis turns on the seed under the fade** (Sydney's riding, above). The candidate, tied by full pulls
   alone, writes every link alike between seeds in both cities and modes on `bake22`'s loads, and differs from the fade
   as built at that link alone. Whether to take it, keep the fade as built with the one link, or another rule is the
   orchestrator's; `bake23` should wait on it as well as on `city8`.
2. **Fourteen more of Melbourne's riding counts on a crossing** have a link, a ridden crossing, though the crossing
   nearest their point (0.0 to 4.5 m off) is walked: La Trobe Street East's fault on `city5`. All fourteen are kept out of
   the fit already (riders on a crossing, or counting across their link), so only the report's links show it. The
   rule's first form gave them no link (Melbourne's unmatched 43 to 57); it was narrowed to a reason alone, since only La
   Trobe Street East was asked for. They are Swanston Street's three (43891, 58146, 58148), Flinders Street (58149),
   Albert Street's two (58102, 58104), Clarendon Street (58103; the record spells it Claredon), La Trobe Street (58254),
   Grattan Street (58513), Exhibition Street (58525), Abbotsford Street's two (59441, 59442), Victoria Street (60380) and
   Elizabeth Street (60384). Whether they lose their links is the orchestrator's.
3. **The order of a bake's runs** from `bake23`: seed 1 with `--parameters`, seed 2 with `--parameters`, then seed 1's
   write again, so that its words take the figure judged on the mean. The first seed's first write judges its own figure
   and is replaced.
4. **For C:** the Southern Cross Bridge riding count (`com-transport-activity-counts:49131:ride`, "Southern Cross Bridge,
   path") has `on: crossing` in `counts.json`, so it is kept out as riders on a crossing and given the walked crossing's
   reason; its name says a path.

### `bake23-city8`: round thirteen on N's eighth network

Written from a git archive of 7bf1f07 with `--ends-at-doors` (`doors-7`) and the kept classes, on `city8-pristine` (N's
`city8` copied with `cp -cR`) in new folders, in the order item 4 sets (`d27/c8/chain27.sh`): seed 1 with `--stage fit
--parameters` (`bake23-city8-fit`, which it leaves as it found it), seed 2 with `--parameters` (`bake23-city8-seed2`),
then seed 1 again without `--parameters` from its cached loads (`bake23-city8`), so that its words take the mean. The
earlier bake folders are as they were. Both writes in each city pass the review's check (`check_write.py`: all checks
pass) and `validate.ts` (a good movement file each; a good parameters file), `bake23-city8-fit` differs from
`city8-pristine` in no file, and `diff -rq` finds 0 files differing between `city8-pristine` and N's `city8` in either
city, before the chain and after it (`d27/c8/proof27.sh`, `proofs.out`).

| Melbourne | `bake22-city7`, seeds 1 and 2 | `bake23-city8`, seeds 1 and 2 |
|---|---|---|
| The centre's scale | 2.7559, 2.6352 | 2.5399, 2.5773 |
| Walks a person, each seed's own | 1.603, 1.534 | 1.479, 1.500 |
| The figure found; written | 1.603, seed 1's own; 1.6 | 1.4895, the mean of the two; 1.5 |
| The knot (sites, places) | 95,899 (135, 105), 95,210 (134, 104) | 95,210 (136, 104) on both |
| Walking, left out: within ×2 (×3) | 88 (110) of 135, 86 (111) of 134 | 88 (109), 87 (110) of 136 |
| median, rms log | 0.965, 1.1933; 0.961, 1.1715 | 0.911, 0.9967; 0.943, 1.0086 |
| Every walking site the fit was not shown: within ×2 (×3) | 96 (119) of 153, 94 (120) of 152 | 96 (119), 95 (120) of 155 |
| rms log | 1.5564, 1.5478 | 1.3241, 1.3350 |
| Walking sites apart from the fit | 23, 24 | 24 on both |
| Walking counts with no link | 18 | 20 |
| The model's km to the survey's | ×2.048, ×2.037 | ×2.029, ×2.033 |
| Walking links written observed; tied | 194; 36,209 on both | 196; 37,560 and 37,524 |
| Walking people-km a weekday | 5,204,369, 5,175,512 | 5,157,000, 5,165,686 |
| Riding, left out: within ×2 (×3) of 56; rms log | 23 (31), 21 (31); 1.8683, 1.8668 | 23 (31), 21 (31); 1.8677, 1.8662 |
| Riding links written observed; tied | 68; 8,899 | 68; 9,075 |
| Riding counts with no link | 23 | 23 |

| Sydney | `bake22-city7`, seeds 1 and 2 | `bake23-city8`, seeds 1 and 2 |
|---|---|---|
| The centre's scale | 1.0676, 1.0611 | 1.0828, 1.0814 |
| Walks a person, each seed's own | 0.710, 0.705 | 0.720, 0.719 |
| The figure found; written | 0.710, seed 1's own; 0.7 | 0.7195, the mean of the two; 0.7 |
| The knot (sites, places) | 66,693 (115, 113) | the same |
| Walking, left out: within ×2 (×3) of 115 | 82 (102), 81 (102) | 80 (101), 80 (101) |
| median, rms log | 1.149, 0.8739; 1.143, 0.8891 | 1.140, 0.8762; 1.131, 0.8944 |
| Every walking site the fit was not shown: within ×2 (×3) of 124 | 85 (107), 84 (107) | 83 (106), 83 (106) |
| Walking counts with no link | 1 | 1 |
| The model's km to the survey's | ×1.586, ×1.591 | ×1.590, ×1.591 |
| Walking links written observed; tied | 240; 46,407 and 46,321 | 241; 47,316 on both |
| Walking people-km a weekday | 6,871,044, 6,894,768 | 6,890,395, 6,892,145 |
| Riding, left out: within ×2 (×3) of 110 | 67 (86), 67 (85) | 67 (86), 68 (85) |
| Riding links written observed; tied | 0; 29,807 | 0; 30,047 and 30,048 |

**The figure under the mean of two seeds.** Melbourne's seeds find 1.479 and 1.500, and their mean, 1.4895, lies 0.061
below the edge of the kept 1.6's tenth (1.55), more than a third of a tenth: the second seed moves the kept figure to 1.5
(`lastBake` 1.49 on `a1434b6c55`, seeds 1 and 2). Both seeds' pages say "1.5 short walks a day"; their words differ from
`bake22`'s there alone. Sydney's seeds find 0.720 and 0.719; the mean, 0.7195, keeps 0.7, and the pages are `bake22`'s
word for word. The bake's whole `parameters.json` is in the notes folder (`model-M-parameters-bake23.json`); the branch's
is `bake22`'s.

**What moved it** (`d27/fitrun28.py` with one site kept out: the fit stage alone on `bake23`'s loads in scratch roots,
writing nothing but their reports; `d27/tun28-decomp.out`). City Square's steps, in the fit for the first time at ×5.5
their count, lower the seeds' figures by 0.048 and 0.050: without them the seeds find 1.527 and 1.550 (scale 2.6234 and
2.6630), and the mean, 1.5385, keeps 1.6. Grattan Street's path 61215, back in the fit at ×0.31, raises them by 0.018
each: without it they find 1.461 and 1.482. Taken one at a time on `bake23`'s loads, the two account for 0.031 of the
mean's fall of 0.079 from `bake22`'s two seeds (1.5685); the rest is `city8`'s other changes, among them Flinders
Street's underpass walkway, which `bake22`'s first seed held in its fit at ×0.052 and both of `bake23`'s hold apart.
Each run laid 8 loads afresh in its scratch root (2,942 s to 3,517 s, beside other runs).

**The counts on `city8`** (`d27/sec27.py`: every count matched as `run` matches them, at 7bf1f07, against `city7` at the
same matching code and counts, `d26/sec26-root15`; `d27/seccmp27.py`). Melbourne keeps 393 of its 436 counts with a link
and Sydney 314 of 322, as on `city7`; no count gains or loses a link in either city. 13 of Melbourne's walking counts
with a link and 11 of Sydney's take other links (`city8`'s ids, or a link cut anew), and 50 and 100 of riding's. The
Shrine's path, left (59023), takes a link of its own on `city8` (`0_-2:1407884584`), so it is no longer kept out as
sharing one with Man With The Donkey's path and the Shrine's right-hand path; it joins its block of the test (count
1,324, the model 526 and 522).

**Grattan Street and Arden** are back on their links, in the fit's sites. Grattan Street's path 61215 takes
`-1_1:1765561951` (its link on `city7`, cut anew) and lays 3,374 and 3,351 a weekday against 10,999 counted (×0.31).
Arden's split1 takes `-2_1:1490628118` and lays 18 and 19 against 1,073 (×0.017), under a fiftieth, so it stays out of
the scale. 61216 and split2 are out with no link, as second counts; they are Melbourne's two walking counts with no link
beyond `bake22`'s 18.

**The 18 with no link.** None gains a link. Four are now crossed by the middle lines `city8` lays down pedestrian areas,
which the bake draws as malls (mapped 0). A count line leaves the bake's connectors out (`counts.connector`), so their
reason becomes "only connectors the bake laid cross its line" (`d27/probe27.py`):

| Count | The middle line across it | Its length |
|---|---|---|
| Edge, Marina, path, left (58031) | `-2_-2:1348146100` | 7.0 m |
| Edge, Marina, path, right (58032) | `-2_-2:36706417` | 5.8 m |
| Capital City Trail, path (58798) | `-2_-1:1680045488` | 84.5 m |
| Shrine Of Remembrance, path, northwest, north (59024) | `0_-2:118565188` | 98.2 m |

On `city7` no link crossed any of the four. The other fourteen keep their reasons; Countline 1's nearest link moves from
29.4 m to 12.8 m.

**What the fade-in changed** (`d27/weekrun28.py`: the week stage of 7bf1f07 on `bake23`'s cached loads, each rule in a
scratch root of its own, every load read from the cache; against every count's pull full and none carrying only itself
for being under one, 11ca25e's rule; `d27/cmp28.py`).

| On `bake23`'s loads, seeds 1 and 2 | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| Links every pull full ties that the fade writes estimated | 56, 92 | 0, 0 | 75, 0 | 11, 10 |
| Links whose volume moves | 1,047, 1,631 | 0, 0 | 1,391, 0 | 101, 84 |
| Their people a weekday, every pull full → the fade | 209,574 → 197,075; 340,720 → 317,330 | | 448,324 → 434,393 | 4,929 → 4,686; 6,463 → 6,197 |
| Links whose basis differs between the seeds: the fade; every pull full | 36; 0 | 0; 0 | 0; 75 | 1; 0 |

The fade writes no link tied that every pull full leaves estimated. Where a volume moves, it moves by one step of the
tile's byte at the median (×0.952), and from ×0.29 to ×1.05. In Melbourne every moved link lies within 875 m of Arden's
steps, the one walking count whose pull lies between nought and one; the two that carry only themselves have nothing
laid under them, so no rule has anything of theirs to scale. In Sydney's walking the fade moves Craigend Road's links on
seed 1, where the model lays 0.377 under its count and every pull full would tie 75 links; on seed 2 the model lays
nothing there under either rule, so every pull full would make those 75 labels differ between the seeds. The fade's run
writes the bake's tied and observed links in every city, mode and seed, and every run finds the bake's scale, so the
runs differ by the rule alone.

**Counts in the fade band** (one to two walks a weekday at scale one): walking's Arden Station's steps in Melbourne
(1.658 and 1.306; pull 0.658 and 0.306; counted 1,080 a weekday, the model laying 2 and 1), and Sydney's riding three
of `bake22`: Missenden Road and King Street's junction (1.022 and 1.182; pull 0.022 and 0.182), the M4 Cycleway at
Holroyd (1.996 and 1.993) and the Captain Cook Bridge cycleway (1.764 and 1.765). Ashfield's and Ingleburn's bike
sheds lie in the band too (1.736 and 1.731, 1.037 and 0.763), but a bike shed corrects no week. On `bake22`'s loads
Arden's steps lay under one and carried only themselves. Counts carrying only themselves: Sydney's walking, Craigend Road's south side
(0.377 on seed 1, nothing on seed 2); Melbourne's walking, Garden Courtyard's northwest path and Man With The Donkey's
entrance (nothing laid); riding, as on `bake22`. The steps at City Square and the Shrine's south steps, which carried only
themselves on `bake22`, now have the model under them (below).

**No label may differ between the seeds; 37 do.** Melbourne's walking writes 36 links tied on seed 1 and estimated on
seed 2: 639 m of links 149 m to 729 m from Arden's steps, whose pull is 0.658 on seed 1 and 0.306 on seed 2. Sydney's
riding writes the footway `-3_-3:164083700` by Missenden Road estimated on seed 1 and tied on seed 2, as round thirteen
found on `bake22`'s loads. Every other link's basis is alike between the seeds in both cities and modes. Both are the
fault the fade's band makes (round thirteen's item 1, above).

The candidate, measured on the same loads and committed nowhere (`d27/cand-week.patch` in a scratch root: a link is tied
by the counts whose pull is full alone), makes no label differ between the
seeds in either city. It writes Melbourne's walking tied on 37,489 links on both seeds (71 and 35 fewer than the fade),
Sydney's riding on 30,047 on both (seed 2's footway by Missenden Road estimated), and every other mode as the fade
does; it moves no volume. Every pull full makes 75 labels differ, the fade 37, the candidate none.

**The two seeds otherwise** agree as `bake22`'s did: of the estimated walking links of 1,000 or more a weekday, 79.1% and
96.4% lie within ×1.1 and ×1.25 of each other in Melbourne (`bake22` 77.8%, 96.1%), 80.6% and 97.2% in Sydney (80.4%,
97.2%); links of 1,000 or more in the same class, walking and riding, 87.0% and 95.6% in Melbourne, 85.1% and 97.9% in
Sydney (`d27/cmp/cmp27.py`, `cmp27-seeds.out`).

**What `city8` moved, site by site** (`d24/sites24.py`, seed 1 against `bake22`'s seed 1; `d27/sites27.out`). Sydney's
median site ×1.003, 96.1% of 127 within ×1.1 and 99.2% within ×2; St James Road's north side alone moves by more than
×1.35 (7,678 to 1,856 against 6,045 counted). Melbourne's median ×0.963 (the scale's fall), 85.2% of 176 within ×1.1 and
97.2% within ×2. The largest moves are where the passages now lie below the street:

| Site | Count | `bake22` → `bake23` |
|---|---|---|
| The steps at City Square (Swanston St, path, steps) | 1,901 | 0 → 10,468 |
| Flinders Street's underpass, walkway (apart) | 15,785 | 823 → 45 |
| Swanston Street, road, crossing (58091) | 10,891 | 4,566 → 8,991 |
| Flinders Street (south) | 11,514 | 9,178 → 12,423 |
| The Shrine's south steps | 1,208 | 0 → 46 |
| Vic Harbour Promenade, path (apart) | 3,237 | 2,731 → 712 |
| Arts Centre, path | 2,041 | 2,399 → 1,144 |

Walking laid on links in a tunnel within 400 m of Flinders Street and Swanston Street doubles (2.5 to 5.1 million
people-metres a weekday, on 1,046 m of such links before and 2,642 m now), and a 6 m link in a tunnel at the station's
Swanston Street corner (`0_-1:1324514198`, -37.81851, 144.96719) carries 51,164 a weekday on `bake23` (`d27/cmp/fss27b.py`).
The underpass's walkway is written at its count on both bakes (15,592 a weekday). The steps at City Square, a
reader's link that no route took, are in the fit, and the model, left out with its neighbours, lays 10,468 there
against 1,901 counted (×5.5); at scale one the walks to and from trains lay 2,408, those to and from trams 1,131, those about the
centre 2,564 and buses and amenities 38, and the held purposes 410. N's note says Town
Hall's concourse now reaches the street by its mapped stairs alone, and the subway under Flinders Street's platforms is
joined to its entrances.

**Unjoined.** The walks of the origins that join nothing, a weekday: Melbourne 1,375, Sydney 1,345 (`bake22` 286 and 702).
The rise is 2d7ea5d's (item 5 of round twelve): the walks about a centre now count theirs, Melbourne 1,089 (`centre.one`)
and Sydney 642 (`centre` 50, `centre.one` 592), the figures `bake22`'s balance gave as "with nothing in reach". Every other
component's are `bake22`'s to the walk. Lost walks: Melbourne 4,152 and 4,155, Sydney 12,724 and 12,746, as on `bake22`.

### Times

The chain ran one run at a time beside other sessions' work: the first began at a load average of 109, and the others
between 8 and 54, so none of these is a bake's cost. Melbourne: seed 1's fit 2,718 s, seed 2 2,587 s, seed 1's write
from its cached loads 373 s; Sydney: 1,473 s, 1,445 s and 193 s. The most memory the runs' processes held at once,
measured as for `bake22`: 29, 29 and 7 GB in Melbourne, 21, 21 and 5 GB in Sydney (`bake22`: 28 and 30, 20 and 22).

### The Metro Tunnel measure

The orchestrator's question: what does the fit say once every site near the Metro Tunnel's five stations is left out,
while N's network does not yet hold them? `d27/fitrun28.py` runs the fit stage alone of 7bf1f07 on `bake23`'s cached
loads and `city8-pristine`, in scratch roots, with no `--parameters`, so nothing is written but each scratch root's
report; the bake's folders are untouched. A site leaves when its point or any end of its count line lies within 400 m of
an entrance of Arden, Parkville, State Library, Town Hall or Anzac: 52 entrances, the timetable's (`ptv-gtfs`, the
stations' children of location type 2) and the entrance nodes of each station's OpenStreetMap stop area
(`d27/tunnel/entrances.py`, `entrances.json`). Such a site is kept out as `fit.kept_out` keeps one, from the fit, the
test and the knots. A control run with no site left out writes the bake's scales, figures and scores to the last place
on both seeds.

**What it leaves out.** Within 400 m lie 164 of Melbourne's sites, 103 walking and 61 riding. Of the walking fit's 136
sites, 63 leave: 28 by Town Hall, 22 by State Library, 10 by Parkville and 3 by Arden; none of the fit's sites lies near
Anzac. Of riding's 50, 16 leave (6, 4, 3 and 3). The other 40 walking sites within 400 m were never in the fit: 12 of
the Kings Domain and St Kilda Road block chosen before fitting (by Anzac; now unscored too), 4 apart, 19 kept out
before, and 5 with no model or no count. The 63 hold 12 of the fit's 13 sites counting 20,000 or more a weekday and 29 of
its 40 counting 10,000 or more (median 8,794, against 3,503 for the 73 that stay); they run from Swanston Street's paths
at Town Hall's entrances (28,167 and 17,437 counted) through Melbourne Central and QV2 (27,698, 29,570) to Grattan
Street's paths at Parkville and Arden's steps. The full list, with each site's distance, station and entrance, is
`d27/tun28-tunnel.out`.

| Melbourne walking | As built, seeds 1 and 2 | The 63 left out, seeds 1 and 2 |
|---|---|---|
| The fit's sites (places) | 136 (104) | 73 (57) |
| The centre's scale | 2.5399, 2.5773 | 1.8737, 1.8739 |
| Walks a person, each seed's own | 1.479, 1.500 | 1.106, 1.106 |
| Their mean; the figure written over a kept 1.5 | 1.4895; 1.5 | 1.1060; 1.1 |
| The knots: least; quartile | 14,069; 95,210 | 14,069; 70,021 |
| Left out, the 73 sites both fits hold: within ×2 (×3) | 51 (62), 52 (62) | 49 (62), 48 (61) |
| median, rms log | 1.226, 0.7219; 1.248, 0.7298 | 1.066, 0.7110; 1.094, 0.7173 |
| Left out, the 63 as built: within ×2 (×3); median, rms log | 37 (47), 35 (48); 0.766, 1.2368; 0.742, 1.2709 | — |
| Every walking site not shown: within ×2 (×3) | 96 (119), 95 (120) of 155 | 53 (66), 52 (65) of 80 |
| Riding, left out: within ×2 (×3) | 23 (31), 21 (31) of 56 | 14 (18), 12 (18) of 40 |

The scale falls by a quarter and the figure from 1.49 to 1.11, on both seeds alike: the model lays under the 63's counts
(median ×0.77 left out as built), so they pull the centre's scale up, and the knots' quartile moves with them, since they are read from
the fit's sites alone. On the 73 sites both fits hold, leaving the 63 out moves their median from ×1.226 and ×1.248 to
×1.066 and ×1.094 and the rms of their logs from 0.722 and 0.730 to 0.711 and 0.717, while two and four fewer lie within
×2; as built, the 63's rms of the logs is 1.237 and 1.271. Riding's left-out score on the 34 sites both its fits hold is the same to the
last place. The rule moves the figure past the kept rule's margin whichever of 1.5 or 1.6 is kept: the sentence would
read 1.1. Each run laid 8 loads afresh in its scratch root, for scales the bake's cache did not hold (2,214 s and 1,848 s,
beside other runs). Nothing was changed.

### For the orchestrator, after `bake23`

1. **Melbourne's sentence moves to 1.5.** The mean of two seeds, 1.4895, moved the kept figure; both pages say 1.5.
   City Square's steps, in the fit for the first time at ×5.5 their count, lower the mean by 0.049; without them it is
   1.5385 and 1.6 stands. Grattan Street's path raises it by 0.018.
2. **37 labels turn on the seed** (Melbourne's walking 36, by Arden's steps in the fade band; Sydney's riding one).
   The candidate, measured on `bake23`'s loads, makes none differ in either city and moves no volume. Round
   thirteen's item 1 stands.
3. **Lines down pedestrian areas and the count lines.** Four of the 18 are crossed only by the middle lines `city8` lays
   down pedestrian areas, which a count line leaves out as connectors the bake laid. Whether a count line may take such a
   line is the orchestrator's; nothing was changed.
4. **The passages by Flinders Street and Town Hall.** The model lays 10,468 on City Square's steps against 1,901
   counted, in the fit, and 45 on the underpass's walkway against 15,785. Which routes reach the steps is for N and the
   reader.
5. **The Metro Tunnel measure.** Leaving out every site within 400 m of the five stations' entrances takes 63 of
   the walking fit's 136 sites, among them 12 of its 13 busiest; the scale falls to 1.874 on both seeds and the figure
   to 1.106, which the kept rule writes as 1.1 over either 1.5 or 1.6. The left-out score on the 73 that stay is
   49 (62) and 48 (61) within ×2 (×3), rms log 0.711 and 0.717, against 51 (62), 52 (62), 0.722 and 0.730 as built.
   Whether those sites stay out until the five are added is the orchestrator's; nothing was changed.
6. Still open from round thirteen: the fourteen riding counts on crossings (item 2) and, for C, the Southern Cross
   Bridge's `on: crossing` (item 4).

## Round twelve

The orchestrator's five items on the review of round eleven (10 December 2026), built in 886b7a8, e4e525b, 92c2d95,
9e5428b, a2992e3, fe76bbf and 11ca25e. 225 tests pass at 11ca25e. Each change's tests failed on the code before it, and
the mutants' tests on their mutants. On the orchestrator's word, 11ca25e was baked on N's seventh network (`city7`, N's
2206715), two seeds in each city (`bake22-city7`, below). Nothing was tuned after the test; nothing was pushed.

### 1. Count lines: any walking kind (886b7a8, 11ca25e)

`--count-lines KINDS,METRES` (`counts.LINES`, `line_rule`) sets a count line against the links crossing it of the kinds
its record names (`record`, the rule as it stands) or of any walking kind (`any`), with its line stretched by METRES at
each end (1.5 as it stands). The rule as it stands is the default. A variant runs only to be measured: with
`--parameters`, or into a week (stage `write` or `all`), it stops. The report names the rule it ran (`countLines`).

On `city5-pristine`'s Melbourne (`d22/lines/four22.py`, `four22-melbourne.json`), of 118 lines:

| Rule | Lines with no link | Lines that differ from the rule as it stands |
|---|---|---|
| `record`, 1.5 m (as it stands) | 32 | |
| `any`, 1.5 m | 26 | 7 (six gain a link; 58091, Swanston Street's crossing, gains a path beside its crossing) |
| `record`, 3 m | 26 | 8 (six gain links; 55575 and 56974, Grattan Street's and Batman Avenue's paths, gain a third and a second) |
| `any`, 3 m | 18 | 17 |

Under `any`, lines named for a path take a crossing alone (58616 and 59665 at 1.5 m, and 58621 and 59669 besides at
3 m), and three named for a crossing take a footpath (58513, 58902, 60384).

The blind reader judged the 32 with no link and three the rule moved (43891, 55575, 60976): 17 carried by a walking link
of the tiles, 18 not (9 unmapped, 4 on pedestrian areas the tiles draw no link through, 3 an outdoor gym's edges, 2 on
the Dixon Veloway, foot=no). Scored as a bake writes the links (`d23/score23.py`), the 41 against round ten's verdicts:

| Rule | The 17: right | The 18: no link | The 41: right |
|---|---|---|---|
| `record`, 1.5 m (as it stands) | 3 | 18 | 40 |
| `any`, 1.5 m | 9 | 18 | 40 |
| `record`, 3 m | 4 | 15 | 39 (Batman Avenue's path takes a second link) |
| `any`, 3 m | 12 | 15 | 39 |

`any` at 1.5 m alone gives none of the 18 a link and breaks none of the 41. Of the 17 it still gets eight wrong (the
steps at City Square, Arden Station, Grattan Street's crossing on the left, Collins Street, the Shrine's north stairs,
Man With The Donkey, Gratton Street east, Grattan Street's path 61216), each given a kept section by item 3's rule
(`d23/sec23.py`); with them all 35 are right and the 41 as they were. It also gave 58091, Swanston Street's crossing on
the road, a second link beside its crossing: the reader judged it too, and the second link is a 2.2 m passage of the
Town Hall station below (OpenStreetMap level -3), drawn at street height with no tunnel flag, a fault for N.

The orchestrator confirmed the choice and checked it with a scorer of its own. 11ca25e makes `any` at 1.5 m the default
and gives Melbourne's `count-sections.json` nine counts, judged "judged blind from the source and the aerial, 10 December
2026": the eight, and 58091 at its crossing's middle (way 931222628). From an archive of 11ca25e (`d23/check23.py`): the
36 all right; the 41, Melbourne 24 of 24 and Sydney 16 of 17 (Chalmers Street, as before); Melbourne's walking counts
with no link are the reader's 18. The report lists City Square's steps (1.45 m) and 58091 (0.59 m) beside round eleven's
four sections within 1.5 m of another link.

### 2. The knot: each place once (e4e525b), a log-normal's quartile (fe76bbf)

A place is a cell of 100 m of the trip ends' grid, where the people present are read; the fit's sites in one cell
(count lines of one camera, Grattan Street's three and Leveson Street's three in Melbourne) are one value among the knots'
values (e4e525b). Melbourne's 128 sites in the fit are 101 places, Sydney's 115 are 113.

The orchestrator chose the knot on its meaning, the quieter end of the counted evidence (10 December 2026): the lower
quartile of a log-normal fitted to the logarithms of the people present at the places, exp(mean - 0.6745 sd), the sd of
a sample (fe76bbf). `centre_knots` keeps the places' plain quartile beside it (`placesQuartile`). Over the reviewer's
2,000 resamplings of bake21's places (`knots11.py`'s draws; `d22/knot/least22.py`):

| Knot | Melbourne | span | Sydney | span |
|---|---|---|---|---|
| the sites' plain quartile (round eleven) | 69,422 | 122% | 54,490 | 28% |
| the places' plain quartile (e4e525b) | 133,496 | 87% | 53,455 | 32% |
| the places' geometric mean (proposed, not chosen) | 175,992 | 31% | 143,628 | 35% |
| the log-normal's quartile (fe76bbf) | 93,414 | 46% | 66,693 | 36% |
| the least | 14,069 | 4.8% | 17,084 | 21% |

The geometric mean passes the span but sets two thirds of Melbourne's places below the full scale, so it changes what
the knot means. No lower quartile spans 40% in Melbourne, whose places are sparse at the low end; the log-normal's spans
least while keeping the meaning, and the orchestrator's bound becomes half the knot's value. The least spans less than the
quartile in both cities and stays.

Fits on `bake21`'s seed-1 loads under each knot (`d22/knot/knots22.py`: e4e525b with the estimator switched, the joins
at `doors-6`, so the loads are read from the cache and the centre's two parts alone are laid again; `--stage fit`,
writing nowhere else). Melbourne's plain-quartile and geometric-mean runs were stopped on the orchestrator's word once
the knot was chosen. The fit chose `centre` in each.

| | Knot | Scale | Walks a person (written) | Cells at the full scale | Left out: within ×2 (×3) | rms log, median |
|---|---|---|---|---|---|---|
| Melbourne, `bake21` (the sites' plain quartile) | 69,422 | 2.7754 | 1.639 (1.6) | 657 | 82 (105) of 128 | 1.0347, 0.987 |
| Melbourne, the log-normal's quartile | 93,414 | 2.8307 | 1.648 (1.6) | 549 | 82 (105) of 128 | 1.0361, 0.980 |
| Sydney, `bake21` (the sites' plain quartile) | 54,490 | 1.0433 | 0.711 (0.7) | 1,714 | 80 (101) of 115 | 0.8933, 1.146 |
| Sydney, the places' plain quartile | 53,455 | 1.0426 | 0.715 (0.7) | 1,774 | 80 (101) of 115 | 0.8933, 1.145 |
| Sydney, the log-normal's quartile | 66,693 | 1.0498 | 0.698 (0.7) | 1,356 | 80 (101) of 115 | 0.8936, 1.150 |
| Sydney, the places' geometric mean | 143,628 | 1.0835 | 0.665 (0.7) | 603 | 81 (101) of 115 | 0.8944, 1.157 |

The knot moves the scale by 2.0% in Melbourne and by 0.6% in Sydney, and the left-out score by none of 128 and none of
115; every site the fit was not shown scores as in `bake21` in both cities (Melbourne 90 (114) of 144, Sydney 83 (106)
of 124). Neither sentence's figure moves.

### 3. A kept section reads its way (92c2d95)

A section takes only a walking link lying along its OpenStreetMap way, every vertex within 0.5 m of the way's line
(`WAY_M`), on the way's level (a tunnel's section a tunnel's link, a bridge's a bridge's, the ground's the ground's), the
one nearest its point within 2 m. `ways.section_ways` reads the ways from the bake's extract,
`.geo/<city>/osm/layers.pkl`: its road layer holds every way by its id, the unnamed footways too, so no other source is
needed. A way the extract lacks leaves the count no link, named "(not in the extract)".

All 15 sections (Melbourne 7, Sydney 8) find the extract's way and keep the link they had (`d22/sec/kept22.py`). The
report lists each section whose point lies within 1.5 m of another walking link (`keptSections.nearAnother`), and each
whose way it cannot find (`wayNotFound`: none):

| Count | Its way | The other link |
|---|---|---|
| Flinders Underpass - Walkway (Melbourne) | 10587423 | 1.06 m, off the way |
| Flinders Underpass - Myki Barriers | 10587423 | 1.39 m, off the way |
| Tin Alley-Swanston St (West) | 1194192425 | 0.78 m, off the way |
| Druitt Street, Between Clarence Street and York Street (Sydney) | 1013938601 | 0.34 m, two pieces of the same way |

Round eleven's words had each point at least 2 m inside its link's ends. Two are not: the underpass walkway's link is
3.0 m long and Druitt Street's 0.7 m, and each point lies at its link's middle. The points are right; the words are
corrected (round eleven's item e, below, and `count-sections.json`'s `what` in both cities).

### 4. The last step never crosses water (9e5428b; the joins rule `doors-7`)

A point the far step refused, with no piece within 150 m, fell to the last step, the nearest node of any piece within
600 m, and crossed the same water. The last step is now held to the same share: a line half or more over water is not
taken, and the nearest node alone is tried, as at the far step (a second try would send ten of Goat Island's twelve
cells back across). A point it refuses joins nothing. `assign.run` counts the trips of each origin that joins nothing as
`unjoined`, beside `lost`, and the report's components carry them.

On `city5-pristine` (`d22/water/water22.py`, against the last step as before):

| | Sydney | Melbourne |
|---|---|---|
| Cells that now join nothing | 1,007 (weight 546) | 191 (274) |
| their residents, jobs | 334, 63 | 84, 100 |
| the share of the line refused that lay over water | 50% to 100%, the median 71% | 50% to 100%, the median 67% |
| Stops whose join changes | none | none |
| Cells beyond 600 m of any node, joining nothing before | 17,808 | 10,373 |

The heaviest, at -33.85483, 151.20444 (weight 55), had crossed 181 m, 73% of it over water. In Melbourne, a cell at
-37.84018, 144.90121 (78) had crossed 418 m, 54% over water. The trips of every cell that joins nothing, by this rule or
beyond 600 m, are now counted under `unjoined`; before, an origin with no node was dropped unseen.

### 5. The mutants (a2992e3)

The review's twelve survivors of round eleven (`mutate11.py`), run again one at a time on this code with every test
(`d22/mut/mut22.py`, `mut22.out`): eleven now fail on their mutant.

| Mutant | The test that catches it |
|---|---|
| A7: a count line takes a tunnel's link | the count lines' switches (886b7a8) |
| B3: a named side reaches 25 m | a footway on the side, parallel to the anchor 9.2 m off, is not taken |
| K5: a section finds a link walking may not use | a cycleway's way finds no link |
| K6: a kept-out count line stays out | a line crossing nothing, with a section, stands on it |
| W3, W5, W6, W9: overlapping water counted twice; the graph given no water; the water out of the joins' key; exactly half not half | the water test asks each |
| D6: the 150 m clause measured to the farthest door | a second door 261 m off leaves the cell at the first |
| F6: the figure recorded as the bake's own, rounded | a bake of 1.57 against the kept 1.5 records 1.5 |
| Ob2: a shared class not asked that none lie beyond 40% | an hour 45% off breaks the class's hold on the site |

B4 (a named side anchoring on a crossing) cannot fail: a City of Sydney survey takes the default walking kinds, which
hold no crossing, so the clause has nothing to exclude. The test pins that premise, and the clause stays. Three
mutants of this round's code fail too: the last step across water, an origin joining nothing left uncounted, and the
report leaving `unjoined` out.

### `bake22-city7`: round twelve on N's seventh network

Written from a git archive of 11ca25e with `--ends-at-doors` (`ends` in the report: `doors-7`, with the water's key),
the kept classes, seed 1 with `--parameters` and seed 2 without, on `city7-pristine` in new folders (`bake22-city7`,
`bake22-city7-seed2`); `city7-pristine` is N's `city7` copied with `cp -cR`, and the earlier bake folders are as they
were (`v`: Melbourne d2646d16b1 and 11c3bab5a8, Sydney 9948a81eaa and 2c85fdd31f). All four writes pass the review's check (`check_write.py`: all checks pass) and `validate.ts` (a good movement
file each; a good parameters file for each seed 1's `parameters.json`), and `diff -rq` finds 0 files differing between
`city7-pristine` and N's `city7` in either city, before the chain and after it (`d24/c7/proof24.sh`, `post24.out`).

N's `city7` has 3,943,933 links in Melbourne (`city5` 4,119,760) and 2,333,084 in Sydney (2,392,613). Against
`bake21-city5` (seed 1), by the reports, with a fit of 11ca25e's rules on `bake21`'s seed-1 loads between them
(`d24/c7/fitc5.sh`: a copy of 11ca25e with the joins held at `doors-6`, so the loads are read from the cache and the
centre's parts alone are laid again; `--stage fit`, writing nowhere else). The middle column is the rules and the knot
on the fifth network; from it to `bake22` is the seventh network with `doors-7`, which a fit on cached loads cannot part:

| Melbourne | `bake21-city5` | the rules on `bake21`'s loads | `bake22-city7` |
|---|---|---|---|
| The centre's scale | 2.7754 | 2.6769 | 2.7559 |
| Walks a person (written) | 1.639 (1.6) | 1.557 (1.5) | 1.603 (1.6) |
| The knot (sites, places) | 69,422 (128) | 95,956 (135, 105) | 95,899 (135, 105) |
| Cells at the full scale | 657 | 548 | 548 |
| Walking, left out: within ×2 (×3) | 82 (105) of 128 | 88 (111) of 135 | 88 (110) of 135 |
| median, rms log | 0.987, 1.0347 | 0.968, 1.1624 | 0.965, 1.1933 |
| Every walking site the fit was not shown: within ×2 (×3) | 90 (114) of 144 | 96 (120) of 153 | 96 (119) of 153 |
| Walking counts with no link | 32 | 18 | 18 |
| The model's km to the survey's | ×2.072 | | ×2.048 |
| Walking links written observed | 179 | | 194 |
| Riding, left out: within ×2 (×3) of 56; rms log | 23 (31); 1.8761 | the same | 23 (31); 1.8683 |
| Riding counts with no link | 22 | 22 | 23 |

| Sydney | `bake21-city5` | the rules on `bake21`'s loads | `bake22-city7` |
|---|---|---|---|
| The centre's scale | 1.0433 | 1.0498 | 1.0676 |
| Walks a person (written) | 0.711 (0.7) | 0.698 (0.7) | 0.710 (0.7) |
| The knot (sites, places) | 54,490 (115) | 66,693 (115, 113) | 66,693 (115, 113) |
| Cells at the full scale | 1,714 | 1,356 | 1,356 |
| Walking, left out: within ×2 (×3) of 115 | 80 (101) | 80 (101) | 82 (102) |
| median, rms log | 1.146, 0.8933 | 1.150, 0.8936 | 1.149, 0.8739 |
| Every walking site the fit was not shown: within ×2 (×3) of 124 | 83 (106) | 83 (106) | 85 (107) |
| Walking counts with no link | 1 | 1 | 1 |
| The model's km to the survey's | ×1.582 | | ×1.586 |
| Walking links written observed | 240 | | 240 |
| Riding, left out: within ×2 (×3) of 110 | 67 (85) | the same | 67 (86) |

**The sentences.** Melbourne's first seed writes 1.6, its own 1.603 lying beyond the kept 1.5's tenth by more than a
third of a tenth, and by item 4's rule the `parameters.json` it wrote moves the kept figure to 1.6 (`lastBake` 1.603, on
`11ae3c4f66`). Its words differ from `bake21`'s in one place: "2.1 times the kilometres" becomes "twice" (×2.048).
Sydney's are word for word, 0.7 kept (`lastBake` 0.710, on `9754e163d5`). The branch's `parameters.json` keeps the
kept 1.5 with `bake20`'s record until the orchestrator's word; the bake's whole file is in the notes folder
(`model-M-parameters-bake22.json`).

**What the rules and the knot moved** (the middle columns). In Sydney the count lines and sections change no site in
the fit: the fit's 115 sites are `bake21`'s, every site's figure within 1% of it, and the knot alone moves the scale, by
0.6%. In Melbourne the count lines of any walking kind and the nine sections give 14 of the 32 lines with no link a
link, and the fit takes 135 sites in place of 128: nine enter it (the steps at City Square, Franklin Street's west
crossing, Grattan Street's crossings on the left and the right, Gratton Street's west path, Elizabeth Street's path and
crossing, the Southern Cross Bridge's path, Collins Street's path), and two leave it. Arden Station's split2 and
Grattan Street's path 61216, with no link before, have sections on the links that split1 and 61215 take, and a count
sharing its link with another, not one of its two halves, is kept out: all four are now out. On `bake22` the nine lie
at ×0 (the steps, below), ×5.06, ×2.33 and ×0.76 (Grattan Street's crossings, right and left), ×0.57, ×1.93 and ×0.77
(Elizabeth Street's path and crossing), ×1.45 and ×0.94 of their counts. With them the scale falls from 2.8307 (the knot
alone, above) to 2.6769, and walks a person from 1.648 to 1.557, which would write 1.5. Every site's figure lies within
×1.25 of `bake21`'s, the median ×0.980, the scale's fall alone.

**What the seventh network moved** (the last columns): the scale rises by 3.0% in Melbourne and by 1.7% in Sydney, the
knot by 0.1% at most, and Melbourne's figure crosses back to 1.6. Site by site against the rules' fit on the fifth network
(`d24/sites24.py`): Melbourne's median ×1.014, 85.2% of 176 sites within ×1.1, 93.8% within ×1.25 and 98.9% within ×2;
Sydney's ×1.005, 96.1% of 127 within ×1.1, 96.9% within ×1.25, all within ×2. The largest moves:

| Site | Count | fifth network → seventh |
|---|---|---|
| Royal Parade, path, LHS (apart) | 1,277 | 245 → 49 |
| Chinatown, Little Bourke Street (South) | 7,266 | 3,150 → 4,806 |
| Flinders Lane, crossing | 9,647 | 10,466 → 7,032 |
| I-Hub, King and La Trobe Streets | 4,513 | 3,428 → 2,338 |
| Westwood Place | 729 | 3,564 → 4,737 |
| Swanston Street, crossing, south | 5,634 | 12,406 → 14,957 |
| Prince Alfred Park, along the main path (Sydney) | 4,608 | 7,644 → 4,944 |
| Chalmers Street at Devonshire Street (Sydney) | 13,245 | 22,658 → 17,789 |
| Victoria Street, Craigend to Surrey Streets (Sydney) | 8,562 | 9,427 → 7,464 |

Two of Melbourne's sites change their test: the Flinders Street underpass's walkway enters the fit's set from the paths'
record, and Yarra Promenade East leaves it for the record (more than half its links now paths walked for their own
sake). Sydney's two doubtful counts of round eleven, Chalmers Street and Prince Alfred Park, come nearer their counts.
Riding moves by a little: Melbourne's La Trobe Street East crossing finds no riding link within reach (the nearest 41.8
m), and riding's people a weekday move by 0.2% in each city.

**The 18 with no link.** Melbourne's walking counts with no link are the reader's 18 exactly, on both networks: 17 with
no walking link across the line, one (Moonee Ponds Creek's east path) crossed only by links no route takes. Sydney's one
is Naremburn's freeway path, as before.

**The kept sections.** All 29 (Melbourne 21, Sydney 8) find their way on `city7`. Those whose point lies within 1.5 m of
another walking link:

| Count | Its way | The other links |
|---|---|---|
| Flinders Underpass - Walkway | 1418833591 | 1.06 m, off the way |
| Flinders Underpass - Myki Barriers | 10587423 | 1.39 m, off the way |
| Tin Alley-Swanston St (West) | 1194192425 | 0.78 m, off the way |
| Swanston St, path, steps | 1427026308 | 1.45 m, off the way |
| Swanston St, road, crossing (58091) | 931222628 | 0.59 m and 1.31 m, off the way |
| Druitt Street, Clarence to York Streets (Sydney) | 1013938601 | 0.34 m and 0.35 m along the way, 0.35 m off it |

**Lines the model lays nothing on.** Four of Melbourne's lines with a reader's link carry nothing at scale one, on both
networks (`d24/probe24.py`): the Shrine's south steps (1,208 counted), whose six flights lie on pieces of 8 and 9 nodes
apart from the main one, so no walk reaches them; the steps at City Square (1,901), a 14.8 m path on the main piece; Man
With The Donkey's entrance (1,270), a 6.8 m mall link on it; and Arden Station's steps (1,080). Each is written
observed, its count on its links, where the counts' hours hold. The first is a fault of the network, for N; the others
lie on links no route takes, and two of them, in the fit, stay out of the scale by the fiftieth.

**Unjoined.** The walks of the origins that join nothing, a weekday: Melbourne 286, Sydney 702 (school, errands,
recreation, work, lunch, amenity and the visitors); their origins are those beyond 600 m of any node, dropped unseen
before, and those the last step now refuses (on `city5` 191 cells in Melbourne and 1,007 in Sydney). Lost walks move by
a few: Melbourne 4,155 → 4,152, Sydney 12,745 → 12,724. The walks about a centre count none: an origin that joins
nothing reaches no destination in the balance, which sends it nothing, so its walks stand among the balance's "with
nothing in reach" (Melbourne 1,089 a draw, Sydney 642), not under `unjoined`.

**The two seeds** (`bake22-city7` and `bake22-city7-seed2`; `d24/cmp/cmp20.py`, `pkm24.py`, `d24/rep24.py`):

| | Melbourne | Sydney |
|---|---|---|
| The centre's scale | 2.7559, 2.6352 | 1.0676, 1.0611 |
| Walks a person, the bake's own (written) | 1.603 (1.6), 1.534 (1.6) | 0.710 (0.7), 0.705 (0.7) |
| The knot (sites, places) | 95,899 (135, 105), 95,210 (134, 104) | 66,693 (115, 113) on both |
| The page's words | word for word (×2.048 and ×2.037, "twice") | word for word (×1.586 and ×1.591) |
| Walking, left out: within ×2 (×3) | 88 (110) of 135, 86 (111) of 134 | 82 (102), 81 (102) of 115 |
| Every walking site the fit was not shown | 96 (119) of 153, 94 (120) of 152 | 85 (107), 84 (107) of 124 |
| Walking sites apart from the fit | 23, 24 | 3 on both |
| Walking links written observed; tied | 194; 36,209, on both | 240 on both; 46,407 and 46,321 |
| Walking people-km a weekday | 5,204,369, 5,175,512 | 6,871,044, 6,894,768 |
| Estimated walking links of 1,000 or more: within ×1.1, ×1.25 | 77.8%, 96.1% | 80.4%, 97.2% |
| Links of 1,000 or more in the same class: walking, riding | 86.8%, 95.5% | 84.9%, 97.9% |
| Riding, left out: within ×2 (×3) | 23 (31), 21 (31) of 56 | 67 (86), 67 (85) of 110 |
| Riding links written observed; tied | 68; 8,899, on both | 0; 29,807, on both |
| Riding people-km a weekday | 1,176,750, 1,176,619 | 737,073, 737,070 |

`bake21`'s seeds agreed as closely (Melbourne 77.6% and 96.3% of the estimated walking links of 1,000 or more, Sydney
79.0% and 97.1%; the same class 87.1% and 84.6%). From `bake21` to `bake22` (seed 1) walking's people-km fall 1.2% in
Melbourne (5,265,007) and rise 0.3% in Sydney (6,853,305), riding's move by under 0.1% in both.

Melbourne's sentence turns on the seed again. Seed 1's own 1.603 lies 0.020 beyond the edge of 1.5's tenth (1.583) and
moves the kept figure; seed 2's own 1.534 lies inside both 1.5's tenth and 1.6's, so it writes whichever is kept: 1.6
in this chain, which ran it after seed 1 had moved the figure, and 1.5 against the branch's `parameters.json`. The
seeds' scales differ by 4.6%.

The Flinders Street underpass's walkway (15,785 counted; 823 and 697 laid) is in the fit on seed 1, which lists it near
the half (0.521 of the walking on its way), and apart on seed 2, where the paths walked for their own sake take more
than half its links. So seed 2's fit and knot hold a site and a place fewer. The report lists such counts as round
eight's decision 2 asks; Hamer Hall's entrance (0.518, 0.528) stays in the fit on both.

Sydney's seeds tie 86 walking links differently: 1.56 km of footways and paths in Darlinghurst and Surry Hills, 273 m to
680 m from the Craigend Road count (582 counted; the model 0 a weekday at scale one on both seeds, out of the scale's
fit by the fiftieth). Seed 1 laid a fraction of a walk on its link on some day, so the count had a ratio and its pull
entered the share of every link within reach, though the pull, never past the count, moved none of them; with it 86
links' share reached a half and they were written tied. Seed 2 laid nothing there, so the count carries itself on its
own link (the week's `countOnly`) and pulls nothing, and those links are written estimated. Their figures are the same on
both seeds (the median ratio 1.00, the median link 185 a weekday). `bake21`'s seeds wrote every link's basis alike in
both cities, and Melbourne's seeds here do too.

### Times

The chain ran one bake at a time beside other sessions' work (a load average of 9 to 30 at the starts and ends), so
none of these is a bake's cost: Melbourne 3,100 s and 3,379 s (seeds 1 and 2), Sydney 2,060 s and 1,376 s. The most
memory the bake's processes held at once, measured as for `bake21`: 28, 30, 20 and 22 GB.

### For the orchestrator

1. **Melbourne's sentence.** Seed 1 writes "1.6 short walks a day" and moves the kept figure (`lastBake` 1.603 on
   `11ae3c4f66`); seed 2's own 1.534 would keep either figure. The rules on `bake21`'s loads gave 1.557, which keeps 1.5;
   the seventh network raises the scale 3.0% and carries the figure across. The branch's `parameters.json` keeps 1.5
   with `bake20`'s record until the orchestrator's word; the bake's whole file is in the notes folder
   (`model-M-parameters-bake22.json`).
2. **A truth label that turns on the seed** (Sydney, above): a count the model lays a fraction of a walk on ties the
   links round it, and one it lays nothing on ties none. Whether the share should count a pull that moves nothing, or a
   count with no model under it, is the orchestrator's; nothing was changed.
3. **Arden Station's split2 and Grattan Street's path 61216** have sections on links that split1 and 61215 take, so all
   four are kept out as sharing a link. Their sections, or the rule, are the orchestrator's.
4. **For N:** the Shrine's south steps lie on pieces of 8 and 9 nodes apart from the main one; the 2.2 m passage of the
   Town Hall station below Swanston Street (level -3) is drawn at street height with no tunnel flag. The steps at City
   Square, Man With The Donkey's entrance and Arden Station's steps lie on the main piece on links no route takes.
5. **The walks about a centre's refused origins** stand in the balance's "with nothing in reach", not under `unjoined`
   (Melbourne 1,089 a draw, Sydney 642). If the orchestrator wants them under `unjoined`, the report changes.
6. **Riding at La Trobe Street East's crossing** finds no riding link within reach on `city7` (the nearest 41.8 m).
7. **Memory:** Melbourne's bake now holds up to 30 GB at once and Sydney's 22 GB, against 13 GB and 10 GB for `bake21`
   on `city5`. The step that holds it is not yet measured.

### After the orchestrator's word on round twelve (10 December 2026)

The orchestrator kept item 4's rule (Melbourne's kept figure is 1.6 from `bake22`'s first seed), sent item 4 of the list
to N, left items 2 and 3 to the review and item 7 to the reviewer, and decided item 5.

**Item 5: the walks about a centre count an origin that joins nothing under `unjoined` (2d7ea5d).** The balance records
the mass of the origins that join nothing apart (`unjoined`), and keeps among those "with nothing in reach"
(`unreached`) only the origins that join the network and reach no destination. `lay_balanced` puts that mass, times the
part's share, in each part's `unjoined`, as `assign.run` does for every other component, so the report's components
carry it by kind: `walk.centre` and `walk.centre.one`, which sum to the whole. The balanced components' cache key gains a
tag so that a cached centre records it; no load changes. The test (on the shore: 40 joining nothing, 25 out of reach,
parts of a quarter and a half) failed on 11ca25e; 226 tests pass.

**Three lines on the main piece that no route takes** (the orchestrator's question; measured on `city7-pristine` and
`bake22-city7`'s seed-1 loads at scale one, `d25/steps25.py`, `loads25.py`, `follow25.py`, `cf25.py`, `where_end25.py`,
`joins25.py`, `along25.py`, `osm25.py`, `osm25b.py`; nothing changed). None of the three is a cost on steps or a shorter link alongside. In each, the ends send
nobody that way.

| Count | Its link | The way round between its ends | Why no walk takes it |
|---|---|---|---|
| The steps at City Square (1,901) | footway 1427026308, 14.8 m, costed as level ground | 18.3 m of path, 1.19 and 1.29 times its cost | a landing between two groups of one cell's join nodes |
| Arden Station's steps (1,080) | a path, 6.2 m | 68.2 m with 11.7 m of steps, 13.6 and 14.5 times its cost | it leads only to the station's forecourt, and the model has no Arden Station |
| Man With The Donkey's entrance (1,270) | a pedestrian way, 6.8 m | none: a spur | it ends in the park, at the edge of a plaza the network does not cross |

*City Square.* The counted footway runs from the foot of the steps (way 1427026304, 6.5 m) to the footway in from
Swanston Street (1423478734); the two ways named "Entrance/Exit 1 - Collins Street" (Town Hall station's) meet at the
steps' foot. The only trip end joined about the landing is the cell 32 m south of it (1,815 jobs, 90 residents), at six
nodes each 24 m off, all south of the landing: two below its west end and four below its east end. Its walks end at the
first of its nodes they reach: 11,937 a weekday come in along Swanston Street's footway to the west end's two, and 1,682
come down the steps to the east end's four. A walk would cross the landing only on its way to a trip end beyond it. Were
the landing's east end the only trip end there, 3,665 of the 5,371 nodes within 800 m would reach it along the counted
footway. Were the station's two entrance nodes trip ends, none would: each end of the landing reaches them by another
way. The 6.5 m steps carry 1,682 a weekday at scale one, against 1,901 counted.

*Arden.* The counted path leads from the footpath on the station's east side into a pocket of 22 nodes within 73 m, the
station's forecourt, which holds both of Arden Station's entrance nodes. The 4.2 m steps beyond it carry nothing, as do the links
at both entrance nodes. Melbourne's stations are read from the train service passenger counts of June 2025, before the
Metro Tunnel opened, so its 216 stations lack Arden, Parkville, State Library, Town Hall and Anzac: their names stand on
tram and bus stops alone. No walk goes to or from those five stations. Were Arden's east entrance a trip end, 3,114 of
the 3,773 nodes within 800 m would reach it along the counted path (63 by more than the draws' 15%), and 3,162 would be
reached from it.

*Man With The Donkey.* The counted link ends at a node joined to nothing else, with no other node within 10 m, in the
park 2.9 m from a plaza, a pedestrian area the network draws no link across, as for four of the reader's 18. No building
or entrance stands there. A route takes a dead end only to begin or end there, and no trip end joins it. Were its end a
trip end, 3,243 of the 3,395 nodes within 800 m would reach it along the link.

What the model would need, for some of those walks:

- Arden: the Metro Tunnel's five stations among the stops, with their walks, from an open source of their patronage since
  they opened. Joined at its entrances, Arden's walkers from the east and north would take the counted path. Their
  absence touches the walking counts near Town Hall, State Library, Parkville, Anzac and Arden.
- Man With The Donkey: the plaza drawn as walkable, so the spur goes on (N's network), or a trip end at its end.
- City Square: a trip end beyond the landing, such as a walkway or a place in the square itself. Neither a cost nor the
  station at its mapped entrance would load it. Whether the count belongs on the steps beside it, which carry 1,682
  against 1,901, is the reader's question.

## Round eleven

The orchestrator's six items on the review of round ten (9 December 2026), built in c02bf3e, 6324f6a, fc27b97, 610274d,
e1986d8, 9479693, 3fa6c2e and cb80b49, and written as `bake21-city5` (seeds 1 and 2 in both cities) from a copy of
cb80b49 with the joins rule on. 223 tests pass at cb80b49; each item's tests failed on the code before it. Nothing was
tuned after the test; nothing was pushed. The run on N's sixth network waits for the orchestrator's word.

### 1. The far step never crosses water (c02bf3e; the joins rule `doors-5`)

A trip end's step to the main piece or its place, within 600 m, is taken only where less than half its straight line
lies over the map's water; otherwise the point joins the piece it stood on, as before the rule. The water is the bake's
drawing of it (`modellib/water.py`): Overture's sea and OpenStreetMap's water of 250 m² or more, wastewater aside,
less the piers drawn over it, since Station Pier's cells lie 385 m along the pier from the shore. The stops' step ashore
keeps a stop's marked nodes where its line would cross. `parameters.json` records the share as `walkFarStepWater`, and
the water's key joins the rule's in the caches and the report.

On `city5-pristine` (`d21/water21.py`), the rule changes the join of 101 of Sydney's cells (weight 533: residents, jobs
and 30 for each shop and place to eat) and 27 of Melbourne's (97); in each, the line it no longer takes lies at least
half over water. Goat Island's 12 cells (weight 254) keep the island, where they were sent 183 to 466 m across the
harbour; Garden Island's northern tip, 7 cells (160), keeps its two nodes, where they were sent 415 to 565 m to Mrs
Macquaries Point. The review's measure (`water10.py`) counted 80 cells (527) and 22 (96): it took only lines with 50 m
or more of water under them, and OpenStreetMap's water without the sea, reservoirs, basins and ponds.

### 2. Doors (6324f6a; `doors-6`)

`amenity=parking_entrance` and `entrance=no` are not doors: Melbourne's doors on large buildings go from 1,192 to 1,180,
Sydney's from 1,308 to 1,280. Where a cell's nearest usable door lies beyond the near reach (150 m) of its middle, it
joins as a building with no usable door does, at the nearest nodes of the main piece off its lanes. Against `doors-5` on
`city5-pristine` (`d21/doorscmp21.py`), `doors-6` changes the join of 50 of Melbourne's cells (weight 26,702) and 74 of
Sydney's (52,005); the 150 m clause moves 43 (22,122) and 57 (35,186) of them, the doors left out the rest.

| The Glen (door at -37.87784, 145.16471) | weight | door | before | after |
|---|---|---|---|---|
| cell at -37.87622, 145.16582 | 3,416 | 205 m | the door, 205 m | six nodes, the nearest 28 m |
| -37.87622, 145.16468 | 985 | 180 m | 180 m | 54 m |
| -37.87532, 145.16582 | 895 | 296 m | 296 m | 51 m |
| -37.87712, 145.16582 | 353 | 126 m | 126 m | the door, as before |
| -37.87712, 145.16468 | 293 | 80 m | 80 m | the door, as before |
| -37.87532, 145.16468 | 265 | 280 m | 280 m | 20 m |
| -37.87441, 145.16468 | 200 | 380 m | 380 m | 14 m |
| -37.87802, 145.16582 | 111 | 100 m | 100 m | the door, as before |

The building by Hurstville Station (door at -33.96722, 151.10362), four cells of weight 5,788: the two within 150 m of
the door keep it (2,515 at 144 m, 894 at 72 m), and the two beyond now join the main piece, 1,497 at 210 m now 3 m from
its nearest node and 881 at 282 m now 70 m.

### 3. The review's eight surviving mutants (fc27b97)

A test for each: a bake not asked to refit clusters nothing and writes the kept classes, not its own members' hours; a
refit with no reason stops before anything is read, and one with a reason keeps what it fitted; `run` hands
`--ends-at-doors` to its inputs and the report names the rule; a door 210 m from any node is not a door; the doors' key
changes with the rule's name. Each mutant, applied to the code as it stands, fails its test (8 of 8,
`d21/mut/mut21.py`). `parameters.json`'s words for the joins follow the rule as it now stands (610274d: the far step
over water, the doors left out, the 150 m clause).

### 4. The sentence's figure is kept (e1986d8)

`parameters.json` holds each walking sentence's figure (`model.sentenceFigure`: Melbourne 1.5 walks a person, Sydney
0.7), with the bake that last moved it (`lastBake`). A bake writes the kept figure unless its own lies beyond the kept
figure's tenth by more than a third of a tenth (for 1.5, below 1.417 or above 1.583); only a bake of the first seed run
with `--parameters` moves it. The report's `centreRate` gives the figure kept before the bake, the figure written and
the bake's own. Melbourne's seed 2 of `bake20` (1.448) now writes 1.5, as the test asks. The reviewer's "about one and a
half" changes words a visitor reads and waits for Viveka; the sentence writes its figure as a decimal, as before.

### 5. Observed only where none lies beyond 40% (9479693)

A link is written observed only where nine in ten of its tested hours lie within 25% of its count on each kind of day
counted and none beyond 40%; otherwise it is written tied. Every step judges so (the kept class, another class, a class
of its own), and two sites share a class only where it holds each within 40% less twice a byte's half step. In `bake20`
RMIT Building 14 was written observed with a weekday hour 47% off.

### 6. Counts' sections (3fa6c2e, cb80b49)

**a. A count line by its own line.** A City of Melbourne walking count line is set against the links of its kind that
cross the source's own line at 45 degrees or more, the line stretched 1.5 m at each end, the bake's connectors (paths
and malls it drew, mapped 0) left out; links that meet the line only at a shared node count once. The lines are the
dataset's geometry, written for the 118 walking count lines in `shared/movement/melbourne/count-lines.json` (CC BY 4.0,
from C's downloads). Riding's count lines keep their cross-sections.

**b. A named side.** A City of Sydney survey of one named side takes the footway on that side within 8 m of the point,
anchored on the link there that runs most nearly along the street (the bearings compared to three places, ties to the
nearer). OpenStreetMap draws St James Road 33 degrees off its kerbside path, so nothing on the north side ran along it
within 25 degrees and the survey had fallen back to a scrap on an island across the carriageway.

**c** was dropped on the orchestrator's word: as worded it broke Birrarung Marr East and Monash Road at Swanston Street,
both judged right, and no angle to the source's way told its mends (69 and 46 degrees) from its breaks (48 and 83).

**e. Kept sections.** `shared/movement/<city>/count-sections.json` holds, for each of the 41 that a and b still get
wrong, its right sections as the reader judged them: each an OpenStreetMap way and a point on it at least 2 m inside the
link's ends, or at the middle of a link shorter than 4 m (the Flinders Street underpass's walkway, 3.0 m, and Druitt
Street's footway at 1013938601, 0.7 m; corrected in round twelve), with the reader's reason and "judged from the source and the aerial, 9 December 2026". The model sets the
count against the walking link nearest each point within 2 m, tunnels and spurs included; a section it cannot find
leaves the count unmatched, the way named. A count with no section is kept out of the fit and the test.

| Kept section | OpenStreetMap way |
|---|---|
| Boyd Park (`com-pedestrian-hourly:140`) | 479425211, the park's path |
| Flinders Underpass, Walkway (`:209`) | 1418833591, in the subway |
| Flinders Underpass, Myki Barriers (`:6`) | 10587423, in the subway |
| Tin Alley at Swanston Street, West (`:44`) | 1194192425 |
| Royal Park, path, 2and4 (`com-transport-activity-counts:45218:walk`) | 1253825905 and 1253825907 |
| Swanston St, path, LHS (`:57885:walk`) | 715181653 |
| Darlinghurst Road, Baroda Street to Barncleuth Square (`cos-walking-count-surveys:21`), the Fitzroy Gardens | 903969665 |
| Druitt Street, Clarence to York Streets (`:40`) | 1214991111 and 1013938601 |
| Glebe Point Road, Wigram Road to Hereford Street (`:53`) | 1310003333 and 1310965022 |
| Oxford Street, Greens Road to Verona Road (`:74`) | 1100788547 and 1214760701 |
| Naremburn, offramp path (`tfnsw-historic-cycle-counters:100005:walk`) | 475994767 |
| Naremburn, freeway path (`:100006:walk`) | none: kept out |

Naremburn's freeway path is a cycle counter of Transport for NSW on the cycleway from the fork along the freeway
(OpenStreetMap way 47189524), which the network closes to walking. Its file counts people on foot too, 74 on a weekday
against 319 riders; with walking closed there, its walking count leaves the fit and the test, and its riding count
stands as it was.

**The 41 against the reader's right sets** (`d21/sec/score22.py`; a key merged into its twin stands for the twin that
carries it):

| | right of 41 | Melbourne (24) | Sydney (17) |
|---|---|---|---|
| 9479693, before a and b | 21 | 13 | 8 |
| a and b (3fa6c2e) | 28 | 18 | 10 |
| a, b and the kept sections (cb80b49) | 40 | 24 | 16 |

Nothing the reader judged right changes. The one left is Chalmers Street at Devonshire Street, an intersection the
reader was unsure of, which keeps the rule's five links; it and Prince Alfred Park, whose point lies on the lawn 13 m
from the path it names and which the rule gets right, stay as the rule gives them and are doubtful. Today's 21 is the
reader's 20 and Narre Warren, which `right.json` scores right with one link of a pair (its twin `allowed`).

**Every walking count whose links change** (on `city5-pristine`, 9479693 to cb80b49; the links by their key's last four
figures): 58 in Melbourne (rule a 52, of them 32 with no link; kept sections 6, two of which a had moved) and 8 in
Sydney (b 2, kept sections 6). The full list with keys is in the notes folder (`model-M-count-links-round11.md`).

Rule a moves 20 other count lines in Melbourne to other links: Abbotsford St crossing east, Arden Station split1, the
three Batman Avenue lines, Flinders Ln, the three Grattan St paths (55575, 61215, 61217), the ICR Trail's east and north
arms, the Legacy Garden's two paths, Leveson St LHS, the Shrine's RHS path, Swanston St's elevator entrance and RHS
path, the Swanston crossing, the Victoria Harbour promenade and Yarra Promenade East.

**The 32 count lines that cross no link** are all walking (riding's count lines keep their cross-sections). Each leaves
the fit and the left-out score, and the report names why in `unmatched`:

| Why | Count lines |
|---|---|
| the nearest walking link 9 to 29 m from the stretched line | Drummond St island front (11.1 m) and RHS (9.5 m), Powlett Park gym East (11.4 m), Domain Rd crossing (12.8 m) and path (23.8 m), St Kilda Rd's two crossings (14.1, 12.4 m), Countline 1 (29.4 m) |
| the nearest under 9 m from it, crossing it nowhere at 45 degrees or more | Arden Station split2 (2.4 m), Capital City Trail (8.6 m), Collins St path (0.7 m), Edge marina Left (0.9 m) and Right (0.8 m), Grattan St crossing LHS (0.4 m), Grattan St path 61216 (0.1 m), Gratton St path east (0.5 m), Moonee Ponds Creek south (1.7 m) and west (4.8 m), Powlett Park gym North (0.0 m) and West (0.9 m), Royal Park North (3.6 m), the Shrine's northwest-north path (7.1 m), Swanston St steps (0.1 m) |
| only links of another kind than the record's `on` cross it | Elizabeth St crossing and path, Franklin St crossing west, Grattan St crossing RHS, Gratton St path west, Southern Cross Bridge path (a path's line across a crossing) |
| only spurs, tunnels or links a route never takes cross it | Man With The Donkey entrance, Moonee Ponds Creek east, the Shrine's south path |

A link 0.0 m off touches the stretched line at its end or meets it under 45 degrees. Of the 32, `bake20` had 10 in the
fit and the left-out score (Capital City Trail, Collins St, Elizabeth St crossing and path, Franklin St crossing west,
Grattan St's two crossings, Gratton St path west, the Southern Cross Bridge path, Swanston St steps), 5 held out as
blocks of the City of Melbourne's count, 2 apart (the Edge's marina paths) and 15 already kept out (sharing a link with
another count, or counted on too few days).

### `bake21-city5`: the six items on two seeds

Written from a copy of cb80b49 with `--ends-at-doors` (`ends` in the report: `doors-6`, with the water's key), the kept
classes, seed 1 with `--parameters` and seed 2 without, on `city5-pristine` in new folders; the earlier bake folders are
as they were. Each write is proved as before: the review's `check_write.py` (ALL CHECKS PASS), `validate.ts` on its
`movement.json` and on the `parameters.json` its code copy wrote, and `city5-pristine` against N's `city5` by `diff -rq`
(no file differs). Against `bake20-city5` (seed 1), by the reports:

| | Melbourne | Sydney |
|---|---|---|
| The centre's scale | 2.5546 → 2.7754 | 1.0430 → 1.0433 |
| Walks a person, the bake's own (written) | 1.469 (1.5) → 1.639 (1.6) | 0.710 (0.7) → 0.711 (0.7) |
| The centre's knot, the lower quartile of people present at the fit sites | 124,797 → 69,422 | as before |
| Cells where the scale holds in full | 495 → 657 | 1,714 → 1,714 |
| The page's words (`fit` in `movement.json`) | walking's: "1.5" → "1.6" walks, "twice" → "2.1 times" the kilometres; riding's word for word | word for word |
| Walking, left out with their neighbours: within ×2 (×3) | 83 (102) → 82 (105) of 128 | 79 (100) → 80 (101) of 115 |
| median, rms log | 0.922, 1.4203 → 0.987, 1.0347 | 1.153, 1.2044 → 1.146, 0.8933 |
| Every walking site the fit was not shown: within ×2 (×3) | 91 (113) of 147 → 90 (114) of 144 | 82 (105) of 123 → 83 (106) of 124 |
| Walking counts under a fiftieth | Boyd Park, the Southern Cross Bridge path, Arden Station's steps → Arden Station's steps and split1 | St James Road, Craigend Road → Craigend Road |
| The model's km to the survey's | ×2.013 → ×2.072 | ×1.577 → ×1.582 |
| Riding's fit, left-out score and sites | the same | the same |
| Walking links written observed | 186 → 179 | 246 → 240 |

**Melbourne's figure moves.** The bake's own walks a person, 1.639, lie beyond the kept 1.5's tenth by more than a third
of a tenth, so by item 4's rule the first seed writes 1.6 and moves the kept figure to 1.6 in the `parameters.json` it
wrote (`lastBake` 1.639). Two fits on `bake21`'s seed-1 loads tell the causes apart (`d21/c5/meas21.sh`: measuring
copies of cb80b49 run with `--stage fit`, writing nowhere else); the loads differ from `bake20`'s by the water and
`doors-6` alone:

| | the fit's sites | the knot | cells at the full scale | the centre's scale | walks a person |
|---|---|---|---|---|---|
| `bake20` | 128 | 124,797 | 495 | 2.5546 | 1.469 |
| `bake21`'s loads, every count matched as 9479693 matched it | 128 | 124,797 | 495 | 2.5552 | 1.470 |
| and rules a, b and the kept sections, the 32 under the rule before | 136 | 69,422 | 657 | 2.6191 | 1.547 |
| `bake21`: the 32 out | 128 | 69,422 | 657 | 2.7754 | 1.639 |

The water and the doors move nothing in the fit: no site crosses a line, and the scale moves by 0.02%. The counts move
the rest. Seven count lines that shared a link with another count in `bake20` stand on separate links under rule a and
the kept sections and enter the fit: Abbotsford Street's two crossings, Leveson Street's two paths, Royal Park's
paths 1 and 2and4, and Grattan Street's path entrance. Swanston Street's two paths, one sum in `bake20`, are now two
sites; Yarra Promenade East, now on two links of which one is a path walked for its own sake, is a street's count and
enters the fit; Boyd Park, now on the park's path, leaves it for the paths' record. The places that entered, in
Parkville and North Melbourne, have fewer people about, so the knot, the lower quartile of the people present within
800 m of the fit's sites, falls from 124,797 to 69,422, the full scale covers 657 cells in place of 495, and the scale
rises by 2.5%. Leaving the 32 out raises it by 6.0% more (below); with them gone, Arden Station's split1 and Grattan
Street's path 61215, which shared links with two of them, enter the fit too.

**Which counts' links changed, and what the fit did with them** (`d21/sec/fate21.py`; ratio the model over the count, as
the left-out score gives it, `bake20` → `bake21`):

| Count | `bake20` | `bake21` |
|---|---|---|
| Boyd Park (kept section) | left out, 2 against 2,112, under a fiftieth | apart (the paths' record), 1,994, ×0.94: carried |
| St James Road, North side (b) | left out, 0 against 6,045, under a fiftieth | left out, 7,391, ×1.22: carried |
| Elizabeth Street, West side (b) | ×1.48 | ×0.59 |
| Darlinghurst Road, Baroda to Barncleuth (kept) | ×3.12 | ×4.03 |
| Glebe Point Road (kept) | ×1.20 | ×1.07 |
| Druitt Street, Oxford Street at Greens Road (kept) | ×0.96, ×2.29 | the same, within 0.1% |
| Naremburn, offramp path (kept) | kept out, sharing a link | far from a centre, 5 against 66, ×0.07 |
| Naremburn, freeway path | kept out, sharing a link | kept out: walking closed there |
| Flinders Underpass, Walkway (kept, in the subway) | apart, ×0.51 | apart, 822 against 15,785, ×0.05 |
| Tin Alley at Swanston Street (kept) | ×1.83 | ×1.35 |
| Swanston Street's paths, LHS (kept) and RHS (a) | one sum, in no test | ×0.57 and ×0.65 |
| Royal Park, path, 2and4 (kept) | kept out, sharing a link | ×1.63 |
| Swanston crossing (a: the 3 m piece of crossing on its line, for a 25 m crossing whose middle lies 18 m off) | ×1.05 | ×5.64 |
| Flinders Ln (a: one link of two) | ×0.67 | ×0.44 |
| Grattan St path 55575 (a) | ×0.51 | ×0.11 |
| Yarra Promenade East (a) | apart, ×0.39 | left out, ×0.59 |
| Victoria Harbour promenade (a) | apart, ×0.81 | apart, ×0.87 |

The Flinders Street underpass's walkway is now counted in the subway, where the reader put it, and the model sends a
twentieth of the count through it; the link between the two river walks at the bridge head, which `bake20` set it
against, carried half. Boyd Park and St James Road are carried, so the fiftieth no longer keeps them out of
the scale: St James Road is in the scale's fit, and Boyd Park, on the park's path, is in the paths' record. Arden
Station's split1, which entered the fit, is under a fiftieth (21 at scale one against 1,073) and stays out of the scale.

**Leaving the 32 out.** All 32 are walking count lines; riding's fit, its left-out score and every riding site's figure
are the same as `bake20`'s in both cities. Of the 32, `bake20` had 10 in the fit (the Southern Cross Bridge path already
out of the scale by the fiftieth), 5 held out, 2 apart and 15 kept out. Measured alone (the table above, its last two
rows), with them Melbourne's fit holds 136 sites, the scale is 2.6191 and walks a person 1.547; without them, 128 sites,
2.7754 and 1.639, the knot 69,422 either way. Leaving the 32 out raises the scale by 6.0%. Of the ten that leave the
fit, three lay far above their counts (Swanston Street's steps ×14.7, Franklin Street's crossing ×5.1, Elizabeth
Street's path ×2.1) and five below (Capital City Trail ×0.19, Gratton Street ×0.34, Grattan Street's left crossing
×0.75, Elizabeth Street's crossing ×0.76, Collins Street ×0.92). The left-out score with them: 85 (110) of 136 within ×2
(×3), median 0.953, rms log 1.3008; without them, 82 (105) of 128, 0.987, 1.0347.

**The observed sites** (`d21/cmp/obs31.py`; the notes folder's `model-M-observed-sites-city5.json` gains `bake21`):
under item 5 no walking or riding site in either city is written observed with an hour beyond 40%. RMIT Building 14,
which `bake20` wrote observed with a weekday hour 47% off, is written observed in a class of its own, every tested hour
within 2%: the steps look for a class that holds each site before they tie it. Melbourne's walking sites written
observed: 169 → 167 (the worst tested hour: median 0.0168, nine in ten 0.1847, the most 0.2948); riding's 36 (the most
0.2909 → 0.1707). Sydney's walking 114 (the most 0.0234).

**Water and doors in the bake.** Lost walks a weekday move by a few: Melbourne's walk.errands 1,272 → 1,274, walk.lunch
711 → 717, walk.school 1,660 → 1,661; Sydney's walk.lunch 939 → 982, walk.errands 3,813 → 3,835, walk.school 5,247 →
5,255, walk.amenity 11 → 10; the stops' components keep every walk as in `bake20`.

**The two seeds** (`bake21-city5` and `bake21-city5-seed2`):

| | Melbourne | Sydney |
|---|---|---|
| The centre's scale | 2.7754, 2.7489 | 1.0433, 1.0102 |
| Walks a person, the bake's own (written) | 1.639 (1.6), 1.624 (1.6) | 0.711 (0.7), 0.692 (0.7) |
| The page's words | word for word | word for word |
| Walking, left out: within ×2 (×3) | 82 (105), 83 (105) of 128 | 80 (101) of 115, 80 (102) of 114 |
| Walking sites apart from the fit | the same | Hyde Park at Park and Elizabeth Streets apart on seed 2 alone, as in `bake20` |
| Estimated walking links of 1,000 or more: within ×1.1, ×1.25 | 77.6%, 96.3% | 79.0%, 97.1% |
| Links of 1,000 or more in the same class: walking, riding | 87.1%, 95.9% | 84.6%, 95.4% |

Melbourne's sentence no longer turns on the seed: both write 1.6, where `bake20`'s wrote 1.5 and 1.4. Seed 2 ran with
the kept figure seed 1 had moved to 1.6; against the 1.5 kept before, its own 1.624 lies beyond as well and writes 1.6.
From `bake20` to `bake21` (seed 1) every riding link keeps its volume in both cities; Melbourne's estimated walking
links of 1,000 or more lie within ×1.1 at 56.7% and within ×1.25 at 98.7%, most of them moved by the scale (8.6%), and
Sydney's within ×1.1 at 95.7% and within ×1.25 at 98.0%. Sydney's scale moves by 0.03% and its knot not at all, and the
counts' rules reach only the fit, so what moves on Sydney's estimated links is the joins' doing, the water and
`doors-6`.

### Times

The chain ran one bake at a time, beside other sessions' work (a load average of 8 to 44 at the starts and ends) and,
from Sydney's first seed on, beside the two measures, so none of these is a bake's cost: Melbourne 2,272 s and 2,373 s
(seeds 1 and 2), Sydney 1,271 s and 1,159 s; the most memory the bake's processes held at once, 13, 12, 10 and 10 GB.

### For the orchestrator

1. **Melbourne's sentence.** With round eleven's rules both seeds write "1.6 short walks a day" and "2.1 times the
   kilometres the survey records", where `bake20` wrote 1.5 and "twice". Item 4's rule moved the kept figure in the
   `parameters.json` the bake wrote (1.6, `lastBake` 1.639). This branch's `parameters.json` takes the rest of that file
   and keeps 1.5 with `bake20`'s record, as the orchestrator set it and two tests hold it, until the orchestrator says
   whether 1.6 stands; the bake's whole file is in the notes folder (`model-M-parameters-bake21.json`). The move comes
   from which counts are in the fit, above.
2. **The counts rule a moves, for the blind reader.** Beside the 32 with no link (the notes folder's
   `model-M-count-links-round11.md`), three of the twenty moved lines now lie further from their counts: the Swanston
   crossing (×1.05 → ×5.64, on a 3 m piece of crossing), Grattan Street's path 55575 (×0.51 → ×0.11) and Flinders Ln
   (×0.67 → ×0.44). Nothing was changed for them.
3. **The Flinders Street underpass's walkway**, set in the subway where the reader put it, is carried at a twentieth of
   its count (822 and 1,477 against 15,785 on the two seeds). Naremburn's offramp path, on the reader's section, is
   carried at 5 against 66.
4. **RMIT Building 14** is written observed in a class of its own, every tested hour within 2%, not tied: under item
   5 each step looks for a class that holds a site before it ties it. If the orchestrator meant it tied, the steps
   change.
5. **Doubtful:** Chalmers Street at Devonshire Street and Prince Alfred Park, as the rule gives them.
6. **N's sixth network** waits for the orchestrator's word.

## Round ten

The orchestrator's four mends on the review of round eight (9 December 2026), its word on the joins, and its choice on
twins, all on N's fifth bakes (`city5-pristine`). The mends are built in 9ee5e97, 3e9679d, a2dbfb7, 751ef24, a60a3ab and
63b9f0b and written as `bake18-city5` (seeds 1 and 2), the joins rule off. The joins rule as it now stands (b5ec15c,
68d3dfd) and the twins' kind order with a count on one twin set against both (7cba9c7) are written with the joins rule on
as `bake20-city5` (seeds 1 and 2). `bake19-city5` (b5ec15c and 7cba9c7, seed 1 in each city) found two faults in the
joins and is superseded. Each bake ran from a copy of its commit, so later edits could not reach it. Nothing was tuned
after the test; nothing was pushed.

### Mend 1: the week's classes fitted once and kept (8bfd7bb, 63b9f0b)

The classes are fitted on purpose (`model.py --refit-classes REASON`) and kept a file a city,
`shared/movement/<city>/classes.json`: walking's 48 centroids and riding's 24, the mean square they were fitted at, the
bake they were fitted on and the reason. Every other bake gives each link the nearest kept class, and its report sets
its own mean square beside the fitted one (`week.classesKept`), so drift shows. The kept classes were fitted on a clone of
`bake4-pristine`, seed 1, from a copy of 8bfd7bb, with the reason "the orchestrator's mend 1 on the review of round eight,
9 December 2026: the classes fitted once, on bake17-city4 seed 1 as written, and kept". Proved in both cities: the
refit's folder and a bake with the kept classes each equal `bake17-city4` file for file and byte for byte (`diff -rq`, no
file differing), and the reviewer's centroids equal the kept ones bit for bit. A test holds that a twin of the volumes a
step of the byte up moves classes as built and moves no class byte with the classes kept.

A refit is a command run on purpose, never a bake's default; its reason goes in the file and in this hand-over.

### Mend 2: the fiftieth judged on the weekday (9ee5e97)

A count leaves the scale's fit where the whole model at one lays under a fiftieth of it over the weekday bands it
counted (a nought is no band), or of its daily mean over the model's whole weekday; where it counted no weekday, in the
band it counted most. The report's `underAFiftieth` says what each was judged on (`judgedOn`).

### Mend 3: the room counted on the groups that need a class, a quiet day judged on its total (3e9679d, a2dbfb7)

`groups_of` counts the room under 256 on the groups that need a class (a group needs one where any member waits; a join
saves room only where both groups need one) and stops once they fit. A counted day with no hour of twenty or more is
judged on its total over the hours counted, within the tolerance asked. The reviewer's five surviving mutants (O2, O3,
O5, O9, O10) each now fail a test, as do four mutants of the room's count and two of the quiet day. The measure asked
for, with no rule changed, is in the report's `week.observedSites` and below.

### Mend 4: twins (751ef24, a60a3ab, 7cba9c7)

Of two links joining one pair of nodes at exactly one cost, the graph kept the first by the links' order. On the fifth
network they are mostly one piece drawn twice: of the pairs of two, 45,386 of 52,917 in Sydney and 135,052 of 150,899 in
Melbourne coincide within 5 cm. `bake18` orders the tie by the link's key, the same both ways (by each direction's own
key, a pair's two ways would part on 87,046 of Melbourne's walking pairs). By the key alone, which kind carried was a
coin's toss. `bake19` orders it by kind, then by the key: crossing, footpath, mall, steps, path, track, shared, cycleway,
lane, street. The kinds the orchestrator did not name stand where the same reading puts them: a mall and steps among the
ways for walking alone, a track beside a path, a cycleway beside a shared path, a cycle lane before the street it runs
in. They meet in 1,038 of Melbourne's 337,284 walking twin edges and 1,780 of Sydney's 119,216.

Walking's node pairs with twins at one cost, by which kind carries (`d20/twins12.py`):

| | the first by order (round nine) | the key (`bake18`) | the kind, then the key (`bake19`) |
|---|---|---|---|
| Melbourne, 168,642 pairs | crossing 112,091, footpath 34,031, path 13,281, street 8,226 | crossing 57,354, footpath 52,473, path 28,956, street 24,681 | crossing 116,438, footpath 30,719, path 13,102, street 7,419 |
| Sydney, 59,608 pairs | crossing 27,470, footpath 19,315, street 7,091, path 4,988 | footpath 18,614, crossing 16,250, street 12,771, path 9,672 | crossing 30,959, footpath 16,988, street 6,027, path 4,887 |

From `bake18` to `bake19` the carrying twin changes on 73,329 of Melbourne's walking pairs and 21,226 of Sydney's
(directed edges 146,658 and 42,452), most from a footpath to the crossing it repeats (66,896 and 13,824 edges). Streets'
edges carry 14,836 of Melbourne's walking twin edges against 49,360 by the key, and 12,052 of Sydney's against 25,540.
Riding takes the same order: its carrying twin changes on 67,043 of Melbourne's edges and 26,188 of Sydney's, and
streets' edges carry 2,523 and 1,123 of them against 33,714 and 12,373 (`d20/twins13.py`).

A count on one twin is set against both: the graph records, for each twin it merged, the twin that carries
(`Graph.carried_by`), a merged twin is a place a count may stand (`on_routes`), and each count's link that is a merged
twin gives way to the one that carries (`counts.carriers`). Before, a count could meet only the twin that carries, and
was set against whatever link of its kind lay next. On the fifth network the two steps move these counts' links:

| | the kind order alone | the count rule |
|---|---|---|
| Melbourne | two pedestrian counters (Chinatown at Little Bourke Street south, 231 Bourke Street) from one footpath to another; one riding crossing (La Trobe Street) to its twin | the same two counters to the crossing their footpath repeats, across a lane's mouth; La Trobe Street East's riding crossing, matched to nothing before, to a crossing; four riding crossings to their twins; the Victoria Harbour promenade's riding line gains a path |
| Sydney | the riding count at Parramatta Road and University Avenue loses a path arm | Druitt Street's survey from a footpath to the crossing it repeats; the riding counts at Parramatta Road and at Epsom and Link Roads gain a crossing and a shared path as arms |

Tests: twins of two kinds carry on the kind's order whichever is first in the tile, for seven pairs of kinds, either key
and either order; every kind has its place; `carried_by` names the carrier and leaves a dearer link alone; a counter 1 m
from a footpath twin is set against the crossing that carries it, where before it stood on the footpath 9 m off.
`parameters.json` records the order as `twinsCarry`.

### The joins (b5ec15c, 68d3dfd)

**The rule as it stands** (`--ends-at-doors`, its key `doors-4`, 68d3dfd). A piece of the walking graph off its main one
(the largest strongly joined piece) is a place of its own where it holds 25 km of walking links or more, or holds a wharf
with every node of it beyond 150 m (the near reach) of the main piece; every other piece off the main one is a fragment.
A cell joins the main piece, and a place of its own only where the cell's own nearest node lies on that place: its six
nearest nodes of that pool within 150 m (the near reach); where there are none, the pool's nearest node within 600 m (the
far step); where there is none, as before the rule (its six nearest of any piece within 150 m, else its nearest within
600 m). A cell in a large building joins at its mapped doors as before, each door at its pool's nearest node within
30 m. A stop keeps its marked nodes (a station's entrances, a stop, a wharf) on the main piece or on its own place where
any lie within its reach (400 m for a station or a wharf, 40 m for a tram or bus stop); a stop whose marked nodes all lie
off them joins its pool as a cell does, its four nearest within 60 m, else the nearest within 600 m, else its marked nodes
as before. `parameters.json` records the line as `walkPlacesApart` beside `walkEndsAtDoors`.

**How it came to stand so.** The far step (b5ec15c, `doors-3`) joined a cell with no main node within 150 m to the main
piece's nearest within 600 m, and a stop kept its marked nodes on the main piece, else all of them. `bake19-city5` wrote
it (Melbourne seed 1, Sydney seed 1) and broke two things: Showgrounds Station's walks were lost (walk.rail lost 2,823 a
weekday in Melbourne, 0 in `bake18`), and Cockatoo Island's 28 cells were sent 300 m and more across the harbour, away
from their wharf (walk.rail lost 6,365 a weekday in Sydney). The orchestrator then asked for one rule telling a fragment
from a place by the piece itself, with the line at a break in a table of the pieces (below). By length Cockatoo Island
falls among the fragments; its wharf beyond the near reach sets it apart (R2, chosen over R1, a wharf anywhere, so that
Bayview's jetty, 34 m off, and the shared path on Johnstons Bay, 101 m off, are fragments whose ferries' walkers go
ashore). As first built, the pool of the main piece and every place let the far step send Garden Island's cells, on a
fragment, to Fort Denison, 469 m across the water, the main piece lying 531 m off; I stopped there, and on the
orchestrator's word a point now joins a place only where its own nearest node lies on it. `bake19-city5` stays as
written and is superseded; its second seed was held and never run.

**What the rule does on the fifth network** (`d20/doors/check26.py`, `check27.py`; cells with any trip ends' weight):

| place | cells whose nearest node lies on it | their weight |
|---|---:|---:|
| Pittwater's western shore and Ku-ring-gai Chase west of Church Point (74.5 km, five wharves) | 3,348 | 262 |
| the tracks by Grose Vale and Yarramundi (45.2 km) | 591 | 474 |
| Ku-ring-gai Chase by Akuna Bay (39.2 km) | 1,469 | 128 |
| the tracks south of Katoomba (35.3 km) | 0 | 0 |
| Nattai and Burragorang's tracks (32.1 km) | 115 | 0 |
| Scotland Island (12.3 km, five wharves, 349 m off) | 67 | 693 |
| Cockatoo Island (8.2 km, a wharf, 305 m off) | 28 | 37 |
| Great Mackerel Beach, Shark Island, Currawong Beach | 0 | 0 |
| Fort Denison (548 m off) | 1 | 75 |
| The Basin (1,498 m off) | 15 | 10 |
| a wharf on Pittwater's western shore (1,358 m off) | 1 | 1 |
| the Bellarine (392.5 km, 14.6 km off) | 4,671 | 9,729 |
| Portarlington's pier and the streets beside it (14.6 km off) | 0 | 0 |

Against the pool as first built, the mend moves 104 of Sydney's cells (weight 66) and 13 of Melbourne's (weight 45): the
two Garden Island cells of weight 7 join the main piece at 531 m and two of weight 1 stay on their fragment; by
Yarramundi 16 cells (weight 12) go to the main piece and 84 (weight 46) stay on their fragments, the main piece lying
621 to 2,069 m off; Portarlington's 13 cells on small fragments stay on them, the main piece lying 16 km off, no worse
than `bake18`. The only cells still touching a place they do not lie on reach it by the old rule's step (else as
before): two by Yarramundi (weight 1) and nine in Portarlington's streets (weight 61), the same land, not across water.
The far step sends a cell to a place only where the cell's nearest node lies on it. The stops on a place: in Sydney
Cockatoo Island Wharf (1,790 a day) alone, at its marked node on the island; in Melbourne the Bellarine's buses.
Showgrounds Station's three pieces are stubs of path, 28, 35 and 52 m, each holding one of the station's entrances, 75
to 123 m from the main piece, whose nearest nodes lie on paths of the main piece: the platform's paths, not the
showground's. Its stop joins the main piece as a cell does.

The large unjoined pieces a metre or a few from the main one (Chullora 7.0 km, Fishermans Bend 9.1 km, Denham Court
9.7 km at 18 m, Macquarie Links 17.3 km at 235 m) are the network's to join; the orchestrator has sent N the table. Until
N's sixth bake their cells join the main piece by this rule.

**The far step's twenty heaviest cells** (`d20/doors/far29.py`; the notes folder's `model-M-far-cells-city5.json` holds
`doors-3`'s list for N, these are `doors-4`'s): the step joins 7,112 of Sydney's cells (0.32% of the trip ends' weight)
and 4,612 of Melbourne's (0.37%) where before they joined a piece apart; every one of the twenty heaviest in each city
joins the main piece. Weight is residents + jobs + 30 x shops and food places (round nine's).

| city | lat, lon | council | weight | residents | jobs | shops | the piece before (nodes) | its nearest (m) | its nearest node's link | now | m |
|---|---|---|---:|---:|---:|---:|---|---:|---|---|---:|
| Sydney | -33.80885, 151.30387 | Northern Beaches | 562 | 0 | 561 | 0 | 6 | 277.6 | footpath 8_6:1142108244 | main | 303.6 |
| Sydney | -33.71509, 150.82401 | Blacktown | 502 | 0 | 502 | 0 | 2 | 226.1 | crossing -36_16:655342916 | main | 330.1 |
| Sydney | -33.86474, 151.22821 | Sydney | 499 | 0 | 498 | 0 | 2 | 245.7 | crossing 1_0:388682456 | main | 305.4 |
| Sydney | -33.80795, 150.92992 | Cumberland | 406 | 0 | 406 | 0 | 2 | 77.3 | street (a service way's edge) -26_6:2041574786 | main | 180.6 |
| Sydney | -33.86204, 150.9029 | Fairfield | 392 | 2 | 390 | 0 | 7, 4 | 131.1 | path -29_0:959637062 | main | 175.7 |
| Sydney | -33.899, 151.06718 | Strathfield | 378 | 0 | 348 | 1 | 8 | 127.2 | footpath -14_-4:61744556 | main | 158.8 |
| Sydney | -33.69255, 150.8975 | Blacktown | 361 | 0 | 360 | 0 | 2, 2 | 109.9 | crossing -29_19:1232297133 | main | 230.5 |
| Sydney | -33.80795, 151.30495 | Northern Beaches | 352 | 0 | 352 | 0 | 6 | 359.6 | footpath 8_6:1142108244 | main | 392.3 |
| Sydney | -33.84311, 151.02395 | Cumberland | 334 | 0 | 334 | 0 | 2 | 195.2 | crossing -18_2:1085363775 | main | 278.1 |
| Sydney | -33.73222, 150.69972 | Penrith | 320 | 0 | 320 | 0 | 2 | 22.9 | street (a service way's edge) -48_15:2063584301 | main | 154.6 |
| Sydney | -33.84942, 150.8975 | Fairfield | 319 | 0 | 109 | 7 | 3 | 39.9 | path -29_2:1049429350 | main | 157.9 |
| Sydney | -33.86294, 151.05853 | Cumberland | 301 | 0 | 301 | 0 | 2 | 123.5 | crossing -15_0:1175780784 | main | 174.7 |
| Sydney | -33.78541, 151.13311 | Ryde | 295 | 0 | 145 | 5 | 4 | 49.1 | street (a service way's edge) -8_9:656826113 | main | 157.9 |
| Sydney | -33.8413, 151.02287 | Cumberland | 290 | 0 | 290 | 0 | 2, 2 | 89.9 | crossing -18_3:1197903231 | main | 345.9 |
| Sydney | -33.74213, 150.69647 | Penrith | 280 | 0 | 280 | 0 | 2 | 153.8 | street (a service way's edge) -48_13:1985677935 | main | 209.8 |
| Sydney | -33.93506, 150.86399 | Liverpool | 279 | 0 | 279 | 0 | 35 | 104.4 | crossing -32_-8:472832289 | main | 311.9 |
| Sydney | -33.74664, 151.13527 | Ku-ring-gai | 277 | 0 | 277 | 0 | 14 | 105.7 | path -7_13:218436350 | main | 198.1 |
| Sydney | -33.71869, 150.83373 | Blacktown | 274 | 0 | 274 | 0 | 2 | 135.4 | path -35_16:1295789114 | main | 181 |
| Sydney | -33.89359, 151.04232 | Canterbury-Bankstown | 259 | 0 | 259 | 0 | 96 | 120.1 | street (a service way's edge) -16_-3:607949495 | main | 219.9 |
| Sydney | -33.70787, 151.212 | Northern Beaches | 255 | 0 | 135 | 4 | 2 | 20.1 | track 0_17:2064446801 | main | 178 |
| Melbourne | -37.669, 144.84783 | Hume | 975 | 0 | 674 | 10 | 189 | 27 | path -11_15:883936966 | main | 170.8 |
| Melbourne | -37.84648, 144.93073 | Port Phillip | 888 | 0 | 888 | 0 | 5 | 192.5 | path -3_-4:2070554003 | main | 384.7 |
| Melbourne | -38.05551, 145.22828 | Greater Dandenong | 865 | 0 | 865 | 0 | 4, 2 | 97.9 | path 23_-27:1432253929 | main | 202.3 |
| Melbourne | -37.65368, 144.9932 | Whittlesea | 626 | 0 | 566 | 2 | 2 | 272.5 | crossing 2_17:480260595 | main | 305.7 |
| Melbourne | -37.80864, 144.81603 | Brimbank | 537 | 0 | 537 | 0 | 2 | 127 | street (a service way's edge) -13_0:2063490104 | main | 204.5 |
| Melbourne | -37.89604, 145.13175 | Monash | 509 | 0 | 509 | 0 | 8, 2 | 65.4 | path 14_-10:1466938434 | main | 159.5 |
| Melbourne | -37.6771, 144.9489 | Hume | 427 | 0 | 427 | 0 | 73 | 83.6 | footpath -2_15:581400220 | main | 220.3 |
| Melbourne | -37.81405, 144.93187 | Melbourne | 427 | 0 | 427 | 0 | 176 | 173.1 | footpath -3_-1:112096664 | main | 281.8 |
| Melbourne | -37.70143, 144.85578 | Hume | 379 | 0 | 379 | 0 | 44 | 89.1 | street (a service way's edge) -10_12:85840157 | main | 154.1 |
| Melbourne | -38.01316, 145.24645 | Greater Dandenong | 355 | 0 | 355 | 0 | 38, 7 | 87.3 | path 24_-23:1717916003 | main | 246.1 |
| Melbourne | -37.61224, 144.94436 | Hume | 347 | 0 | 347 | 0 | 10 | 74.4 | street (a service way's edge) -2_22:1821243527 | main | 165.6 |
| Melbourne | -37.6681, 144.84669 | Hume | 335 | 0 | 5 | 11 | 189 | 11.7 | path -11_16:393250402 | main | 312.1 |
| Melbourne | -37.83027, 145.19194 | Whitehorse | 334 | 0 | 154 | 6 | 2 | 113.3 | crossing 20_-2:1992548688 | main | 172.9 |
| Melbourne | -37.65728, 144.99433 | Whittlesea | 302 | 0 | 302 | 0 | 2 | 112.7 | crossing 2_17:193392855 | main | 206.4 |
| Melbourne | -37.64827, 144.93641 | Hume | 302 | 0 | 302 | 0 | 42 | 107.1 | footpath -3_18:981210503 | main | 204.6 |
| Melbourne | -37.69512, 144.85351 | Hume | 301 | 0 | 301 | 0 | 5 | 93.6 | path -10_13:510079014 | main | 176.5 |
| Melbourne | -37.69512, 144.85464 | Hume | 285 | 0 | 285 | 0 | 5 | 144.4 | path -10_13:510079014 | main | 154.4 |
| Melbourne | -37.64107, 144.95913 | Hume | 271 | 0 | 271 | 0 | 2 | 167.1 | street (a service way's edge) -1_19:1111396828 | main | 200.9 |
| Melbourne | -37.91225, 145.15673 | Monash | 258 | 0 | 258 | 0 | 4 | 99.9 | street (a service way's edge) 16_-11:41135918 | main | 186.8 |
| Melbourne | -37.83207, 145.19194 | Whitehorse | 243 | 0 | 243 | 0 | 2 | 98.3 | crossing 20_-2:1992548688 | main | 196.7 |

Tests: a place by length or by a wharf beyond the near reach, and a jetty with a wharf 34 m off a fragment; an island's
cell keeps the island, a fragment's cell joins the main piece by the far step, a cell 2 km from anything keeps its piece;
Garden Island's case, a fragment nearer an island than the mainland joining the mainland, for a cell and for a stop whose
reach holds the island's wharf; a stop on a jetty goes ashore, a stop on an island keeps its wharf, a stop 2 km off keeps
its marked node; without the rule, the jetty's stop keeps its marked node.

### `bake18-city5`: the mends, the joins rule off

Every write, both cities and both seeds, is proved by the review's `check_write.py`, by `validate.ts` on `movement.json`
and on 63b9f0b's `parameters.json`, and by `diff -rq` of `city5-pristine` against N's `city5` (no file differs). Seed 2's
report is written beside seed 1's as `report-<v>-seed2.json`.

Against `bake17-city5` (seed 1), by the reports:

| | Melbourne | Sydney |
|---|---|---|
| The centre's scale | 2.7004 → 2.6345 | 1.0648 → 1.0628 |
| Walks a person, the sentence's figure | 1.547 → 1.509 | 0.720 → 0.718 |
| The page's words (`fit` in `movement.json`) | word for word | word for word |
| Walking, left out with their neighbours: within ×2 (×3) | 82 (102) → 81 (103) of 128 | 81 (100) of 115, both |
| median, rms log | 0.937, 1.4273 → 0.943, 1.4222 | 1.164, 1.2030 → 1.163, 1.2029 |
| Walking counts under a fiftieth | Boyd Park, the Southern Cross Bridge's path, Arden Station's steps, both | St James Road, Craigend Road and the Harbour Bridge's south end → the first two (the bridge judged on the weekday) |
| Riding counts under a fiftieth | the Capital City Trail at Footscray Road and the Edge's two lines → the Edge's two lines | three intersections, both |
| Walking sites that moved (across ×2 or ×3, or by more than ×1.25) | 4: Chinatown at Little Bourke Street south ×0.19 → ×0.44 and 231 Bourke Street ×0.91 → ×1.48 (their footpath twins carried by the key), RMIT Building 51 ×0.50 and Elizabeth Street's path ×2.01 → ×2.00, on the lines | none |
| The model's km to the survey's | ×2.035 → ×2.028 | ×1.601 → ×1.600 |
| Node pairs of 1,000 or more a weekday within ×1.1 (×1.5 beyond) | 98.0% (27) | 99.6% (8) |
| The kept classes' mean square, fitted → this bake: walking, riding | 0.02374 → 0.02347, 0.004099 → 0.004100 | 0.02764 → 0.02738, 0.003264 → 0.003266 |

Links compared one by one differ more than node pairs do, since the twins' carrier changes with the key: 2,836 of
Melbourne's estimated walking links of 1,000 or more and 2,373 of Sydney's carry on one bake alone.

**The two seeds** (`bake18-city5` and `bake18-city5-seed2`):

| | Melbourne | Sydney |
|---|---|---|
| The centre's scale | 2.6345, 2.5882 | 1.0628, 1.0309 |
| Walks a person | 1.509, 1.482 | 0.718, 0.700 |
| The page's words | word for word | word for word |
| Walking sites apart from the fit | the same | Hyde Park at Park and Elizabeth Streets apart on seed 2 alone, as on round eight's seeds |
| Estimated walking links of 1,000 or more: within ×1.1, ×1.25 | 79.2%, 96.7% (`bake17-city4`'s seeds 78.6%, 96.5%) | 78.9%, 97.0% (78.8%, 97.0%) |
| Links of 1,000 or more in the same class: walking, riding | 87.1%, 95.9% (`bake17-city4`'s seeds 12.0%, 0.03%) | 84.6%, 95.4% (4.8%, 17.0%) |

The kept classes do what mend 1 asked: two seeds now give a busy link the same class nine times in ten or near it, where
classes made afresh each bake gave it one time in eight or less; the volumes agree between seeds as before.

### `bake20-city5`: the joins rule as it stands, the twins by kind

Written from a copy of 68d3dfd with `--ends-at-doors` (`ends` in the report: `doors-4`), seeds 1 and 2, the kept classes;
proved as `bake18-city5` was, with 68d3dfd's `parameters.json`. Against `bake18-city5` (seed 1), by the reports:

| | Melbourne | Sydney |
|---|---|---|
| The centre's scale | 2.6345 → 2.5546 | 1.0628 → 1.0430 |
| Walks a person, the sentence's figure | 1.509 → 1.469 | 0.718 → 0.710 |
| The page's words (`fit` in `movement.json`) | word for word | word for word |
| Walking, left out with their neighbours: within ×2 (×3) | 81 (103) → 83 (102) of 128 | 81 (100) → 79 (100) of 115 |
| median, rms log | 0.943, 1.4222 → 0.922, 1.4203 | 1.163, 1.2029 → 1.153, 1.2044 |
| Counts under a fiftieth | the same three walking, one riding | the same two walking, three riding |
| Walking sites that moved (across ×2 or ×3, or by more than ×1.25) | 26, about Flinders Street and the river | 6 |
| Riding's left-out score | the same | the same |
| The model's km to the survey's | ×2.028 → ×2.013 | ×1.600 → ×1.577 |
| Node pairs of 1,000 or more a weekday: within ×1.1, ×1.25 | 80.7%, 91.7% | 81.1%, 91.1% |
| Riding's node pairs of 1,000 or more within ×1.1 | 100% | 100% |
| The kept classes' mean square, this bake: walking, riding | 0.02347, 0.004099 | 0.02757, 0.003266 |

Melbourne's 26 are the moves round nine measured for the joins (6309481), within a few hundredths of the figures written
there: nearer their counts the Flinders Street underpass's walkway (×0.09 → ×0.51), Sandridge Bridge (×0.36 → ×0.69),
Flinders Street's south side (×0.41 → ×0.75) and the Flinders Lane crossing (×0.57 → ×1.08); further, Flinders Street at
ACMI (×1.70 → ×2.70), Flinders Lane at Swanston Street (×1.26 → ×1.72) and Swanston Street's steps (×10.4 → ×14.6).
Sydney's six: York Street nearer (×1.86 → ×1.27), as round nine measured; Market Street (×0.51 → ×0.49) and George
Street between Grosvenor and Essex Streets (×0.51 → ×0.50) on the line; Rozelle Bay's walking path, apart, at 2 a
weekday both; and two by Central Station further: Chalmers Street at Devonshire Street ×1.24 → ×1.71 and Prince Alfred
Park's main path ×1.07 → ×1.66. Those two are the stops' step. Central Station joins its twelve nearest entrances within
400 m; without the rule the nearest, 111 m off, lies on a piece of five nodes and 43 m of links, and a twelfth of the
station's walks to and from trains began and ended there. With the rule that entrance gives way to the thirteenth, on
the main piece 200 m off at the Devonshire Street end, and the walks to trains on the two counts' links double (Chalmers
Street 5,772 → 12,062 a weekday at scale one, Prince Alfred Park 3,377 → 6,104). `bake19-city5` moved the same sites in
both cities; from `bake19` to `bake20` no site moves in either.

**The two seeds** (`bake20-city5` and `bake20-city5-seed2`):

| | Melbourne | Sydney |
|---|---|---|
| The centre's scale | 2.5546, 2.5176 | 1.0430, 1.0098 |
| Walks a person | 1.469, 1.448 | 0.710, 0.692 |
| The page's words | walking's figure 1.5 on seed 1, 1.4 on seed 2; riding's word for word | word for word |
| Walking sites apart from the fit | the same | Hyde Park at Park and Elizabeth Streets apart on seed 2 alone, as on `bake18`'s |
| Estimated walking links of 1,000 or more: within ×1.1, ×1.25 | 79.2%, 97.1% | 79.3%, 97.1% |
| Links of 1,000 or more in the same class: walking, riding | 86.8%, 95.9% | 84.5%, 95.4% |

Melbourne's sentence turns on the seed. `bake20`'s code lowers the centre's scale by 3% (2.6345 → 2.5546 on seed 1,
the joins measured alone in round nine 2.4%), and the figure of walks a person falls on the rounding line: 1.469 writes
1.5 and 1.448 writes 1.4. Without the joins, round eight's eight seeds on the fourth network (the scale 2.598 to 2.693)
and `bake18`'s two (1.509 and 1.482) all write 1.5.

Lost walks a weekday, `bake18` → `bake20` (the report's `components[].load.lost`; walk.centre's two parts, 0 in both, left
out):

| | Melbourne | Sydney |
|---|---|---|
| walk.school | 2,459 → 1,660 | 6,751 → 5,247 |
| walk.errands | 3,102 → 1,272 | 7,290 → 3,813 |
| walk.recreation | 958 → 186 | 3,267 → 1,984 |
| walk.work | 164 → 32 | 804 → 614 |
| walk.rail | 0 → 0 | 0 → 0 |
| walk.tram | 7,260 → 0 | 0 → 0 |
| walk.bus | 800 → 57 | 133 → 63 |
| walk.lunch | 2,113 → 711 | 2,858 → 939 |
| walk.amenity | 2 → 8 | 7 → 11 |
| walk.visitors | 219 → 219 | 0 → 0 |
| riding's three | 77 → 77 | 144 → 144 |

**Stop by stop** (`d20/doors/stops28.py`; the notes folder's `model-M-stops-lost-city5.json`): the three stops
components laid again as the model lays them, each stop's walks sent less those laid, without the rule (equal to
`bake18`'s report) and with it. Under the rule each stop loses at most what it lost in `bake18`, so the list asked for,
stops losing 500 a day more, is empty. What is left: walk.rail and walk.tram keep every walk in both cities; walk.bus
loses 63 a weekday in Sydney at four stops (St Ives Showground's two on Mona Vale Road, 23 and 22; Peter Brock Drive at
Auto Place, 10 and 8, by Eastern Creek's raceway) and 57 in Melbourne at two (Werribee Zoo and Werribee Park Mansion on
Main Drive, 29 each), each as in `bake18`. What the rule gains: RMIT University's tram stop on Swanston Street, 7,260 a
weekday lost in `bake18`, loses none; Tallawong's Boundary Road stop (36), Taren Point Public School's (14) and two on
Peter Brock Drive (10 each) in Sydney, and twelve bus stops in Melbourne (Mitcham Road at Whitehorse Road 97, Tarneit
P-9 College 96, Milton Court 92, two on Keynes Circuit 88 and 86, and seven more of 68 to 14), lose none.

### The observed sites' measure (mend 3's ask; no rule changed)

Each site whose links are all written observed, read back as the page reads it (its links' bytes in their classes),
against its counted hours of twenty or more on each kind of day; the worst hour's departure |page − count| / count, and
how many sites each of two rules would write tied. From `bake20-city5`'s reports, seed 1 (the report's
`week.observedSites`; every site by name, each bake and seed, in the notes folder's
`model-M-observed-sites-city5.json`):

| | Melbourne walking | Melbourne riding | Sydney walking |
|---|---|---|---|
| Sites written observed (with an hour tested) | 169 (168) | 36 (33) | 114 (114) |
| The worst tested hour: median, nine in ten, the most | 0.0175, 0.2066, 0.4715 | 0.0124, 0.1207, 0.2909 | 0.0090, 0.0187, 0.0251 |
| Would be tied: every tested hour within 25% | 7 | 1 | 0 |
| Would be tied: nine in ten within 25% on each day counted, none beyond 40% | 1 | 0 | 0 |

Melbourne's seven under the first rule: RMIT Building 14 (the most, a weekday hour 47% off, and the one under the second
rule), the Edge's marina path (right), Elizabeth Street's path, William Street's crossing, Swanston Street's south
crossing, Grattan and Swanston Streets (west) and Melbourne Central at Elizabeth Street (east); riding's one, Swanston
Street's road (bottom). Sydney writes its riding links estimated or tied. `bake18` and both bakes' second seeds tie the
same sites in every column, the medians within 0.002. Melbourne's riding sites written observed are 36 against
`bake18`'s 37: the Victoria Harbour promenade's riding count now stands on the shared path and the path it repeats
(7cba9c7), and the path, a merged twin, is not written observed, so the measure leaves the site out; it counted every
hour under twenty, so the measure's figures stand.

### Times

The bakes ran two at a time until 19:19 and beside other sessions' work throughout (a load average of 9 to 68 at their
starts and ends), and `bake20`'s model folder was cloned from `bake19`'s with its caches, so none of these is a bake's
cost. `bake18-city5`: Melbourne 3,917 s and 3,558 s (seeds 1 and 2), Sydney 2,054 s and 2,048 s. `bake19-city5`:
Melbourne 4,358 s. `bake20-city5`: Melbourne 3,026 s and 2,654 s, Sydney 1,176 s and 1,666 s.

### The screen line, for a look blind to the model

Held, as the orchestrator asked. The notes folder holds `model-M-screen-line-city5.json`: each walking count whose links
the line would change on the fifth network (24 in Melbourne, 17 in Sydney; round nine's 23 and 15 were on the fourth),
with the source's record of the site (name, side, what it counts; Transport for NSW's counters by their name in
`counts.json`), its point, and the links it takes now and the links the line would take, each with its key, kind,
length and distance from the point, without volumes. The two under a fiftieth (Boyd Park, St James Road) are marked; the
fiftieth keeps them out of the scale until the orchestrator decides.

### For the orchestrator

1. **The bake.** `bake20-city5` holds the mends, the joins as they stand and the twins by kind, proved on two seeds in
   each city; whether R draws its sheets from it is the orchestrator's. `bake18-city5` stays as written beside it, with
   the joins off.
2. **Melbourne's sentence on two seeds.** With the joins, seed 1 writes 1.5 walks a person and seed 2 writes 1.4 (1.469
   and 1.448). Which figure stands, or whether the sentence rounds coarser, is the orchestrator's.
3. **Which rule ties a site written observed.** Every tested hour within 25% would tie seven of Melbourne's walking sites
   and one riding site; nine in ten within 25% and none beyond 40% would tie one, RMIT Building 14. Sydney's sites stay
   observed under both.
4. **For N.** Central Station's nearest entrance (-33.88350, 151.20694), 111 m from the stop, lies on a piece of five
   nodes and 43 m of links; the rule leaves it, and the walks it carried now leave from the entrance at the Devonshire
   Street end. The large pieces a metre or a few from the main one (Chullora, Fishermans Bend, Denham Court, Macquarie
   Links) are in N's hands with the table below. The far step's twenty heaviest cells under `doors-4` are in the notes
   folder (`model-M-far-cells-city5-doors4.json`) beside `doors-3`'s.
5. **The screen line** is held, as above, until the orchestrator decides; the fiftieth keeps Boyd Park and St James Road
   out of the scale meanwhile.

### The pieces off the main one, on N's fifth network

Every piece of the walking graph off the main one (strongly joined, as `Graph.pieces` finds them) that holds a marked
node (e a station entrance, s a stop, w a wharf), a weight over 50 (residents + jobs + 30 x shops and food places, round
nine's) or 5 km of links, by its length of walking links (each once). Cells and weight: those whose nearest walking node
within 600 m lies on the piece. Main: the least distance from a node of the piece to a node of the main piece. Stops:
those whose marked nodes, as a stop joins them without the rule (a station within 400 m, a tram or bus stop within 40
m), lie on the piece, alightings and boardings a day. Names come from the suburbs in nearby stops' names or, marked "by
position", from the coordinates alone. The column R2 says which side of the line each piece falls: a place of its own
(25 km or more, or a wharf with the main piece beyond 150 m of every node) or a fragment. `d20/doors/pieces22.py` to
`pieces25.py`; the notes folder's `model-M-pieces-city5.json` holds every row.

**The line.** No length separates Cockatoo Island from the fragments: at 8.2 km it lies among unjoined estates and
grounds, Denham Court (9.7 km, 18 m off) and Macquarie Links (17.3 km, 235 m off) above it, Chullora (7.0 km, 1 m off)
below it, Fishermans Bend in Melbourne (9.1 km, 1 m off). The breaks in length lie between 18.7 and 32.1 km in Sydney
and between 20.6 and 392.5 km in Melbourne; the line at 25 km falls in both. What sets Cockatoo Island apart is its
wharf with the main piece beyond the near reach.

**Each side.** Places of their own, thirteen in Sydney and two in Melbourne: by length the Bellarine, Pittwater's
western shore, the tracks by Grose Vale and Yarramundi, Ku-ring-gai Chase by Akuna Bay, the tracks south of Katoomba and
Nattai's; by a wharf beyond the near reach Scotland, Cockatoo and Shark Islands, Fort Denison, Great Mackerel Beach,
Currawong Beach, The Basin, a wharf on Pittwater's western shore and Portarlington's pier (unjoined from the Bellarine).
Fragments: every other piece, among them Bayview's marina jetty (a wharf 34 m off) and the shared path on Johnstons Bay
(101 m off), whose ferries' walkers go ashore onto the main piece, Showgrounds Station's three entrance stubs, RMIT's
stop, Olympic Boulevard, Caulfield Park, and the large unjoined pieces a metre or a few from the main one (Chullora,
Fishermans Bend, Denham Court, Macquarie Links), which are the network's to join. Herring Island, 54 m off by the punt,
falls with the fragments: its one cell, of weight 2, joins the bank, a cost the orchestrator accepted.

#### Melbourne (722 pieces; network 1487f81dfe)

| length (m) | nodes | main (m) | cells | weight | e | s | w | R2 | what it is | lat, lon | stops on it (a day) |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| 392,508 | 5829 | 14,571 | 4217 | 9,682 |  | 40 |  | place | the Bellarine: Portarlington, Indented Head, St Leonards | -38.13148, 144.66947 | Wrathall Reserve/The Esplanade (bus, 13); Tower Rd/Portarlington Rd (bus, 13); Sunset Bvd/The Esplanade (bus, 13) |
| **25 km** | | | | | | | | | **the line: above, places by length; below, fragments but for a piece with a wharf beyond 150 m of the main piece** | | |
| 20,581 | 128 | 2,185 | 1 | 30 |  |  |  | fragment | the Western Treatment Plant, Werribee (by position) | -37.99769, 144.62741 |  |
| 11,490 | 50 | 40 | 75 | 28 |  |  |  | fragment |  | -37.99307, 145.39903 |  |
| 11,324 | 80 | 14 | 2 | 4 |  |  |  | fragment |  | -37.77351, 145.07428 |  |
| 9,106 | 176 | 1 | 22 | 968 |  |  |  | fragment | Fishermans Bend, Lorimer Street | -37.81382, 144.92746 |  |
| 7,786 | 53 | 12 | 0 | 0 |  |  |  | fragment |  | -38.16911, 145.21549 |  |
| 7,765 | 210 | 29 | 23 | 354 |  | 2 |  | fragment | Tudor Village, Lilydale | -37.75294, 145.37082 | Tudor Village/Maroondah Hwy (bus, 35); Tudor Village/Maroondah Hwy (bus, 20) |
| 7,710 | 169 | 27 | 14 | 433 |  |  |  | fragment |  | -37.85055, 144.88519 |  |
| 7,255 | 220 | 120 | 48 | 2,520 |  | 1 |  | fragment | by the South Gippsland Highway, Lyndhurst | -38.02271, 145.2384 | Waterview Cl/South Gippsland Hwy (bus, 24); Pound Rd/South Gippsland Hwy (bus, 24); South Link/South Gippsland Hwy (bus, 24) |
| 6,858 | 65 | 27 | 238 | 35 |  |  |  | fragment |  | -38.06149, 145.23157 |  |
| 6,466 | 133 | 35 | 53 | 1,135 |  |  |  | fragment |  | -38.01371, 145.2346 | Hallam Valley Rd/South Gippsland Hwy (bus, 24); Greens Rd/South Gippsland Hwy (bus, 24); 105 South Gippsland Hwy (bus, 24) |
| 5,960 | 68 | 251 | 151 | 86 |  |  |  | fragment |  | -37.68116, 144.83806 |  |
| 5,451 | 104 | 17 | 10 | 673 |  |  |  | fragment |  | -37.85621, 144.81241 |  |
| 5,442 | 55 | 47 | 0 | 0 |  |  |  | fragment |  | -38.17003, 145.22619 |  |
| 5,088 | 161 | 17 | 5 | 289 |  |  |  | fragment |  | -37.95022, 145.17912 |  |
| 4,870 | 73 | 16 | 13 | 1,217 |  |  |  | fragment |  | -37.67785, 144.94825 |  |
| 4,346 | 48 | 12 | 27 | 69 |  |  |  | fragment |  | -37.83532, 145.22353 |  |
| 4,214 | 189 | 28 | 71 | 1,869 |  |  |  | fragment |  | -37.66956, 144.84599 |  |
| 4,037 | 89 | 26 | 33 | 282 |  |  |  | fragment |  | -37.78645, 144.74469 |  |
| 3,646 | 20 | 110 | 13 | 278 |  |  |  | fragment |  | -37.77302, 144.78114 |  |
| 3,612 | 16 | 53 | 35 | 522 |  |  |  | fragment |  | -37.82839, 144.75261 |  |
| 3,463 | 32 | 31 | 106 | 208 |  | 1 |  | fragment |  | -38.14413, 145.30472 | Devon Rd/South Gippsland Hwy (bus, 3) |
| 3,137 | 17 | 8 | 40 | 170 |  |  |  | fragment |  | -37.73745, 145.21171 |  |
| 2,984 | 59 | 59 | 10 | 334 |  |  |  | fragment |  | -38.03246, 145.24554 |  |
| 2,908 | 50 | 16 | 33 | 492 |  |  |  | fragment |  | -37.88913, 144.69319 |  |
| 2,870 | 12 | 14 | 18 | 78 |  | 1 |  | fragment |  | -37.77996, 144.78208 |  |
| 2,621 | 106 | 82 | 46 | 328 |  |  |  | fragment |  | -37.67452, 144.84736 |  |
| 2,465 | 137 | 14 | 37 | 865 |  |  |  | fragment |  | -37.66751, 144.85082 |  |
| 2,415 | 59 | 13 | 16 | 255 |  | 1 |  | fragment |  | -37.73245, 144.66457 | Elizabeth St/Westcott Pde (bus, 19) |
| 2,385 | 8 | 185 | 5 | 171 |  |  |  | fragment |  | -37.62429, 144.94638 | La Mirage Convention Centre/210 Sydney Rd (bus, 30); La Mirage Convention Centre/210 Sydney Rd (bus, 29) |
| 2,328 | 41 | 65 | 5 | 292 |  |  |  | fragment |  | -37.65691, 144.9509 |  |
| 2,255 | 10 | 29 | 9 | 609 |  |  |  | fragment |  | -37.61217, 144.94391 |  |
| 2,062 | 83 | 14 | 2 | 84 |  |  |  | fragment |  | -38.05817, 145.38836 |  |
| 2,004 | 14 | 37 | 10 | 563 |  |  |  | fragment |  | -38.02958, 145.2109 |  |
| 1,971 | 24 | 476 | 58 | 118 |  |  |  | fragment |  | -38.0654, 145.19739 |  |
| 1,880 | 21 | 16 | 12 | 144 |  |  |  | fragment |  | -37.90041, 145.34831 |  |
| 1,871 | 44 | 15 | 5 | 433 |  |  |  | fragment |  | -37.70305, 144.85605 |  |
| 1,861 | 47 | 33 | 13 | 554 |  |  |  | fragment |  | -38.00604, 145.21626 |  |
| 1,852 | 21 | 14,556 | 0 | 0 |  | 2 | **1** | place | Portarlington's pier and the streets beside it | -38.11152, 144.65288 |  |
| 1,825 | 73 | 10 | 4 | 164 |  |  |  | fragment |  | -38.12173, 145.19467 |  |
| 1,810 | 8 | 7 | 12 | 931 |  |  |  | fragment |  | -37.75183, 144.79637 |  |
| 1,683 | 40 | 1 | 6 | 334 |  |  |  | fragment |  | -37.67034, 144.85253 |  |
| 1,675 | 17 | 15 | 5 | 105 |  |  |  | fragment |  | -38.14658, 145.17755 |  |
| 1,645 | 20 | 134 | 1 | 61 |  |  |  | fragment |  | -37.99638, 145.10091 |  |
| 1,605 | 4 | 15 | 4 | 136 |  |  |  | fragment |  | -38.00368, 145.28222 |  |
| 1,596 | 39 | 13 | 6 | 401 |  |  |  | fragment |  | -37.77035, 145.30279 |  |
| 1,587 | 79 | 45 | 11 | 109 |  |  |  | fragment |  | -37.79336, 144.74607 |  |
| 1,522 | 6 | 109 | 37 | 61 |  |  |  | fragment |  | -37.69672, 144.83055 |  |
| 1,506 | 6 | 77 | 5 | 39 | 1 |  |  | fragment |  | -37.84926, 144.88207 |  |
| 1,484 | 15 | 84 | 6 | 569 |  |  |  | fragment |  | -37.98929, 145.15281 |  |
| 1,467 | 6 | 8 | 9 | 59 |  |  |  | fragment |  | -37.77256, 145.19216 |  |
| 1,444 | 7 | 10 | 3 | 199 |  |  |  | fragment |  | -37.84303, 144.8165 |  |
| 1,418 | 8 | 289 | 67 | 84 |  |  |  | fragment |  | -38.0091, 145.36485 |  |
| 1,412 | 21 | 157 | 22 | 152 |  |  |  | fragment |  | -37.62142, 144.94577 |  |
| 1,401 | 6 | 539 | 99 | 50 |  |  |  | fragment |  | -37.68538, 144.6908 |  |
| 1,374 | 9 | 632 | 160 | 54 |  |  |  | fragment |  | -37.61365, 144.84851 |  |
| 1,368 | 17 | 83 | 29 | 139 |  |  |  | fragment |  | -38.02198, 145.35073 |  |
| 1,286 | 15 | 12 | 3 | 53 |  |  |  | fragment |  | -37.93038, 145.08551 |  |
| 1,275 | 4 | 24 | 15 | 60 |  |  |  | fragment |  | -38.05165, 145.24407 |  |
| 1,260 | 26 | 218 | 36 | 75 |  |  |  | fragment |  | -37.73889, 144.68026 |  |
| 1,209 | 8 | 36 | 2 | 167 |  | 1 |  | fragment |  | -37.94493, 145.17038 | Jewish Cemetery/Princes Hwy (bus, 30) |
| 1,206 | 31 | 7 | 8 | 111 |  |  |  | fragment |  | -37.89793, 145.32896 |  |
| 1,188 | 10 | 48 | 19 | 229 |  |  |  | fragment |  | -37.92682, 144.63135 |  |
| 1,176 | 6 | 33 | 5 | 211 |  |  |  | fragment |  | -38.02824, 145.21115 |  |
| 1,156 | 43 | 14 | 8 | 412 |  |  |  | fragment |  | -38.03613, 145.23446 |  |
| 1,145 | 6 | 124 | 8 | 283 |  |  |  | fragment |  | -38.01258, 145.21746 |  |
| 1,129 | 94 | 19 | 3 | 79 |  |  |  | fragment |  | -37.66961, 144.95652 |  |
| 1,060 | 32 | 40 | 14 | 485 |  |  |  | fragment |  | -38.00679, 145.21869 | Dana Ct/Frankston-Dandenong Rd (bus, 53); Johnston Ct/Frankston-Dandenong Rd (bus, 52) |
| 1,038 | 4 | 144 | 4 | 54 |  |  |  | fragment |  | -38.13305, 145.18239 |  |
| 1,007 | 22 | 109 | 12 | 77 |  |  |  | fragment |  | -37.78283, 144.7438 |  |
| 996 | 4 | 97 | 8 | 174 |  |  |  | fragment |  | -38.0126, 145.21269 | Greens Rd/Frankston-Dandenong Rd (bus, 53) |
| 975 | 21 | 14 | 2 | 259 |  |  |  | fragment |  | -37.83204, 145.28542 |  |
| 966 | 26 | 11 | 5 | 286 |  |  |  | fragment |  | -37.72178, 145.02931 |  |
| 965 | 8 | 16 | 12 | 71 |  |  |  | fragment |  | -37.8028, 145.2089 |  |
| 962 | 8 | 73 | 11 | 229 |  |  |  | fragment |  | -38.07306, 145.38972 |  |
| 923 | 42 | 19 | 5 | 351 |  |  |  | fragment |  | -37.64645, 144.93702 |  |
| 920 | 4 | 15 | 3 | 93 |  |  |  | fragment |  | -37.87549, 145.15708 |  |
| 902 | 11 | 10 | 2 | 236 |  | 1 |  | fragment |  | -37.9516, 145.17741 | Ardgower Rd/Princes Hwy (bus, 30) |
| 899 | 7 | 44 | 16 | 253 |  |  |  | fragment |  | -38.07, 145.38716 |  |
| 899 | 23 | 27 | 2 | 86 |  |  |  | fragment |  | -37.64735, 145.06248 |  |
| 891 | 32 | 10 | 3 | 526 |  |  |  | fragment |  | -37.65317, 145.02412 |  |
| 885 | 28 | 41 | 8 | 276 |  |  |  | fragment |  | -38.03178, 145.24388 |  |
| 880 | 12 | 11 | 3 | 72 |  |  |  | fragment |  | -37.9029, 145.19732 |  |
| 877 | 4 | 133 | 4 | 114 |  |  |  | fragment |  | -37.93871, 145.23215 |  |
| 867 | 4 | 51 | 2 | 201 |  |  |  | fragment |  | -37.85069, 144.87958 |  |
| 864 | 17 | 54 | 1 | 2 |  |  | **1** | fragment | Herring Island | -37.83321, 145.00303 |  |
| 852 | 9 | 30 | 3 | 154 |  | 1 |  | fragment |  | -37.96619, 145.0752 | Tanti St/Warrigal Rd (bus, 65) |
| 799 | 14 | 37 | 6 | 346 |  |  |  | fragment |  | -38.00007, 145.21952 |  |
| 788 | 30 | 280 | 8 | 52 |  |  |  | fragment |  | -37.78756, 144.74314 |  |
| 786 | 10 | 20 | 2 | 1,195 |  |  |  | fragment |  | -37.81145, 145.22977 |  |
| 783 | 5 | 613 | 73 | 50 |  |  |  | fragment |  | -38.0666, 145.20311 |  |
| 726 | 5 | 72 | 16 | 101 |  |  |  | fragment |  | -37.89224, 144.68615 |  |
| 708 | 8 | 565 | 76 | 156 |  |  |  | fragment |  | -37.71346, 145.38774 |  |
| 706 | 9 | 65 | 5 | 367 |  |  |  | fragment |  | -37.77434, 145.17708 |  |
| 704 | 41 | 194 | 4 | 81 |  |  |  | fragment |  | -38.02347, 145.24257 |  |
| 692 | 2 | 58 | 5 | 229 |  |  |  | fragment |  | -38.0094, 145.21851 |  |
| 663 | 6 | 332 | 50 | 299 |  |  |  | fragment |  | -38.09715, 145.23705 |  |
| 656 | 4 | 30 | 3 | 52 |  |  |  | fragment |  | -37.92176, 145.08462 |  |
| 654 | 10 | 11 | 3 | 3,063 |  |  |  | fragment |  | -37.78375, 145.12718 |  |
| 649 | 20 | 278 | 7 | 159 |  |  |  | fragment |  | -37.62203, 144.94881 |  |
| 620 | 3 | 18 | 1 | 89 |  |  |  | fragment |  | -38.09541, 145.1643 |  |
| 619 | 6 | 44 | 2 | 162 |  |  |  | fragment |  | -38.01125, 145.21765 |  |
| 618 | 16 | 77 | 4 | 67 |  |  |  | fragment |  | -38.05415, 145.33363 |  |
| 617 | 8 | 719 | 54 | 40 |  | 1 |  | fragment |  | -38.14521, 145.31163 | Rawlins Rd/South Gippsland Hwy (bus, 3); Rawlins Rd/South Gippsland Hwy (bus, 1) |
| 617 | 15 | 10 | 4 | 89 |  |  |  | fragment |  | -37.69193, 144.79201 |  |
| 608 | 25 | 5 | 2 | 320 |  |  |  | fragment |  | -37.9027, 145.23392 |  |
| 605 | 3 | 43 | 3 | 202 |  |  |  | fragment |  | -38.03174, 145.21068 |  |
| 602 | 6 | 174 | 2 | 119 |  |  |  | fragment |  | -37.80361, 144.8046 |  |
| 600 | 2 | 13 | 3 | 190 |  |  |  | fragment |  | -37.79143, 145.19853 |  |
| 597 | 39 | 23 | 2 | 85 |  |  |  | fragment |  | -37.79489, 145.022 |  |
| 596 | 23 | 56 | 4 | 374 |  |  |  | fragment |  | -37.95606, 145.06837 |  |
| 585 | 22 | 22 | 8 | 127 |  |  |  | fragment |  | -37.68943, 144.84705 |  |
| 582 | 19 | 68 | 2 | 30 |  | 1 |  | fragment |  | -37.7523, 145.36915 |  |
| 578 | 21 | 61 | 6 | 364 |  |  |  | fragment |  | -37.92979, 145.22259 |  |
| 572 | 52 | 31 | 6 | 137 |  |  |  | fragment |  | -37.6914, 144.86943 |  |
| 569 | 22 | 18 | 3 | 48 |  | 2 |  | fragment |  | -38.01305, 145.33493 | Sittella Dr/Whistler Dr (bus, 17); Sittella Dr/Whistler Dr (bus, 17) |
| 566 | 2 | 108 | 5 | 133 |  |  |  | fragment |  | -37.94295, 145.07817 |  |
| 564 | 8 | 20 | 5 | 16 |  | 1 |  | fragment |  | -38.15971, 145.10358 | Bembridge Ave/Nepean Hwy (bus, 64) |
| 558 | 15 | 266 | 16 | 125 |  | 1 |  | fragment |  | -37.81751, 144.90854 |  |
| 556 | 15 | 11 | 5 | 130 |  |  |  | fragment |  | -38.15305, 145.19221 |  |
| 549 | 6 | 526 | 35 | 66 |  |  |  | fragment |  | -38.14759, 145.3131 |  |
| 540 | 14 | 196 | 8 | 362 |  |  |  | fragment |  | -37.6515, 144.937 |  |
| 532 | 23 | 15 | 4 | 86 |  |  |  | fragment |  | -38.04046, 145.32181 |  |
| 524 | 16 | 14 | 2 | 70 |  |  |  | fragment |  | -37.87509, 144.77026 |  |
| 523 | 16 | 13 | 3 | 126 |  |  |  | fragment |  | -37.87529, 144.77251 |  |
| 514 | 6 | 151 | 32 | 117 |  |  |  | fragment |  | -38.08316, 145.18111 |  |
| 497 | 5 | 20 | 5 | 211 |  |  |  | fragment |  | -38.03238, 145.23858 |  |
| 479 | 7 | 39 | 3 | 234 |  | 1 |  | fragment |  | -37.90816, 145.2365 | Kingsley Cl/Stud Rd (bus, 62) |
| 475 | 13 | 36 | 4 | 95 |  |  |  | fragment |  | -37.85488, 145.22935 |  |
| 468 | 4 | 27 | 4 | 754 |  |  |  | fragment |  | -37.59707, 145.10992 |  |
| 450 | 6 | 416 | 40 | 53 |  |  |  | fragment |  | -37.68559, 144.84503 |  |
| 440 | 5 | 23 | 2 | 111 |  |  |  | fragment |  | -38.04407, 145.26214 |  |
| 435 | 2 | 21 | 10 | 102 |  |  |  | fragment |  | -37.72989, 144.66002 |  |
| 434 | 4 | 65 | 3 | 61 |  |  |  | fragment |  | -37.95704, 145.1606 |  |
| 426 | 2 | 13 | 1 | 65 |  |  |  | fragment |  | -37.74947, 145.04598 |  |
| 423 | 18 | 17 | 2 | 99 |  |  |  | fragment |  | -37.90078, 145.17769 |  |
| 422 | 66 | 15 | 1 | 335 |  |  |  | fragment |  | -37.61719, 144.92276 |  |
| 421 | 14 | 17 | 2 | 185 |  |  |  | fragment |  | -37.90318, 145.23312 |  |
| 414 | 2 | 32 | 3 | 586 |  |  |  | fragment |  | -37.87442, 144.71694 |  |
| 413 | 4 | 52 | 9 | 133 |  |  |  | fragment |  | -38.04222, 145.20785 |  |
| 412 | 2 | 113 | 5 | 131 |  |  |  | fragment |  | -37.82545, 144.91431 |  |
| 408 | 5 | 17 | 3 | 337 |  |  |  | fragment |  | -37.92986, 145.13856 |  |
| 408 | 9 | 22 | 3 | 930 |  |  |  | fragment |  | -38.08778, 145.28023 |  |
| 408 | 2 | 48 | 2 | 97 |  |  |  | fragment |  | -37.74579, 144.94957 |  |
| 407 | 4 | 20 | 3 | 112 |  |  |  | fragment |  | -37.79293, 144.83495 |  |
| 402 | 6 | 23 | 7 | 375 |  |  |  | fragment |  | -38.00138, 145.21879 |  |
| 398 | 2 | 87 | 9 | 107 |  |  |  | fragment |  | -37.66221, 145.12647 |  |
| 397 | 4 | 23 | 11 | 16 |  | 1 |  | fragment |  | -38.1328, 145.29634 | Craig Rd/South Gippsland Hwy (bus, 1) |
| 396 | 2 | 30 | 3 | 162 |  |  |  | fragment |  | -37.94291, 145.14273 |  |
| 390 | 13 | 10 | 4 | 273 |  |  |  | fragment |  | -37.78801, 144.90518 |  |
| 389 | 2 | 45 | 4 | 308 |  |  |  | fragment |  | -37.90952, 145.23572 |  |
| 388 | 2 | 46 | 7 | 62 |  |  |  | fragment |  | -38.07318, 145.2634 |  |
| 382 | 15 | 23 | 3 | 102 |  |  |  | fragment |  | -37.76271, 144.75488 |  |
| 380 | 4 | 3 | 4 | 99 |  |  |  | fragment |  | -37.80296, 145.29533 |  |
| 379 | 4 | 147 | 7 | 827 |  |  |  | fragment |  | -37.91212, 145.15539 |  |
| 377 | 2 | 69 | 6 | 114 |  |  |  | fragment |  | -37.96424, 145.30788 |  |
| 377 | 4 | 10 | 3 | 90 |  |  |  | fragment |  | -37.79434, 144.80928 |  |
| 374 | 11 | 71 | 6 | 247 |  |  |  | fragment |  | -38.01241, 145.16147 |  |
| 372 | 2 | 248 | 68 | 55 |  |  |  | fragment |  | -37.72476, 145.30849 |  |
| 370 | 17 | 15 | 1 | 77 |  |  |  | fragment |  | -37.83588, 144.96577 |  |
| 370 | 4 | 210 | 2 | 209 |  |  |  | fragment |  | -37.62627, 144.94766 |  |
| 369 | 17 | 24 | 2 | 86 |  |  |  | fragment |  | -37.79686, 144.79929 |  |
| 368 | 9 | 31 | 1 | 224 |  |  |  | fragment |  | -38.07427, 145.30778 |  |
| 364 | 17 | 26 | 2 | 90 |  |  |  | fragment |  | -37.79702, 144.80132 |  |
| 362 | 2 | 188 | 5 | 120 |  |  |  | fragment |  | -37.66512, 144.74879 |  |
| 362 | 6 | 14 | 1 | 0 |  | 1 |  | fragment |  | -37.80277, 144.92568 | Freight Terminal/Dynon Rd (bus, 55) |
| 359 | 2 | 14 | 9 | 63 |  |  |  | fragment |  | -37.77049, 145.22141 |  |
| 356 | 10 | 30 | 3 | 182 |  |  |  | fragment |  | -37.85442, 144.8853 |  |
| 349 | 4 | 206 | 1 | 99 |  |  |  | fragment |  | -37.79423, 144.784 |  |
| 346 | 8 | 7 | 2 | 2,460 |  |  |  | fragment |  | -37.73911, 145.02925 |  |
| 341 | 7 | 19 | 1 | 75 |  |  |  | fragment |  | -37.82005, 145.15515 |  |
| 339 | 13 | 5 | 1 | 41 |  | 1 |  | fragment |  | -37.87646, 145.18436 | Mimosa St/High Street Rd (bus, 46) |
| 339 | 5 | 36 | 1 | 80 |  |  |  | fragment |  | -37.96791, 145.15898 |  |
| 333 | 7 | 8 | 2 | 937 |  |  |  | fragment |  | -37.90192, 145.24505 |  |
| 331 | 10 | 16 | 1 | 57 |  |  |  | fragment |  | -37.82818, 145.02154 |  |
| 326 | 2 | 12 | 3 | 130 |  |  |  | fragment |  | -38.09119, 145.16004 |  |
| 326 | 4 | 12 | 7 | 559 |  |  |  | fragment |  | -38.09115, 145.1609 |  |
| 324 | 2 | 52 | 2 | 540 |  |  |  | fragment |  | -37.92012, 145.06476 |  |
| 320 | 15 | 28 | 3 | 79 |  |  |  | fragment |  | -38.10939, 145.29487 |  |
| 316 | 4 | 90 | 7 | 321 |  |  |  | fragment |  | -37.8189, 145.3185 |  |
| 312 | 13 | 41 | 2 | 55 |  |  |  | fragment |  | -37.83678, 144.84521 |  |
| 312 | 8 | 33 | 5 | 56 |  | 1 |  | fragment |  | -38.00109, 145.22956 | South Gippsland Hwy/Princes Hwy (bus, 34) |
| 306 | 6 | 0 | 2 | 43 |  | 1 |  | fragment |  | -37.72643, 145.14683 | Mt Pleasant Rd/Main Rd (bus, 109) |
| 306 | 8 | 70 | 2 | 212 |  |  |  | fragment |  | -37.94452, 145.05728 |  |
| 302 | 12 | 11 | 2 | 61 |  |  |  | fragment |  | -37.80888, 144.93647 |  |
| 297 | 4 | 18 | 1 | 77 |  |  |  | fragment |  | -37.87839, 145.23385 |  |
| 295 | 11 | 49 | 1 | 1 | 1 |  |  | fragment |  | -37.63459, 144.8046 |  |
| 295 | 2 | 55 | 2 | 75 |  |  |  | fragment |  | -37.59286, 145.08479 |  |
| 293 | 5 | 71 | 3 | 126 |  |  |  | fragment |  | -37.94812, 145.18152 |  |
| 290 | 5 | 8 | 1 | 103 |  |  |  | fragment |  | -37.78073, 145.12321 |  |
| 290 | 4 | 12 | 1 | 52 |  |  |  | fragment |  | -37.89605, 144.74717 |  |
| 288 | 4 | 35 | 2 | 80 |  |  |  | fragment |  | -37.77521, 144.93801 |  |
| 288 | 2 | 31 | 3 | 51 |  |  |  | fragment |  | -38.14883, 145.13929 |  |
| 284 | 7 | 15 | 2 | 180 |  |  |  | fragment |  | -37.97416, 145.27453 |  |
| 282 | 11 | 40 | 2 | 663 |  |  |  | fragment |  | -37.69915, 144.77057 |  |
| 280 | 29 | 1 | 1 | 138 |  |  |  | fragment |  | -37.82806, 144.92191 |  |
| 279 | 21 | 31 | 2 | 186 |  |  |  | fragment |  | -37.9086, 145.23777 |  |
| 278 | 17 | 16 | 2 | 73 |  |  |  | fragment |  | -37.58643, 144.7001 |  |
| 277 | 8 | 42 | 5 | 69 |  |  |  | fragment |  | -37.7845, 145.3523 |  |
| 277 | 7 | 43 | 2 | 2,350 |  |  |  | fragment |  | -38.15345, 145.16662 |  |
| 276 | 5 | 62 | 2 | 55 |  |  |  | fragment |  | -37.93772, 145.24121 |  |
| 273 | 20 | 47 | 1 | 738 |  |  |  | fragment |  | -37.83576, 144.99518 |  |
| 268 | 16 | 50 | 3 | 296 |  |  |  | fragment |  | -37.97507, 145.2197 |  |
| 266 | 11 | 20 | 2 | 60 |  |  |  | fragment |  | -37.87395, 145.24481 |  |
| 265 | 3 | 24 | 1 | 271 |  |  |  | fragment |  | -37.74251, 145.03354 |  |
| 263 | 24 | 16 | 1 | 63 |  |  |  | fragment |  | -37.83752, 144.95578 |  |
| 262 | 8 | 67 | 3 | 58 |  |  |  | fragment |  | -37.68082, 144.91073 |  |
| 259 | 3 | 15 | 2 | 237 |  |  |  | fragment |  | -38.09911, 145.16932 |  |
| 257 | 3 | 50 | 2 | 112 |  |  |  | fragment |  | -38.04426, 145.34762 |  |
| 256 | 2 | 59 | 1 | 284 |  |  |  | fragment |  | -37.91114, 145.15416 |  |
| 253 | 20 | 10 | 2 | 331 |  |  |  | fragment |  | -37.80655, 144.94151 |  |
| 252 | 6 | 32 | 4 | 31 |  | 1 |  | fragment |  | -37.96793, 145.22429 | Judith St/Stud Rd (bus, 72) |
| 249 | 6 | 78 | 6 | 108 |  |  |  | fragment |  | -37.72316, 145.03884 |  |
| 248 | 4 | 84 | 4 | 399 | 1 |  |  | fragment |  | -37.9021, 145.19553 |  |
| 247 | 2 | 28 | 2 | 233 |  |  |  | fragment |  | -37.71724, 145.04479 |  |
| 247 | 12 | 44 | 1 | 12 | 3 |  |  | fragment |  | -37.99043, 145.20964 | Dandenong Station (rail, 12,614) |
| 246 | 6 | 23 | 2 | 62 |  |  |  | fragment |  | -38.01232, 145.13377 |  |
| 244 | 4 | 28 | 3 | 84 |  |  |  | fragment |  | -37.7573, 145.0249 |  |
| 243 | 2 | 26 | 2 | 73 |  |  |  | fragment |  | -37.80489, 145.27988 |  |
| 240 | 13 | 13 | 2 | 56 |  |  |  | fragment |  | -38.1512, 145.20321 |  |
| 240 | 2 | 1 | 1 | 162 |  |  |  | fragment |  | -37.69369, 144.87006 |  |
| 238 | 2 | 60 | 1 | 122 |  |  |  | fragment |  | -37.83361, 144.65154 |  |
| 236 | 2 | 32 | 3 | 205 |  |  |  | fragment |  | -37.85613, 145.03111 |  |
| 232 | 2 | 48 | 2 | 878 |  |  |  | fragment |  | -37.88349, 145.01763 |  |
| 230 | 8 | 35 | 1 | 77 |  |  |  | fragment |  | -37.92399, 145.08421 |  |
| 225 | 11 | 17 | 1 | 185 |  |  |  | fragment |  | -37.90749, 145.14066 |  |
| 224 | 2 | 45 | 3 | 395 |  |  |  | fragment |  | -37.70423, 145.07101 |  |
| 224 | 4 | 17 | 2 | 277 |  |  |  | fragment |  | -37.93845, 145.07679 |  |
| 220 | 2 | 42 | 2 | 69 |  |  |  | fragment |  | -38.01043, 145.21695 |  |
| 219 | 2 | 21 | 2 | 98 |  |  |  | fragment |  | -37.99204, 145.06819 |  |
| 218 | 10 | 36 | 2 | 748 |  |  |  | fragment |  | -37.78965, 145.02512 |  |
| 218 | 4 | 384 | 1 | 129 |  |  |  | fragment |  | -38.02281, 145.24115 |  |
| 216 | 4 | 19 | 3 | 104 |  |  |  | fragment |  | -37.94193, 145.14447 |  |
| 216 | 2 | 91 | 2 | 124 |  |  |  | fragment |  | -37.75361, 145.06957 |  |
| 215 | 2 | 81 | 2 | 181 |  |  |  | fragment |  | -37.88453, 144.74458 |  |
| 215 | 2 | 39 | 2 | 77 |  |  |  | fragment |  | -37.78003, 145.02185 |  |
| 214 | 2 | 33 | 1 | 259 |  |  |  | fragment |  | -38.03308, 145.26488 |  |
| 212 | 2 | 4 | 1 | 81 |  |  |  | fragment |  | -37.86466, 144.97746 |  |
| 206 | 2 | 28 | 1 | 146 |  |  |  | fragment |  | -37.90333, 145.16216 |  |
| 203 | 21 | 34 | 2 | 70 |  |  |  | fragment |  | -37.81785, 145.2259 |  |
| 202 | 13 | 15 | 3 | 211 |  |  |  | fragment |  | -38.0445, 145.24551 |  |
| 202 | 2 | 27 | 1 | 60 |  |  |  | fragment |  | -37.78638, 145.10671 |  |
| 201 | 2 | 110 | 4 | 95 |  |  |  | fragment |  | -37.86709, 144.75478 |  |
| 200 | 2 | 23 | 1 | 82 |  |  |  | fragment |  | -37.85056, 144.72451 |  |
| 197 | 24 | 27 | 1 | 431 |  |  |  | fragment |  | -37.81847, 144.96701 |  |
| 193 | 9 | 28 | 2 | 117 |  |  |  | fragment |  | -38.11953, 145.1583 |  |
| 193 | 4 | 2 | 1 | 66 |  |  |  | fragment |  | -37.67566, 144.9417 |  |
| 190 | 4 | 14 | 2 | 56 |  |  |  | fragment |  | -38.00444, 145.31252 |  |
| 188 | 8 | 34 | 3 | 288 |  |  |  | fragment |  | -37.65189, 145.01478 |  |
| 188 | 2 | 303 | 63 | 70 |  |  |  | fragment |  | -37.65005, 144.67843 |  |
| 188 | 2 | 13 | 1 | 115 |  |  |  | fragment |  | -37.95083, 145.22029 |  |
| 183 | 2 | 92 | 1 | 56 |  |  |  | fragment |  | -37.99186, 145.0675 |  |
| 182 | 2 | 87 | 3 | 239 |  |  |  | fragment |  | -37.75812, 144.81913 |  |
| 182 | 3 | 118 | 8 | 323 |  |  |  | fragment |  | -37.66179, 144.9535 |  |
| 179 | 4 | 105 | 6 | 81 |  |  |  | fragment |  | -37.91091, 145.25998 |  |
| 178 | 11 | 14 | 1 | 56 |  |  |  | fragment |  | -37.84616, 144.95687 |  |
| 177 | 3 | 43 | 1 | 154 |  |  |  | fragment |  | -37.82015, 145.15642 |  |
| 176 | 2 | 11 | 1 | 120 |  |  |  | fragment |  | -37.82519, 144.95917 |  |
| 174 | 6 | 6 | 3 | 119 |  |  |  | fragment |  | -37.84081, 145.01823 |  |
| 174 | 2 | 9 | 2 | 147 |  |  |  | fragment |  | -37.99807, 145.22117 |  |
| 172 | 2 | 41 | 2 | 61 |  |  |  | fragment |  | -37.71682, 144.84803 |  |
| 171 | 7 | 28 | 1 | 1,169 |  |  |  | fragment |  | -37.66623, 145.06169 |  |
| 170 | 4 | 67 | 3 | 898 |  |  |  | fragment |  | -37.84931, 144.70454 |  |
| 168 | 10 | 23 | 3 | 309 |  |  |  | fragment |  | -37.98745, 145.11406 |  |
| 168 | 2 | 49 | 2 | 84 |  |  |  | fragment |  | -37.8718, 145.15134 |  |
| 167 | 2 | 5 | 2 | 94 |  |  |  | fragment |  | -38.05252, 145.25731 |  |
| 166 | 6 | 328 | 19 | 133 |  |  |  | fragment |  | -37.75673, 145.23815 |  |
| 165 | 3 | 66 | 4 | 350 |  |  |  | fragment |  | -37.90378, 145.13487 |  |
| 162 | 19 | 132 | 2 | 157 |  |  |  | fragment |  | -37.9088, 145.23995 |  |
| 162 | 4 | 120 | 2 | 55 |  |  |  | fragment |  | -37.66464, 144.85504 |  |
| 161 | 2 | 32 | 2 | 205 |  |  |  | fragment |  | -37.73299, 144.96379 |  |
| 160 | 10 | 11 | 2 | 54 |  |  |  | fragment |  | -37.80033, 145.17351 |  |
| 160 | 2 | 40 | 1 | 118 |  |  |  | fragment |  | -37.72395, 145.05715 |  |
| 160 | 6 | 22 | 1 | 1,412 |  |  |  | fragment |  | -37.81279, 145.01033 |  |
| 159 | 3 | 15 | 0 | 0 |  | 1 |  | fragment |  | -37.86194, 144.98516 | Argyle St/St Kilda Rd (stop 33) (tram, 664) |
| 159 | 2 | 23 | 2 | 115 |  |  |  | fragment |  | -37.79629, 144.82953 |  |
| 158 | 15 | 15 | 1 | 1,506 | 1 |  |  | fragment |  | -37.81923, 145.12164 | Box Hill Station (rail, 17,232) |
| 156 | 10 | 41 | 2 | 58 |  |  |  | fragment |  | -37.83096, 145.27142 |  |
| 155 | 4 | 39 | 2 | 60 |  |  |  | fragment |  | -37.64691, 145.06443 |  |
| 155 | 2 | 44 | 1 | 70 |  |  |  | fragment |  | -37.98392, 145.21681 |  |
| 154 | 3 | 95 | 3 | 128 |  |  |  | fragment |  | -37.94913, 145.14078 |  |
| 150 | 2 | 298 | 24 | 67 |  |  |  | fragment |  | -37.74075, 145.31607 |  |
| 147 | 2 | 177 | 2 | 61 |  |  |  | fragment |  | -37.93838, 145.23239 |  |
| 146 | 2 | 51 | 2 | 124 |  |  |  | fragment |  | -37.87626, 144.71911 |  |
| 145 | 9 | 23 | 1 | 176 |  |  |  | fragment |  | -38.0203, 145.10002 |  |
| 145 | 7 | 11 | 1 | 92 |  |  |  | fragment |  | -38.04677, 145.36722 |  |
| 145 | 4 | 226 | 48 | 53 |  |  |  | fragment |  | -37.67248, 145.3834 |  |
| 144 | 18 | 4 | 1 | 90 |  |  |  | fragment |  | -37.9421, 145.14059 |  |
| 142 | 2 | 393 | 2 | 172 |  |  |  | fragment |  | -38.02253, 145.24194 |  |
| 142 | 10 | 12 | 1 | 68 |  |  |  | fragment |  | -38.10784, 145.28199 |  |
| 142 | 5 | 60 | 3 | 76 |  |  |  | fragment |  | -37.68885, 144.84753 |  |
| 142 | 4 | 33 | 3 | 57 |  |  |  | fragment |  | -37.80664, 145.30993 |  |
| 142 | 3 | 9 | 0 | 0 |  | 1 |  | fragment |  | -37.80318, 144.88397 | Sunshine Rd/Geelong Rd (bus, 42) |
| 140 | 2 | 36 | 1 | 335 |  |  |  | fragment |  | -37.59343, 144.91167 |  |
| 139 | 2 | 22 | 2 | 59 |  |  |  | fragment |  | -38.10888, 145.23333 |  |
| 138 | 3 | 24 | 2 | 2 |  | 1 |  | fragment |  | -37.78701, 144.90709 |  |
| 138 | 8 | 76 | 1 | 509 |  |  |  | fragment |  | -37.89681, 145.13129 |  |
| 137 | 3 | 82 | 4 | 361 |  |  |  | fragment |  | -37.98639, 145.14916 |  |
| 137 | 7 | 134 | 3 | 360 |  |  |  | fragment |  | -38.01334, 145.24523 |  |
| 134 | 7 | 53 | 2 | 77 |  |  |  | fragment |  | -37.85412, 145.26368 |  |
| 134 | 2 | 8 | 2 | 77 |  |  |  | fragment |  | -37.79606, 145.12229 |  |
| 129 | 3 | 22 | 1 | 198 |  |  |  | fragment |  | -37.82581, 144.9938 |  |
| 129 | 3 | 93 | 1 | 111 |  |  |  | fragment |  | -37.94431, 145.05614 |  |
| 128 | 7 | 14 | 3 | 98 |  |  |  | fragment |  | -37.78921, 145.02231 |  |
| 128 | 4 | 1 | 1 | 28 |  | 1 |  | fragment |  | -37.7759, 144.81827 | Maylands St/Ballarat Rd (bus, 62) |
| 128 | 6 | 66 | 1 | 639 |  |  |  | fragment |  | -37.67057, 144.85192 |  |
| 126 | 2 | 58 | 2 | 72 |  |  |  | fragment |  | -37.75926, 144.82708 |  |
| 125 | 2 | 4 | 1 | 3,616 |  |  |  | fragment |  | -37.83585, 145.16406 |  |
| 124 | 2 | 48 | 2 | 126 |  |  |  | fragment |  | -37.79726, 145.26061 |  |
| 122 | 2 | 233 | 16 | 220 |  |  |  | fragment |  | -38.04264, 145.2051 |  |
| 120 | 6 | 36 | 2 | 62 |  |  |  | fragment |  | -37.62625, 144.92632 |  |
| 118 | 4 | 1 | 1 | 33 |  | 2 |  | fragment | Caulfield Park | -37.87315, 145.02823 | Caulfield Park Bowling Club/Balaclava Rd (stop 52) (tram, 380) |
| 118 | 2 | 24 | 5 | 255 |  |  |  | fragment |  | -37.98685, 145.1108 | Boundary Rd/Lower Dandenong Rd (bus, 23); Boundary Rd/Lower Dandenong Rd (bus, 22) |
| 117 | 7 | 16 | 1 | 70 |  |  |  | fragment |  | -37.78745, 144.94044 |  |
| 117 | 6 | 60 | 2 | 58 |  |  |  | fragment |  | -37.85425, 145.22795 |  |
| 117 | 4 | 24 | 2 | 566 |  |  |  | fragment |  | -37.83659, 144.99514 |  |
| 117 | 2 | 37 | 2 | 93 |  |  |  | fragment |  | -37.81147, 145.24248 |  |
| 116 | 4 | 17 | 2 | 71 |  |  |  | fragment |  | -37.88415, 144.77407 |  |
| 116 | 5 | 14 | 1 | 60 |  |  |  | fragment |  | -37.93065, 144.67056 |  |
| 114 | 6 | 790 | 43 | 22 |  | 1 |  | fragment |  | -38.14071, 145.307 | Devon Rd/South Gippsland Hwy (bus, 1) |
| 114 | 2 | 100 | 5 | 119 |  |  |  | fragment |  | -38.03447, 145.22576 |  |
| 113 | 6 | 14 | 2 | 70 |  |  |  | fragment |  | -37.82116, 145.23303 |  |
| 113 | 4 | 76 | 8 | 0 |  | 1 |  | fragment |  | -37.68215, 144.85808 |  |
| 113 | 8 | 7 | 1 | 75 |  |  |  | fragment |  | -37.80846, 144.95551 |  |
| 113 | 2 | 43 | 2 | 75 |  |  |  | fragment |  | -37.99334, 145.11152 |  |
| 112 | 4 | 36 | 2 | 38 |  | 1 |  | fragment |  | -37.92736, 145.22598 | Viewtech Pl/Wellington Rd (bus, 24) |
| 112 | 3 | 13 | 2 | 71 |  |  |  | fragment |  | -37.77407, 145.19202 |  |
| 111 | 7 | 30 | 12 | 111 |  |  |  | fragment |  | -37.7633, 145.24421 |  |
| 111 | 12 | 48 | 1 | 100 |  |  |  | fragment |  | -37.66893, 145.07691 |  |
| 111 | 2 | 13 | 2 | 116 |  |  |  | fragment |  | -37.91796, 145.19041 |  |
| 110 | 16 | 6 | 1 | 2,325 |  |  |  | fragment |  | -37.81579, 144.96703 |  |
| 110 | 4 | 57 | 4 | 58 |  |  |  | fragment |  | -37.7992, 145.27293 |  |
| 110 | 2 | 46 | 2 | 67 |  |  |  | fragment |  | -37.72803, 145.06016 |  |
| 109 | 10 | 60 | 2 | 996 |  |  |  | fragment |  | -37.84872, 144.98263 |  |
| 108 | 8 | 27 | 3 | 149 |  |  |  | fragment |  | -37.81345, 145.0897 |  |
| 108 | 4 | 111 | 2 | 266 |  |  |  | fragment |  | -37.90858, 145.24029 |  |
| 108 | 3 | 14 | 1 | 60 |  |  |  | fragment |  | -37.88772, 145.08566 |  |
| 107 | 3 | 67 | 2 | 54 |  |  |  | fragment |  | -37.79381, 145.32083 |  |
| 106 | 4 | 119 | 9 | 869 |  |  |  | fragment |  | -38.05463, 145.22772 |  |
| 104 | 2 | 42 | 3 | 290 |  |  |  | fragment |  | -37.90586, 145.14045 |  |
| 104 | 4 | 200 | 2 | 111 |  |  |  | fragment |  | -37.99394, 145.10139 |  |
| 104 | 2 | 7 | 1 | 257 |  |  |  | fragment |  | -37.80876, 145.0298 |  |
| 103 | 20 | 13 | 1 | 69 |  |  |  | fragment |  | -37.84345, 144.98576 |  |
| 103 | 2 | 45 | 1 | 284 |  |  |  | fragment |  | -37.73639, 144.89177 |  |
| 102 | 2 | 14 | 2 | 103 |  |  |  | fragment |  | -37.81774, 144.73287 |  |
| 102 | 2 | 100 | 2 | 140 |  |  |  | fragment |  | -37.70029, 144.77192 |  |
| 102 | 2 | 31 | 1 | 219 |  |  |  | fragment |  | -37.77264, 144.95827 |  |
| 101 | 4 | 28 | 2 | 51 |  |  |  | fragment |  | -37.90611, 145.26342 |  |
| 100 | 9 | 4 | 0 | 0 |  | 1 |  | fragment | RMIT's stop, Swanston Street | -37.80771, 144.96297 | RMIT University/Swanston St (stop 7) (tram, 2,795) |
| 100 | 2 | 15 | 1 | 1,919 |  |  |  | fragment |  | -37.9057, 145.16307 |  |
| 99 | 2 | 25 | 3 | 238 |  |  |  | fragment |  | -37.65926, 144.95337 | Jesica Rd/Sydney Rd (bus, 29) |
| 99 | 2 | 69 | 4 | 220 |  |  |  | fragment |  | -38.11686, 145.14226 |  |
| 99 | 2 | 15 | 1 | 224 |  |  |  | fragment |  | -37.77336, 145.19317 |  |
| 99 | 2 | 38 | 2 | 83 |  |  |  | fragment |  | -37.73653, 144.77461 |  |
| 98 | 2 | 15 | 1 | 121 |  |  |  | fragment |  | -37.73686, 144.77455 |  |
| 98 | 4 | 74 | 2 | 2,044 |  |  |  | fragment |  | -37.75122, 144.77449 |  |
| 98 | 2 | 28 | 1 | 58 |  |  |  | fragment |  | -38.00257, 145.24245 |  |
| 97 | 4 | 35 | 2 | 67 |  |  |  | fragment |  | -37.88612, 145.07539 |  |
| 96 | 4 | 25 | 1 | 408 |  |  |  | fragment |  | -37.84013, 144.95594 |  |
| 96 | 11 | 11 | 1 | 1,209 |  |  |  | fragment |  | -37.82462, 144.98478 |  |
| 96 | 2 | 75 | 2 | 214 |  |  |  | fragment |  | -37.75414, 145.3618 |  |
| 96 | 5 | 31 | 1 | 120 |  |  |  | fragment |  | -37.60069, 145.09422 |  |
| 96 | 2 | 32 | 1 | 65 |  |  |  | fragment |  | -37.81587, 145.15624 |  |
| 95 | 2 | 30 | 1 | 51 |  |  |  | fragment |  | -37.91097, 144.99259 |  |
| 95 | 4 | 49 | 1 | 80 |  |  |  | fragment |  | -37.85788, 145.16701 |  |
| 95 | 2 | 10 | 1 | 671 |  |  |  | fragment |  | -37.88428, 145.08308 |  |
| 94 | 2 | 39 | 3 | 91 |  |  |  | fragment |  | -37.726, 145.03353 |  |
| 92 | 8 | 8 | 2 | 55 |  |  |  | fragment |  | -37.82166, 144.74923 |  |
| 91 | 10 | 35 | 2 | 401 |  |  |  | fragment |  | -37.82699, 144.90381 |  |
| 91 | 3 | 5 | 2 | 155 |  |  |  | fragment |  | -38.14, 145.12667 |  |
| 90 | 3 | 122 | 2 | 165 |  |  |  | fragment |  | -38.02825, 145.24365 |  |
| 90 | 2 | 75 | 3 | 56 |  |  |  | fragment |  | -37.64363, 145.02382 |  |
| 90 | 2 | 85 | 1 | 72 |  |  |  | fragment |  | -37.85089, 144.72509 |  |
| 89 | 2 | 25 | 1 | 218 |  |  |  | fragment |  | -37.88429, 144.99877 |  |
| 86 | 3 | 31 | 2 | 60 |  |  |  | fragment |  | -37.5927, 144.91198 |  |
| 86 | 2 | 57 | 4 | 67 |  |  |  | fragment |  | -37.92998, 145.01792 |  |
| 85 | 2 | 54 | 1 | 135 |  |  |  | fragment |  | -37.91649, 145.14901 |  |
| 84 | 14 | 8 | 1 | 155 |  |  |  | fragment |  | -38.06834, 145.14406 |  |
| 84 | 3 | 13 | 1 | 494 |  |  |  | fragment |  | -37.82046, 145.03892 |  |
| 84 | 2 | 42 | 2 | 89 |  |  |  | fragment |  | -37.76477, 144.98608 |  |
| 83 | 2 | 19 | 2 | 58 |  |  |  | fragment |  | -37.61006, 145.09418 |  |
| 83 | 2 | 32 | 1 | 92 |  |  |  | fragment |  | -37.90413, 145.16231 |  |
| 82 | 2 | 12 | 1 | 616 |  |  |  | fragment |  | -37.81894, 145.12364 |  |
| 82 | 2 | 21 | 2 | 68 |  |  |  | fragment |  | -37.76262, 145.02179 |  |
| 82 | 2 | 30 | 2 | 90 |  |  |  | fragment |  | -37.78395, 144.74693 |  |
| 81 | 2 | 1 | 1 | 88 |  |  |  | fragment |  | -37.88449, 145.06824 |  |
| 80 | 3 | 14 | 1 | 258 |  |  |  | fragment |  | -37.94625, 145.1983 |  |
| 79 | 4 | 37 | 2 | 56 |  |  |  | fragment |  | -37.70647, 145.09947 |  |
| 78 | 4 | 28 | 1 | 326 |  |  |  | fragment |  | -38.00531, 145.24876 |  |
| 78 | 11 | 1 | 1 | 58 |  |  |  | fragment |  | -38.1195, 145.30448 |  |
| 78 | 3 | 14 | 1 | 18 |  | 1 |  | fragment |  | -37.77531, 144.81461 | Perth Ave/Ballarat Rd (bus, 62) |
| 77 | 3 | 22 | 26 | 113 |  |  |  | fragment |  | -37.98358, 145.10443 |  |
| 77 | 2 | 57 | 2 | 66 |  |  |  | fragment |  | -37.71813, 144.9342 |  |
| 77 | 4 | 38 | 1 | 188 |  |  |  | fragment |  | -37.86512, 145.2192 |  |
| 76 | 4 | 58 | 3 | 59 |  |  |  | fragment |  | -37.86903, 145.21365 |  |
| 76 | 2 | 16 | 2 | 110 |  |  |  | fragment |  | -37.81338, 144.77795 |  |
| 75 | 5 | 28 | 1 | 135 |  |  |  | fragment |  | -37.65475, 145.02404 |  |
| 74 | 3 | 67 | 3 | 213 |  |  |  | fragment |  | -37.87908, 145.06325 |  |
| 74 | 2 | 33 | 1 | 57 |  |  |  | fragment |  | -37.81254, 145.0836 |  |
| 73 | 6 | 11 | 1 | 60 |  |  |  | fragment |  | -37.86896, 145.23718 |  |
| 73 | 8 | 9 | 1 | 95 |  |  |  | fragment |  | -37.64275, 144.95733 |  |
| 73 | 4 | 57 | 1 | 360 |  |  |  | fragment |  | -37.95888, 145.05601 |  |
| 72 | 3 | 33 | 0 | 0 | 2 |  |  | fragment |  | -37.78755, 144.90693 | Flemington Racecourse Station (rail, 343) |
| 72 | 3 | 29 | 1 | 237 |  |  |  | fragment |  | -37.82214, 145.03612 |  |
| 72 | 3 | 22 | 2 | 77 |  |  |  | fragment |  | -37.68589, 145.00539 |  |
| 71 | 15 | 90 | 2 | 56 |  |  |  | fragment |  | -37.72523, 144.79457 |  |
| 71 | 9 | 2 | 0 | 0 |  | 1 |  | fragment | RMIT's stop, Swanston Street | -37.80835, 144.96327 | RMIT University/Swanston St (stop 7) (tram, 2,791) |
| 71 | 2 | 65 | 2 | 144 |  |  |  | fragment |  | -38.14187, 145.20847 |  |
| 71 | 2 | 76 | 3 | 221 |  |  |  | fragment |  | -37.8077, 145.19034 |  |
| 71 | 2 | 121 | 8 | 74 |  |  |  | fragment |  | -37.68833, 145.21019 |  |
| 71 | 2 | 79 | 4 | 539 |  |  |  | fragment |  | -37.80878, 144.81767 |  |
| 71 | 2 | 261 | 8 | 90 |  |  |  | fragment |  | -38.05086, 145.14867 |  |
| 70 | 11 | 55 | 1 | 127 |  |  |  | fragment |  | -37.61935, 144.70422 |  |
| 70 | 2 | 70 | 2 | 296 |  |  |  | fragment |  | -37.70684, 144.86226 |  |
| 70 | 4 | 65 | 1 | 117 |  |  |  | fragment |  | -37.66936, 145.07632 |  |
| 70 | 2 | 204 | 15 | 60 |  |  |  | fragment |  | -37.76017, 145.28368 |  |
| 69 | 2 | 27 | 1 | 63 |  |  |  | fragment |  | -37.97771, 145.22009 |  |
| 69 | 3 | 146 | 7 | 56 |  |  |  | fragment |  | -37.65161, 145.38238 |  |
| 68 | 5 | 28 | 1 | 352 |  |  |  | fragment |  | -37.71309, 145.1123 |  |
| 68 | 7 | 95 | 2 | 65 |  |  |  | fragment |  | -37.8814, 144.78191 |  |
| 68 | 3 | 24 | 1 | 674 |  |  |  | fragment |  | -37.86808, 144.99219 |  |
| 67 | 8 | 84 | 1 | 540 |  |  |  | fragment |  | -37.95851, 145.05529 |  |
| 67 | 8 | 14 | 1 | 124 |  |  |  | fragment |  | -37.89785, 145.1148 |  |
| 66 | 10 | 15 | 0 | 0 |  | 1 |  | fragment |  | -37.81628, 145.19322 | Mitcham Rd/Whitehorse Rd (bus, 54) |
| 66 | 8 | 75 | 2 | 111 |  |  |  | fragment |  | -37.90012, 145.23968 |  |
| 66 | 13 | 5 | 1 | 75 |  |  |  | fragment |  | -37.77268, 144.87967 |  |
| 66 | 4 | 68 | 1 | 93 |  |  |  | fragment |  | -37.82389, 144.76431 |  |
| 66 | 2 | 53 | 2 | 98 |  |  |  | fragment |  | -37.95185, 145.14036 |  |
| 66 | 2 | 12 | 1 | 788 |  |  |  | fragment |  | -37.82597, 144.99537 |  |
| 65 | 14 | 29 | 1 | 76 |  |  |  | fragment |  | -37.70605, 144.89574 |  |
| 65 | 2 | 47 | 1 | 435 |  |  |  | fragment |  | -37.93418, 145.18919 |  |
| 64 | 2 | 89 | 3 | 194 |  |  |  | fragment |  | -37.75711, 144.81703 |  |
| 63 | 7 | 14 | 1 | 75 |  |  |  | fragment |  | -37.7324, 144.88064 |  |
| 63 | 2 | 45 | 4 | 304 |  |  |  | fragment |  | -37.7017, 144.9928 |  |
| 63 | 10 | 4 | 1 | 218 |  |  |  | fragment |  | -37.8942, 145.02061 |  |
| 63 | 2 | 21 | 2 | 81 |  |  |  | fragment |  | -37.83612, 145.20994 |  |
| 62 | 6 | 153 | 3 | 543 |  |  |  | fragment |  | -37.8265, 144.92699 |  |
| 62 | 12 | 4 | 2 | 85 |  |  |  | fragment |  | -37.88786, 145.01459 |  |
| 62 | 12 | 4 | 1 | 78 |  |  |  | fragment |  | -37.75332, 144.94635 |  |
| 62 | 5 | 12 | 1 | 84 |  |  |  | fragment |  | -37.90242, 144.66013 |  |
| 62 | 2 | 29 | 1 | 854 |  |  |  | fragment |  | -37.65035, 145.06929 |  |
| 62 | 2 | 8 | 1 | 65 |  |  |  | fragment |  | -37.64806, 145.06358 |  |
| 62 | 2 | 35 | 3 | 73 |  |  |  | fragment |  | -37.8022, 144.86007 |  |
| 62 | 2 | 3 | 1 | 1,087 |  |  |  | fragment |  | -37.67202, 144.85066 |  |
| 61 | 14 | 20 | 0 | 0 |  | 2 |  | fragment |  | -37.69796, 144.72672 | Keynes Cct/Aspire Bvd (bus, 35); Keynes Cct/Aspire Bvd (bus, 34) |
| 61 | 5 | 6 | 0 | 0 | 1 |  |  | fragment |  | -37.79937, 144.95733 |  |
| 61 | 2 | 25 | 1 | 155 |  |  |  | fragment |  | -37.73666, 145.2208 |  |
| 61 | 8 | 11 | 1 | 100 |  |  |  | fragment |  | -38.1135, 145.15618 |  |
| 61 | 2 | 70 | 1 | 75 |  |  |  | fragment |  | -37.86082, 145.30557 |  |
| 60 | 6 | 21 | 1 | 91 |  |  |  | fragment |  | -37.84394, 144.94526 |  |
| 60 | 2 | 12 | 2 | 215 |  |  |  | fragment |  | -37.94088, 145.10344 |  |
| 60 | 4 | 24 | 1 | 77 |  |  |  | fragment |  | -37.61779, 144.94828 |  |
| 60 | 2 | 57 | 1 | 65 |  |  |  | fragment |  | -37.6759, 144.92222 |  |
| 60 | 2 | 113 | 3 | 370 |  |  |  | fragment |  | -37.83459, 145.0318 |  |
| 59 | 3 | 21 | 2 | 318 |  |  |  | fragment |  | -37.81045, 145.0296 |  |
| 59 | 2 | 36 | 2 | 232 |  |  |  | fragment |  | -37.83159, 144.89406 |  |
| 58 | 6 | 117 | 1 | 101 |  |  |  | fragment |  | -37.76121, 144.75268 |  |
| 58 | 14 | 43 | 2 | 111 |  |  |  | fragment |  | -37.70085, 144.75154 |  |
| 58 | 5 | 28 | 1 | 60 |  |  |  | fragment |  | -37.76966, 145.01219 |  |
| 58 | 7 | 0 | 0 | 0 |  | 1 |  | fragment |  | -38.12783, 145.13472 | Grant Ave/Frankston-Dandenong Rd (bus, 22) |
| 57 | 2 | 215 | 5 | 105 |  |  |  | fragment |  | -38.01445, 145.23179 |  |
| 57 | 4 | 17 | 1 | 36 |  | 1 |  | fragment |  | -37.67822, 145.05408 | McKimmies Rd/Botanica Bvd (bus, 24) |
| 57 | 4 | 64 | 1 | 397 |  |  |  | fragment |  | -37.81091, 144.90158 |  |
| 56 | 2 | 48 | 1 | 68 |  |  |  | fragment |  | -38.04129, 145.24644 |  |
| 56 | 2 | 39 | 1 | 56 |  |  |  | fragment |  | -37.84413, 144.9585 |  |
| 56 | 10 | 87 | 1 | 60 |  |  |  | fragment |  | -37.64501, 144.99533 |  |
| 56 | 2 | 49 | 2 | 53 |  |  |  | fragment |  | -38.12118, 145.28959 |  |
| 56 | 2 | 66 | 8 | 184 |  |  |  | fragment |  | -38.00584, 145.14062 |  |
| 56 | 2 | 56 | 1 | 72 |  |  |  | fragment |  | -37.8037, 145.29104 |  |
| 56 | 2 | 224 | 9 | 101 |  |  |  | fragment |  | -37.70608, 144.62932 |  |
| 55 | 9 | 22 | 1 | 133 |  |  |  | fragment |  | -37.6538, 145.0781 |  |
| 55 | 9 | 4 | 0 | 0 |  | 1 |  | fragment |  | -37.73615, 144.98497 | George St/Murray Rd (bus, 35) |
| 54 | 4 | 14 | 2 | 52 |  |  |  | fragment |  | -37.69801, 145.00787 |  |
| 54 | 2 | 18 | 2 | 70 |  |  |  | fragment |  | -37.77026, 145.10562 |  |
| 54 | 11 | 28 | 1 | 318 |  |  |  | fragment |  | -37.81587, 144.94518 |  |
| 54 | 11 | 101 | 3 | 91 |  |  |  | fragment |  | -37.81232, 144.75519 |  |
| 54 | 4 | 33 | 1 | 163 |  |  |  | fragment |  | -37.8402, 144.74893 |  |
| 54 | 9 | 24 | 1 | 70 |  |  |  | fragment |  | -37.88796, 145.29438 |  |
| 54 | 5 | 85 | 4 | 586 |  |  |  | fragment |  | -37.69425, 144.85333 |  |
| 54 | 2 | 26 | 1 | 107 |  |  |  | fragment |  | -38.02503, 145.10161 |  |
| 54 | 9 | 23 | 0 | 0 |  | 1 |  | fragment |  | -37.74243, 145.05063 | Milton Ct/Southern Rd (bus, 55) |
| 53 | 11 | 27 | 1 | 87 |  |  |  | fragment |  | -37.64999, 144.98366 |  |
| 53 | 11 | 14 | 0 | 0 |  | 1 |  | fragment |  | -37.89559, 144.99206 | Martin St/Drake St (bus, 44) |
| 53 | 11 | 35 | 1 | 255 |  |  |  | fragment |  | -37.64251, 145.05327 |  |
| 53 | 11 | 28 | 1 | 113 |  |  |  | fragment |  | -37.71032, 144.85017 |  |
| 53 | 2 | 49 | 1 | 62 |  |  |  | fragment |  | -37.75844, 144.9573 |  |
| 53 | 2 | 48 | 2 | 143 |  |  |  | fragment |  | -37.72132, 145.14652 |  |
| 53 | 11 | 29 | 1 | 68 |  |  |  | fragment |  | -37.64334, 145.0512 |  |
| 53 | 2 | 51 | 2 | 107 |  |  |  | fragment |  | -37.91469, 145.16545 |  |
| 52 | 11 | 20 | 1 | 111 |  |  |  | fragment |  | -37.77783, 144.91476 |  |
| 52 | 11 | 28 | 2 | 107 |  |  |  | fragment |  | -38.09498, 145.1735 |  |
| 52 | 5 | 51 | 1 | 930 |  |  |  | fragment |  | -37.95815, 145.05485 |  |
| 52 | 11 | 26 | 2 | 53 |  |  |  | fragment |  | -37.67377, 145.06781 |  |
| 52 | 11 | 12 | 1 | 54 |  |  |  | fragment |  | -37.84694, 144.65578 |  |
| 52 | 2 | 13 | 1 | 53 |  |  |  | fragment |  | -38.10976, 145.29418 |  |
| 52 | 5 | 75 | 1 | 1 | 1 |  |  | fragment | Showgrounds Station's entrance path | -37.78338, 144.91498 | Showgrounds Station (rail, 434) |
| 52 | 2 | 54 | 2 | 58 |  |  |  | fragment |  | -37.79229, 145.07291 |  |
| 51 | 11 | 16 | 1 | 213 |  |  |  | fragment |  | -37.85927, 145.02645 |  |
| 51 | 4 | 20 | 1 | 65 |  |  |  | fragment |  | -37.78174, 144.97317 |  |
| 51 | 2 | 55 | 2 | 61 |  |  |  | fragment |  | -37.71352, 144.75792 |  |
| 51 | 2 | 176 | 3 | 110 |  |  |  | fragment |  | -37.89227, 145.29782 |  |
| 51 | 2 | 376 | 30 | 57 |  |  |  | fragment |  | -37.73174, 145.32521 |  |
| 50 | 4 | 104 | 2 | 92 |  |  |  | fragment |  | -37.66387, 144.93798 |  |
| 50 | 2 | 106 | 2 | 97 |  |  |  | fragment |  | -37.72778, 145.0595 |  |
| 50 | 2 | 87 | 1 | 420 |  |  |  | fragment |  | -37.73915, 145.03066 |  |
| 49 | 11 | 23 | 0 | 0 |  | 1 |  | fragment |  | -37.83558, 144.66069 | Felix Way/Hummingbird Bvd (bus, 22) |
| 49 | 11 | 11 | 2 | 52 |  |  |  | fragment |  | -37.67065, 145.07372 |  |
| 48 | 11 | 19 | 3 | 123 |  |  |  | fragment |  | -37.73581, 144.79105 |  |
| 48 | 11 | 22 | 2 | 235 |  |  |  | fragment |  | -37.6889, 144.88618 |  |
| 48 | 11 | 24 | 1 | 64 |  |  |  | fragment |  | -37.9628, 145.1773 |  |
| 48 | 4 | 93 | 1 | 846 |  |  |  | fragment |  | -37.82834, 144.84742 |  |
| 48 | 11 | 3 | 0 | 0 |  | 1 |  | fragment |  | -37.96674, 145.14031 | Spring Valley Reserve/Spring Rd (bus, 10) |
| 48 | 11 | 25 | 1 | 50 |  |  |  | fragment |  | -37.80421, 144.88512 |  |
| 48 | 4 | 43 | 1 | 1,405 |  |  |  | fragment |  | -37.8186, 145.12055 |  |
| 48 | 2 | 35 | 1 | 271 |  |  |  | fragment |  | -37.64125, 144.9571 |  |
| 48 | 11 | 28 | 1 | 89 |  |  |  | fragment |  | -37.80367, 144.75933 |  |
| 48 | 10 | 13 | 1 | 518 |  |  |  | fragment |  | -37.90314, 144.65803 |  |
| 48 | 5 | 157 | 2 | 926 |  |  |  | fragment |  | -37.84465, 144.9314 |  |
| 48 | 11 | 20 | 2 | 84 |  |  |  | fragment |  | -38.07609, 145.29267 |  |
| 48 | 11 | 35 | 1 | 65 |  |  |  | fragment |  | -37.88052, 144.7533 |  |
| 48 | 11 | 23 | 2 | 62 |  |  |  | fragment |  | -37.70515, 145.06242 | Noorong Ave/Greenwood Dr (bus, 28) |
| 48 | 11 | 21 | 0 | 0 |  | 1 |  | fragment |  | -37.98046, 145.02005 | Central Ave/Fourth St (bus, 47) |
| 48 | 8 | 12 | 1 | 53 |  |  |  | fragment |  | -37.81884, 144.94332 |  |
| 47 | 11 | 14 | 2 | 78 |  |  |  | fragment |  | -37.87889, 145.10525 |  |
| 46 | 11 | 23 | 1 | 116 |  |  |  | fragment |  | -37.87828, 145.06729 |  |
| 46 | 7 | 29 | 1 | 2,934 |  |  |  | fragment |  | -37.81431, 144.97273 |  |
| 46 | 2 | 42 | 2 | 202 |  |  |  | fragment |  | -37.78205, 144.9152 |  |
| 46 | 2 | 98 | 2 | 91 |  |  |  | fragment |  | -37.63861, 144.95666 |  |
| 45 | 2 | 10 | 1 | 209 |  |  |  | fragment |  | -37.82847, 145.00697 |  |
| 44 | 5 | 34 | 2 | 766 |  |  |  | fragment |  | -37.85316, 145.16694 |  |
| 44 | 3 | 91 | 2 | 71 |  | 1 |  | fragment |  | -38.09517, 145.18757 | Luscombe Ave/Cadles Rd (bus, 24); Luscombe Ave/Cadles Rd (bus, 22) |
| 44 | 2 | 6 | 1 | 84 |  |  |  | fragment |  | -37.82614, 145.01016 |  |
| 43 | 3 | 10 | 1 | 46 |  | 1 |  | fragment |  | -37.90791, 145.07091 | Baker St/North Rd (bus, 44) |
| 43 | 2 | 15 | 1 | 68 |  |  |  | fragment |  | -37.78537, 144.95999 |  |
| 43 | 2 | 84 | 1 | 73 |  |  |  | fragment |  | -37.87298, 145.2453 |  |
| 42 | 2 | 44 | 1 | 64 |  |  |  | fragment |  | -37.86114, 144.9902 |  |
| 42 | 5 | 20 | 1 | 63 |  |  |  | fragment |  | -37.93739, 145.05595 |  |
| 42 | 3 | 56 | 1 | 30 |  | 1 |  | fragment |  | -37.6565, 144.95282 |  |
| 41 | 6 | 61 | 2 | 126 |  |  |  | fragment |  | -37.85747, 144.68658 | Sycamore St/Derrimut Rd (bus, 38) |
| 41 | 2 | 72 | 1 | 60 |  |  |  | fragment |  | -38.15346, 145.10927 |  |
| 40 | 6 | 13 | 1 | 62 |  |  |  | fragment |  | -37.63665, 144.94741 |  |
| 40 | 2 | 63 | 1 | 78 |  |  |  | fragment |  | -37.79314, 144.96305 |  |
| 40 | 2 | 7 | 1 | 66 |  |  |  | fragment |  | -37.95461, 145.19745 |  |
| 40 | 2 | 64 | 1 | 64 |  |  |  | fragment |  | -37.85976, 145.30465 |  |
| 40 | 2 | 1 | 1 | 62 |  |  |  | fragment |  | -37.75186, 144.99716 |  |
| 38 | 4 | 5 | 1 | 242 |  |  |  | fragment |  | -37.90429, 145.22448 |  |
| 38 | 4 | 135 | 3 | 254 |  |  |  | fragment |  | -37.64788, 144.95559 |  |
| 38 | 4 | 4 | 1 | 183 |  |  |  | fragment |  | -37.90751, 145.22184 |  |
| 38 | 4 | 5 | 2 | 174 |  |  |  | fragment |  | -37.90529, 145.22203 |  |
| 38 | 2 | 12 | 1 | 268 |  |  |  | fragment |  | -37.79956, 144.98596 |  |
| 37 | 2 | 92 | 3 | 144 |  |  |  | fragment |  | -37.72502, 145.02978 |  |
| 37 | 2 | 95 | 2 | 176 |  |  |  | fragment |  | -37.8991, 145.13284 |  |
| 37 | 2 | 44 | 5 | 146 |  |  |  | fragment |  | -38.02557, 145.21286 |  |
| 37 | 4 | 4 | 1 | 80 |  |  |  | fragment |  | -37.89068, 145.04515 |  |
| 36 | 5 | 58 | 1 | 5,112 |  |  |  | fragment |  | -37.81304, 145.22959 |  |
| 36 | 4 | 9 | 2 | 161 |  |  |  | fragment |  | -37.82607, 144.93772 |  |
| 36 | 4 | 14 | 0 | 0 |  | 2 |  | fragment | Olympic Boulevard | -37.8238, 144.98677 | Olympic Boulevard (stop 7D) (tram, 380) |
| 35 | 5 | 90 | 4 | 82 |  |  |  | fragment |  | -37.83429, 144.91503 |  |
| 35 | 2 | 43 | 1 | 180 |  |  |  | fragment |  | -37.68875, 144.95902 |  |
| 35 | 2 | 99 | 0 | 0 | 1 |  |  | fragment | Showgrounds Station's entrance path | -37.78337, 144.91463 | Showgrounds Station (rail, 434) |
| 35 | 4 | 26 | 1 | 155 |  |  |  | fragment |  | -37.89553, 144.75353 |  |
| 35 | 2 | 53 | 1 | 95 |  |  |  | fragment |  | -37.59446, 144.91283 |  |
| 34 | 12 | 8 | 1 | 107 |  |  |  | fragment |  | -37.77707, 144.97859 |  |
| 34 | 2 | 7 | 1 | 113 |  |  |  | fragment |  | -37.91047, 145.13311 |  |
| 34 | 2 | 84 | 2 | 87 |  |  |  | fragment |  | -37.69088, 144.95766 |  |
| 33 | 4 | 22 | 1 | 155 |  |  |  | fragment |  | -37.78798, 144.95807 |  |
| 33 | 2 | 0 | 2 | 133 |  |  |  | fragment |  | -38.01858, 145.2954 |  |
| 32 | 2 | 10 | 1 | 157 |  |  |  | fragment |  | -37.78156, 144.95768 |  |
| 32 | 2 | 31 | 1 | 109 |  |  |  | fragment |  | -37.88688, 144.78449 |  |
| 32 | 3 | 32 | 2 | 96 |  | 1 |  | fragment |  | -37.77584, 144.81723 | Maylands St/Ballarat Rd (bus, 62) |
| 32 | 2 | 7 | 1 | 220 |  |  |  | fragment |  | -37.80064, 144.96846 |  |
| 32 | 2 | 4 | 1 | 206 |  |  |  | fragment |  | -37.81557, 145.11524 |  |
| 31 | 2 | 128 | 3 | 118 |  |  |  | fragment |  | -37.74477, 144.84939 |  |
| 31 | 2 | 61 | 1 | 393 |  |  |  | fragment |  | -37.67056, 144.84788 |  |
| 30 | 2 | 28 | 1 | 81 |  |  |  | fragment |  | -37.98202, 145.20691 |  |
| 30 | 5 | 46 | 1 | 1,470 |  |  |  | fragment |  | -37.78415, 145.12562 |  |
| 30 | 2 | 25 | 1 | 810 |  |  |  | fragment |  | -37.82373, 144.95917 |  |
| 30 | 2 | 13 | 1 | 80 |  |  |  | fragment |  | -37.98132, 145.06265 |  |
| 30 | 2 | 19 | 1 | 129 |  |  |  | fragment |  | -37.80685, 144.96739 |  |
| 30 | 2 | 17 | 1 | 123 |  |  |  | fragment |  | -37.91795, 145.15363 |  |
| 30 | 2 | 24 | 1 | 487 |  |  |  | fragment |  | -37.79356, 144.96968 |  |
| 29 | 2 | 80 | 3 | 200 |  |  |  | fragment |  | -38.04287, 145.34641 |  |
| 29 | 2 | 8 | 1 | 521 |  |  |  | fragment |  | -37.80527, 144.96163 |  |
| 28 | 2 | 123 | 1 | 1 | 1 |  |  | fragment | Showgrounds Station's entrance path | -37.78338, 144.91432 | Showgrounds Station (rail, 434) |
| 28 | 5 | 133 | 4 | 435 |  |  |  | fragment |  | -37.90727, 145.23906 |  |
| 28 | 2 | 17 | 1 | 434 |  |  |  | fragment |  | -37.93495, 145.03591 |  |
| 28 | 2 | 13 | 1 | 53 |  |  |  | fragment |  | -37.84813, 144.95326 |  |
| 28 | 2 | 61 | 1 | 82 |  |  |  | fragment |  | -37.79032, 144.97024 |  |
| 28 | 2 | 86 | 2 | 373 |  |  |  | fragment |  | -37.65329, 145.0299 |  |
| 28 | 2 | 28 | 1 | 3,851 |  |  |  | fragment |  | -37.80953, 144.9694 |  |
| 27 | 2 | 49 | 2 | 71 |  |  |  | fragment |  | -37.70492, 144.99849 |  |
| 27 | 2 | 14 | 1 | 168 |  |  |  | fragment |  | -37.80139, 144.95143 |  |
| 27 | 2 | 102 | 2 | 64 |  |  |  | fragment |  | -37.86039, 145.30401 |  |
| 27 | 2 | 27 | 1 | 57 |  |  |  | fragment |  | -37.79783, 144.88893 |  |
| 27 | 2 | 76 | 2 | 98 |  |  |  | fragment |  | -37.88001, 145.28618 |  |
| 27 | 2 | 183 | 3 | 269 |  |  |  | fragment |  | -37.84139, 144.77801 |  |
| 26 | 3 | 38 | 2 | 639 |  |  |  | fragment |  | -38.01999, 145.30934 |  |
| 26 | 2 | 1 | 1 | 193 |  |  |  | fragment |  | -37.90457, 145.23052 |  |
| 26 | 4 | 49 | 3 | 288 |  |  |  | fragment |  | -37.89933, 145.3145 |  |
| 26 | 2 | 96 | 2 | 371 |  |  |  | fragment |  | -37.89655, 145.13087 |  |
| 26 | 4 | 62 | 2 | 140 |  |  |  | fragment |  | -37.89955, 145.23963 |  |
| 26 | 2 | 12 | 1 | 52 |  |  |  | fragment |  | -37.81758, 145.0057 |  |
| 26 | 2 | 29 | 1 | 476 |  |  |  | fragment |  | -37.71684, 145.00869 |  |
| 26 | 2 | 72 | 3 | 154 |  |  |  | fragment |  | -37.97116, 145.15931 |  |
| 25 | 2 | 41 | 1 | 2,329 |  |  |  | fragment |  | -37.79741, 144.9553 |  |
| 25 | 2 | 26 | 1 | 927 |  |  |  | fragment |  | -37.82764, 145.01947 |  |
| 25 | 2 | 64 | 1 | 84 |  |  |  | fragment |  | -37.8188, 145.00685 |  |
| 24 | 2 | 49 | 1 | 109 |  |  |  | fragment |  | -37.83492, 144.99518 |  |
| 24 | 2 | 76 | 2 | 400 |  |  |  | fragment |  | -37.8971, 145.13173 |  |
| 24 | 2 | 37 | 1 | 348 |  |  |  | fragment |  | -37.92545, 145.13764 |  |
| 23 | 2 | 4 | 1 | 532 |  |  |  | fragment |  | -37.81205, 144.9554 |  |
| 23 | 3 | 125 | 4 | 205 |  |  |  | fragment |  | -38.0092, 145.25661 |  |
| 23 | 2 | 100 | 3 | 230 |  |  |  | fragment |  | -37.70268, 144.95627 |  |
| 23 | 2 | 45 | 1 | 53 |  |  |  | fragment |  | -38.11289, 145.1511 |  |
| 23 | 4 | 30 | 1 | 63 |  |  |  | fragment |  | -37.81214, 145.11637 |  |
| 22 | 2 | 19 | 1 | 61 |  |  |  | fragment |  | -37.88157, 144.99544 |  |
| 22 | 2 | 90 | 2 | 122 |  |  |  | fragment |  | -37.78303, 144.86378 |  |
| 22 | 7 | 7 | 1 | 75 |  |  |  | fragment |  | -37.79608, 145.17941 |  |
| 22 | 2 | 8 | 1 | 134 |  |  |  | fragment |  | -37.84034, 144.93221 |  |
| 22 | 2 | 32 | 1 | 64 |  |  |  | fragment |  | -37.87142, 144.98907 |  |
| 22 | 2 | 15 | 1 | 949 |  |  |  | fragment |  | -37.81153, 144.97032 |  |
| 22 | 2 | 25 | 1 | 126 |  |  |  | fragment |  | -37.81626, 145.20487 |  |
| 22 | 2 | 204 | 3 | 306 |  |  |  | fragment |  | -37.8923, 145.29717 |  |
| 21 | 2 | 3 | 1 | 72 |  |  |  | fragment |  | -37.86375, 144.97528 |  |
| 21 | 2 | 56 | 1 | 537 |  |  |  | fragment |  | -37.8943, 144.72508 |  |
| 21 | 2 | 31 | 1 | 132 |  |  |  | fragment |  | -37.68236, 144.91735 |  |
| 20 | 2 | 12 | 1 | 431 |  |  |  | fragment |  | -37.82219, 144.95364 |  |
| 20 | 2 | 35 | 1 | 142 |  |  |  | fragment |  | -37.85522, 145.16382 |  |
| 20 | 2 | 18 | 1 | 127 |  |  |  | fragment |  | -37.86898, 144.98753 |  |
| 20 | 2 | 100 | 1 | 91 |  |  |  | fragment |  | -37.93191, 145.05007 |  |
| 20 | 2 | 14 | 1 | 477 |  |  |  | fragment |  | -37.91111, 145.12928 |  |
| 20 | 2 | 12 | 1 | 140 |  |  |  | fragment |  | -37.80701, 144.94425 |  |
| 19 | 2 | 22 | 1 | 53 |  |  |  | fragment |  | -37.78325, 145.01201 |  |
| 19 | 2 | 11 | 1 | 961 |  |  |  | fragment |  | -38.0328, 145.26579 |  |
| 18 | 2 | 59 | 2 | 58 |  |  |  | fragment |  | -37.83651, 145.23465 |  |
| 18 | 2 | 48 | 1 | 69 |  |  |  | fragment |  | -37.79708, 144.94075 |  |
| 18 | 2 | 13 | 1 | 53 |  |  |  | fragment |  | -38.10348, 145.17857 |  |
| 18 | 2 | 31 | 1 | 85 |  |  |  | fragment |  | -37.87802, 144.99321 |  |
| 18 | 2 | 11 | 1 | 62 |  |  |  | fragment |  | -37.83378, 144.65261 |  |
| 18 | 2 | 37 | 1 | 166 |  |  |  | fragment |  | -37.84803, 145.23313 |  |
| 18 | 2 | 57 | 2 | 168 |  |  |  | fragment |  | -37.76324, 144.98628 |  |
| 17 | 2 | 198 | 5 | 278 |  |  |  | fragment |  | -37.66975, 144.95788 |  |
| 17 | 2 | 57 | 1 | 93 |  |  |  | fragment |  | -37.70311, 144.95616 |  |
| 16 | 2 | 10 | 2 | 89 |  |  |  | fragment |  | -37.74957, 145.35252 |  |
| 16 | 2 | 40 | 1 | 233 |  |  |  | fragment |  | -37.80683, 144.94342 |  |
| 16 | 2 | 48 | 2 | 121 |  |  |  | fragment |  | -37.8561, 145.26249 |  |
| 16 | 2 | 1 | 1 | 55 |  |  |  | fragment |  | -37.70521, 144.73672 |  |
| 16 | 2 | 246 | 20 | 147 |  |  |  | fragment |  | -37.97454, 145.30167 |  |
| 15 | 2 | 33 | 1 | 56 |  |  |  | fragment |  | -38.0265, 145.31597 |  |
| 15 | 2 | 30 | 2 | 74 |  |  |  | fragment |  | -38.00217, 145.25071 |  |
| 14 | 2 | 41 | 2 | 237 |  |  |  | fragment |  | -37.82862, 144.92299 |  |
| 14 | 2 | 47 | 1 | 1,028 |  |  |  | fragment |  | -37.8077, 144.96381 |  |
| 14 | 2 | 24 | 2 | 54 |  |  |  | fragment |  | -37.85784, 145.23998 |  |
| 14 | 2 | 43 | 1 | 57 |  |  |  | fragment |  | -37.7697, 144.95885 |  |
| 14 | 2 | 17 | 1 | 398 |  |  |  | fragment |  | -37.88642, 145.02169 |  |
| 14 | 2 | 46 | 1 | 60 |  |  |  | fragment |  | -37.84169, 144.96691 |  |
| 14 | 2 | 119 | 5 | 177 |  |  |  | fragment |  | -37.70653, 144.82341 |  |
| 14 | 2 | 27 | 2 | 94 |  |  |  | fragment |  | -38.00911, 145.20178 |  |
| 13 | 2 | 43 | 1 | 300 |  |  |  | fragment |  | -37.81157, 145.15231 |  |
| 12 | 3 | 44 | 1 | 353 |  |  |  | fragment |  | -37.70302, 145.10389 |  |
| 12 | 2 | 33 | 1 | 200 |  |  |  | fragment |  | -37.9132, 145.21711 |  |
| 11 | 2 | 29 | 1 | 122 |  |  |  | fragment |  | -37.78221, 144.93283 |  |
| 11 | 2 | 1 | 1 | 75 |  |  |  | fragment |  | -38.09557, 145.16342 |  |
| 11 | 2 | 43 | 2 | 407 |  |  |  | fragment |  | -37.7923, 144.89915 |  |
| 11 | 2 | 125 | 7 | 210 |  |  |  | fragment |  | -37.6655, 144.75387 |  |
| 11 | 2 | 30 | 1 | 79 |  |  |  | fragment |  | -37.78715, 145.31108 |  |
| 11 | 3 | 9 | 1 | 92 |  |  |  | fragment |  | -37.81665, 144.76732 |  |
| 11 | 2 | 42 | 1 | 176 |  |  |  | fragment |  | -37.82473, 144.95331 |  |
| 11 | 2 | 17 | 1 | 851 |  |  |  | fragment |  | -37.79416, 145.23633 |  |
| 11 | 2 | 42 | 1 | 319 |  |  |  | fragment |  | -37.79767, 145.07512 |  |
| 11 | 2 | 13 | 1 | 626 |  |  |  | fragment |  | -37.8184, 144.94532 |  |
| 11 | 2 | 1 | 1 | 53 |  |  |  | fragment |  | -37.91506, 145.0542 |  |
| 11 | 2 | 12 | 2 | 186 |  |  |  | fragment |  | -37.72923, 145.04354 |  |
| 11 | 2 | 127 | 4 | 186 |  |  |  | fragment |  | -38.09041, 145.16664 |  |
| 11 | 2 | 57 | 2 | 77 |  |  |  | fragment |  | -37.98607, 145.08276 |  |
| 10 | 3 | 51 | 1 | 68 |  |  |  | fragment |  | -37.82278, 144.96848 |  |
| 10 | 3 | 12 | 2 | 60 |  |  |  | fragment |  | -37.7258, 144.79949 |  |
| 10 | 2 | 44 | 1 | 138 |  |  |  | fragment |  | -37.80634, 145.02954 |  |
| 10 | 2 | 47 | 1 | 150 |  |  |  | fragment |  | -37.669, 144.85 |  |
| 10 | 2 | 13 | 1 | 128 |  |  |  | fragment |  | -37.91148, 145.13392 |  |
| 10 | 2 | 23 | 1 | 115 |  |  |  | fragment |  | -37.88612, 144.6991 |  |
| 9 | 2 | 23 | 1 | 757 |  |  |  | fragment |  | -37.84329, 144.93166 |  |
| 8 | 2 | 25 | 1 | 481 |  |  |  | fragment |  | -37.88122, 144.70387 |  |
| 8 | 2 | 23 | 1 | 392 |  |  |  | fragment |  | -38.06833, 145.1427 |  |
| 8 | 2 | 38 | 1 | 56 |  |  |  | fragment |  | -37.82933, 145.05201 |  |
| 8 | 2 | 17 | 1 | 623 |  |  |  | fragment |  | -37.94909, 145.15081 |  |
| 8 | 2 | 50 | 1 | 62 |  |  |  | fragment |  | -37.89845, 145.13389 |  |
| 8 | 3 | 16 | 1 | 58 |  |  |  | fragment |  | -37.80857, 145.34409 |  |
| 8 | 2 | 1 | 1 | 51 |  |  |  | fragment |  | -37.969, 145.19663 |  |
| 7 | 2 | 15 | 1 | 368 |  |  |  | fragment |  | -37.92782, 145.00708 |  |
| 7 | 2 | 57 | 1 | 165 |  |  |  | fragment |  | -37.78786, 145.14532 |  |
| 7 | 2 | 59 | 2 | 180 |  |  |  | fragment |  | -38.1519, 145.16617 |  |
| 7 | 2 | 340 | 6 | 768 |  |  |  | fragment |  | -37.65545, 144.99539 |  |
| 7 | 2 | 24 | 1 | 52 |  |  |  | fragment |  | -37.82769, 144.97742 |  |
| 7 | 2 | 77 | 2 | 145 |  |  |  | fragment |  | -37.90063, 145.19266 |  |
| 7 | 2 | 228 | 1 | 302 |  |  |  | fragment |  | -37.65672, 144.99543 |  |
| 7 | 2 | 126 | 4 | 619 |  |  |  | fragment |  | -37.83124, 145.19145 |  |
| 7 | 2 | 101 | 3 | 67 |  |  |  | fragment |  | -37.66048, 144.79267 |  |
| 6 | 2 | 36 | 1 | 450 |  |  |  | fragment |  | -37.90522, 145.16172 |  |
| 6 | 2 | 99 | 2 | 187 |  |  |  | fragment |  | -37.82321, 144.91275 |  |
| 6 | 2 | 230 | 2 | 61 |  |  |  | fragment |  | -37.65619, 144.9963 |  |
| 6 | 2 | 41 | 2 | 161 |  |  |  | fragment |  | -37.73234, 144.87101 |  |
| 6 | 2 | 160 | 1 | 65 |  |  |  | fragment |  | -37.82412, 144.91303 |  |
| 6 | 2 | 71 | 2 | 836 |  |  |  | fragment |  | -37.82812, 144.90487 |  |
| 6 | 2 | 151 | 1 | 96 |  |  |  | fragment |  | -37.82366, 144.9129 |  |
| 6 | 2 | 15 | 1 | 369 |  |  |  | fragment |  | -37.78511, 145.31473 |  |
| 6 | 2 | 66 | 1 | 1,945 |  |  |  | fragment |  | -37.82243, 144.94584 |  |
| 6 | 2 | 103 | 1 | 71 |  |  |  | fragment |  | -37.8145, 144.95064 |  |
| 5 | 2 | 39 | 1 | 59 |  |  |  | fragment |  | -37.888, 144.73428 |  |
| 5 | 2 | 74 | 1 | 2,594 |  |  |  | fragment |  | -37.98722, 145.21873 |  |
| 4 | 2 | 90 | 2 | 1,073 |  |  |  | fragment |  | -37.77177, 144.88787 |  |
| 4 | 2 | 217 | 4 | 108 |  |  |  | fragment |  | -37.79072, 144.74768 |  |
| 4 | 2 | 34 | 1 | 92 |  |  |  | fragment |  | -37.79538, 144.9643 |  |
| 3 | 2 | 10 | 1 | 277 |  |  |  | fragment |  | -37.90414, 145.3316 |  |
| 3 | 3 | 54 | 1 | 244 |  |  |  | fragment |  | -37.79798, 145.07603 |  |
| 3 | 2 | 58 | 1 | 58 |  |  |  | fragment |  | -37.82749, 144.84737 |  |
| 3 | 2 | 7 | 1 | 66 |  |  |  | fragment |  | -37.84374, 144.95121 |  |
| 2 | 2 | 9 | 2 | 222 |  |  |  | fragment |  | -38.02252, 145.18145 |  |
| 2 | 2 | 1 | 1 | 70 |  |  |  | fragment |  | -37.92934, 145.12721 |  |
| 2 | 2 | 20 | 1 | 264 |  |  |  | fragment |  | -38.01756, 145.10197 |  |
| 1 | 2 | 19 | 1 | 970 |  |  |  | fragment |  | -37.98701, 145.21673 |  |
| 1 | 2 | 62 | 2 | 112 |  |  |  | fragment |  | -37.92699, 145.00797 |  |

#### Sydney (743 pieces; network b6086ece15)

| length (m) | nodes | main (m) | cells | weight | e | s | w | R2 | what it is | lat, lon | stops on it (a day) |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| 74,547 | 315 | 2 | 2903 | 261 |  |  | **5** | place | Pittwater's western shore and Ku-ring-gai Chase west of Church Point (five wharves) | -33.62277, 151.26901 |  |
| 45,215 | 269 | 98 | 578 | 469 |  | 1 |  | place | footpaths and tracks by Grose Vale and Yarramundi (by position; no stop within 1 km) | -33.60076, 150.66727 |  |
| 39,152 | 183 | 94 | 1340 | 128 |  |  |  | place | Ku-ring-gai Chase's roads and tracks by Akuna Bay (by position) | -33.63888, 151.22375 |  |
| 35,295 | 86 | 1,752 | 0 | 0 |  |  |  | place | Blue Mountains tracks south of Katoomba (by position) | -33.91429, 150.29143 |  |
| 32,119 | 89 | 1,783 | 0 | 0 |  |  |  | place | Nattai and Burragorang tracks (by position) | -34.12407, 150.39694 |  |
| **25 km** | | | | | | | | | **the line: above, places by length; below, fragments but for a piece with a wharf beyond 150 m of the main piece** | | |
| 18,713 | 71 | 57 | 404 | 67 |  |  |  | fragment | Camden Park, by Camden South (by position) | -34.09197, 150.71905 |  |
| 17,948 | 90 | 193 | 197 | 76 |  |  |  | fragment | The Oaks, Montpellier Drive | -34.1031, 150.5533 |  |
| 17,280 | 368 | 235 | 68 | 1,457 |  |  |  | fragment | Macquarie Links, the golf estate at Macquarie Fields (by position) | -33.98058, 150.87252 |  |
| 14,259 | 50 | 1,497 | 15 | 8 |  |  |  | fragment |  | -33.59276, 150.62519 |  |
| 13,943 | 134 | 1,959 | 484 | 6 |  |  |  | fragment |  | -33.99132, 150.95064 |  |
| 13,333 | 57 | 14 | 0 | 0 |  |  |  | fragment |  | -33.58696, 150.27148 |  |
| 12,278 | 205 | 349 | 67 | 693 |  |  | **5** | place | Scotland Island | -33.63964, 151.2915 |  |
| 11,033 | 66 | 255 | 206 | 10 |  |  |  | fragment |  | -34.09915, 150.73191 |  |
| 10,829 | 29 | 848 | 0 | 0 |  |  |  | fragment |  | -33.59476, 150.37933 |  |
| 9,726 | 216 | 18 | 93 | 182 |  |  |  | fragment | Denham Court | -33.98865, 150.84735 | Campbelltown Rd at Dickson Rd, DENHAM COURT (bus, 10); Campbelltown Rd opp Dickson Rd, DENHAM COURT (bus, 1) |
| 8,246 | 260 | 305 | 28 | 37 |  |  | **1** | place | Cockatoo Island | -33.8477, 151.17227 | Cockatoo Island Wharf (rail, 1,790) |
| 7,842 | 19 | 14,745 | 0 | 0 |  |  |  | fragment |  | -34.1054, 150.25095 |  |
| 7,521 | 29 | 40 | 64 | 550 |  |  |  | fragment |  | -33.9461, 150.96437 |  |
| 7,396 | 28 | 36 | 42 | 408 |  |  |  | fragment |  | -34.00771, 150.84503 | Stennett Rd after Williamson Rd, INGLEBURN (bus, 7) |
| 7,021 | 96 | 1 | 23 | 1,268 |  | 2 |  | fragment | Chullora, Muir Road | -33.8925, 151.04337 | Muir Rd after Dasea St, CHULLORA (bus, 20); Muir Rd opp Dasea St, CHULLORA (bus, 5) |
| 6,686 | 91 | 9 | 3 | 60 |  | 1 |  | fragment | North Head's Quarantine Station | -33.81628, 151.28821 | Quarantine Station, North Head Scenic Dr, MANLY (bus, 19) |
| 6,089 | 205 | 13 | 22 | 346 |  |  |  | fragment |  | -33.95887, 150.82245 |  |
| 5,916 | 26 | 22 | 152 | 70 |  |  |  | fragment |  | -33.80919, 150.66255 |  |
| 5,699 | 17 | 437 | 126 | 9 |  |  |  | fragment |  | -33.89832, 150.7223 |  |
| 5,602 | 140 | 7 | 61 | 240 |  |  |  | fragment |  | -33.94298, 151.1854 |  |
| 5,303 | 17 | 31 | 117 | 21 |  |  |  | fragment |  | -33.71579, 150.52946 |  |
| 4,652 | 90 | 24 | 69 | 415 |  |  |  | fragment |  | -33.67605, 150.61734 |  |
| 4,547 | 159 | 28 | 44 | 469 |  |  |  | fragment |  | -33.92915, 150.99627 | Nancy Ellis Leebold Dr at Milperra Rd, MILPERRA (bus, 1) |
| 4,374 | 50 | 28 | 14 | 69 |  |  |  | fragment |  | -33.60382, 150.76054 |  |
| 4,242 | 48 | 40 | 100 | 113 |  |  |  | fragment |  | -33.78993, 150.75568 | Lansdowne Rd after Samuel Marsden Rd, ORCHARD HILLS (bus, 1) |
| 4,051 | 206 | 11 | 13 | 1,311 |  |  |  | fragment |  | -33.7232, 151.02043 |  |
| 4,017 | 25 | 44 | 12 | 2 |  | 2 |  | fragment |  | -33.79472, 151.15218 | Delhi Rd opp Northern Suburbs Memorial Gardens, NORTH RYDE (bus, 8); Northern Suburbs Memorial Gardens, Delhi Rd, NORTH RYDE (bus, 8) |
| 3,901 | 15 | 38 | 47 | 238 |  | 1 |  | fragment |  | -33.6501, 150.78164 | The Northern Rd opp Francis Greenway Correctional Complex, LONDONDERRY (bus, 4) |
| 3,799 | 101 | 5 | 14 | 545 |  |  |  | fragment |  | -33.77673, 150.74909 | Gipps St before Sunflower Dr, CLAREMONT MEADOWS (bus, 0) |
| 3,496 | 191 | 74 | 0 | 0 |  | 8 |  | fragment |  | -34.10162, 150.76767 |  |
| 3,487 | 21 | 22 | 31 | 69 |  |  |  | fragment |  | -33.72916, 150.86823 |  |
| 3,380 | 72 | 81 | 17 | 2,034 |  |  |  | fragment |  | -33.76948, 150.95628 |  |
| 3,314 | 146 | 13 | 10 | 696 |  | 2 |  | fragment |  | -33.78283, 150.82003 | Cloyton Rd at Sterling Rd, MINCHINBURY (bus, 1); Cloyton Rd at Sterling Rd, MINCHINBURY (bus, 0) |
| 3,288 | 32 | 172 | 62 | 131 |  |  |  | fragment |  | -33.68871, 150.74008 |  |
| 2,883 | 10 | 286 | 169 | 106 |  |  |  | fragment |  | -33.70939, 150.64379 |  |
| 2,770 | 22 | 280 | 108 | 96 |  |  |  | fragment |  | -33.94394, 150.72395 |  |
| 2,506 | 29 | 1,480 | 0 | 0 |  |  | **1** | place | Great Mackerel Beach | -33.59066, 151.29975 |  |
| 2,474 | 39 | 24 | 8 | 70 |  |  |  | fragment |  | -33.64173, 150.28439 |  |
| 2,339 | 41 | 14 | 8 | 746 |  |  |  | fragment |  | -33.76789, 150.95602 |  |
| 2,324 | 44 | 29 | 59 | 351 |  |  |  | fragment |  | -34.05864, 150.79672 |  |
| 2,297 | 11 | 24 | 143 | 278 |  |  |  | fragment |  | -33.89252, 150.76139 |  |
| 2,224 | 35 | 12 | 34 | 310 |  |  |  | fragment |  | -33.93363, 150.86586 |  |
| 2,096 | 24 | 14 | 4 | 68 |  |  |  | fragment |  | -33.95018, 151.10753 |  |
| 2,094 | 12 | 92 | 24 | 71 |  |  |  | fragment |  | -33.71768, 150.86251 |  |
| 2,093 | 38 | 14 | 20 | 260 |  |  |  | fragment |  | -34.07368, 150.69242 |  |
| 2,063 | 33 | 12 | 7 | 356 |  |  |  | fragment |  | -33.84332, 150.93971 |  |
| 1,756 | 22 | 7 | 5 | 949 |  |  |  | fragment |  | -34.05439, 150.82187 |  |
| 1,720 | 167 | 7 | 2 | 127 |  |  |  | fragment |  | -33.88403, 151.20658 |  |
| 1,649 | 12 | 52 | 26 | 243 |  |  |  | fragment |  | -33.68472, 151.25672 |  |
| 1,640 | 54 | 13 | 25 | 554 |  |  |  | fragment |  | -33.72345, 150.87187 |  |
| 1,608 | 40 | 62 | 14 | 185 |  | 3 |  | fragment |  | -33.89491, 151.03717 | Rookwood Rd opp William Holmes St, YAGOONA (bus, 13); Rookwood Rd after William Holmes St, YAGOONA (bus, 13) |
| 1,604 | 25 | 44 | 10 | 266 |  |  |  | fragment |  | -33.80142, 150.8875 |  |
| 1,603 | 11 | 105 | 7 | 310 |  |  |  | fragment |  | -33.70752, 151.20592 |  |
| 1,568 | 7 | 64 | 74 | 66 |  |  |  | fragment |  | -34.04193, 150.78371 |  |
| 1,476 | 10 | 26 | 6 | 76 |  |  |  | fragment |  | -33.807, 150.95963 |  |
| 1,469 | 9 | 47 | 11 | 151 |  |  |  | fragment |  | -33.94739, 150.96229 |  |
| 1,458 | 16 | 15 | 6 | 2,361 |  |  |  | fragment |  | -33.92438, 151.17675 |  |
| 1,428 | 6 | 20 | 5 | 398 |  |  |  | fragment |  | -33.81684, 150.79616 |  |
| 1,418 | 32 | 25 | 28 | 55 |  |  |  | fragment |  | -33.59981, 150.78135 |  |
| 1,303 | 14 | 5 | 4 | 131 |  |  |  | fragment |  | -33.72539, 151.04116 |  |
| 1,274 | 22 | 52 | 4 | 76 |  |  |  | fragment |  | -33.85742, 151.07436 |  |
| 1,269 | 26 | 20 | 8 | 70 |  |  |  | fragment |  | -33.71179, 150.31633 |  |
| 1,266 | 35 | 13 | 4 | 524 |  |  |  | fragment |  | -33.91884, 151.18576 |  |
| 1,254 | 4 | 42 | 27 | 132 |  |  |  | fragment |  | -33.64528, 150.78496 |  |
| 1,236 | 6 | 12 | 20 | 132 |  |  |  | fragment |  | -33.98706, 150.80388 |  |
| 1,208 | 28 | 17 | 6 | 475 |  |  |  | fragment |  | -33.76921, 150.82543 |  |
| 1,184 | 7 | 77 | 56 | 63 |  |  |  | fragment |  | -33.78382, 150.72968 |  |
| 1,173 | 19 | 215 | 14 | 280 |  |  |  | fragment |  | -33.85162, 151.19757 |  |
| 1,172 | 24 | 21 | 48 | 59 |  |  |  | fragment |  | -33.72075, 150.68412 |  |
| 1,162 | 40 | 22 | 22 | 42 |  | 1 |  | fragment |  | -33.92925, 150.96828 | Newbridge Rd opp Riverside Rd, MOOREBANK (bus, 2) |
| 1,152 | 17 | 27 | 3 | 60 |  |  |  | fragment |  | -33.93819, 151.2118 |  |
| 1,077 | 52 | 57 | 7 | 50 |  |  |  | fragment |  | -34.05478, 150.67158 |  |
| 1,046 | 4 | 31 | 19 | 129 |  |  |  | fragment |  | -33.94864, 151.2162 |  |
| 1,036 | 25 | 11 | 7 | 460 |  |  |  | fragment |  | -33.76543, 150.73805 |  |
| 1,008 | 32 | 13 | 7 | 69 |  |  |  | fragment |  | -33.99067, 150.84479 |  |
| 993 | 26 | 16 | 2 | 101 |  |  |  | fragment |  | -33.95377, 150.8637 |  |
| 993 | 35 | 44 | 13 | 200 |  |  |  | fragment |  | -33.80476, 150.92443 |  |
| 981 | 34 | 17 | 7 | 211 |  |  |  | fragment |  | -33.79187, 151.01752 | Redeemer Baptist School, Masons Dr, NORTH PARRAMATTA (bus, 39); Masons Dr opp Centre For Ministry, NORTH PARRAMATTA (bus, 2) |
| 980 | 4 | 56 | 9 | 89 |  |  |  | fragment |  | -34.02285, 151.2136 |  |
| 974 | 17 | 13 | 3 | 63 |  |  |  | fragment |  | -33.76894, 150.84577 |  |
| 922 | 13 | 11 | 3 | 69 |  |  |  | fragment |  | -33.75807, 151.25242 | Goroka Park, Ethie Rd, BEACON HILL (bus, 1); Ethie Rd opp Goroka Park, BEACON HILL (bus, 0) |
| 908 | 4 | 23 | 8 | 445 |  |  |  | fragment |  | -33.78383, 151.13272 |  |
| 897 | 30 | 156 | 8 | 165 |  | 1 |  | fragment |  | -33.79027, 151.01696 | Tara Anglican School for Girls, Denistone Rd, NORTH PARRAMATTA (bus, 22) |
| 869 | 32 | 11 | 1 | 147 |  |  |  | fragment |  | -33.8698, 151.11661 |  |
| 791 | 6 | 10 | 6 | 134 |  |  |  | fragment |  | -33.69683, 151.21687 |  |
| 787 | 3 | 161 | 22 | 63 |  |  |  | fragment |  | -33.70401, 150.55407 |  |
| 779 | 11 | 58 | 4 | 124 |  |  |  | fragment |  | -33.61662, 150.81325 |  |
| 777 | 6 | 14 | 5 | 77 |  |  |  | fragment |  | -33.98654, 150.86794 |  |
| 762 | 4 | 27 | 18 | 157 |  |  |  | fragment |  | -33.9143, 151.23211 |  |
| 747 | 5 | 140 | 2 | 122 |  |  |  | fragment |  | -33.80415, 150.91869 |  |
| 716 | 4 | 35 | 5 | 333 |  |  |  | fragment |  | -33.92618, 150.87362 |  |
| 702 | 17 | 27 | 3 | 111 |  |  |  | fragment |  | -34.02117, 150.83713 |  |
| 702 | 19 | 79 | 3 | 465 |  |  |  | fragment |  | -33.96149, 151.25322 |  |
| 698 | 11 | 226 | 36 | 112 |  |  |  | fragment |  | -33.94515, 151.18416 |  |
| 693 | 14 | 72 | 3 | 153 |  |  |  | fragment |  | -33.67985, 151.30886 |  |
| 692 | 3 | 78 | 5 | 537 |  |  |  | fragment |  | -34.03386, 150.75144 |  |
| 684 | 8 | 66 | 4 | 551 |  |  |  | fragment |  | -34.03087, 151.13033 |  |
| 683 | 37 | 49 | 1 | 1 |  | 1 |  | fragment |  | -33.63039, 150.27739 | Mountains Christian College Bus Bay, BLACKHEATH (bus, 48) |
| 674 | 14 | 90 | 10 | 759 |  |  |  | fragment |  | -33.74805, 151.13485 |  |
| 671 | 8 | 10 | 2 | 276 |  |  |  | fragment |  | -33.67777, 151.28729 |  |
| 669 | 20 | 556 | 0 | 0 |  |  | **1** | place | Shark Island | -33.85936, 151.2579 |  |
| 668 | 2 | 143 | 26 | 86 |  |  |  | fragment |  | -33.63012, 150.79108 |  |
| 666 | 4 | 18 | 3 | 126 |  |  |  | fragment |  | -33.72972, 151.05728 |  |
| 662 | 15 | 99 | 4 | 232 |  |  |  | fragment |  | -33.70892, 150.95174 |  |
| 660 | 24 | 12 | 2 | 631 |  |  |  | fragment |  | -33.73144, 150.97073 |  |
| 658 | 20 | 16 | 3 | 981 |  |  |  | fragment |  | -33.78435, 151.12134 |  |
| 653 | 21 | 62 | 3 | 160 |  |  |  | fragment |  | -33.80749, 151.05076 |  |
| 639 | 10 | 28 | 5 | 381 |  |  |  | fragment |  | -33.84547, 150.87498 |  |
| 629 | 8 | 44 | 5 | 228 |  |  |  | fragment |  | -33.74173, 150.69134 |  |
| 627 | 11 | 35 | 2 | 271 |  |  |  | fragment |  | -33.76334, 151.26099 |  |
| 594 | 14 | 24 | 4 | 259 |  |  |  | fragment |  | -33.81937, 150.783 |  |
| 580 | 2 | 90 | 1 | 64 |  |  |  | fragment |  | -33.74141, 150.76161 |  |
| 577 | 7 | 40 | 2 | 76 |  |  |  | fragment |  | -33.85852, 151.07626 |  |
| 567 | 9 | 14 | 7 | 558 |  |  |  | fragment |  | -33.96116, 151.21686 |  |
| 559 | 10 | 20 | 6 | 143 |  |  |  | fragment |  | -34.04793, 151.09517 |  |
| 546 | 4 | 13 | 4 | 79 |  |  |  | fragment |  | -33.92222, 151.21536 |  |
| 540 | 22 | 14 | 4 | 123 |  |  |  | fragment |  | -33.73995, 151.00569 |  |
| 535 | 7 | 9 | 1 | 220 |  |  |  | fragment |  | -33.73224, 150.97378 |  |
| 530 | 11 | 24 | 9 | 76 |  |  |  | fragment |  | -33.68982, 151.26964 |  |
| 511 | 2 | 54 | 9 | 99 |  |  |  | fragment |  | -33.63771, 150.78513 |  |
| 511 | 10 | 29 | 4 | 3,756 |  | 1 |  | fragment |  | -33.91579, 151.03886 | Bankstown Central, North Tce, Stand F, BANKSTOWN (bus, 13) |
| 509 | 7 | 60 | 4 | 173 |  |  |  | fragment |  | -33.77694, 151.10476 |  |
| 506 | 3 | 205 | 13 | 101 |  |  |  | fragment |  | -34.04989, 150.67441 |  |
| 501 | 7 | 37 | 7 | 1,088 |  |  |  | fragment |  | -33.86047, 150.90369 |  |
| 495 | 19 | 20 | 3 | 75 |  |  |  | fragment |  | -33.71915, 150.9354 |  |
| 493 | 27 | 25 | 1 | 90 |  |  |  | fragment |  | -33.74587, 150.77924 |  |
| 489 | 18 | 88 | 4 | 69 |  |  |  | fragment |  | -33.74571, 151.24846 |  |
| 489 | 6 | 17 | 4 | 388 |  |  |  | fragment |  | -33.94544, 151.03266 |  |
| 488 | 8 | 5 | 1 | 107 |  |  |  | fragment |  | -33.72931, 150.92193 |  |
| 484 | 3 | 5 | 1 | 81 |  |  |  | fragment |  | -34.03904, 150.82873 |  |
| 478 | 7 | 50 | 5 | 306 |  |  |  | fragment |  | -33.85049, 150.88882 |  |
| 473 | 7 | 60 | 2 | 91 |  |  |  | fragment |  | -33.93246, 150.99663 |  |
| 470 | 2 | 9 | 3 | 288 |  |  |  | fragment |  | -33.9197, 150.9655 |  |
| 460 | 22 | 14 | 3 | 76 |  |  |  | fragment |  | -33.90733, 151.05354 |  |
| 460 | 8 | 24 | 1 | 28 |  | 1 |  | fragment |  | -34.04209, 150.7522 | Narellan Rd opp Alamein Ave, SMEATON GRANGE (bus, 25) |
| 457 | 2 | 54 | 5 | 89 |  |  |  | fragment |  | -34.05457, 151.09281 |  |
| 456 | 24 | 14 | 1 | 402 |  |  |  | fragment |  | -33.75333, 151.24836 |  |
| 455 | 8 | 37 | 4 | 1,174 |  |  |  | fragment |  | -33.77912, 151.11371 |  |
| 441 | 22 | 42 | 10 | 287 |  |  |  | fragment |  | -33.81249, 150.92302 |  |
| 438 | 19 | 12 | 3 | 61 |  |  |  | fragment |  | -33.73812, 151.02864 |  |
| 436 | 5 | 23 | 2 | 77 |  |  |  | fragment |  | -33.77771, 151.10947 |  |
| 425 | 27 | 127 | 4 | 65 |  |  |  | fragment |  | -33.68757, 151.22478 |  |
| 420 | 10 | 29 | 4 | 63 |  |  |  | fragment |  | -33.72724, 150.68315 |  |
| 414 | 5 | 84 | 4 | 52 |  |  |  | fragment |  | -33.66107, 151.13383 |  |
| 411 | 11 | 1 | 1 | 85 |  |  |  | fragment |  | -34.02846, 151.0566 |  |
| 410 | 21 | 37 | 2 | 66 |  |  |  | fragment |  | -33.6863, 151.22577 |  |
| 404 | 5 | 21 | 3 | 69 |  |  |  | fragment |  | -33.68491, 151.1164 |  |
| 403 | 6 | 1,629 | 0 | 0 |  |  | **1** | place | Currawong Beach | -33.59652, 151.29896 |  |
| 400 | 2 | 212 | 2 | 406 |  |  |  | fragment |  | -33.80735, 150.93038 |  |
| 397 | 3 | 49 | 4 | 163 |  | 1 |  | fragment |  | -33.99794, 151.11605 | Princes Hwy opp Blake Ave, BLAKEHURST (bus, 17) |
| 394 | 5 | 39 | 5 | 1,087 |  |  |  | fragment |  | -33.6722, 151.30475 |  |
| 385 | 6 | 382 | 22 | 52 |  |  |  | fragment |  | -33.68573, 150.7336 |  |
| 381 | 29 | 17 | 1 | 70 |  |  |  | fragment |  | -33.86208, 151.04364 |  |
| 379 | 3 | 95 | 6 | 90 |  |  |  | fragment |  | -33.90384, 151.22092 |  |
| 378 | 19 | 86 | 3 | 88 |  |  |  | fragment |  | -33.80258, 150.93592 |  |
| 359 | 2 | 77 | 3 | 934 |  |  |  | fragment |  | -33.89814, 151.04692 |  |
| 353 | 2 | 58 | 4 | 140 |  |  |  | fragment |  | -33.67283, 150.58848 |  |
| 352 | 10 | 22 | 2 | 147 |  |  |  | fragment |  | -33.71385, 151.10729 |  |
| 351 | 2 | 28 | 2 | 60 |  |  |  | fragment |  | -33.84626, 150.87529 |  |
| 350 | 27 | 275 | 12 | 11 |  | 1 |  | fragment |  | -34.00847, 150.89716 | 42 Wills Rd, LONG POINT 2564 (bus, 1) |
| 350 | 2 | 19 | 1 | 68 |  |  |  | fragment |  | -33.92406, 151.17828 |  |
| 346 | 40 | 38 | 1 | 359 |  |  |  | fragment |  | -33.87659, 151.22297 |  |
| 346 | 2 | 831 | 112 | 55 |  |  |  | fragment |  | -33.85905, 150.66689 |  |
| 341 | 10 | 46 | 4 | 104 |  |  |  | fragment |  | -33.69713, 150.36294 |  |
| 339 | 24 | 20 | 3 | 180 |  |  |  | fragment |  | -33.72922, 151.16487 |  |
| 336 | 15 | 0 | 2 | 72 |  |  |  | fragment |  | -33.78739, 151.16202 |  |
| 330 | 2 | 47 | 4 | 580 |  |  |  | fragment |  | -33.90913, 150.9211 |  |
| 327 | 3 | 76 | 5 | 336 |  |  |  | fragment |  | -33.70257, 151.02812 |  |
| 314 | 2 | 37 | 2 | 84 |  |  |  | fragment |  | -33.88567, 151.22517 |  |
| 314 | 2 | 17 | 3 | 96 |  |  |  | fragment |  | -33.77125, 151.10778 |  |
| 312 | 14 | 13 | 1 | 51 |  |  |  | fragment |  | -33.75988, 150.82799 |  |
| 310 | 3 | 65 | 2 | 356 |  |  |  | fragment |  | -33.96051, 151.06374 |  |
| 310 | 2 | 30 | 1 | 424 |  |  |  | fragment |  | -34.07184, 150.8067 |  |
| 309 | 5 | 34 | 5 | 368 |  |  |  | fragment |  | -33.83228, 151.04379 |  |
| 307 | 8 | 38 | 3 | 261 |  |  |  | fragment |  | -33.94579, 151.21245 |  |
| 307 | 8 | 26 | 7 | 60 |  |  |  | fragment |  | -33.67394, 150.61446 | Winmalee HS, WINMALEE (bus, 143) |
| 304 | 2 | 49 | 3 | 784 |  |  |  | fragment |  | -33.86725, 150.91092 |  |
| 304 | 2 | 19 | 4 | 95 |  |  |  | fragment |  | -33.96329, 150.88067 |  |
| 304 | 2 | 25 | 2 | 370 |  |  |  | fragment |  | -33.83597, 151.0254 |  |
| 303 | 2 | 50 | 1 | 63 |  |  |  | fragment |  | -34.01985, 151.12023 |  |
| 303 | 2 | 56 | 2 | 179 |  |  |  | fragment |  | -33.92752, 151.14623 |  |
| 302 | 3 | 19 | 4 | 57 |  |  |  | fragment |  | -33.72646, 151.01622 |  |
| 300 | 24 | 37 | 8 | 7 |  | 2 |  | fragment |  | -34.0061, 150.89674 | Wills Rd before Oakley Rd, LONG POINT 2564 (bus, 1); Wills Rd after Oakley Rd, LONG POINT 2564 (bus, 0) |
| 296 | 2 | 125 | 5 | 52 |  |  |  | fragment |  | -33.72738, 151.15539 |  |
| 294 | 9 | 24 | 4 | 112 |  |  |  | fragment |  | -33.85014, 151.15956 |  |
| 293 | 15 | 20 | 3 | 235 |  |  |  | fragment |  | -34.02961, 151.08324 |  |
| 292 | 2 | 95 | 6 | 68 |  |  |  | fragment |  | -33.76968, 151.01484 |  |
| 292 | 3 | 26 | 1 | 51 |  |  |  | fragment |  | -33.72737, 151.03606 |  |
| 291 | 14 | 36 | 4 | 294 |  |  |  | fragment |  | -33.69211, 151.09313 |  |
| 291 | 2 | 107 | 7 | 396 |  |  |  | fragment |  | -33.76011, 150.77332 |  |
| 288 | 6 | 67 | 5 | 83 |  |  |  | fragment |  | -34.08626, 150.56818 |  |
| 287 | 6 | 58 | 4 | 57 |  |  |  | fragment |  | -33.76246, 151.08255 |  |
| 286 | 3 | 84 | 3 | 617 |  |  |  | fragment |  | -33.75547, 151.24828 |  |
| 285 | 8 | 15 | 2 | 95 |  |  |  | fragment |  | -33.93133, 150.99902 |  |
| 283 | 26 | 10 | 4 | 56 |  |  |  | fragment |  | -33.96293, 150.94271 |  |
| 282 | 3 | 0 | 2 | 293 |  |  |  | fragment |  | -33.76964, 150.81629 |  |
| 281 | 3 | 78 | 2 | 61 |  |  |  | fragment |  | -33.71807, 151.03254 |  |
| 280 | 2 | 1 | 1 | 55 |  |  |  | fragment |  | -33.87377, 151.01427 |  |
| 279 | 3 | 25 | 1 | 92 |  |  |  | fragment |  | -33.92397, 151.20963 |  |
| 277 | 3 | 66 | 5 | 263 |  |  |  | fragment |  | -33.87153, 151.00451 |  |
| 276 | 10 | 44 | 3 | 110 |  |  |  | fragment |  | -33.69096, 150.54386 |  |
| 276 | 6 | 42 | 5 | 90 |  |  |  | fragment |  | -33.86241, 150.99501 |  |
| 274 | 14 | 19 | 3 | 102 |  |  |  | fragment |  | -33.79295, 150.97671 |  |
| 272 | 4 | 27 | 3 | 50 |  |  |  | fragment |  | -33.72226, 150.34263 |  |
| 272 | 2 | 33 | 5 | 69 |  |  |  | fragment |  | -33.69239, 151.21922 |  |
| 270 | 3 | 51 | 3 | 203 |  |  |  | fragment |  | -34.05541, 150.81777 |  |
| 270 | 8 | 25 | 5 | 112 |  |  |  | fragment |  | -33.78086, 151.13427 |  |
| 266 | 9 | 32 | 2 | 64 |  |  |  | fragment |  | -33.92963, 151.00057 |  |
| 266 | 10 | 47 | 2 | 87 |  |  |  | fragment |  | -33.76628, 150.6174 | Glenbrook Public School, Woodville St, GLENBROOK (bus, 48) |
| 265 | 3 | 171 | 6 | 83 |  |  |  | fragment |  | -33.74558, 151.01689 |  |
| 262 | 9 | 12 | 3 | 60 |  |  |  | fragment |  | -34.07504, 151.05634 |  |
| 262 | 3 | 54 | 3 | 54 |  |  |  | fragment |  | -33.66886, 151.12022 |  |
| 262 | 9 | 63 | 2 | 76 |  |  |  | fragment |  | -33.95641, 151.00739 |  |
| 261 | 5 | 16 | 3 | 137 |  |  |  | fragment |  | -33.7241, 150.92427 |  |
| 259 | 6 | 18 | 4 | 81 |  |  |  | fragment |  | -33.85919, 151.07227 |  |
| 258 | 8 | 16 | 1 | 204 |  |  |  | fragment |  | -33.73017, 150.90251 |  |
| 258 | 4 | 123 | 4 | 81 |  |  |  | fragment |  | -33.69913, 151.11635 |  |
| 255 | 2 | 19 | 2 | 186 |  |  |  | fragment |  | -33.89929, 151.2434 |  |
| 254 | 3 | 11 | 4 | 67 |  |  |  | fragment |  | -33.73219, 151.22707 |  |
| 253 | 2 | 45 | 1 | 129 |  |  |  | fragment |  | -34.04251, 150.75379 |  |
| 249 | 2 | 35 | 1 | 270 |  |  |  | fragment |  | -33.8465, 151.0436 |  |
| 241 | 7 | 9 | 2 | 54 |  |  |  | fragment |  | -33.82535, 151.16993 |  |
| 240 | 6 | 101 | 1 | 42 |  |  | **1** | fragment | a shared path on Johnstons Bay, between Balmain East and Pyrmont (by position) | -33.86173, 151.18594 |  |
| 238 | 2 | 65 | 1 | 147 |  |  |  | fragment |  | -33.8131, 151.04003 |  |
| 238 | 9 | 58 | 3 | 109 |  |  |  | fragment |  | -33.92655, 151.22431 |  |
| 236 | 4 | 18 | 2 | 54 |  |  |  | fragment |  | -33.95834, 151.05782 |  |
| 234 | 4 | 5 | 1 | 92 |  |  |  | fragment |  | -33.93614, 151.06957 |  |
| 234 | 3 | 97 | 5 | 99 |  |  |  | fragment |  | -33.73626, 151.028 |  |
| 233 | 4 | 16 | 3 | 162 |  |  |  | fragment |  | -33.75397, 150.91454 |  |
| 232 | 5 | 3 | 2 | 179 |  |  |  | fragment |  | -33.82713, 151.02071 |  |
| 232 | 2 | 13 | 1 | 66 |  |  |  | fragment |  | -33.91923, 151.13353 |  |
| 231 | 2 | 82 | 2 | 55 |  |  |  | fragment |  | -33.93505, 151.2002 |  |
| 231 | 9 | 35 | 3 | 564 |  |  |  | fragment |  | -34.05357, 150.82058 |  |
| 230 | 2 | 84 | 1 | 123 |  |  |  | fragment |  | -33.91766, 150.83917 |  |
| 219 | 9 | 46 | 2 | 152 |  |  |  | fragment |  | -33.85595, 150.9381 |  |
| 218 | 3 | 21 | 1 | 478 |  |  |  | fragment |  | -33.91974, 151.09898 |  |
| 217 | 15 | 96 | 5 | 53 |  |  |  | fragment |  | -33.69457, 150.57935 |  |
| 216 | 3 | 16 | 1 | 103 |  |  |  | fragment |  | -33.81414, 151.01523 |  |
| 214 | 5 | 7 | 1 | 30 |  | 1 |  | fragment |  | -33.80738, 151.22956 | Sailors Bay Rd opp Clive Park, NORTHBRIDGE (bus, 0) |
| 213 | 7 | 34 | 2 | 88 |  |  |  | fragment |  | -33.95669, 150.99193 | East Hills Girls Technology High School, Lucas Rd, EAST HILLS (bus, 48) |
| 212 | 16 | 66 | 2 | 125 |  |  |  | fragment |  | -33.81966, 150.95164 |  |
| 212 | 2 | 71 | 2 | 56 |  |  |  | fragment |  | -34.03331, 150.813 |  |
| 212 | 2 | 30 | 2 | 69 |  |  |  | fragment |  | -33.9101, 150.92326 |  |
| 212 | 5 | 27 | 2 | 5 |  | 1 |  | fragment |  | -33.70644, 150.52668 | Great Western Hwy opp Bellevue Rd, FAULCONBRIDGE (bus, 7) |
| 212 | 2 | 70 | 2 | 104 |  |  |  | fragment |  | -33.74416, 151.26689 |  |
| 209 | 14 | 1 | 1 | 80 | 1 |  |  | fragment |  | -34.07199, 150.7971 | Macarthur Station (rail, 5,491) |
| 208 | 6 | 48 | 1 | 107 |  |  |  | fragment |  | -33.94474, 151.14844 |  |
| 207 | 2 | 39 | 1 | 60 |  |  |  | fragment |  | -33.71965, 150.94306 |  |
| 205 | 11 | 22 | 2 | 69 |  |  |  | fragment |  | -34.00598, 151.00949 |  |
| 202 | 6 | 108 | 4 | 166 |  |  |  | fragment |  | -33.81255, 150.95448 |  |
| 199 | 2 | 40 | 1 | 315 |  |  |  | fragment |  | -33.89083, 151.18148 |  |
| 199 | 3 | 65 | 3 | 456 |  |  |  | fragment |  | -33.772, 151.01016 |  |
| 196 | 3 | 63 | 4 | 61 |  |  |  | fragment |  | -33.7954, 151.23769 |  |
| 195 | 2 | 50 | 2 | 201 |  |  |  | fragment |  | -33.90881, 150.94046 |  |
| 195 | 2 | 83 | 2 | 59 |  |  |  | fragment |  | -33.73227, 151.15496 |  |
| 192 | 12 | 318 | 11 | 55 |  |  |  | fragment |  | -33.91025, 151.23099 |  |
| 192 | 14 | 26 | 1 | 187 |  |  |  | fragment |  | -33.7449, 150.69035 |  |
| 191 | 5 | 86 | 4 | 66 |  |  |  | fragment |  | -33.84277, 150.89692 |  |
| 191 | 5 | 37 | 2 | 197 |  |  |  | fragment |  | -33.72885, 150.97531 |  |
| 191 | 5 | 67 | 5 | 377 |  |  |  | fragment |  | -34.03903, 150.76254 |  |
| 190 | 2 | 49 | 1 | 81 |  |  |  | fragment |  | -33.84231, 151.20877 |  |
| 188 | 3 | 18 | 1 | 94 |  |  |  | fragment |  | -33.81288, 150.96176 |  |
| 186 | 16 | 2 | 1 | 92 |  |  |  | fragment |  | -33.76836, 150.82213 |  |
| 186 | 10 | 23 | 3 | 600 |  |  |  | fragment |  | -33.84017, 151.19496 |  |
| 185 | 21 | 35 | 2 | 98 |  |  |  | fragment |  | -33.96386, 150.99645 |  |
| 183 | 4 | 59 | 6 | 139 |  | 1 |  | fragment |  | -33.6666, 150.90033 | Windsor Rd at Nelson Rd, BOX HILL (bus, 19) |
| 181 | 2 | 158 | 1 | 235 |  |  |  | fragment |  | -33.96139, 151.25225 |  |
| 180 | 2 | 3 | 1 | 182 |  |  |  | fragment |  | -33.94591, 151.1908 |  |
| 178 | 2 | 64 | 5 | 60 |  |  |  | fragment |  | -33.68417, 151.25483 |  |
| 178 | 2 | 18 | 1 | 199 |  |  |  | fragment |  | -33.91815, 151.03274 |  |
| 177 | 8 | 21 | 1 | 285 |  |  |  | fragment |  | -33.89516, 151.20255 |  |
| 176 | 6 | 33 | 5 | 121 |  |  |  | fragment |  | -33.9007, 151.00495 |  |
| 174 | 3 | 101 | 6 | 383 |  |  |  | fragment |  | -33.84117, 150.88382 |  |
| 172 | 3 | 21 | 3 | 599 |  |  |  | fragment |  | -33.90346, 151.19749 |  |
| 172 | 2 | 39 | 2 | 81 |  |  |  | fragment |  | -33.78256, 150.82861 |  |
| 170 | 20 | 22 | 1 | 60 |  |  |  | fragment |  | -33.85662, 151.21519 |  |
| 170 | 2 | 70 | 2 | 110 |  |  |  | fragment |  | -33.95944, 150.88429 |  |
| 170 | 2 | 189 | 16 | 611 |  |  |  | fragment |  | -33.70822, 151.21244 |  |
| 169 | 3 | 46 | 2 | 89 |  |  |  | fragment |  | -33.71276, 150.32349 |  |
| 169 | 7 | 23 | 1 | 74 |  |  |  | fragment |  | -33.9871, 150.89661 |  |
| 169 | 2 | 91 | 4 | 428 |  |  |  | fragment |  | -33.95369, 151.20991 |  |
| 167 | 2 | 94 | 6 | 115 |  |  |  | fragment |  | -33.69631, 150.57712 |  |
| 164 | 2 | 46 | 3 | 156 |  |  |  | fragment |  | -34.03017, 151.10388 |  |
| 163 | 3 | 218 | 2 | 220 |  |  |  | fragment |  | -33.80441, 150.82942 |  |
| 163 | 2 | 101 | 2 | 53 |  |  |  | fragment |  | -33.82582, 150.9424 |  |
| 161 | 2 | 85 | 3 | 156 |  |  |  | fragment |  | -33.71977, 151.1115 |  |
| 161 | 3 | 141 | 3 | 56 |  |  |  | fragment |  | -33.73753, 151.02924 |  |
| 160 | 10 | 19 | 1 | 461 |  |  |  | fragment |  | -33.86107, 151.17245 |  |
| 160 | 4 | 34 | 3 | 175 |  |  |  | fragment |  | -33.9479, 151.02547 |  |
| 160 | 2 | 19 | 2 | 56 |  |  |  | fragment |  | -33.97964, 150.80389 |  |
| 160 | 2 | 39 | 1 | 56 |  |  |  | fragment |  | -34.02697, 151.08955 |  |
| 158 | 7 | 44 | 2 | 78 |  |  |  | fragment |  | -33.72686, 151.0985 |  |
| 158 | 2 | 40 | 1 | 169 |  |  |  | fragment |  | -33.82987, 151.04671 |  |
| 156 | 2 | 68 | 2 | 63 |  |  |  | fragment |  | -33.95092, 150.81991 |  |
| 155 | 11 | 15 | 1 | 481 |  |  |  | fragment |  | -33.92125, 150.92338 |  |
| 154 | 25 | 65 | 1 | 64 |  |  |  | fragment |  | -33.76917, 151.09722 |  |
| 154 | 2 | 30 | 4 | 295 |  |  |  | fragment |  | -33.93935, 150.88758 |  |
| 151 | 7 | 327 | 9 | 73 |  |  |  | fragment |  | -33.91015, 151.2308 |  |
| 150 | 5 | 113 | 3 | 96 |  |  |  | fragment |  | -33.86595, 151.01736 |  |
| 148 | 11 | 109 | 1 | 310 |  |  |  | fragment |  | -33.96257, 151.25404 |  |
| 148 | 9 | 24 | 1 | 55 |  |  |  | fragment |  | -33.87893, 151.12884 |  |
| 147 | 2 | 27 | 2 | 143 |  |  |  | fragment |  | -33.92818, 150.90876 |  |
| 146 | 4 | 23 | 2 | 105 |  |  |  | fragment |  | -33.8568, 150.94204 |  |
| 144 | 8 | 27 | 2 | 518 |  |  |  | fragment |  | -33.89985, 151.06589 |  |
| 144 | 2 | 11 | 2 | 53 |  |  |  | fragment |  | -33.79007, 151.18692 |  |
| 144 | 2 | 51 | 3 | 76 |  |  |  | fragment |  | -33.90376, 151.0308 |  |
| 144 | 4 | 45 | 2 | 178 |  |  |  | fragment |  | -33.75577, 150.71379 |  |
| 144 | 11 | 36 | 1 | 192 |  |  |  | fragment |  | -33.76554, 150.82733 |  |
| 144 | 2 | 164 | 15 | 52 |  |  |  | fragment |  | -33.70579, 150.54963 |  |
| 144 | 4 | 32 | 2 | 133 |  |  |  | fragment |  | -33.95646, 151.0058 |  |
| 144 | 3 | 59 | 3 | 93 |  |  |  | fragment |  | -33.78145, 150.68433 |  |
| 143 | 19 | 31 | 3 | 225 |  |  |  | fragment |  | -33.81281, 150.92216 |  |
| 142 | 2 | 93 | 2 | 185 |  |  |  | fragment |  | -33.7767, 150.95367 |  |
| 141 | 2 | 68 | 1 | 179 |  |  |  | fragment |  | -33.92341, 150.91697 |  |
| 140 | 4 | 74 | 3 | 255 |  |  |  | fragment |  | -33.66871, 151.30274 |  |
| 140 | 8 | 9 | 1 | 161 |  |  |  | fragment |  | -34.06289, 150.82384 |  |
| 140 | 4 | 120 | 4 | 80 |  |  |  | fragment |  | -33.74519, 151.13841 |  |
| 140 | 2 | 35 | 2 | 413 |  |  |  | fragment |  | -33.73586, 150.96293 |  |
| 138 | 3 | 22 | 1 | 246 |  |  |  | fragment |  | -33.96821, 151.11076 |  |
| 136 | 8 | 52 | 2 | 57 |  |  |  | fragment |  | -33.98168, 151.23748 |  |
| 136 | 2 | 1 | 2 | 65 |  |  |  | fragment |  | -33.75717, 151.25269 |  |
| 135 | 2 | 48 | 6 | 80 |  |  |  | fragment |  | -33.68409, 151.26007 |  |
| 135 | 2 | 86 | 4 | 196 |  |  |  | fragment |  | -33.95883, 150.87767 |  |
| 135 | 2 | 119 | 2 | 96 |  |  |  | fragment |  | -33.92869, 150.87137 |  |
| 134 | 2 | 51 | 1 | 372 |  |  |  | fragment |  | -33.8786, 151.12984 |  |
| 133 | 3 | 149 | 8 | 52 |  |  |  | fragment |  | -33.74351, 151.24787 |  |
| 132 | 5 | 25 | 2 | 30 |  | 1 |  | fragment |  | -33.7786, 150.81056 | Great Western Hwy before John Hines Ave, MINCHINBURY (bus, 18) |
| 129 | 14 | 59 | 4 | 191 |  |  |  | fragment |  | -33.95823, 151.01773 |  |
| 128 | 3 | 62 | 2 | 72 |  |  |  | fragment |  | -33.71844, 151.10086 |  |
| 126 | 5 | 28 | 1 | 1,139 |  |  |  | fragment |  | -33.91969, 150.92456 | Westfield Liverpool, Elizabeth Dr Stand A, LIVERPOOL (bus, 22) |
| 126 | 3 | 26 | 1 | 108 |  |  |  | fragment |  | -33.91306, 151.02793 |  |
| 126 | 2 | 33 | 4 | 54 |  |  |  | fragment |  | -33.75362, 150.68351 |  |
| 125 | 9 | 14 | 1 | 148 |  |  |  | fragment |  | -33.76363, 151.21997 |  |
| 125 | 6 | 20 | 2 | 54 |  |  |  | fragment |  | -33.72211, 151.28437 |  |
| 125 | 2 | 67 | 1 | 98 |  |  |  | fragment |  | -34.04229, 150.75297 |  |
| 124 | 3 | 36 | 1 | 168 |  |  |  | fragment |  | -33.88242, 151.23418 |  |
| 124 | 2 | 43 | 1 | 55 |  |  |  | fragment |  | -33.90454, 150.91311 |  |
| 123 | 2 | 2 | 1 | 59 |  |  |  | fragment |  | -33.90173, 151.06397 |  |
| 122 | 6 | 20 | 1 | 184 |  |  |  | fragment |  | -34.08428, 150.8131 |  |
| 122 | 7 | 548 | 1 | 75 |  |  | **1** | place | Fort Denison | -33.85474, 151.2255 |  |
| 122 | 2 | 44 | 1 | 66 |  |  |  | fragment |  | -33.78177, 150.81862 |  |
| 122 | 2 | 22 | 2 | 246 |  |  |  | fragment |  | -33.72855, 150.98001 |  |
| 122 | 2 | 65 | 3 | 152 |  |  |  | fragment |  | -33.97657, 150.90035 |  |
| 121 | 2 | 61 | 3 | 98 |  |  |  | fragment |  | -33.97313, 151.25547 |  |
| 120 | 2 | 7 | 2 | 184 |  |  |  | fragment |  | -33.79194, 151.19562 |  |
| 120 | 2 | 84 | 1 | 158 |  |  |  | fragment |  | -34.02593, 151.11919 |  |
| 118 | 10 | 54 | 2 | 60 |  |  |  | fragment |  | -33.77802, 151.13463 |  |
| 118 | 6 | 18 | 2 | 91 |  |  |  | fragment |  | -33.94484, 151.14939 |  |
| 116 | 2 | 16 | 1 | 107 |  |  |  | fragment |  | -33.93323, 151.05288 |  |
| 116 | 3 | 50 | 2 | 51 |  |  |  | fragment |  | -33.79032, 150.67419 |  |
| 116 | 2 | 22 | 2 | 77 |  |  |  | fragment |  | -34.03978, 151.05281 |  |
| 114 | 4 | 114 | 3 | 53 |  |  |  | fragment |  | -33.97244, 150.81371 |  |
| 112 | 2 | 42 | 1 | 143 |  |  |  | fragment |  | -33.70232, 151.209 |  |
| 112 | 5 | 36 | 5 | 191 |  |  |  | fragment |  | -33.82607, 150.92194 |  |
| 111 | 4 | 56 | 5 | 89 |  |  |  | fragment |  | -33.65181, 151.30264 |  |
| 111 | 12 | 44 | 2 | 63 |  |  |  | fragment |  | -34.03896, 151.0929 |  |
| 110 | 9 | 10 | 1 | 339 |  |  |  | fragment |  | -33.87912, 151.1592 |  |
| 110 | 6 | 60 | 3 | 98 |  |  |  | fragment |  | -33.88947, 150.97202 |  |
| 108 | 2 | 57 | 1 | 159 |  |  |  | fragment |  | -33.72776, 151.16646 |  |
| 108 | 2 | 17 | 2 | 122 |  |  |  | fragment |  | -33.75264, 150.99018 |  |
| 106 | 2 | 35 | 3 | 633 |  |  |  | fragment |  | -34.05861, 150.81619 |  |
| 106 | 14 | 20 | 1 | 104 |  |  |  | fragment |  | -34.03494, 151.06519 |  |
| 103 | 4 | 24 | 2 | 2,120 |  |  |  | fragment |  | -33.88072, 151.20541 |  |
| 103 | 2 | 11 | 1 | 75 |  |  |  | fragment |  | -33.76963, 151.10579 |  |
| 102 | 4 | 43 | 1 | 78 |  |  |  | fragment |  | -33.70129, 150.92768 |  |
| 101 | 8 | 43 | 6 | 225 |  |  |  | fragment |  | -33.67855, 151.26008 | Hamazkaine Arshak & Sophie Galstaun School, Sophie Ave, INGLESIDE (bus, 123) |
| 100 | 7 | 69 | 1 | 78 |  |  |  | fragment |  | -33.77894, 151.10425 |  |
| 99 | 8 | 25 | 1 | 445 |  |  |  | fragment |  | -33.83351, 151.01309 |  |
| 99 | 4 | 67 | 5 | 63 |  | 2 |  | fragment |  | -33.62023, 150.27545 | Weber's Nursery, Great Western Hwy, BLACKHEATH (bus, 2); Great Western Hwy opp Weber's Nursery, BLACKHEATH (bus, 2) |
| 99 | 10 | 21 | 1 | 80 |  |  |  | fragment |  | -33.77547, 151.29246 |  |
| 98 | 15 | 55 | 1 | 114 |  |  |  | fragment |  | -33.76925, 151.09744 |  |
| 98 | 4 | 26 | 3 | 106 |  |  |  | fragment |  | -33.7574, 150.83257 |  |
| 98 | 2 | 151 | 1 | 103 |  |  |  | fragment |  | -33.93828, 151.20272 |  |
| 98 | 6 | 14 | 1 | 1 |  | 1 |  | fragment |  | -33.79488, 150.70583 | Cross Rd Penrith Anglican College, ORCHARD HILLS (bus, 202) |
| 98 | 3 | 15 | 1 | 90 |  |  |  | fragment |  | -33.9178, 150.92262 |  |
| 97 | 19 | 9 | 0 | 0 |  | 1 |  | fragment |  | -34.0192, 151.12283 | Taren Point Public School, Toorak Ave, TAREN POINT (bus, 14) |
| 96 | 2 | 34 | 1 | 69 |  |  |  | fragment |  | -33.73027, 151.12261 |  |
| 96 | 2 | 18 | 3 | 80 |  |  |  | fragment |  | -33.88247, 151.2646 |  |
| 96 | 2 | 5 | 1 | 85 |  |  |  | fragment |  | -33.72552, 150.99893 |  |
| 95 | 6 | 5 | 1 | 136 |  |  |  | fragment |  | -33.91785, 150.92338 |  |
| 95 | 2 | 33 | 1 | 177 |  |  |  | fragment |  | -33.90867, 151.03052 |  |
| 92 | 8 | 23 | 2 | 60 |  |  |  | fragment |  | -33.98248, 151.14755 |  |
| 92 | 6 | 19 | 1 | 708 |  |  |  | fragment |  | -33.88348, 151.20149 | Harris St before Broadway, ULTIMO (bus, 259) |
| 90 | 4 | 34 | 4 | 220 |  |  | **1** | fragment | Bayview's marina jetty | -33.6589, 151.29881 |  |
| 90 | 8 | 9 | 1 | 151 |  |  |  | fragment |  | -33.98914, 151.14637 |  |
| 90 | 2 | 107 | 4 | 71 |  |  |  | fragment |  | -33.7086, 151.21567 |  |
| 89 | 14 | 47 | 7 | 116 |  |  |  | fragment |  | -33.74088, 151.26721 |  |
| 89 | 2 | 77 | 8 | 157 |  |  |  | fragment |  | -33.72947, 151.23285 |  |
| 88 | 10 | 12 | 0 | 0 | 1 |  |  | fragment |  | -33.86776, 151.21016 | Martin Place Station (rail, 74,189) |
| 88 | 2 | 161 | 17 | 343 |  |  |  | fragment |  | -33.60081, 150.78728 |  |
| 88 | 2 | 129 | 2 | 63 |  |  |  | fragment |  | -33.74431, 151.26756 |  |
| 87 | 2 | 25 | 2 | 60 |  |  |  | fragment |  | -33.80273, 150.8831 |  |
| 87 | 9 | 39 | 1 | 420 |  |  |  | fragment |  | -33.78415, 150.85411 |  |
| 86 | 6 | 18 | 2 | 112 |  |  |  | fragment |  | -33.68459, 151.30727 |  |
| 85 | 6 | 126 | 11 | 76 |  |  |  | fragment |  | -33.67378, 151.03249 |  |
| 84 | 5 | 40 | 1 | 1,498 |  |  |  | fragment |  | -33.76635, 150.81976 |  |
| 84 | 2 | 86 | 9 | 69 |  |  |  | fragment |  | -33.68339, 151.2846 |  |
| 83 | 4 | 32 | 1 | 67 |  |  |  | fragment |  | -33.75898, 150.68305 |  |
| 82 | 4 | 33 | 2 | 240 |  |  |  | fragment |  | -33.72182, 151.11981 |  |
| 82 | 2 | 84 | 2 | 305 |  |  |  | fragment |  | -33.84949, 150.91504 |  |
| 82 | 2 | 27 | 1 | 124 |  |  |  | fragment |  | -33.89478, 151.10814 |  |
| 81 | 6 | 26 | 2 | 113 |  |  |  | fragment |  | -33.74866, 151.13583 |  |
| 80 | 7 | 11 | 1 | 239 |  |  |  | fragment |  | -33.84726, 151.0454 |  |
| 78 | 6 | 89 | 2 | 57 |  |  |  | fragment |  | -33.77462, 150.9703 |  |
| 78 | 4 | 77 | 2 | 50 |  |  |  | fragment |  | -33.74973, 150.74311 |  |
| 77 | 2 | 59 | 2 | 192 |  |  |  | fragment |  | -33.93944, 150.92134 |  |
| 77 | 2 | 16 | 1 | 66 |  |  |  | fragment |  | -33.87748, 151.12247 |  |
| 76 | 2 | 15 | 1 | 1,723 |  |  |  | fragment |  | -33.96647, 151.13617 | Bayside High School near President Ave, Princes Hwy, KOGARAH (bus, 2) |
| 76 | 2 | 55 | 2 | 54 |  |  |  | fragment |  | -34.05762, 150.69277 |  |
| 74 | 3 | 13 | 1 | 271 |  |  |  | fragment |  | -33.67354, 151.30948 |  |
| 74 | 3 | 57 | 1 | 95 |  |  |  | fragment |  | -33.81094, 151.01328 |  |
| 74 | 2 | 66 | 1 | 116 |  |  |  | fragment |  | -33.94093, 151.19861 |  |
| 74 | 2 | 1 | 1 | 66 |  |  |  | fragment |  | -33.91884, 151.13346 |  |
| 74 | 2 | 44 | 8 | 332 |  |  |  | fragment |  | -34.01561, 151.21299 |  |
| 74 | 2 | 38 | 1 | 175 |  |  |  | fragment |  | -33.87187, 150.89004 |  |
| 74 | 2 | 50 | 3 | 66 |  |  |  | fragment |  | -33.61553, 151.15217 |  |
| 73 | 2 | 160 | 7 | 173 |  |  |  | fragment |  | -33.89486, 151.03457 |  |
| 72 | 4 | 51 | 1 | 74 |  |  |  | fragment |  | -33.91118, 150.98494 |  |
| 72 | 2 | 81 | 3 | 192 |  |  |  | fragment |  | -33.96154, 151.03832 |  |
| 72 | 2 | 26 | 1 | 72 |  |  |  | fragment |  | -34.05668, 150.69278 |  |
| 71 | 8 | 78 | 1 | 368 |  |  |  | fragment |  | -33.77413, 150.95624 |  |
| 71 | 4 | 60 | 4 | 348 |  |  |  | fragment |  | -34.03104, 151.09868 |  |
| 71 | 2 | 16 | 1 | 645 |  |  |  | fragment |  | -33.89714, 151.21212 |  |
| 70 | 10 | 37 | 1 | 71 |  |  |  | fragment |  | -33.77014, 151.09738 |  |
| 70 | 2 | 109 | 2 | 65 |  |  |  | fragment |  | -33.7255, 150.88122 |  |
| 70 | 2 | 64 | 7 | 89 |  |  |  | fragment |  | -33.6981, 151.0274 |  |
| 70 | 5 | 358 | 7 | 60 |  |  |  | fragment |  | -34.05288, 150.67539 |  |
| 70 | 3 | 79 | 3 | 1,283 |  |  |  | fragment |  | -33.8498, 150.89801 |  |
| 70 | 2 | 63 | 2 | 198 |  |  |  | fragment |  | -33.85558, 151.05931 |  |
| 68 | 4 | 18 | 2 | 69 |  | 1 |  | fragment |  | -33.90265, 151.06482 | Roberts Rd at Oleander St, GREENACRE (bus, 3) |
| 68 | 2 | 41 | 1 | 960 |  |  |  | fragment |  | -34.07467, 150.79845 |  |
| 68 | 2 | 22 | 1 | 153 |  |  |  | fragment |  | -34.06942, 150.7291 |  |
| 67 | 8 | 47 | 1 | 63 |  |  |  | fragment |  | -33.7383, 151.16621 |  |
| 67 | 7 | 14 | 1 | 304 |  |  |  | fragment |  | -34.07731, 150.80538 |  |
| 67 | 4 | 23 | 1 | 112 |  |  |  | fragment |  | -34.05274, 150.83047 |  |
| 67 | 4 | 20 | 1 | 336 |  |  |  | fragment |  | -33.70705, 151.09761 |  |
| 67 | 2 | 72 | 2 | 56 |  |  |  | fragment |  | -33.78787, 150.89335 |  |
| 66 | 13 | 19 | 1 | 57 |  |  |  | fragment |  | -33.85118, 151.01203 |  |
| 66 | 2 | 21 | 1 | 796 |  |  |  | fragment |  | -33.74271, 150.92331 |  |
| 66 | 6 | 22 | 5 | 74 |  |  |  | fragment |  | -33.77861, 150.71307 |  |
| 66 | 2 | 19 | 1 | 84 |  |  |  | fragment |  | -33.77429, 151.21608 |  |
| 65 | 7 | 25 | 1 | 341 |  |  |  | fragment |  | -33.87075, 151.22901 |  |
| 65 | 2 | 59 | 6 | 559 |  |  |  | fragment |  | -33.74339, 150.69574 |  |
| 65 | 3 | 89 | 2 | 59 |  |  |  | fragment |  | -33.75004, 151.02738 |  |
| 64 | 2 | 18 | 1 | 98 |  |  |  | fragment |  | -33.80642, 151.2862 |  |
| 64 | 4 | 52 | 2 | 72 |  |  |  | fragment |  | -33.98842, 151.10257 |  |
| 64 | 2 | 2 | 2 | 198 |  |  |  | fragment |  | -33.86735, 150.92196 |  |
| 64 | 5 | 16 | 1 | 50 |  |  |  | fragment |  | -33.7763, 151.2923 |  |
| 63 | 2 | 40 | 1 | 1,929 |  |  |  | fragment |  | -33.81144, 151.00482 |  |
| 63 | 3 | 206 | 9 | 222 |  |  |  | fragment |  | -33.97161, 151.24529 |  |
| 62 | 5 | 25 | 1 | 63 |  |  |  | fragment |  | -33.7331, 151.05969 |  |
| 62 | 4 | 6 | 1 | 55 |  |  |  | fragment |  | -33.85867, 150.92224 |  |
| 61 | 4 | 21 | 1 | 96 |  |  |  | fragment |  | -33.7655, 150.74074 |  |
| 61 | 2 | 70 | 2 | 542 |  |  |  | fragment |  | -33.93631, 151.02922 |  |
| 60 | 8 | 56 | 1 | 148 |  |  |  | fragment |  | -33.74473, 150.74107 |  |
| 60 | 13 | 11 | 1 | 86 |  |  |  | fragment |  | -33.85315, 150.97805 |  |
| 60 | 2 | 43 | 1 | 73 |  |  |  | fragment |  | -33.79005, 150.67158 |  |
| 60 | 4 | 102 | 2 | 91 |  |  |  | fragment |  | -33.73277, 150.7058 |  |
| 60 | 2 | 28 | 1 | 72 |  |  |  | fragment |  | -33.83705, 150.93641 |  |
| 59 | 5 | 11 | 11 | 58 |  |  |  | fragment |  | -33.70955, 151.02128 |  |
| 58 | 2 | 15 | 1 | 121 |  |  |  | fragment |  | -33.85781, 151.28215 |  |
| 57 | 6 | 35 | 1 | 117 |  |  |  | fragment |  | -33.87067, 150.98487 |  |
| 57 | 4 | 47 | 2 | 89 |  |  |  | fragment |  | -33.74926, 150.69013 |  |
| 56 | 4 | 19 | 1 | 22 |  | 1 |  | fragment |  | -33.76402, 151.20599 | Warringah Rd opp Valley Rd, KILLARNEY HEIGHTS (bus, 83) |
| 56 | 6 | 14 | 1 | 5,651 |  |  |  | fragment |  | -33.79699, 151.18392 |  |
| 56 | 2 | 32 | 2 | 1,100 |  |  |  | fragment |  | -33.69595, 151.29699 |  |
| 56 | 3 | 162 | 6 | 145 |  |  |  | fragment |  | -33.60024, 150.78286 |  |
| 55 | 8 | 37 | 2 | 367 |  |  |  | fragment |  | -33.78117, 150.81727 |  |
| 55 | 2 | 31 | 1 | 574 |  |  |  | fragment |  | -33.95886, 150.88503 |  |
| 55 | 2 | 93 | 2 | 118 |  |  |  | fragment |  | -34.02313, 150.76632 |  |
| 55 | 2 | 17 | 1 | 110 |  |  |  | fragment |  | -33.87593, 151.12653 |  |
| 54 | 4 | 188 | 7 | 95 |  |  |  | fragment |  | -33.92045, 150.99528 |  |
| 54 | 2 | 56 | 2 | 68 |  |  |  | fragment |  | -33.74385, 151.2689 |  |
| 54 | 2 | 61 | 3 | 447 |  |  |  | fragment |  | -33.80567, 151.29216 |  |
| 54 | 6 | 25 | 0 | 0 |  | 2 |  | fragment |  | -33.60034, 150.26618 |  |
| 54 | 2 | 23 | 1 | 87 |  |  |  | fragment |  | -33.89117, 151.13324 |  |
| 53 | 4 | 55 | 1 | 80 |  |  |  | fragment |  | -33.88691, 151.09352 |  |
| 53 | 9 | 14 | 1 | 31 |  | 1 |  | fragment |  | -33.79756, 150.92611 | Blacktown Rd after Ellam Dr, TOONGABBIE (bus, 20) |
| 53 | 11 | 24 | 1 | 54 |  |  |  | fragment |  | -33.87043, 151.0413 |  |
| 52 | 11 | 52 | 1 | 193 |  |  |  | fragment |  | -33.89582, 151.20879 |  |
| 52 | 14 | 5 | 1 | 50 |  |  |  | fragment |  | -33.72305, 150.72578 |  |
| 52 | 2 | 2 | 2 | 184 |  |  |  | fragment |  | -33.91784, 151.16052 |  |
| 51 | 5 | 54 | 1 | 12,270 |  |  |  | fragment |  | -33.81815, 151.00261 |  |
| 51 | 2 | 4 | 1 | 199 |  |  |  | fragment |  | -33.7769, 151.12212 |  |
| 51 | 2 | 12 | 2 | 63 |  |  |  | fragment |  | -33.91857, 151.22874 |  |
| 51 | 2 | 94 | 2 | 57 |  |  |  | fragment |  | -33.84549, 151.02473 |  |
| 50 | 4 | 18 | 1 | 198 |  |  |  | fragment |  | -33.89062, 151.19372 |  |
| 50 | 2 | 115 | 5 | 76 |  |  |  | fragment |  | -33.6108, 150.82021 |  |
| 50 | 12 | 59 | 1 | 118 |  |  |  | fragment |  | -33.94497, 151.20411 |  |
| 50 | 2 | 90 | 2 | 1,046 |  |  |  | fragment |  | -33.91727, 151.19693 |  |
| 49 | 5 | 57 | 1 | 1,519 |  |  |  | fragment |  | -33.77701, 151.12004 |  |
| 49 | 4 | 24 | 2 | 178 |  |  |  | fragment |  | -33.95868, 151.21804 |  |
| 49 | 4 | 33 | 1 | 102 |  |  |  | fragment |  | -33.75722, 150.82062 |  |
| 49 | 2 | 134 | 4 | 160 |  |  |  | fragment |  | -33.98091, 151.14651 |  |
| 49 | 4 | 95 | 2 | 74 |  |  |  | fragment |  | -33.71234, 150.35168 |  |
| 48 | 11 | 28 | 2 | 105 |  |  |  | fragment |  | -33.93096, 151.1883 |  |
| 48 | 4 | 30 | 2 | 54 |  |  |  | fragment |  | -33.92703, 150.8688 |  |
| 48 | 2 | 163 | 6 | 403 |  |  |  | fragment |  | -33.73239, 150.69953 |  |
| 48 | 2 | 81 | 1 | 105 |  |  |  | fragment |  | -33.94384, 151.20306 |  |
| 48 | 7 | 54 | 1 | 91 |  |  |  | fragment |  | -33.71511, 151.10518 |  |
| 47 | 11 | 37 | 1 | 196 |  |  |  | fragment |  | -33.82419, 151.00592 |  |
| 47 | 11 | 8 | 1 | 76 |  |  |  | fragment |  | -33.9576, 150.95298 |  |
| 47 | 4 | 99 | 2 | 235 |  |  |  | fragment |  | -33.74359, 150.69011 |  |
| 47 | 6 | 20 | 1 | 146 |  |  |  | fragment |  | -33.69995, 150.56873 |  |
| 46 | 2 | 100 | 4 | 265 |  |  |  | fragment |  | -33.78861, 150.89744 |  |
| 46 | 2 | 30 | 2 | 450 |  |  |  | fragment |  | -33.93197, 151.02932 |  |
| 46 | 2 | 148 | 4 | 115 |  |  |  | fragment |  | -33.94198, 150.87634 |  |
| 46 | 2 | 15 | 1 | 129 |  |  |  | fragment |  | -33.72566, 151.09863 |  |
| 46 | 2 | 46 | 3 | 86 |  |  |  | fragment |  | -33.7361, 150.64811 |  |
| 45 | 6 | 11 | 2 | 70 |  |  |  | fragment |  | -33.88767, 151.20183 |  |
| 44 | 4 | 125 | 7 | 116 |  |  |  | fragment |  | -33.72416, 150.87992 |  |
| 44 | 2 | 23 | 1 | 268 |  |  |  | fragment |  | -33.95237, 150.85525 |  |
| 44 | 5 | 31 | 1 | 1,329 |  |  |  | fragment |  | -33.87271, 151.09282 |  |
| 44 | 2 | 41 | 2 | 85 |  |  |  | fragment |  | -33.85565, 150.88942 |  |
| 44 | 3 | 23 | 0 | 0 |  | 1 |  | fragment |  | -33.90745, 150.86699 | The Valley Plaza, GREEN VALLEY (bus, 147) |
| 44 | 2 | 71 | 2 | 619 |  |  |  | fragment |  | -33.75693, 150.68354 |  |
| 43 | 5 | 25 | 0 | 0 | 1 |  |  | fragment |  | -33.88352, 151.20689 | Central Station (rail, 173,101) |
| 42 | 4 | 6 | 1 | 173 |  |  |  | fragment |  | -34.03824, 151.11498 |  |
| 42 | 2 | 25 | 1 | 460 |  |  |  | fragment |  | -33.85103, 151.15345 |  |
| 42 | 2 | 0 | 1 | 71 |  |  |  | fragment |  | -33.9766, 150.89771 |  |
| 42 | 5 | 24 | 1 | 791 | 2 |  |  | fragment |  | -33.96745, 151.10253 | Hurstville Station (rail, 36,166) |
| 42 | 2 | 53 | 3 | 73 |  |  |  | fragment |  | -33.91696, 151.17492 |  |
| 42 | 4 | 47 | 1 | 104 |  |  |  | fragment |  | -33.79874, 151.12597 |  |
| 42 | 4 | 64 | 1 | 92 |  | 1 |  | fragment |  | -33.75631, 150.71035 | Kradle 2 Krayons, High St, PENRITH (bus, 11) |
| 42 | 5 | 18 | 1 | 90 |  |  |  | fragment |  | -33.85691, 151.2099 |  |
| 42 | 2 | 56 | 2 | 87 |  |  |  | fragment |  | -33.91816, 151.08404 |  |
| 41 | 2 | 126 | 1 | 125 |  |  |  | fragment |  | -33.94479, 151.20325 |  |
| 41 | 2 | 24 | 1 | 59 |  |  |  | fragment |  | -33.899, 150.99553 |  |
| 41 | 2 | 107 | 2 | 238 |  |  |  | fragment |  | -33.78076, 150.91879 |  |
| 40 | 2 | 96 | 2 | 55 |  |  |  | fragment |  | -33.97079, 150.89255 |  |
| 40 | 3 | 1,498 | 15 | 10 |  |  | **1** | place | The Basin, Pittwater (by position) | -33.60321, 151.30044 |  |
| 40 | 4 | 36 | 3 | 128 |  |  |  | fragment |  | -33.72954, 151.1213 | Blytheswood Ave opp Warrawee Public School, WARRAWEE (bus, 17) |
| 40 | 2 | 8 | 1 | 228 |  |  |  | fragment |  | -33.84754, 151.20967 |  |
| 40 | 2 | 91 | 1 | 83 |  |  |  | fragment |  | -34.02983, 151.07563 |  |
| 40 | 2 | 110 | 1 | 814 |  |  |  | fragment |  | -33.96282, 151.25497 |  |
| 40 | 2 | 30 | 2 | 80 |  |  |  | fragment |  | -33.77842, 151.10579 |  |
| 40 | 2 | 85 | 4 | 106 |  |  |  | fragment |  | -33.91045, 151.04892 |  |
| 39 | 2 | 132 | 1 | 700 |  |  |  | fragment |  | -34.02976, 151.07518 |  |
| 39 | 5 | 1 | 1 | 60 |  |  |  | fragment |  | -33.73743, 150.95534 |  |
| 39 | 4 | 39 | 1 | 372 |  |  |  | fragment |  | -33.93316, 151.25426 |  |
| 39 | 4 | 15 | 1 | 102 |  |  |  | fragment |  | -33.78639, 150.85415 |  |
| 38 | 2 | 24 | 1 | 131 |  |  |  | fragment |  | -33.94551, 151.21199 |  |
| 38 | 4 | 33 | 1 | 75 |  |  |  | fragment |  | -33.77087, 150.71485 |  |
| 38 | 2 | 98 | 1 | 101 |  |  |  | fragment |  | -33.94407, 151.20258 |  |
| 38 | 2 | 26 | 1 | 138 |  |  |  | fragment |  | -33.81242, 151.10506 |  |
| 38 | 3 | 19 | 1 | 110 |  |  |  | fragment |  | -33.83485, 151.0555 |  |
| 38 | 3 | 34 | 0 | 0 | 1 |  |  | fragment |  | -33.92444, 151.15629 | Tempe Station (rail, 2,166) |
| 37 | 2 | 17 | 1 | 235 |  |  |  | fragment |  | -33.77346, 151.11782 |  |
| 37 | 2 | 51 | 1 | 101 |  |  |  | fragment |  | -33.96291, 151.25609 |  |
| 36 | 5 | 48 | 1 | 75 |  |  |  | fragment |  | -33.69375, 151.11724 | 40 Leighton Pl, HORNSBY (bus, 2) |
| 36 | 2 | 52 | 2 | 130 |  |  |  | fragment |  | -34.08584, 150.80112 |  |
| 35 | 2 | 45 | 1 | 228 |  |  |  | fragment |  | -33.86392, 151.01121 |  |
| 35 | 2 | 86 | 1 | 248 |  |  |  | fragment |  | -33.76277, 151.2604 |  |
| 35 | 5 | 27 | 1 | 181 |  |  |  | fragment |  | -33.76178, 151.27593 |  |
| 35 | 2 | 68 | 1 | 1,080 |  |  |  | fragment |  | -33.91876, 150.92477 |  |
| 34 | 5 | 29 | 1 | 94 |  |  |  | fragment |  | -33.73688, 150.72272 |  |
| 34 | 4 | 21 | 2 | 90 |  |  |  | fragment |  | -33.69195, 150.54178 |  |
| 34 | 2 | 41 | 1 | 155 |  |  |  | fragment |  | -33.71409, 150.97189 |  |
| 34 | 2 | 123 | 1 | 68 |  |  |  | fragment |  | -33.7285, 151.16721 |  |
| 34 | 3 | 18 | 1 | 114 |  |  |  | fragment |  | -33.73385, 150.69757 |  |
| 34 | 2 | 45 | 1 | 1,181 |  |  |  | fragment |  | -33.71361, 150.97166 |  |
| 33 | 5 | 38 | 4 | 411 |  |  |  | fragment |  | -33.762, 150.78842 |  |
| 33 | 4 | 73 | 1 | 94 |  |  |  | fragment |  | -33.76991, 151.09696 |  |
| 32 | 2 | 531 | 21 | 775 |  |  |  | fragment |  | -33.86109, 151.22859 |  |
| 32 | 4 | 116 | 1 | 85 |  |  |  | fragment |  | -33.94528, 151.20322 |  |
| 32 | 2 | 38 | 1 | 151 |  |  |  | fragment |  | -34.08376, 150.8132 |  |
| 32 | 2 | 55 | 2 | 507 |  |  |  | fragment |  | -33.88487, 151.07087 |  |
| 31 | 4 | 61 | 1 | 739 |  |  |  | fragment |  | -33.99998, 150.74099 |  |
| 31 | 4 | 111 | 3 | 61 |  |  |  | fragment |  | -33.71171, 151.09094 |  |
| 31 | 2 | 49 | 2 | 94 |  |  |  | fragment |  | -33.85886, 150.94509 |  |
| 31 | 4 | 18 | 1 | 150 |  |  |  | fragment |  | -33.99904, 150.74087 |  |
| 30 | 2 | 34 | 1 | 55 |  |  |  | fragment |  | -33.7796, 151.11157 |  |
| 30 | 5 | 21 | 2 | 119 |  |  |  | fragment |  | -33.91395, 151.04429 |  |
| 30 | 4 | 37 | 1 | 538 |  |  |  | fragment |  | -33.99834, 150.74071 |  |
| 30 | 2 | 28 | 1 | 112 |  |  |  | fragment |  | -33.91626, 151.08869 |  |
| 28 | 2 | 8 | 1 | 323 |  |  |  | fragment |  | -33.78948, 151.16026 |  |
| 28 | 2 | 101 | 1 | 1,020 |  |  |  | fragment |  | -33.77, 150.90525 |  |
| 28 | 2 | 104 | 3 | 431 |  |  |  | fragment |  | -33.72886, 151.16752 |  |
| 28 | 2 | 189 | 6 | 51 |  |  |  | fragment |  | -34.05493, 150.67614 |  |
| 28 | 4 | 40 | 1 | 405 |  |  |  | fragment |  | -33.71262, 150.31931 |  |
| 28 | 2 | 17 | 1 | 302 |  |  |  | fragment |  | -34.04932, 150.75679 |  |
| 27 | 4 | 45 | 1 | 483 |  |  |  | fragment |  | -33.83907, 151.20552 |  |
| 27 | 2 | 18 | 2 | 219 |  |  |  | fragment |  | -33.79941, 150.91866 |  |
| 27 | 2 | 15 | 1 | 1,659 |  |  |  | fragment |  | -33.91931, 151.23921 |  |
| 27 | 2 | 63 | 1 | 71 |  |  |  | fragment |  | -33.74342, 151.20588 |  |
| 27 | 2 | 96 | 2 | 230 |  |  |  | fragment |  | -33.74329, 150.92279 |  |
| 26 | 2 | 39 | 2 | 609 |  |  |  | fragment |  | -33.91756, 151.20253 |  |
| 26 | 3 | 83 | 2 | 78 |  |  |  | fragment |  | -33.79733, 150.94409 |  |
| 26 | 3 | 25 | 1 | 722 |  |  |  | fragment |  | -33.69625, 151.29618 |  |
| 26 | 2 | 68 | 1 | 74 |  |  |  | fragment |  | -33.8664, 150.91153 |  |
| 26 | 2 | 20 | 1 | 311 |  |  |  | fragment |  | -33.87219, 151.22968 |  |
| 25 | 2 | 15 | 1 | 261 |  |  |  | fragment |  | -33.73321, 151.30173 |  |
| 25 | 2 | 139 | 3 | 66 |  |  |  | fragment |  | -33.72196, 151.13292 |  |
| 24 | 2 | 1 | 1 | 57 |  |  |  | fragment |  | -33.72154, 151.28597 |  |
| 24 | 2 | 10 | 1 | 533 |  |  |  | fragment |  | -33.79787, 151.18482 |  |
| 24 | 2 | 30 | 1 | 468 |  |  |  | fragment |  | -33.75006, 151.14602 |  |
| 24 | 2 | 45 | 2 | 166 |  |  |  | fragment |  | -33.89626, 151.16659 |  |
| 22 | 2 | 33 | 1 | 68 |  |  |  | fragment |  | -33.69966, 151.00212 |  |
| 22 | 2 | 9 | 1 | 235 |  |  |  | fragment |  | -33.8918, 151.0834 |  |
| 22 | 2 | 22 | 1 | 52 |  |  |  | fragment |  | -33.79222, 151.18817 |  |
| 22 | 4 | 25 | 0 | 0 | 1 |  |  | fragment |  | -33.71182, 150.31118 | Katoomba Station (rail, 2,774) |
| 22 | 4 | 46 | 4 | 392 |  |  |  | fragment |  | -33.86326, 150.90242 |  |
| 22 | 2 | 13 | 1 | 272 |  |  |  | fragment |  | -33.92277, 151.17829 |  |
| 21 | 2 | 31 | 2 | 63 |  |  |  | fragment |  | -33.86909, 150.9716 |  |
| 21 | 2 | 30 | 1 | 84 |  |  |  | fragment |  | -33.88442, 151.22926 |  |
| 20 | 2 | 53 | 2 | 719 |  |  |  | fragment |  | -33.7968, 150.98764 |  |
| 20 | 5 | 13 | 1 | 187 |  |  |  | fragment |  | -33.7693, 151.09857 |  |
| 20 | 2 | 118 | 2 | 135 |  |  |  | fragment |  | -34.02964, 151.07492 |  |
| 20 | 2 | 126 | 2 | 97 |  |  |  | fragment |  | -33.79135, 151.13236 |  |
| 20 | 3 | 24 | 1 | 122 |  |  |  | fragment |  | -33.72234, 150.34957 |  |
| 20 | 2 | 275 | 1 | 53 |  |  |  | fragment |  | -33.98505, 150.86895 |  |
| 20 | 2 | 13 | 1 | 53 |  |  |  | fragment |  | -33.7964, 150.86779 |  |
| 20 | 2 | 76 | 1 | 307 |  |  |  | fragment |  | -33.74219, 150.69126 |  |
| 19 | 2 | 60 | 4 | 274 |  |  |  | fragment |  | -33.71797, 150.83504 |  |
| 19 | 6 | 2 | 1 | 69 |  |  |  | fragment |  | -33.83049, 151.19375 |  |
| 19 | 2 | 5 | 1 | 100 |  |  |  | fragment |  | -33.92962, 151.06065 |  |
| 19 | 5 | 139 | 1 | 137 |  |  |  | fragment |  | -33.96266, 151.25305 |  |
| 19 | 2 | 54 | 2 | 115 |  |  |  | fragment |  | -33.78214, 151.26688 |  |
| 18 | 2 | 35 | 1 | 120 |  |  |  | fragment |  | -33.96181, 150.80578 |  |
| 18 | 2 | 40 | 1 | 146 |  |  |  | fragment |  | -33.7331, 150.98109 |  |
| 18 | 6 | 27 | 15 | 1,272 |  |  |  | fragment |  | -33.80794, 151.301 |  |
| 18 | 2 | 37 | 1 | 2,132 |  |  |  | fragment |  | -33.70352, 151.21317 |  |
| 17 | 2 | 31 | 1 | 97 |  |  |  | fragment |  | -33.78094, 150.77118 |  |
| 17 | 3 | 1,358 | 1 | 1 |  | 1 | **1** | place | a wharf on Pittwater's western shore | -33.63347, 151.27701 |  |
| 17 | 2 | 17 | 1 | 685 |  |  |  | fragment |  | -33.87182, 151.09307 |  |
| 17 | 2 | 25 | 1 | 86 |  |  |  | fragment |  | -33.86497, 151.16199 |  |
| 17 | 2 | 240 | 7 | 268 |  |  |  | fragment |  | -33.76257, 150.63666 |  |
| 17 | 2 | 45 | 1 | 131 |  |  |  | fragment |  | -33.96984, 150.89184 |  |
| 16 | 2 | 77 | 2 | 530 |  |  |  | fragment |  | -34.04623, 151.11292 |  |
| 16 | 4 | 27 | 1 | 148 |  |  |  | fragment |  | -33.89196, 151.13971 |  |
| 16 | 2 | 60 | 2 | 54 |  |  |  | fragment |  | -33.88724, 150.95433 |  |
| 16 | 2 | 50 | 1 | 236 |  |  |  | fragment |  | -33.80584, 151.14796 |  |
| 16 | 3 | 41 | 1 | 100 |  |  |  | fragment |  | -33.7428, 150.95155 |  |
| 16 | 2 | 31 | 2 | 308 |  |  |  | fragment |  | -33.91055, 151.15795 |  |
| 16 | 2 | 28 | 1 | 67 |  |  |  | fragment |  | -33.83637, 151.00593 |  |
| 16 | 2 | 55 | 2 | 467 |  |  |  | fragment |  | -33.842, 151.0672 |  |
| 15 | 2 | 45 | 1 | 77 |  |  |  | fragment |  | -34.0221, 151.10306 |  |
| 15 | 2 | 36 | 1 | 701 |  |  |  | fragment |  | -33.81594, 151.19245 |  |
| 15 | 4 | 81 | 3 | 59 |  |  |  | fragment |  | -33.72443, 151.16124 |  |
| 15 | 2 | 42 | 1 | 288 |  |  |  | fragment |  | -33.77445, 151.11489 |  |
| 14 | 2 | 14 | 2 | 511 |  |  |  | fragment |  | -34.02061, 150.76334 |  |
| 14 | 3 | 0 | 0 | 0 |  | 1 |  | fragment |  | -33.69277, 150.88526 | Boundary Rd after Gordon Rd, TALLAWONG (bus, 38); Boundary Rd before Gordon Rd, TALLAWONG (bus, 26) |
| 14 | 2 | 39 | 1 | 213 |  |  |  | fragment |  | -33.80422, 151.24678 |  |
| 14 | 3 | 5 | 1 | 59 |  |  |  | fragment |  | -33.84482, 151.05069 |  |
| 14 | 2 | 23 | 1 | 112 |  |  |  | fragment |  | -34.02899, 150.84904 |  |
| 14 | 2 | 15 | 1 | 873 |  |  |  | fragment |  | -33.79055, 151.07907 |  |
| 14 | 4 | 23 | 1 | 203 |  |  |  | fragment |  | -33.79342, 151.18967 |  |
| 14 | 2 | 79 | 2 | 766 |  |  |  | fragment |  | -33.90662, 150.91914 |  |
| 13 | 2 | 21 | 1 | 229 |  |  |  | fragment |  | -33.80507, 150.9859 |  |
| 12 | 2 | 49 | 1 | 765 |  |  |  | fragment |  | -33.81702, 151.1888 |  |
| 12 | 2 | 11 | 1 | 50 |  |  |  | fragment |  | -33.92613, 150.86061 |  |
| 12 | 3 | 30 | 1 | 70 |  |  |  | fragment |  | -33.74026, 150.71737 |  |
| 12 | 2 | 6 | 1 | 281 |  |  |  | fragment |  | -33.9181, 151.23035 |  |
| 12 | 2 | 1 | 1 | 68 |  |  |  | fragment |  | -33.88642, 151.24238 |  |
| 12 | 2 | 10 | 1 | 1,177 |  |  |  | fragment |  | -33.85755, 151.21533 |  |
| 12 | 2 | 48 | 1 | 65 |  |  |  | fragment |  | -33.80652, 150.98058 |  |
| 12 | 2 | 31 | 1 | 52 |  |  |  | fragment |  | -33.75729, 150.74954 |  |
| 11 | 2 | 47 | 1 | 194 |  |  |  | fragment |  | -33.72119, 151.07908 |  |
| 11 | 2 | 97 | 2 | 187 |  |  |  | fragment |  | -33.71521, 151.10324 |  |
| 11 | 3 | 24 | 1 | 135 | 1 |  |  | fragment |  | -33.94539, 151.14038 | Banksia Station (rail, 2,449) |
| 11 | 2 | 16 | 1 | 107 |  |  |  | fragment |  | -33.75401, 151.26057 |  |
| 11 | 3 | 61 | 2 | 133 |  |  |  | fragment |  | -33.69543, 150.3181 |  |
| 11 | 2 | 44 | 2 | 65 |  |  |  | fragment |  | -34.05818, 150.79819 |  |
| 10 | 2 | 78 | 1 | 141 |  |  |  | fragment |  | -33.78474, 151.12446 |  |
| 10 | 2 | 22 | 4 | 904 |  |  |  | fragment |  | -33.7069, 151.21369 |  |
| 10 | 2 | 13 | 1 | 1,032 |  |  |  | fragment |  | -33.85581, 151.16129 |  |
| 9 | 2 | 16 | 1 | 808 |  |  |  | fragment |  | -33.7529, 151.24401 |  |
| 9 | 2 | 15 | 1 | 201 |  |  |  | fragment |  | -33.88427, 151.07074 |  |
| 9 | 2 | 45 | 1 | 237 |  |  |  | fragment |  | -33.76189, 150.93085 |  |
| 9 | 3 | 100 | 2 | 61 |  |  |  | fragment |  | -33.76994, 151.0711 |  |
| 9 | 2 | 46 | 1 | 66 |  |  |  | fragment |  | -33.87858, 151.15895 |  |
| 8 | 2 | 30 | 1 | 186 |  |  |  | fragment |  | -33.84716, 151.04518 |  |
| 8 | 2 | 22 | 1 | 62 |  |  |  | fragment |  | -33.84202, 150.84653 |  |
| 8 | 2 | 15 | 1 | 199 |  |  |  | fragment |  | -33.86814, 151.22385 |  |
| 8 | 2 | 32 | 1 | 55 |  |  |  | fragment |  | -33.78815, 150.77088 |  |
| 8 | 2 | 18 | 1 | 162 |  |  |  | fragment |  | -33.73399, 151.06069 |  |
| 8 | 2 | 41 | 1 | 133 |  |  |  | fragment |  | -33.75365, 150.70472 |  |
| 8 | 2 | 18 | 1 | 95 |  |  |  | fragment |  | -33.86618, 151.2219 |  |
| 8 | 2 | 70 | 1 | 184 |  |  |  | fragment |  | -33.91551, 151.19755 |  |
| 8 | 2 | 66 | 2 | 126 |  |  |  | fragment |  | -33.80216, 150.83242 |  |
| 8 | 2 | 155 | 1 | 216 |  |  |  | fragment |  | -33.71587, 151.10419 |  |
| 8 | 2 | 17 | 2 | 282 |  |  |  | fragment |  | -33.83548, 150.98227 |  |
| 8 | 2 | 30 | 1 | 150 |  |  |  | fragment |  | -33.73121, 150.70625 |  |
| 8 | 2 | 52 | 1 | 634 |  |  |  | fragment |  | -33.79642, 151.13851 |  |
| 8 | 2 | 66 | 1 | 120 |  |  |  | fragment |  | -33.659, 150.88067 |  |
| 8 | 2 | 13 | 1 | 347 |  |  |  | fragment |  | -33.88824, 151.19057 |  |
| 8 | 2 | 76 | 2 | 75 |  |  |  | fragment |  | -33.80146, 150.99908 |  |
| 7 | 2 | 104 | 2 | 63 |  |  |  | fragment |  | -33.87352, 151.26423 |  |
| 7 | 2 | 66 | 10 | 80 |  |  |  | fragment |  | -33.6014, 150.79182 |  |
| 7 | 2 | 89 | 1 | 572 |  |  |  | fragment |  | -33.77898, 151.12846 |  |
| 7 | 2 | 49 | 1 | 910 |  |  |  | fragment |  | -33.82398, 151.19663 |  |
| 7 | 2 | 165 | 2 | 486 |  |  |  | fragment |  | -33.84485, 151.02442 |  |
| 7 | 2 | 98 | 1 | 56 |  |  |  | fragment |  | -33.71591, 151.1049 |  |
| 7 | 2 | 84 | 1 | 142 |  |  |  | fragment |  | -33.97911, 151.11347 | West St after Lower West St, BLAKEHURST (bus, 9) |
| 7 | 2 | 252 | 4 | 86 |  |  |  | fragment |  | -33.72293, 150.91566 |  |
| 6 | 2 | 129 | 3 | 177 |  |  |  | fragment |  | -33.84086, 151.02032 |  |
| 6 | 2 | 66 | 1 | 145 |  |  |  | fragment |  | -33.78356, 150.792 |  |
| 6 | 2 | 65 | 1 | 115 |  |  |  | fragment |  | -33.83471, 151.0155 |  |
| 6 | 2 | 13 | 1 | 132 |  |  |  | fragment |  | -33.91294, 151.1711 |  |
| 6 | 2 | 187 | 1 | 502 |  |  |  | fragment |  | -33.71711, 150.82347 |  |
| 6 | 2 | 30 | 1 | 244 |  |  |  | fragment |  | -33.7528, 150.69213 |  |
| 6 | 2 | 32 | 1 | 252 |  |  |  | fragment |  | -33.84128, 151.24225 |  |
| 6 | 2 | 79 | 2 | 181 |  |  |  | fragment |  | -33.89201, 151.22844 |  |
| 6 | 2 | 314 | 8 | 172 |  |  |  | fragment |  | -33.72327, 150.91485 |  |
| 6 | 2 | 35 | 1 | 116 |  |  |  | fragment |  | -33.9364, 151.09797 |  |
| 6 | 2 | 118 | 1 | 58 |  |  |  | fragment |  | -33.84487, 151.02661 |  |
| 6 | 2 | 269 | 6 | 367 |  |  |  | fragment |  | -33.69356, 150.89756 |  |
| 6 | 2 | 134 | 7 | 1,332 |  |  |  | fragment |  | -33.8666, 151.22671 |  |
| 6 | 2 | 264 | 2 | 304 |  |  |  | fragment |  | -33.84073, 151.02218 |  |
| 6 | 2 | 68 | 1 | 180 |  |  |  | fragment |  | -33.65804, 150.88072 |  |
| 6 | 2 | 109 | 2 | 57 |  |  |  | fragment |  | -33.7265, 150.91658 |  |
| 6 | 2 | 158 | 2 | 146 |  |  |  | fragment |  | -33.8443, 151.02585 |  |
| 6 | 2 | 36 | 1 | 99 |  |  |  | fragment |  | -33.84846, 151.21936 |  |
| 6 | 2 | 142 | 5 | 108 |  |  |  | fragment |  | -33.72504, 150.91575 |  |
| 6 | 2 | 47 | 1 | 52 |  |  |  | fragment |  | -33.78749, 150.68181 |  |
| 6 | 2 | 83 | 17 | 116 |  |  |  | fragment |  | -33.88638, 150.72004 |  |
| 6 | 2 | 46 | 1 | 207 |  |  |  | fragment |  | -33.8337, 151.01525 |  |
| 6 | 2 | 120 | 2 | 303 |  |  |  | fragment |  | -33.86287, 151.05719 |  |
| 6 | 2 | 71 | 1 | 77 |  |  |  | fragment |  | -33.95779, 150.99243 | Lucas Rd opp East Hills Public School, EAST HILLS (bus, 9) |
| 6 | 2 | 126 | 6 | 129 |  |  |  | fragment |  | -33.72087, 150.91484 |  |
| 5 | 2 | 46 | 1 | 68 |  |  |  | fragment |  | -33.91563, 151.23564 |  |
| 5 | 2 | 53 | 1 | 106 |  |  |  | fragment |  | -33.76411, 150.82049 |  |
| 5 | 2 | 42 | 1 | 191 |  |  |  | fragment |  | -33.86923, 151.18073 |  |
| 4 | 2 | 56 | 1 | 140 |  |  |  | fragment |  | -33.75175, 150.69962 |  |
| 4 | 2 | 14 | 1 | 65 |  |  |  | fragment |  | -33.71208, 150.74303 |  |
| 4 | 2 | 17 | 1 | 166 |  |  |  | fragment |  | -33.71133, 150.33115 |  |
| 3 | 2 | 14 | 1 | 355 |  |  |  | fragment |  | -33.70425, 151.09751 |  |
| 3 | 2 | 39 | 1 | 93 |  |  |  | fragment |  | -33.80813, 151.0217 |  |
| 3 | 2 | 26 | 1 | 87 |  |  |  | fragment |  | -33.79532, 151.1893 |  |
| 3 | 2 | 77 | 1 | 120 |  |  |  | fragment |  | -33.76398, 150.81963 |  |
| 3 | 2 | 1 | 1 | 64 |  |  |  | fragment |  | -33.71241, 151.10617 |  |
| 3 | 2 | 26 | 1 | 203 |  |  |  | fragment |  | -33.73301, 150.95797 |  |
| 2 | 2 | 62 | 1 | 180 |  |  |  | fragment |  | -33.8403, 151.20501 |  |
| 2 | 2 | 39 | 1 | 136 |  |  |  | fragment |  | -33.71799, 150.31178 |  |
| 2 | 2 | 56 | 2 | 260 |  |  |  | fragment |  | -33.91129, 151.11579 |  |
| 2 | 2 | 11 | 1 | 74 |  |  |  | fragment |  | -33.9014, 151.18518 |  |
| 2 | 2 | 64 | 1 | 114 |  |  |  | fragment |  | -33.68287, 151.09856 |  |
| 1 | 2 | 24 | 1 | 2,240 |  |  |  | fragment |  | -33.88657, 151.20882 |  |


## Round nine

The orchestrator's two requests of 9 December 2026 on fbade5a and 6e17fb7: round eight's code on N's fifth bakes, and
the joins. N's fifth bakes (`web/public/<city>/city5` in N's worktree: Melbourne 336fb7b6ef, Sydney d47993cb3b) were
cloned into `.geo/<city>/movement/city5-pristine` with `cp -cR` and proved equal to N's by `diff -rq` before and after;
fbade5a's code wrote both cities on them as `bake17-city5`, seed 1, Melbourne first, `parameters.json` left as
bake17-city4's. The joins are built in 6309481 and measured on the fifth bakes, not baked. Nothing was tuned after the
test; nothing was pushed.

| | Melbourne | Sydney |
|---|---|---|
| `bake17-city5`: `v` (network) | e0476e3c55 (1487f81dfe) | ab3178ff55 (b6086ece15) |

### `bake17-city5`: round eight's code on the fifth network

Each write is proved by the review's `check_write.py` (only `w`, `r`, `meta.json`'s `v` and `movement.json` change; the
report agrees with the tiles) and `validate.ts`. The bakes ran beside other sessions' work (a load average of 100 to
150), so their times are not a bake's cost: Melbourne 4,593 s, Sydney 2,126 s.

Against `bake17-city4` (seed 1), by the reports:

| | Melbourne | Sydney |
|---|---|---|
| The centre's scale | 2.6926 → 2.7004 | 1.0664 → 1.0648 |
| Walks a person, the sentence's figure | 1.542 → 1.547 | 0.721 → 0.720 |
| The page's words (`fit` in `movement.json`) | word for word | word for word |
| Walking, left out with their neighbours: within ×2 (×3) | 82 (102) of 128, both | 81 (101) → 81 (100) of 115 |
| median, rms log | 0.937, 1.4276 → 0.937, 1.4273 | 1.164, 1.203, both |
| Every site the fit was not shown: within ×2 (×3) | 91 (113) of 147, both | 84 (106) → 84 (105) of 123 |
| Walking sites that moved (across ×2 or ×3, or by more than ×1.25) | 1: I-Hub at King and Flinders Streets, ×2.00 → ×2.03 | 1: Craigend Street, ×2.98 → ×3.01 |
| The model's km to the survey's | ×2.035, both | ×1.601, both |
| Riding, left out: within ×2 (×3) | 23 (31) of 56, both | 67 (86) → 67 (85) of 110 |
| Riding sites that moved | none | 1: Buckland and Myrtle Streets, 289 counted, 98 → 35 |

The riding site at Buckland and Myrtle Streets lost two thirds of its riders where a gap riders walked across (bit 7),
95 m south of it, is not ridden on the fifth network.

**Volumes.** The week's classes are made afresh on every bake, so links are compared by their written weekday, paired
where a key names the same piece on both networks (scratch `d19/vol5.py`). Among estimated walking links of 1,000 or
more, Melbourne's 28,734 lie within ×1.1 on 98.21% and beyond ×1.5 on 0.63%; Sydney's 42,599 on 97.12% and 0.71%.
Every one beyond ×1.5 lies within 300 m of a change of the network (Melbourne 143 within 50 m and 38 at 50 to 300 m;
Sydney 236 and 61) but one chain of five links in Sydney at −33.8793, 151.2382, 926 → 1,447, 360 to 465 m from a change
whose routes pass both. The weekday is the same to the byte on 93.4% of those walking links in Melbourne and 91.6% in
Sydney. Riding's estimated links of 1,000 or more all lie within ×1.1, the same to the byte on 98.6% in Melbourne and on
every one in Sydney. People-km a weekday on the links both walk: Melbourne 5,138,956 → 5,145,968, Sydney 6,897,944 →
6,900,641.

**What the network changed.** Against the fourth bakes, by each link's key:

| | Sydney | Melbourne |
|---|---|---|
| Walking taken off, links (km) | 4,092 (100.7): service ways' edges 3,979 (100.3) | 8,438 (173.7): service ways' edges 8,257 (173.4) |
| Riding put on or taken off | 1,177 links, each also bit 7 (the gaps riders walk across) | 2,169, likewise |
| Keys gone, new | 1,515 (9.7 km), 2,061 (28.9 km) | 3,475 (19.4 km), 3,510 (46.3 km) |
| A key kept, its piece another (its ends more than 5 cm apart) | 2,366 | 5,538 |

All of it is the rules' and the gaps', as N's hand-over says, but the last row. N writes that every link but those a
join cuts in two keeps its id and ends. On the fifth bakes 2,366 links in Sydney and 5,538 in Melbourne keep their key
while it names another piece, its length changed by up to 400 m: of them 1,588 and 4,288 have the fourth's piece on the
fifth under another id in the same tile. Corrs Lane's footpath 0_0:320479535 was 68 m on the fourth and is 22 m on the
fifth, its other part under a new id. Matching by key alone therefore pairs different pieces. The counts are matched
afresh on each network, so they are untouched; my comparisons pair links by their ends. Examples for N: Sydney
−87_21:451798044 (shared, 5 m → 23 m), −87_21:685475486, −87_21:834713567; Melbourne −33_−9:29279152 (footpath, 124 m →
1 m), −33_−9:103210879, −33_−9:302450818.

**The counted links.** Every count matched on both networks: in Melbourne all 413 sit on the same links, the same lines
and the same named way; in Sydney 314 of 315. The one is a riding count, Campbelltown Station's bike shed (Hurley
Street): its 16 m path was one of the gaps riders walk across on the fourth, is not ridden on the fifth (bit 7 again),
and the count now takes the 84 m service way beside it, the same way its source names. The joins left every counted
link whole.

**The tied links.** Walking: Melbourne ties 37,836 links (37,979 on the fourth); 166 of the fourth's are not tied on the
fifth, 123 of them streets' edges no longer walked and 43 pieces a join cut in two or N took away. Sydney ties 48,488
(48,586); 177 of the fourth's are not tied on the fifth: 114 no longer walked (112 streets' edges, 2 footpaths), 60 cut
in two or taken away, 3 still walked. Riding: Melbourne 6 of 9,892 (2 gaps no longer ridden, 3 cut or taken away, 1
still ridden); Sydney 70 of 31,782 (20 gaps no longer ridden, 36 cut or taken away, 14 still ridden).

**The path beside, at N's busiest places.** At each way N's hand-over lists ("The ten busiest, and the named places"),
the walking written on the way's edges and on the paths running along it within 30 m, a weekday, mean by length,
`bake17-city4` → `bake17-city5` (scratch `d19/rule1.py`). Where N drops a side, its walkers reappear on the path beside;
where N keeps one, they stay on it, but at Woodhouse Lane, whose kept side is a dead end the walks no longer take.

| Sydney | N on the fifth | Its edges | The paths beside |
|---|---|---|---|
| Harkeith Street, 674387756 | dropped | 5,792 → 0 | 839 → 6,395 |
| Station Pickup/Dropoff, 1468422955 | dropped | 7,795 → 0 | 3,779 → 5,625 (its sidewalks 4,095 → 10,492 and 140 → 6,395) |
| Railway Colonnade Drive, 173850343 | both sides kept | 8,347 → 8,184 | 17,087 → 17,032 |
| Railway Colonnade Drive, 1116730557 | not a candidate | 7,486 → 7,486 | none within 30 m |
| Circular Quay West, 1240351987 | one side kept, one dropped | 3,046 → 6,347 (66 → 34 m of edge) | 6,462 → 6,462 |
| Woodhouse Lane, 526980257 | one side kept (a dead end), one dropped | 3,648 → 0 | 0 → 1,797 (a new piece of path, 0.3 m off, 9,044) |
| Denison Street, 27375929 | kept (a dead end) | 2,079 → 2,079 | 2,635 → 2,635 |
| Blacktown, 58056680 | dropped | 534 → 0 | 4,009 → 4,432 |
| Willoughby Road, 6111680 | dropped | 2,157 → 0 | 4,372 → 5,116 |
| Fairfield's bus interchange, 1413600084 | kept (a dead end) | 2,915 → 2,915 | 1,343 → 1,382 |
| Station Pickup/Dropoff, 784391847 | not a candidate | 4,107 → 3,181 | 2,639 → 2,781 |
| Station Pickup/Dropoff, 784391848 | not a candidate | 4,960 → 4,960 | 10,020 → 10,117 |
| Railway Colonnade Drive, 228775945 | not a candidate | 7,660 → 7,498 | 14,705 → 14,666 |

| Melbourne | N on the fifth | Its edges | The paths beside |
|---|---|---|---|
| Southbank, by Clarendon and Spencer Streets, 46278049 | both sides dropped | 131 → 0 | 11,182 → 11,215 |
| Queens Bridge Street, 789941182 | dropped | 4,357 → 0 | 4,535 → 5,421 |
| Corrs Lane, 22930652 | both sides dropped | 1,728 → 0 | 974 → 1,920 |
| Watergardens, 910277972 | both sides dropped | 2,474 → 0 | 882 → 2,187 |
| New Chancery Lane, 207460361 | both sides dropped | 2,606 → 0 | 1,024 → 2,493 |
| Cranbourne Station's bus way, 1296971783 | not a candidate | 172 → 0 | 5,076 → 5,278 |
| By Kings Way, 24590330 | dropped | 2,622 → 0 | 7,419 → 8,191 |
| 515110222 | one side dropped, one kept | 1,484 → 2,252 (434 → 237 m of edge) | 449 → 756 |
| Hannah Street, 671543995 | both sides dropped | 1,259 → 0 | 1,247 → 2,607 |
| By Church and Chapel Streets, 227167958 | not a candidate | 0 → 4 | 608 → 643 |
| The lane at −37.81846, 144.99837, 1127652258 | both sides kept (dead ends) | 0 → 0 | 0 → 0 |

One moved that N's table does not explain: Cranbourne Station's bus way (1296971783, `motor_vehicle=no`), which N's
table reads "not a candidate: a building between", is not walked on the fifth. Its edge 28_−32:725638322 (21 m) and
three short edges by it (28_−32:7147377, 28_−32:427179568, 28_−32:1980964613) keep riding and lose walking (flags
00010111 → 00010110). Its walkers are on the shared path and path beside it. For N.

### Trip ends joined where people come out (6309481, measured, not baked)

A cell's trip ends joined the six walking nodes nearest its middle, of any piece and any kind. Westfield Parramatta's
cell (12,270 people a weekday, 10,106 of them jobs) joined five nodes of a piece no walk can leave and, 88 m off, the end
of Aird Street, the lane behind the centre the orchestrator names. A cell in Chatswood (−33.7970, 151.1839) joined six
nodes of a piece cut off from the rest. On N's fifth bakes 17,629 of Sydney's 310,582 cells with trip ends joined only
nodes off the main piece, and 9,356 only nodes on a service way's edges alone.

The rule (`modellib/doors.py`, walking only; riding joins as before):

1. A trip end joins the walking graph's main piece (the largest set of nodes each of which a walk can reach from every
   other), its k nearest nodes there, where any lies within reach; else it joins as before, so a town the main piece
   does not reach (Portarlington, on the Bellarine) keeps its own. The stops' fall-back joins likewise.
2. A cell whose middle lies in a building of 2,500 m² or more joins at the building's mapped doors: an `entrance=*` node
   within 1.5 m of its outline, not `emergency`, `service`, `garage` or `parking`, each joined to its nearest node of the
   main piece within 30 m, at the length of the walk from the cell's middle through the door.
3. Where such a building's doors are unmapped or lie beyond 30 m of the main piece, its cells join the nearest nodes of
   the main piece that are not on a service way's edges alone: the front, not the lane behind.

The rule and a digest of the doors it read go into every walking load's and decay's cache key (`draws.ends`) and into
the report; `parameters.json` records `walkEndsAtDoors` when `--parameters` writes it. Seven tests
(`EndsWherePeopleComeOut`).

What the extracts hold: Sydney 5,515 buildings of 2,500 m² or more, 1,308 doors on 561 of them; Melbourne 8,068 and
1,192 doors on 517. The large buildings hold 11% of each city's trip ends' weight; doors are mapped for about a third of
that.

| Joins that change | Sydney | Melbourne |
|---|---|---|
| Cells with trip ends | 310,582 | 300,079 |
| Joined otherwise | 7,675 (9.6% of the weight) | 6,988 (9.5%) |
| at a large building's doors | 448 cells (4.4%) | 473 (3.6%) |
| in a large building without usable doors, off its lanes | 1,125 of 3,073 (6.9%) | 1,413 of 4,427 (8.9%) |
| elsewhere, from a cut-off piece to the main one | 6,102 (2.4%) | 5,103 (2.3%) |
| the nearest join of those that change, median | 47 m → 72 m | 45 m → 66 m |
| cells left with every join lost | 0 | 0 |

Within 1 km of each city's centre a fifth of the trip ends' weight joins otherwise: Melbourne 20.5% (10.6% at doors,
5.9% off the lanes), Sydney 21.4% (18.5% and 1.2%).

**Measured.** Walking alone to the fit (`--stage fit --mode walk`), seed 1, on N's fifth bakes, each from a copy of its
code (fbade5a without, 6309481 with) reading the worktree's inputs, with model folders cloned apart from bake17-city5's.
The run without the rule reads bake17-city5's loads, so its test is the bake's.

| Walking's fit | Melbourne without → with | Sydney without → with |
|---|---|---|
| The centre's scale | 2.700 → 2.636 | 1.065 → 1.048 |
| Walks a person, the sentence's figure (rounded, the same words) | 1.547 → 1.513 | 0.720 → 0.713 |
| Left out with their neighbours, within ×2 (×3) | 82 (102) → 84 (102) of 128 | 81 (100) → 79 (100) of 115 |
| median, rms log | 0.937, 1.427 → 0.908, 1.425 | 1.164, 1.203 → 1.148, 1.203 |
| Every site the fit was not shown, within ×2 (×3) | 91 (113) → 92 (113) of 147 | 84 (105) → 82 (105) of 123 |
| Sites not shown moving by more than ×1.25 | 21: 12 nearer their counts, 9 further | 1, nearer: York Street, ×1.86 → ×1.27 |
| The left-out sites' median miss, \|log ratio\| | 0.470 → 0.418 | 0.357 → 0.345 |
| Walking's components at scale one, people-km a weekday | 3,468,746 → 3,459,834 | 5,822,482 → 5,774,507 |

By the left-out score the rule moves two sites in each city, Melbourne's up and Sydney's down. Sydney's two sit on the
line: Market Street between George and Pitt Streets ×0.52 → ×0.49, George Street between Grosvenor and Essex Streets
×0.51 → ×0.50. Site by site the rule moves Melbourne more than a second seed does: between round eight's two seeds 8 of
Melbourne's sites and 1 of Sydney's moved by more than ×1.25, between the fourth and fifth networks none. Melbourne's
moves gather about Flinders Street and the river: nearer their counts the Flinders Street underpass's walkway (×0.09 →
×0.52), Sandridge Bridge (×0.36 → ×0.70), Flinders Street's south side (×0.42 → ×0.77) and the Flinders Lane crossing
(×0.58 → ×1.11); further, Flinders Street at ACMI (×1.71 → ×2.74), Flinders Lane at Swanston Street (×1.26 → ×1.74) and
Swanston Street's steps (×10.5 → ×14.8).

At the places named, people-km a weekday at scale one on the walking links within 60 m (80 m at the shopping centres'
middles), without → with:

| Place | Without | With |
|---|---|---|
| Aird Street, Parramatta | 5,178 | 1,313 |
| its two lane edges, −20_5:762193131 and −20_5:1766642692 (people a weekday) | 35,950 and 33,815 | 0 and 0 |
| the path and crossing to the centre's doors, −20_5:1216656396 and −20_5:308522577 | 1,197 and 4,604 | 19,854 and 19,709 |
| Westfield Parramatta's middle (80 m) | 871 | 257 |
| Castle Hill (80 m; the cell's trip ends now join at the centre's doors, 168 to 344 m by the walk through them) | 737 | 61 |
| Chatswood, the cell above | 85 | 255 |
| Melbourne Central | 1,125 | 1,295 |
| The airport's forecourt | 0.2 | 0.2 |

**The stops off the main piece.** A stop joins its marked nodes (a train station's within 400 m, a tram or bus stop's
within 40 m) before the fall-back the rule changes. Where all of a stop's marked nodes lie off the main piece, the cells
that once joined the same piece now join the main one, and the stop's walks find nowhere to go: Melbourne's Showgrounds
Station (2,823 a day; walk.rail's lost trips 0 → 2,823) and 67 tram and bus stops (2,985 a day; walk.tram's lost 7,260
→ 9,328, walk.bus's 800 → 2,507); Sydney's 28 bus stops (826 a day; walk.bus's lost 133 → 810). Cockatoo Island Wharf's
marked nodes lie off the main piece too, but the island's cells join the same piece, so its walks stay (walk.rail's lost
trips 0 with the rule). I propose the
stops join as the cells do (their marked nodes on the main piece where any lie within reach, else as now); not built.
The cells' lost trips fall with the rule (Melbourne's walks to school 2,460 → 1,771, errands 3,102 → 1,652; Sydney's
6,751 → 5,764 and 7,290 → 5,351).

### Cells whose nearest node is off the main piece

Before the rule, 17,629 of Sydney's cells with trip ends (16,714 residents and 39,695 jobs) joined only nodes off the
main piece, and their walks could reach only that piece. The rule joins every cell with the main piece within 150 m to
it. What is left joins only a piece of its own, the main piece further off: Sydney 16,926 cells, 0.35% of the trip ends'
weight (the main piece 150 to 300 m off for 66% of that weight, 300 to 600 m for 26%); Melbourne 10,180 cells, 0.49% (53%
and 21%; for 24% the main piece lies more than 5 km off: the towns of the Bellarine and the Mornington Peninsula). I
propose one step more (not built): where the main piece lies within the far reach (600 m) and beyond 150 m, join it
there before any piece of the cell's own. That leaves 0.03% of Sydney's weight and 0.13% of Melbourne's off the main
piece, and joins the rest to it by a straight line of 150 to 600 m.

N's pieces (handoff-network.md, "Rule 2's cut-off pieces"), all in Melbourne:

| Piece | Cells joined to it before (weight) | After |
|---|---|---|
| The airport's forecourt, −37.67030, 144.85414 (40 nodes) | 10 (973) | 1, the weight nil; the terminal's cells join its doors or the main piece |
| Beside it, −37.67102, 144.84988 | 1 (314) | none |
| Beside it, −37.67020, 144.85074 | none | none |
| Southland, −37.95822, 145.05492 (5 nodes) | 1 (930, five of its six joins) | none |
| Haig Street's two pieces | joined to the main piece in the fifth bakes, as N says | |

One cell at the airport, weight 30 (−37.6690, 144.8410), still joins only a cut-off path 241 m off, the main piece more
than 150 m away; the step proposed above would join it to the main piece. The forecourt itself carries next to nothing
with the rule or without (0.2 people-km a weekday at one): its walking waits on N's piece.

### The six counts under a fiftieth

**Boyd Park and St James Road: a count set against both footways.** In each the routes take one of two lines a few
metres apart and the count is matched to the other. Boyd Park's counter stands 1.4 m from the park's path; its source
counts "north and south", the ways at its point run otherwise, and a counter's footpath within 8 m is preferred to a
nearer path (`PREFER`), so it takes the footpath 7.8 m off, which carries one walker at scale one while the path carries
1,373. St James Road's survey names the north side; the shared path 4.2 m from its point bends 36° from the street, so
the test for lines parallel to the nearest (cos 0.9) passes it over for the footpath 12.8 m off, which carries none at
one while the shared path carries 7,345 (counted 6,196).

I propose a screen line: a count is set against every walking link that crosses a short line through its point at
right angles to the way it counts, 8 m each side for a counter on a footway and 25 m on the named side for a survey of a
street (its present widths), crossings only where the count is a crossing's; each line crossed once. It takes the place
of "parallel to the nearest, of the nearest's kind" (`one_piece`), and keeps the crossings' counts as they are. Measured
with bake17-city4's loads at scale one (all walking components):

| | Counted a weekday | Its links now, at one | With the line, at one |
|---|---|---|---|
| Boyd Park | 2,112 | 1 | 1,374 (the path 1,373, the footpath 1) |
| St James Road, north side | 6,196 | 0 | 7,345 (the shared path) |

It would give other links to 15 of Sydney's 133 walking counts (junctions and crossings left as they are) and 23 of
Melbourne's 197, most of them central: the Flinders Street underpass's walkway (15,785 counted; 933 → 3,527 at one),
Chalmers Street (13,572; 16,691 → 28,617) and Hyde Park at Park and Elizabeth Streets (3,814; 755 → 6,149). It moves the
fit, so it waits for the orchestrator's word; a second choice is to apply it only where the present links carry under a
fiftieth at one, but that is a rule chosen after the test.

**The Southern Cross Bridge and Craigend Street.** Their places and keys, on the fifth bakes, are in the notes folder
(`model-M-islands-city5.json`): Melbourne's piece of 21 nodes and 29 links (107 m of footpath, path and crossing; middle
−37.817895, 144.950455; its nearest main node 1087145958, 14.1 m off) and Sydney's of 40 nodes and 52 links (346 m;
middle −33.876591, 151.222972; its nearest main node 2094305473, 38.0 m off). Both are islands: every walking edge of
each stays within it.

**The Harbour Bridge's south end.** The rules' paths walked for their own sake leave out the bridge's walkway, and
within 400 m of the count lie 85 residents and 1,785 jobs, so the model lays the walk to work over it (736 of 781 at one)
and next to nothing else.

### The Metro Tunnel's five stations

The open counts stop short of the tunnel. The model's stations come from the Department of Transport and Planning's
Train Service Passenger Counts and the annual metropolitan station entries (both CC BY 4.0); each dataset's latest year
is 2024-25, which ends five months before the tunnel opened on 30 November 2025 (checked on Transport Victoria's open
data portal, 9 December 2026: 2025-26 is in neither). The monthly patronage by mode runs to June 2026, by mode alone.
The government's media releases give a few station figures (the opening weekend's riders at each of the five; 7.7
million journeys at Town Hall by 28 October 2026): totals, not counts by hour and kind of day, published without a data
licence.

What `stops.py` would need, once the 2025-26 counts are published:

- `MEL_COUNTS` and `MEL_FILES` pointed at the 2025-26 files, and `mel_counts` kept to the days from the timetable change
  of 1 February 2026, when the Sunbury, Cranbourne and Pakenham lines left the City Loop for the tunnel (the year mixes
  both patterns; its counts at Flinders Street, Southern Cross and the Loop's stations change with it);
- the five stations' parents in a timetable fetched after the change (`ptv-gtfs.zip`), which `mel_build` matches to the
  counts by name within 1.5 km (the timetable is not in this worktree, so whether they are there is unchecked);
- the entries check (`annual_metropolitan_train_station_entries_fy_*.csv`) moved to the same year;
- `ASOF`, `year` and the source's words in `stations.json` changed with it.

### For the orchestrator

1. **`bake17-city5` is written and proved**, the fifth network's candidate for R's sheets. Against `bake17-city4` the
   sentences are word for word, the scales move by under 0.3%, one walking site in each city crosses a line by three
   hundredths, and every count stays on its street.
2. **Two things for N.** 2,366 links in Sydney and 5,538 in Melbourne keep their key while it names another piece
   (examples above); and Cranbourne Station's bus way (1296971783) loses its walking though N's table reads "not a
   candidate". The islands at the Southern Cross Bridge and Craigend Street, with their keys, are in
   `model-M-islands-city5.json`.
3. **The joins rule waits for your word.** By the left-out score it moves two sites in each city, Melbourne's up and
   Sydney's down, at the edge of the bound you set; site by site it moves 21 of Melbourne's (12 nearer their counts),
   against 8 between two seeds, and the centre's scale 2.4% (Melbourne) and 1.6% (Sydney); the sentences' figures
   round to the same words. Before a bake I would add the stops joined as the cells are (Showgrounds Station and 67 tram and bus stops in
   Melbourne, 28 bus stops in Sydney, lose their walks with the rule as built) and, if you agree, the step for cells
   whose main piece lies 150 to 600 m off. Which of these to bake is yours.
4. **The six counts.** The screen line for Boyd Park and St James Road, which gives other links to 15 of Sydney's
   walking counts and 23 of Melbourne's, waits for your word; the Harbour Bridge is the rules' (above).
5. **The Metro Tunnel.** The open counts end with 2024-25; `stops.py` needs the four changes above once 2025-26's are
   published.

## Round eight

The orchestrator's decisions of 9 December 2026 on 7349ac8: three decisions and four mends. Built in fbade5a; both
cities written again from `bake4-pristine` in `bake17-city4` (seed 1) and `bake17-city4-seed2`, proved by the review's
`check_write.py`, `validate.ts` and `diff -rq`. The eight seeds' walking is read again from 21d9ced's cached loads with decisions 1 and 3
and mend 5 in place (the week stage, walking alone, nothing written into the model's folder; the joins' order of mend 6
is not in those loads). Nothing was tuned after the test; nothing was pushed.

| | Melbourne | Sydney |
|---|---|---|
| `bake17-city4`: `v` (network) | 77185546d1 (10c33978d3) | 232776a50a (48b7472bff) |
| `bake17-city4-seed2`: `v` | de4f144fa8 | 0e6f3529e5 |

### Decision 1: a count the model lays next to nothing at takes no part in the scale

A count where the whole model at a scale of one (every component, held and fitted) lays under a fiftieth of what was
counted, in a band it counted, takes no part in the fit of the scale (`fit.NEXT_TO_NOTHING`, `far_under`, `fit_form`) or
in the councils the sentence names (`in_scale`). It stays in the left-out score as the miss it is. The report names
each in `modes.walk.forms.underAFiftieth`, with the band where the model lays least of its count, the count and the
model at one there, and the same over the weekday; `modes.walk.sites.underAFiftieth` counts them, and the bake's log
prints them.

My list is the reviewer's in Melbourne on all eight seeds: Boyd Park, the Southern Cross Bridge's path and Arden
Station's path steps. In Sydney it is St James Road and Craigend Road on every seed, and the Harbour Bridge's south end
on seeds 1, 2, 4 and 5: its Sunday is 6,165 counted against 120 to 123 at one, at the fiftieth's edge of 123.3, so the
draw puts it in or out. By the weekday's total in place of a band the list is the same in Melbourne on every seed, and
in Sydney St James Road and Craigend Road alone: the bridge's south end is ×8 under over the weekday (6,236 against
757).

Why the model lays next to nothing at each, from the cached loads of seed 1 (`bake16-city4`), the walking graph's
strongly joined parts and the stops (scratch `d18/six*.py`):

| Count | Counted a weekday | The model at one | Why it lays next to nothing there |
|---|---|---|---|
| Boyd Park, COM Pole 2837 (Melbourne) | 2,112 | 1 | A count matched beside the routes. Its source counts "north and south" and no way at its point runs so, so it takes its nearest link, a 103 m footpath; the park's paths 10 to 12 m off carry 1,100 to 2,100 a weekday at one (most of it walking for recreation and errands). 13,407 residents and 12,638 jobs lie within 400 m; every link there is joined. |
| Southern Cross Bridge, path (Melbourne) | 17,033 | 0 | A count matched beside the routes, beside a piece joined to nothing. Its source calls it a crossing, so it takes the nearest crossing, 23 m off, which carries none; the bridge's path 4 m from its point carries 4,314 at one. 29 of the 53 walking links within 60 m are an island of 21 nodes and 58 edges with no edge in or out. |
| Arden Station, path, steps (Melbourne) | 1,080 | 0 | No trip ends: the station is not among the model's stops. The stations' passenger counts are the department's of 2024-25, before the Metro Tunnel; none of its five stations (Arden, Parkville, State Library, Town Hall, Anzac) is a stop, so nobody arrives or leaves by train there. The station's paths carry nought to two at one; the footpaths beyond, 90 to 160. |
| St James Road, north side (Sydney) | 6,045 | 0 | A count matched beside the routes. It runs along the street it names, its north side: an 8 m footpath that carries none, while a shared path 4 m from its point carries 5,598 at one (most of it the visitors' walks). |
| Craigend Road, south side (Sydney) | 582 | 0 | A path joined to nothing. 52 of the 55 walking links within 60 m are an island of 40 nodes and 102 edges with no edge in or out; the street its source names is not found (the street there is Craigend Street), and no joined link runs between the two it lies between, so it takes its nearest joined link, a 245 m footpath no route uses. 8,137 residents live within 400 m. |
| The Harbour Bridge, south end (Sydney) | 6,236 | 757 | A rule, and few trip ends. Its band is Sunday: 6,165 counted against 120 to 123 at one, at the fiftieth's edge (123.3), so it is out of the scale on some seeds and in on others. The model lays the walk to work over the bridge (736 of 781 at one) and next to nothing for its own sake: the path is not among the rules' paths walked for their own sake, and within 400 m are 85 residents and 1,785 jobs. On the weekday's total it is ×8 under, not ×50. |

For the joins: two islands joined to nothing (21 nodes at the Southern Cross Bridge, 40 at Craigend Street), the Metro
Tunnel's five stations missing from Melbourne's stops, and two counts matched to a footpath beside the routes where a
mapped path a few metres off carries the walkers (Boyd Park, St James Road; the "one footway mapped twice" of decision
c). The Harbour Bridge's path is the rules' to decide.

### Decision 2: the share rule kept, the counts near the half listed

The rule stands. The report lists, in `modes.walk.nearTheHalf`, every count in the fit or apart with more than half its
links on the rules' paths whose share of the walking on its way lies within ten points of the half
(`model.NEAR_THE_HALF`), nearest first: its name, source, share, people on their way and whether it is in the fit or
apart on that seed. A count apart is listed as well as one in the fit, since the draw moves a count either way; the
sites never shown are not.

| Count | Listed on seeds | Its place | Its share on the way |
|---|---|---|---|
| St Kilda Road at Alexandra Gardens (Melbourne) | all eight | in the fit on 1, 2, 3, 5 and 6; apart on 4, 7 and 8 | 0.486 to 0.518 |
| Birrarung Marr, Pole 1109 | all eight | in the fit | 0.586 to 0.594 |
| Towards the City near Federation Square Bridge, Pole 1120 | 3 to 7 | in the fit | 0.594 to 0.600 |
| Pumping Station No. 2, Macaulay Road | all eight | apart | 0.429 to 0.434 |
| Docklands, path | all but 6 | apart | 0.405 to 0.426 |
| Birrarung Marr East at Batman Avenue's bridge | 3, 5 and 6 | apart | 0.403 to 0.415 |
| Hyde Park at Park and Elizabeth Streets (Sydney) | 1, 2, 3, 4, 6 and 8 | in the fit on 1 and 8; apart on 2, 3, 4 and 6 | 0.422 to 0.549 |

Two of them change place with the seed, the two the orchestrator named: St Kilda Road at Alexandra Gardens (in the fit
on five seeds, apart on three) and Hyde Park at Park and Elizabeth Streets (in the fit on seeds 1, 5 and 8, apart on the
other five; on 5 and 7 its share lay further than ten points from the half, so it is not listed there). The others keep
their place on every seed.

### Decision 3: fewer where fewer are about, only clear of one

"It lays fewer where fewer are about" is written only where the centre's scale is at or beyond ×1.25, or at or under
×0.8 (`model.CLEAR_OF_ONE`, its reason beside it). Measured again with decision 1 in place, the scale's standard error
by leaving a site out is 13.5% in Melbourne and 13.2% in Sydney on seed 1 (the reviewer read 14.3% and 13.2% with every
count of the fit in it). It is never written in Sydney and always in Melbourne, on all eight seeds. A test reads the
sentence on either side of each bound.

### Mend 4: the mutants' effects tested

The reviewer's 51 mutants run against the new tests: all caught. The seven that survived are caught by new tests:

| Mutant | Caught by |
|---|---|
| C4, Inputs keeps the first seed; C6, a second seed's files take the first's names; C8, Sydney carried over from Melbourne's first seed | `test_the_seed_names_and_carries` |
| C5, run does not hand the seed to Inputs; C7, `--parameters` for any seed | `test_run_hands_on_what_its_pieces_make` |
| K15, the origin's place to the nearest 100 m | `test_a_draw_is_keyed_to_the_origins_place_in_whole_metres` |
| K17, the trips laid from an origin kept by `+=` | `test_the_trips_laid_from_an_origin_sum_all_its_draws` |

K17 is not equivalent: a batch's rows are draws of origins, so one origin's draws can share a batch, and `+=` keeps one
of them where `np.add.at` sums them all; the comment says so, and the test lays eight draws. The five that kept each
call and dropped its effect are caught where the effect is tested: D17b (the knots' loads thrown away), D18b (the paths'
figures zeroed) and D16b (the stop swallowed) by `test_run_hands_on_what_its_pieces_make`, which runs `model.run` on
fakes of its pieces and reads what each hands on; D3b (no paths' source) and D10b (the paths' record dropped) by
`test_make_week_names_the_paths_source_and_records_them`. C3's text moved (the draws' record now holds the joins), so it
was run again on the new line: caught.

This round's own changes, undone or bent one at a time: 23 of 24 caught. The one left is equivalent: a band counted as
nought can never be under a fiftieth of nought.

### Mend 5: whether a link is counted no longer turns on the draw

The cause: 255 classes leave room for 183 after walking's 48 and riding's 24 from the clustering, and in Melbourne 196
sites waited for a class of their own. k-means over the waiting sites alone shared classes among them, and which sites
wait turns on the draw (steps 1 and 2 judge a site against the clustering's classes, which are the model's). So the
sites that shared a class, and which of them their class failed, moved with the seed.

The mend: the sites that share a class are found from every counted site's counts, waiting or not, by single linkage
closest first; two join only where the class made from them holds every member within `observed.JOIN_WITHIN` before
rounding (25% less twice the byte's half step, so the byte cannot take one past 25% as written), and only then, if there
is still too little room, the closest regardless. A class is made for each group with a waiting member, from all its
members' counts. Melbourne's seeds 1 and 2 with the new code: walking observed on 188 of 188 counted links on both,
riding 68 of 68, no link differing; 174 classes added, 246 in all, none tied. Before, 183 and 177 observed, 5 and 8
tied. In `bake17-city4` and its second seed, Melbourne's walking is observed on the same 188 counted links and tied on
the same 37,979, riding on 68 and 9,892; Sydney's walking on 247 and 48,586, its riding tied on 31,782, on both seeds.

### Mend 6: ties of no length broken by the place

The cause: every edge carries `assign.EPS` (0.01 m), so no two routes inside a destination's list tie. The tie is
earlier: where two nodes stand in one place, which of them the KD-tree hands back (as a point's one nearest beyond
reach, or at the cut of its k nearest) turned on the network's numbering. The mend: `Graph.nearest` asks the tree for
k + 8 (twice as many again while the k-th's distance runs to the last it gave) and orders those at one distance by
their node's key, the least of the keys of the edges leaving it (else entering it), which stays with the place;
`attach` and the marked stops' joins use it. A test numbers one network two ways and joins the same place.

It is cheap to run: one pass over the edges for the keys and a sort of k + 8 a point. But `assign.JOINS` is in every
cache key that rests on the draws, so every load and decay is laid again once: `bake17-city4` is the first bake on it
and laid them all. Joining every one of Sydney's 588,000 cells takes 1.0 to 1.1 s where the tree's own order took
0.6 s; 31 of them (0.005%) join otherwise, each at the same distances. The relay is what the fifth network's bake would
cost anyway, since every load is keyed to the network.

### Mend 7: the hand-over's slips

Mended in the draw's section above: seed 2's versions (Melbourne cfccff1d36, Sydney 63248998f5); of the links on the
way in one seed alone, a third sit at the floor of 100, not at the half (36 of Melbourne's 120, 75 of Sydney's 216);
the blocks' bits are one origin's, a component's sum differing in its last bits; the cost, below.

### What a whole bake costs, timed alone

Seed 1 was baked one city at a time, each from a fresh clone, every load and decay laid again (mend 6's key moves
them all). It was not quite alone: another session's network jobs shared the machine, about six of its twenty cores on
average through Melbourne's bake and two through Sydney's (sampled every 30 s; the bake itself takes ten). Against
`bake15-city4`, baked the same way the night before, its load unrecorded:

| | Melbourne: bake15 | bake17 | | Sydney: bake15 | bake17 | |
|---|---|---|---|---|---|---|
| The whole bake | 2,054 s | 2,614 s | ×1.27 | 1,149 s | 1,250 s | ×1.09 |
| Walking's loads (the loads' records, a component laid twice counted twice) | 962 s | 1,515 s | ×1.57 | 496 s | 690 s | ×1.39 |
| Riding's loads | 275 s | 310 s | ×1.13 | 147 s | 152 s | ×1.03 |
| Peak memory of the bake's processes | 33 GB | 31 GB | | 21 GB | 20 GB | |

Both inside the bound of twice. Walking's loads take ×1.57 in Melbourne, within the review's ×1.5 to ×1.7, and ×1.39
in Sydney, below it; a whole bake costs less in proportion, its calibration, fit and writing costing what they did.

### `bake17-city4`

The candidate R draws the fresh sheets from. Proved as before: the review's `check_write.py` passes both cities ("ALL
CHECKS PASS": every file of `bake4-pristine` the same but `movement.json`, the tiles' bytes against the report), and
`validate.ts` reads both `movement.json` files and `parameters.json` as good; `bake4-pristine` is still N's `city4` by
`diff -rq` (no difference in either city). `parameters.json` is written from it and gains `fitNextToNothing`; the rest
is as `bake16-city4` wrote it (the centre's knots from Sydney's 115 fitted sites).

Its sentences, beside the sheets' (`bake13-city`):

| | `bake13-city` (the sheets) | `bake17-city4` |
|---|---|---|
| Melbourne, walking (`fit.walk.how`) | The model is fitted to walking counted on streets in the City of Melbourne. Where as many people are about as on most of those streets, the counts find more people on foot than Victoria's household travel survey records, and the model lays 1.6 short walks a day about a centre for every job there, every visit to a shop or place to eat and every arrival by public transport; it lays fewer where fewer are about, and where fewer are about than on any street it was fitted to, the rate is an assumption. Over the whole city the model walks twice the kilometres the survey records. | The model is fitted to walking counted on streets in the City of Melbourne. Where as many people are about as on most of those streets, the counts find more people on foot than Victoria's household travel survey records, and the model lays 1.5 short walks a day about a centre for every job there, every visit to a shop or place to eat and every arrival by public transport; it lays fewer where fewer are about, and where fewer are about than on any street it was fitted to, the rate is an assumption. Over the whole city the model walks twice the kilometres the survey records. |
| Sydney, walking | The model is fitted to walking counted on streets in the City of Sydney and two other councils. Where as many people are about as on most of those streets, the counts find more people on foot than the New South Wales Household Travel Survey records, and the model lays seven short walks a day about a centre for every ten jobs, visits to shops and places to eat, and arrivals by public transport there; where fewer are about than on any street it was fitted to, the rate is an assumption. Over the whole city the model walks 1.6 times the kilometres the survey records. | the same, word for word |
| Both cities, the paths (`sources[model:walks-for-their-own-sake].fit.how`) | The counts on paths through parks and along the shore are kept apart from the model's fit, as a test. | The counts on these paths are kept apart from the model's fit, as a test. |

Melbourne's walking differs in one figure, 1.5 walks a person for bake13's 1.6; the paths' sentence is the one decided
on the review of 5bce7be (first written in `bake14-city`). Riding writes the model as laid in both, with no sentence.

Against `bake16-city4` (seed 1, the same network), the loads at scale one as laid, component by component: at most 0.04%
of a component's links differ by more than 0.1% (most in the centre's second part, `walk.centre.one`: 479 of 1,112,247
in Melbourne, 289 of 787,824 in Sydney), and every component's sum is the same within 0.001%. Those are mend 6's ties.
The weeks as written: Sydney's estimated walking links are bake16's to the byte (51 links of 2,020,827 differ in their
volume); Melbourne's move one step of the byte where the centre's walks reach (nine in ten estimated links of 1,000 or
more within ×1.05, none beyond ×1.5), the scale having gone from 2.830 to 2.693 with Boyd Park out of it. The walked set
is bake16's in both cities, link for link. Melbourne's walking observed on 188 counted links, where bake16 had 183 and
five tied (mend 5); Sydney's on 247, as before.

Its report gives seed 1's reading in the eight seeds' table below (made from 21d9ced's loads, before mend 6) to the
last digit: Melbourne's scale 2.6926, 1.542 walks a person, 82 of 128 left out within ×2, the kilometres ×2.035;
Sydney's 1.0664, 0.721, 81 of 115, ×1.601. Mend 6's joins move none of them. Under a fiftieth: Melbourne's three, and in
Sydney St James Road, Craigend Road and the Harbour Bridge's south end (its Sunday 123.1 at one, the edge 123.3). Near
the half: four in Melbourne (St Kilda Road at Alexandra Gardens, 0.518, and Birrarung Marr, 0.592, in the fit; the
Pumping Station, 0.432, and Docklands' path, 0.405, apart), and in Sydney Hyde Park at Park and Elizabeth Streets
(0.549, in the fit). The councils the sentence names rest on 125 sites in Melbourne and 112 in Sydney (the City 107,
Inner West four, Woollahra one), the fit's 128 and 115 less the counts under a fiftieth.

### Eight seeds

The addendum the draw's section promised. The walking of eight seeds read again from 21d9ced's cached loads, with
decisions 1 and 3 and mend 5 (scratch `d18/fit8`, the week stage, walking alone; no log lays a block, so every load was
read from the cache):

| Seed | Melbourne: the centre's scale (21d9ced's) | Walks a person | Left out within ×2 | Sydney: the centre's scale | Walks a person | Left out within ×2 |
|---|---|---|---|---|---|---|
| 1 | 2.693 (2.830) | 1.54 | 82 of 128 | 1.066 | 0.72 | 81 of 115 |
| 2 | 2.664 (2.664) | 1.53 | 82 of 128 | 1.035 | 0.70 | 81 of 114 |
| 3 | 2.686 (2.686) | 1.54 | 82 of 128 | 1.046 | 0.71 | 81 of 114 |
| 4 | 2.674 (2.806) | 1.53 | 80 of 127 | 1.042 | 0.71 | 81 of 114 |
| 5 | 2.684 (2.761) | 1.54 | 82 of 128 | 1.057 | 0.71 | 80 of 115 |
| 6 | 2.598 (2.598) | 1.49 | 82 of 128 | 1.043 | 0.71 | 79 of 114 |
| 7 | 2.682 (2.682) | 1.54 | 80 of 127 | 1.030 | 0.70 | 81 of 114 |
| 8 | 2.684 (2.684) | 1.54 | 80 of 127 | 1.061 | 0.72 | 81 of 115 |

Melbourne's scale runs from 2.598 to 2.693 (sd 1.1%), where it ran from 2.598 to 2.830 (2.9%): decision 1 moves seeds 1,
4 and 5, those on which Boyd Park's footpath carries a little of the centre's walks. Sydney's is the same to the digit
on every seed, from 1.030 to 1.066 (1.2%): its three counts under a fiftieth carry none of the centre's walks, so their
misses do not turn on the scale. The left-out scores are as they were but Melbourne's seed 1, 82 of 128 within ×2 where
it was 80; a count under a fiftieth stays in them as its miss.

One sentence a city, whatever the seed, as the orchestrator expected. Melbourne, all eight: "...and the model lays 1.5
short walks a day about a centre for every job there, every visit to a shop or place to eat and every arrival by public
transport; it lays fewer where fewer are about, and where fewer are about than on any street it was fitted to, the rate
is an assumption." (21d9ced's wrote 1.6 on seeds 1, 4 and 5.) Sydney, all eight: "...and the model lays seven short
walks a day about a centre for every ten jobs, visits to shops and places to eat, and arrivals by public transport
there; where fewer are about than on any street it was fitted to, the rate is an assumption." (21d9ced's wrote the
clause on seeds 1, 5 and 8.) Walking's kilometres over the survey's: ×2.027 to ×2.035 in Melbourne, ×1.595 to ×1.601 in
Sydney.

### A finding: the week's classes are made afresh on every bake

The hours a link's figure is spread over are its class's, one of 48 for walking and 24 for riding made by k-means
(`week.classes`). The clustering runs on a sample of 300,000 links drawn with weights normalised over every link, so a
change to any link's volume moves which links are drawn, and k-means settles on other classes. Against `bake16-city4`,
where Sydney's walking volumes are the same to the byte on all but 51 links, the class byte differs on 99% of the
steady or busy estimated links and their shapes are close but not the same: the hour at the weekday's peak moves beyond
×1.2 on 3.2% of them (nine in ten within ×1.12), and the page's word at the peak (quiet, steady, busy) on 5.1%;
Melbourne's on 2.2% and 5.0%. A second seed moves the word on 10.5% (Sydney) and 11.3% (Melbourne): about half of that
is the clustering's alone. The fifth bake's delta will carry it too. A sample keyed to the link, as the draw keys a
route, and the clustering begun from those keys, would hold the classes where the volumes hold; it is not in this
round ("nothing else changes").

### For the orchestrator

1. **The Harbour Bridge's south end sits at the fiftieth.** Its Sunday is 6,165 counted against 120 to 123 at one, so
   decision 1 takes it out of the scale on seeds 1, 2, 4 and 5 and leaves it in on the rest. That moves no figure, since
   its path carries none of the centre's walks: only the report's list differs. By the weekday's total the list holds on
   every seed in both cities (it leaves the bridge in). Which to keep is yours.
2. **For the joins.** Of the six, two sit by pieces of footway joined to nothing (21 nodes at the Southern Cross Bridge,
   40 at Craigend Street, each with no edge in or out), two are matched to a footpath a few metres from the mapped path
   the routes take (Boyd Park, St James Road: one footway mapped twice, decision c), and the Harbour Bridge's path is
   the rules'. The scratch script `d18/six4.py` finds such islands by the walking graph's strongly joined parts.
3. **Melbourne's stops miss the Metro Tunnel.** Its five stations are not among the model's stops, whose trains are the
   department's passenger counts of 2024-25, from before the tunnel opened; the City's counter at Arden Station's steps
   finds 1,080 a weekday where the model lays nought. Bringing them in is a change to `stops.py`'s sources, not this
   round's.
4. **The week's classes move with any change** (above). Sydney's peak hour moves beyond ×1.2 on 3.2% of the steady
   or busy estimated links between two bakes whose volumes agree to the byte, the page's word on 5.1%: half of what a
   second seed moves. It reaches R's sheets and the fifth bake's delta; the mend is a round of its own.
5. **The second seed.** Mend 6 moves every load, so the second seed was baked whole as `bake17-city4-seed2` (Melbourne
   `v` de4f144fa8, Sydney 0e6f3529e5), proved the same way. It writes seed 1's sentences in both cities, word for word.
   Against seed 1, among estimated walking links of 1,000 or more, nine in ten lie within ×1.104 in both cities (×1.2
   asked) and 0.53% in Melbourne and 0.48% in Sydney beyond ×1.5 (2% asked); riding's estimated links of 300 or more lie
   within ×1.3 on 99.5% and 99.8%. The page's word at the peak differs between the seeds on 12.5% of Melbourne's steady
   or busy estimated walking links and 11.3% of Sydney's (bake16's seeds: 11.3% and 10.5%), quiet on one and busy on the
   other on two links in Sydney. Its report reads as the eight seeds' table has seed 2: Melbourne 2.6638, 1.526 walks a
   person, 82 of 128 within ×2; Sydney 1.0347, 0.703, 81 of 114, Hyde Park at Park and Elizabeth Streets apart (share
   0.464) and the Harbour Bridge's south end under a fiftieth.
6. **The cost.** A whole bake took ×1.27 bake15's in Melbourne and ×1.09 in Sydney, walking's loads ×1.57 and ×1.39,
   inside the bound of twice; another session's jobs held about six cores through Melbourne's and two through Sydney's.

Not in this round: the joins, and the fifth network, which waits on N's amended rules.

## The draw

The orchestrator's decision on the review of b24c1c4 (9 December 2026): a link's figure becomes the mean of several
keyed draws. Built in 21d9ced; both cities written again from `bake4-pristine` in `bake16-city4` (seed 1) and, as a
second whole bake that differs only in its seed, in `bake16-city4-seed2`; walking alone for seeds three to eight in
`bake16-seeds` (the week stage, which writes nothing into the folder). Every write is proved as before: the review's
`check_write.py` ("ALL CHECKS PASS" for all four) and `validate.ts` (a good movement file, a good parameters file), and
`bake4-pristine` is still N's `city4` by `diff -rq` in both cities. Nothing was tuned after the two seeds were compared;
nothing was pushed.

| | Melbourne | Sydney |
|---|---|---|
| Seed 1, `bake16-city4`: `v` (network) | 4b3a17ecbc (10c33978d3) | 73b4604f11 (48b7472bff) |
| Seed 2, `bake16-city4-seed2`: `v` | cfccff1d36 | 63248998f5 |

### The key

Each edge's factor is a hash of the seed, the draw's number, a draw group, the origin's place and the edge's tile, id
and direction (`assign.draw_key`, `edge_keys`, `perturb`; splitmix64's finaliser chained over the parts, the group's
name by BLAKE2b, the place in whole metres east and north). Every origin draws its own routes: a batch of 16 is 16
draws, each searched on its own costs written into the block's graph in place. A block's rank, its count of origins and
the order of the blocks no longer enter: an origin's loads are the same to the bit alone in its block or with others, in
blocks of 100 m, 1.5 km or 5 km, and with one process or three; a component's sum over its origins differs in its last
bits between those, being summed in another order. A link taken away near one origin leaves another's loads the same to
the bit, walking and riding. The walks about a centre's two parts and their balance share the group
`walk.centre`; every other component has its own, and the walk on from the paths its own beside the walk to them. The
compiled helper and numpy draw the same bits (`-ffp-contract=off`; the library is named by a hash of its source).

### The mean of k draws

Each origin's trips are laid a k-th along each of its k draws (`assign.run`'s `draws`, one number or one an origin), so
a link's figure is the mean of k draws, the trips and the person-kilometres kept. K by component (`loads.DRAWS`,
`parameters.json`'s `routeDraws`):

| Component (draw group) | k | Its own links of 300 or more a weekday, nine in ten within ×, seed 1 against seed 2: Melbourne | Sydney | A draw's laying, Melbourne; Sydney |
|---|---|---|---|---|
| Walks to and from trains (`walk.rail`) | 64 | one draw ×20.6, 32 ×1.26, **64 ×1.17** | ×10.9, ×1.24, **×1.16** | 3.1 s; 2.1 s |
| Walks to and from trams and light rail (`walk.tram`) | 32 | one ×1.42, 16 ×1.09, **32 ×1.06** | ×3.42, ×1.28, **×1.18** | 2.7 s; 0.6 s |
| Walks to and from buses (`walk.bus`) | 4 | one ×1.16, **4 ×1.10**, 8 ×1.06 | ×1.57, **×1.24**, ×1.16 | 14.0 s; 13.3 s |
| Walks from the places visitors go (`walk.visitors`) | 16 | one ×9.95, **16 ×1.36**, 32 ×1.26 | ×7.14, **×1.39**, ×1.28 | 2.9 s; 2.9 s |
| Walks about a centre, both parts and their balance (`walk.centre`) | 8 | one ×1.80 and ×1.68, 4 ×1.34 and ×1.27, **8 ×1.24 and ×1.18** | ×1.92 and ×1.51, ×1.37 and ×1.23, **×1.26 and ×1.15** | 4.2 s and 20.8 s; 3.1 s and 8.7 s, each with a balance |
| The rest, walking and riding (each its own group) | 1 | | | |

Each component's figure here is laid at a scale of one, alone; what counts is the sum on a link, below.

How the k's were chosen. Each walking component was laid on the fourth network (`bake4-pristine`, bake15-city4's knots)
draw after draw on seeds 1 and 2 in both cities, the mean of the first k kept at k = 1, 2, 4, ... up to 64 for the walks
to trains, 32 for trams and visitors, 16 for buses and 8 for the centre; the components that leave from many origins
(school, work, errands, lunch, amenity, recreation) were laid once. A plan's figure on a link is the sum of its
components at their k's, each at bake15-city4's fitted scale, so every one of 5,040 plans could be scored against the
other seed and costed by the seconds its draws took (the scratch folder's `d17/lay.py` and `compose.py`). Among the
estimated walking links of 1,000 or more a weekday:

| Plan | Sydney: nine in ten within | beyond ×1.5 | Melbourne: nine in ten within | beyond ×1.5 | Walking's loads as costed here, Sydney, Melbourne |
|---|---|---|---|---|---|
| One draw each (as bake15) | ×1.52 | 10.5% | ×1.51 | 10.3% | ×1 |
| The starting plan (rail 32, tram 16, bus 8, visitors 16, centre 4) | ×1.14 | 1.1% | ×1.18 | 1.8% | ×1.38, ×1.30 |
| Chosen (rail 64, tram 32, bus 4, visitors 16, centre 8) | ×1.12 | 0.52% | ×1.12 | 0.69% | ×1.54, ×1.49 |

Each k was chosen for what it does to the sum. The starting plan met the target as laid, but with little room in
Melbourne for what the written byte (a step is ×1.05) and the fit's scale add, and with 3.5% of Sydney's links of 10,000
or more beyond ×1.5 (the walks about the centre at four draws); eight draws of the centre bring that to 0.4%. The walks
to stations leave from few stops, each sending thousands, and are the noisiest alone; 64 draws cost Melbourne 14 s and
take the most out of the sum, and trams' 32 cost 17 s. More draws of the buses' walks or the visitors' bought nearly
nothing in the sum (bus 8 and visitors 32: ×1.117 and ×1.123 against ×1.119), because their links carry much other
walking; a bus draw is dear (14 s), so they stay at 4 and 16. The centre was measured to 8; 16 would take walking's
loads to about twice now, at the bound, for a target already met. Origins that send most were not given more draws: the
same number for every origin of a component meets the target inside the bound, and walks from stations and visitors'
places are where the senders are few and large already.

### A balanced component is the mean of layings, each balanced on its own draw

The walks about a centre are held at both ends. Each of the k draws is balanced on its own draw's decays and laid as
balanced on the same draw, and the load is the mean of those layings (`loads.lay_balanced`). Each laying holds every
destination to at most its share and every origin to at most its mass, so their mean does. A balance on the mean of the
draws' decays, laid on each draw's own costs, would not be what was balanced: a draw spreads an origin's walks by its
own costs, so a cafe held to its share on the mean's decays could draw more than its share on a draw's. The two parts
take the same draws and the same balances (kept on the inputs for the second part and for the walks laid again when the
knots move), so they sum to the whole whatever the knots. Each draw costs a balance (500 rounds on Sydney's centre) as
well as a laying: Sydney's centre at eight draws took 110 s, 86 s of it balancing.

### The caches

A component's loads are cached under a key that now carries `loads.draws`: the seed, the scheme's name (`assign.SCHEME`,
"keyed: an origin's draws by the seed, the draw, the group, its place and the edge") and the component's k; its version
is `'v6'` (was `'v5'`). The decays' cache (`calibration-<component>-<key>.json`) carries the same three. The leisure
paths' cache carries `leisure.RULE`, now `leisure-8` (below). A second seed or scheme never reads the first's cache; the
files after the network are named `-seedS` for a seed other than the first (`fit-`, `report-`, `movement-`, `weeks-`),
and `--parameters` is refused for any seed but the first. A decay is found on the first draw of its component's group,
on its own seed.

### What it costs

Walking's loads (the first laying, from the knots to the last walking component, and the walks laid again when the knots
move) took 1,944 s and 1,948 s in Melbourne's two bakes against bake15-city4's 966 s, and 1,346 s and 1,357 s in
Sydney's against 498 s. Those are ×2.0 and ×2.7 as they ran, but the lanes were heavier than bake15's (two bakes of a
city at once, with a timing and a reading beside Sydney's): the components drawn once took ×1.6 their bake15 time in
Melbourne and ×2.2 in Sydney. The old and the new code, run in turn under the same load, lay the walks at lunch in 30.1
s and 31.1 s against 31.0 s and 32.1 s, and the walks to school in 156 s and 163 s against 181 s and 175 s: one origin a
draw costs a component drawn once 3% to 12%. Walking's loads over the components drawn once were 1.14 in Melbourne's
bake15 and are 1.44 now; 1.18 in Sydney's and 1.40 to 1.45 now. So the draws add about a quarter and the key up to a
tenth. The review, laying the components in turn under a load of about 110, measured walking's loads at ×1.5 to ×1.7 what
they took, not the ×1.4 first written here; round eight times a whole bake against the bound of twice. The centre's eight balances are most of
it (Melbourne's centre 195 s and its second part 151 s in this lane, against 25 s and 26 s).

### Two seeds, as written

The weeks as the tiles hold them (a step of the byte is ×1.05), seed 1 against seed 2, by seed 1's figure. The target is
met in both cities:

| Estimated walking links, a weekday | Melbourne: links | nine in ten within | beyond ×1.5 | Sydney: links | nine in ten within | beyond ×1.5 |
|---|---|---|---|---|---|---|
| 300 to 1,000 | 111,812 | ×1.16 | 1.5% | 128,372 | ×1.22 | 1.7% |
| 1,000 to 3,000 | 24,827 | ×1.16 | 0.7% | 34,805 | ×1.10 | 0.5% |
| 3,000 to 10,000 | 4,057 | ×1.10 | 0.5% | 7,134 | ×1.10 | 0.3% |
| 10,000 or more | 134 | ×1.10 | 0% | 698 | ×1.10 | 0.4% |
| **1,000 or more (the target: ×1.2, 2%)** | **29,018** | **×1.10** | **0.62%** | **42,637** | **×1.10** | **0.48%** |

| Tied walking links | Melbourne | | | Sydney | | |
|---|---|---|---|---|---|---|
| 300 to 1,000 | 6,293 | ×1.35 | 5.4% | 9,731 | ×1.35 | 4.8% |
| 1,000 to 3,000 | 6,009 | ×1.22 | 2.5% | 8,595 | ×1.16 | 1.6% |
| 3,000 to 10,000 | 4,819 | ×1.16 | 1.1% | 5,167 | ×1.10 | 0.5% |
| 10,000 or more | 1,226 | ×1.10 | 0% | 2,093 | ×1.10 | 0.1% |

The median link moves one step of the byte in Melbourne (×1.05): the centre's fitted scale is 2.83 on seed 1 and 2.66 on
seed 2, and that moves every link the centre's walks reach. The tied links move more than the estimated below 3,000 a
weekday. No link is estimated in one seed and tied in the other. Before the draw, one draw each moved one in ten
estimated links of 1,000 or more beyond ×1.5 (laid, 10.5% and 10.3%).

### The records

| | Melbourne: bake15 | seed 1 | seed 2 | Sydney: bake15 | seed 1 | seed 2 |
|---|---|---|---|---|---|---|
| Walking left out with their neighbours, within ×2 (×3) | 80 (101) of 128 | 80 (100) | 82 (105) | 77 (100) of 114 | 81 (101) of 115 | 81 (101) of 114 |
| Their median ratio | 0.99 | 0.96 | 0.95 | 1.17 | 1.16 | 1.16 |
| The centre's scale | 2.944 | 2.830 | 2.664 | 1.059 | 1.066 | 1.035 |
| Walks about a centre a person | 1.69 | 1.62 | 1.53 | 0.72 | 0.72 | 0.70 |
| Walking's km over the survey's | ×2.058 | ×2.047 | ×2.033 | ×1.602 | ×1.601 | ×1.597 |
| The knots' quartile (sites) | 124,797 (128) | the same | the same | 53,973 (114) | 54,490 (115) | 53,973 (114) |
| The paths' test, written, within ×2 (×3) | 6 (10) of 22 | 6 (10) | 6 (10) | 0 (1) of 4 | 0 (1) of 3 | 0 (1) of 4 |
| On the way somewhere | 1,375 links, 49.1 km | 1,315, 45.8 km | 1,305, 46.0 km | 2,489, 76.9 km | 2,554, 79.2 km | 2,556, 80.0 km |
| Riding left out, within ×2 (×3) | 23 (31) of 50 | 23 (31) | 22 (31) | 67 (85) of 110 | 67 (86) | 68 (85) |
| Riding's km over the survey's | ×1.381 | ×1.381 | ×1.381 | ×0.780 | ×0.779 | ×0.779 |

The Harbour Bridge: the walkway 6,395 a weekday in all three (×1.78 the State's count; the model alone 765, 775 and
776), the cycleway 3,197 (×2.17; alone 3,292, 3,281 and 3,287). The line across Bennelong Point by the links' ends
carries 56,063 a weekday on seed 1 and 57,176 on seed 2 (the count 36,212). The trips lost are bake15's to within twenty
a component.

The named places, people-km a weekday on their walking links, seed 1 and seed 2: Eastland's ramp 11,221 and 11,009;
Westfield Doncaster's ramps 5,948 and 5,853; Watergardens 9,550 and 9,501; by Tanner Street, Richmond 21,945 and 21,486;
Westmead Hospital 2,634 and 2,631; Wanderers Way, Hornsby 5,393 and 5,412; Macarthur Square 4,140 and 4,134; Harkeith
Street, Mona Vale 8,160 and 8,105; Aird Street, Parramatta 5,228 and 5,169; the Opera House forecourt 4,952 and 4,950.

The ten busiest are the same streets on both seeds. Melbourne's walking: Swanston Street by QV and its count lines
(46,340 a weekday on both), Elizabeth Street at 368, Chinatown, Spencer at Collins, Degraves Street's crossing,
Melbourne Central. Sydney's: the path near Pitt Street at Barlow Street, Haymarket (79,888 on both), George Street from
Park to Bathurst, Market Street, Pitt Street Mall, George Street's mall, the steps at Parramatta station. Riding's
busiest carries 6,086 a weekday on both seeds in both cities: on St Georges Road in Melbourne, at Murray and Union
Streets in Sydney.

### The page's word at the peak

The word a visitor reads (quiet under 60 an hour at the weekday's peak, busy from 600) differs between the seeds on
11.3% of Melbourne's estimated walking links that are steady or busy in either (7,603 of 67,284) and 10.5% of Sydney's
(9,996 of 95,087); on 6.8% and 7.0% of the tied; on 7.7% and 9.8% of riding's estimated. Each is a link near 60 or 600
that a step or two of the byte carries over. None is quiet in one seed and busy in the other but two of Sydney's
estimated walking links.

### On the way somewhere, by seed

Melbourne's set holds 1,315 links on seed 1 and 1,305 on seed 2; 1,250 (44.2 km) are in both, 65 (1.6 km) in seed 1's
alone and 55 (1.8 km) in seed 2's. Sydney's holds 2,554 and 2,556; 2,447 (76.5 km) in both, 107 (2.8 km) in seed 1's
alone and 109 (3.5 km) in seed 2's. Those in one seed alone sit at the rule's half: Melbourne's busiest, the shared path
at -37.81873, 144.96819 by Flinders Street station, has 4,258 of 8,462 on their way on seed 1 and 3,993 of 8,192 on seed
2. Sydney's are in Hyde Park at Park Street (-33.87265, 151.21090) and on a mall at -33.86118, 151.21042, between two
fifths and three fifths on their way. A third sit at the floor of 100 instead: on 36 of Melbourne's 120 and 75 of
Sydney's 216, half or more of the walking is on its way on both seeds, and the walkers on their way cross 100.

One count moves with them. Hyde Park's count at Park and Elizabeth Streets is apart in bake15 and on seed 2, its link
walked for its own sake; on seed 1 that link is on the way somewhere, so the count joins the fit (115 sites, not 114)
and moves the knots' quartile from 53,973 to 54,490 present within 800 m. The rule decides a count's place by a share
that two seeds put either side of a half.

### Eight seeds

Seeds three to eight walked in `bake16-seeds` (the week stage, walking alone). With this section's code the centre's
scale ran from 2.598 to 2.830 in Melbourne, 1.6 walks a person on seeds 1, 4 and 5 and 1.5 on the rest, and from 1.030
to 1.066 in Sydney, the clause on fewer where fewer are about written on seeds 1, 5 and 8; round eight's addendum gives
the eight seeds again with its decisions in place. The named links, written, a weekday:

| Named link | Seed 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Parliament station's steps (Melbourne `0_0:1066764206`) | 5,246 tied | 3,359 tied | 3,897 tied | 3,709 tied | 2,151 tied | 4,303 tied | 2,496 tied | 3,709 tied |
| The path beside them (`0_0:17433149`) | 3,709 tied | 3,359 tied | 4,751 tied | 3,530 tied | 5,792 tied | 3,897 tied | 3,897 tied | 4,992 tied |
| Gertrude Street's footpath, Napier to Young (`1_0:1042208253`) | 6,086 | 6,719 | 5,246 | 6,719 | 6,086 | 5,246 | 6,086 | 5,792 |
| Gertrude Street's footpath at Napier Street (`1_0:602232953`) | 6,719 | 7,419 | 7,060 | 6,719 | 8,191 | 6,395 | 6,086 | 6,395 |
| The crossing of Napier Street (`1_0:1938343510`) | 7,060 | 9,044 | 7,795 | 8,607 | 7,795 | 7,419 | 7,060 | 7,795 |
| Orrs Walk's path (`-2_-2:1288772615`) | 14,838 | 13,439 | 13,439 | 14,122 | 13,439 | 14,122 | 13,439 | 14,122 |
| Orrs Walk's mall (`-2_-2:224379847`) | 13,439 | 12,172 | 12,172 | 12,172 | 12,172 | 12,790 | 11,584 | 12,790 |
| The Corso's crossing of East Esplanade at Manly wharf (Sydney `6_7:443659317`) | 16,383 | 16,383 | 16,383 | 16,383 | 16,383 | 16,383 | 16,383 | 16,383 |
| The crossing at the Corso's foot (`6_7:675796663`) | 8,191 | 7,419 | 8,607 | 8,607 | 7,795 | 8,191 | 8,191 | 8,191 |
| Church Street's footpath at Centenary Square (`-20_6:1197172633`) | 7,795 | 7,419 | 7,795 | 7,419 | 7,419 | 7,795 | 8,191 | 7,795 |

All are estimated but Parliament's two. In bake15 the steps had none and the path beside them 9,503: the walkers now
divide between them, by a share that moves with the seed; the two together hold 6,393 to 8,955.

The sentences the two seeds write differ in two places. Melbourne's lays 1.6 short walks a day about a centre for every
job, visit and arrival on seed 1 and 1.5 on seed 2. Sydney's adds "it lays fewer where fewer are about" on seed 1, whose
scale (1.066) lies more than 5% from one, and not on seed 2 (1.035).

### Riding

Riding draws once. Laid on two seeds at one draw, 99.7% of Sydney's estimated riding links of 300 or more a weekday lie
within ×1.3 of the other seed and 99.4% of Melbourne's (nine in ten within ×1.04 and ×1.07): its trips leave from many
origins, each sending few, so a link's riders already average many draws. It takes the same key, one origin a draw, so a
second seed moves it. Across the whole bakes, 99.5% of Melbourne's estimated riding links of 300 or more lie within ×1.3
of the other seed and 99.8% of Sydney's (nine in ten within ×1.05 in both): far from one in ten beyond ×1.3, so riding
takes no k.

### The tests

The six asked, in `tools/movement/tests/test_model.py`:

| Asked | Test |
|---|---|
| A change to the network away from an origin's routes leaves its loads the same to the bit | `KeyedDraws.test_a_change_away_from_an_origins_routes_leaves_its_loads_the_same` (line 2152), walking and riding; with `test_an_origin_draws_the_same_whatever_else_is_in_its_block` (2168) |
| Two seeds differ | `KeyedDraws.test_two_seeds_differ_and_one_seed_repeats` (2177) |
| The mean of k layings keeps the trips and the people-km | `KeyedDraws.test_a_figure_is_the_mean_of_its_draws` (2186) |
| The centre's parts share their draws | `KeyedDraws.test_the_centres_two_parts_share_their_draws_and_nothing_else_does` (2205) |
| A second seed or scheme never reads the first's cache | `KeyedDrawsInTheLoads.test_a_second_seed_or_scheme_never_reads_the_firsts_cache` (2277), the loads' and the decays' |
| The same seed gives the same bytes whatever the number of processes | `KeyedDrawsInTheLoads.test_the_same_seed_gives_the_same_bytes_whatever_the_processes` (2385), one process or three |

Beside them: each part of the key turns it; the compiled and numpy draws agree; a balanced component is the mean of
draws each balanced on its own, and each draw is laid on the costs it was balanced on; a component is laid as the mean
of its k draws; the walk on from the paths draws k times in a group of its own; a decay is found on its own seed's
draws. 164 pass. Mutation (`d17/mutate.py`, a scratch copy, one change at a time): the review's eight survivors (B11,
B16, D3, D10, D16 to D19) are caught, and 28 mutants of the draws (each part of the key dropped, the block's place for
the origin's, draws numbered on through a block, a draw's share left out, the costs drawn once a batch, the parts in
their own groups, one balance for every draw, a balance and its laying on different draws, the seed, scheme or k missing
from a key, k dropped from the main laying or the walk on from the paths, the decay drawn on the first seed) all turn a
test red: 37 of 37.

### The small mends

- A way of no length brings nothing in (`leisure.rules`: `(tot > 0) & (ok >= WAY_SHARE * tot)`; the path at -33.84178,
  151.21502); `leisure.RULE` is `leisure-8`.
- The report's `pathsWalked.what` and `paths_walked`'s docstring state the rule with its floor: on the way somewhere
  where that is a hundred people a weekday or more.
- Tests fail if `run` stops calling `walked_and_knots`, `sites_on_paths` or `figures_or_stop`, or `make_week` stops
  calling `week_sources` or `paths_record`; the railways are handed on to the rules; sand 10 m from the water is not the
  shore; the rate is handed the walks laid, not those sent.
- The paths' sentence stays as it is. In Sydney four street counts in the fit have a link on these paths by the
  more-than-half rule: Elizabeth Street at Redfern Park, George Street from Argyle to Alfred, Moore Park Road and Glebe
  Point Road.

### For the orchestrator

1. **A count's place turns on the seed.** Hyde Park's count at Park and Elizabeth Streets is apart on seed 2 and in the
   fit on seed 1, because its link's share on the way somewhere sits at half (above). The fit's sites and the knots then
   differ by seed. Deciding a count's place by the rules alone, before the share on the way, would hold it whatever the
   draw; it would also keep apart a count whose link is mostly walked on the way to a stop. The choice is yours.
2. **Sydney's sentence turns on the scale.** "It lays fewer where fewer are about" is written where the centre's scale
   lies more than 5% from one (`model.py` 403). Sydney's is 1.066 on seed 1 and 1.035 on seed 2, so one writes the
   clause and the other does not (eight seeds to come). A wider band, or the scale rounded as the sentence shows it,
   would hold the words; they are yours and R's.
3. **The fit's scale is now most of what moves.** Melbourne's centre scale is 2.83 on seed 1 and 2.66 on seed 2, so the
   sentence reads 1.6 and 1.5 walks a person, and the median link moves a step of the byte. The left-out test scores the
   two alike (80 and 82 of 128 within ×2). More draws of the centre would narrow it, at a balance a draw (about 20 s
   each in Melbourne). Eight seeds' spread is to come.

Not in this round: the joins (Aird Street's trip ends; the cells off the main piece). The fifth network's bake follows.

## The fourth bakes

N's fourth bakes (`web/public/melbourne/city4`, `v` 49911fc6f6; `web/public/sydney/city4`, 234698183a) are cloned with
`cp -cR` into `.geo/<city>/movement/bake4-pristine`, found the same as N's by `diff -rq` and never written to, and
cloned again into `bake15-city4`, where a797fd7's code writes the weeks with the counts matched again to the new
network: Melbourne `v` 33ee9e34fb (network 10c33978d3), Sydney a4f237c8c3 (48b7472bff). Each write is proved by
`write.prove` (only `w`, `r`, `meta.json`'s `v` and `movement` change), by the review's `check_write.py` ("ALL CHECKS
PASS", the pristine clone untouched) and by `validate.ts`. No code changed and the 148 tests pass. The bake computed its
decays again on the new network: their values are the same, and six of the means they give move by a metre or two in
`parameters.json` (Sydney's walk to a bus 454 m to 455 m, Melbourne's walks at lunch 584 m to 582 m). The map extract is
bake14's, so what moved is the network's and the draw's. The figures come from four scripts in the scratch folder:
`t16a.py` (each run's links, weeks, matched counts and walked set, the walked set read again and found as each bake
recorded it), `t16b.py` (bake14 against bake15-city4, link by link by tile and id), `t16c.py` (the walking network's
pieces, the stops and the cells off its main one) and `t16d.py` (how far each moved link lies from a change). Nothing
was tuned; nothing was pushed.

### What the network changed

| bake14 to bake15-city4 | Melbourne | Sydney |
|---|---|---|
| Links | 4,119,570 to 4,119,725 | 2,392,117 to 2,392,067 |
| Walking links (km) | 3,523,637 to 3,523,492 (64,585.9 to 64,574.9) | 2,020,874 to 2,020,827 (51,580.2 to 51,576.4) |
| Riding links (km) | 1,533,141 to 1,533,312 (59,631.7 to 59,632.8) | 977,090 to 977,022 (47,614.5 to 47,604.6) |
| Ids gone; new | 113 (1.63 km); 268 (2.40 km) | 149 (11.32 km); 99 (1.83 km) |
| Kept ids closed to walking | 299 links, 10.60 km | 99, 3.84 km |
| Kept ids closed to riding; opened to it | 24 (0.16 km); 43 (0.58 km) | 19 (0.11 km); 12 (0.36 km) |
| Kept ids with other ends | 191 | 112 |
| Walking on the links closed or gone, bake14, people-km a weekday | 3,799 of 5,198,999 | 1,446 of 6,908,013 |
| Walking off the main piece | 1,182.42 to 1,190.55 km, in 4,494 to 4,499 pieces | 1,168.10 to 1,168.32 km, in 3,887 to 3,883 |
| Stops off it | 144 both | 54 both |

An id gone is not always a link gone: the car park rule cuts some ways at new ends, and their links come back under new
ids (Sydney's 352 m shared path by The Northern Road is a 408 m one of another id, its eight riders the same).

### Most of what moved is the draw, not the network

`assign._block` draws each batch's detours in one stream over its block's edges in the order of the search's matrix
(`rng.uniform` over `base`, batch after batch), seeded by the block's place in the list of blocks and its number of
origins. A link added, closed or given other ends anywhere in a block's box (a square of 1.5 or 3 km and a margin of the
reach about it) moves every draw after it in that stream, so the routes from that block are drawn afresh; the fit then
reads its counted sites again and moves its scale (Melbourne's 2.83 to 2.94, Sydney's 1.04 to 1.06). By distance from
the nearest change, the share of kept links with 50 or more a weekday in bake14 that moved by more than 10%, by more
than ×2 and by more than ×3 (`t16d.py`):

| From the nearest change | Melbourne walking | Sydney walking | Melbourne riding | Sydney riding |
|---|---|---|---|---|
| 0 to 0.2 km | 66.9%; 14.8%; 8.3% | 64.4%; 12.2%; 6.4% | 25.4%; 1.5%; 1.0% | 15.7%; 0.7%; 0.3% |
| 0.2 to 1 km | 66.1%; 11.4%; 5.9% | 64.2%; 10.4%; 5.2% | 26.1%; 1.7%; 1.0% | 21.4%; 1.0%; 0.3% |
| 1 to 3 km | 60.9%; 8.8%; 4.4% | 58.6%; 7.4%; 3.5% | 24.8%; 1.2%; 0.6% | 17.6%; 0.6%; 0.2% |
| 3 to 10 km | 33.9%; 2.2%; 1.0% | 38.5%; 2.6%; 1.0% | 17.8%; 0.6%; 0.3% | 13.6%; 0.1%; 0.0% |
| Beyond 10 km | 1.8%; 0.1%; 0.0% | 1.1%; 0.0%; 0.0% | 3.6% of 387; 0; 0 | 11.7% of 326; 1.5%; 0 |

A car park's aisle cannot turn the routes 5 km from it; the draw can. To tell the two apart, Sydney's errands were laid
three times in a scratch folder at the bake's decay (`t16h2.py`, `t16i.py`): on bake14's network and on the fourth's
with the bake's seed, the second the same to the last bit as the bake's own laying, and on the fourth's with another
seed. Of the kept walking links with 50 or more a day, the share moved by more than 10%, by more than ×2 and by more
than ×3:

| From the nearest change | Links | The network (seed 1 both) | The seed (the fourth network both) |
|---|---|---|---|
| 0 to 0.2 km | 5,660 | 50.5%; 7.7%; 3.7% | 48.6%; 5.7%; 2.8% |
| 0.2 to 1 km | 56,345 | 56.4%; 7.0%; 3.2% | 57.1%; 7.6%; 3.3% |
| 1 to 3 km | 120,223 | 51.3%; 4.7%; 1.9% | 52.9%; 5.0%; 2.0% |
| 3 to 10 km | 59,366 | 33.0%; 2.8%; 1.2% | 50.3%; 4.6%; 1.9% |
| Beyond 10 km | 2,183 | 0.0%; 0.0%; 0.0% | 39.1%; 4.5%; 1.8% |

Within 3 km of a change the network moves the links as much as a new seed does; beyond 10 km it moves none.

So the delta reads true where it sums over many links (kilometres, councils, the records, a place's people-km) and on
the links the rules closed. A single link's gain is the draw's as much as the rules' unless it is far beyond what the
draw does: within 200 m of a change one walking link in 12 to 16 moves by ×3 or more in the whole bake, and the largest
gains listed below are the largest of hundreds of links.

### The counts matched again

Every count matches the links it matched in bake14, and the sets in the fit, held out, apart and kept out are the same:
Melbourne's 226 walking and 186 riding sites, the 23 riding counts matched to no link the same; Sydney's 133 walking
sites and 181 of its 182 riding sites, the seven matched to no link the same. The one that moves is Sydney's riding
count at Macquarie and Bent Streets: of its eight links one, 86 m of the Cahill Expressway's on-ramp (70 riders a
weekday in bake14, tied), is gone by the motorway rule, and the model there falls from 21 a weekday to 12 against a
count of 399. No walking site lies on a link no longer walked.

### The records

| bake14 to bake15-city4 | Melbourne | Sydney |
|---|---|---|
| Walking written as | the walks about a centre at 2.826 to 2.944 | at 1.039 to 1.059 |
| Its kilometres over the survey's | ×2.046 to ×2.058 | ×1.594 to ×1.602 |
| Walks a person about a centre | 1.617 to 1.686 | 0.706 to 0.719 |
| Left out with their neighbours, within ×2 (×3); median; rank | 82 (102) to 80 (101) of 128; ×0.912 to ×0.991; 0.714 to 0.725 | 80 (102) to 77 (100) of 114; ×1.160 to ×1.174; 0.883 to 0.873 |
| The sites held out | Casey 2 (2) of five both, median ×0.686 to ×0.612; the Kings Domain block 7 (9) to 7 (8) of 14 | the State's old cycle counters 2 (4) of seven both, ×2.564 to ×2.594; the one City of Sydney counter ×0.417 to ×0.591 |
| The second knots | the same: 124,796.5 at 128 sites | the same: 53,972.7 at 114 |
| The paths' test, written within ×2 (×3); misses in logs | 6 (10) of 22 both; 2.81 to 2.88 | 0 (1) of four both; 3.32 to 3.20 |
| The paths walked for their own sake; on the way somewhere | 5,092.6 to 5,091.2 km; 47.7 to 49.1 km | 3,653.6 to 3,654.9 km; 78.2 to 76.9 km |
| Riding's kilometres over the survey's | ×1.381 both | ×0.779 to ×0.780 |
| Riding left out with their neighbours, within ×2 (×3) | 22 (31) to 23 (31) of 56 | 68 (85) to 67 (85) of 110 |
| Super Tuesday 2017 (riding, never shown) | 32 (41) of 46 both | |
| The Harbour Bridge, an average day | | walkway 6,330 to 6,329 against 3,562 (×1.78; the model alone 786 to 773); cycleway 3,179 to 3,183 against 1,464 (×2.17; the model alone 3,301 to 3,306) |
| Trips lost (nothing in reach) | walking at lunch 2,078 to 2,111, errands 3,294 to 3,306, recreation 1,049 to 1,053, to school 2,546 to 2,548; the rest the same | at lunch 2,849 to 2,855, errands 7,296 to 7,283, to school 6,775 to 6,762, recreation 3,265 to 3,264; the rest the same |

The rules' paths are the same kilometres in both cities (5,140.3 and 3,731.8). The walked set's few kilometres in and
out (Melbourne 5.74 in, 7.09 out; Sydney 9.77, 8.50) follow the walking on the way somewhere, drawn afresh. The councils
move by under 2%: walking in the City of Melbourne ×5.60 to ×5.66 its survey's kilometres, the City of Sydney's ×3.13 to
×3.18.

### The ten busiest links

The same places in both runs, each link within three steps of the written byte (a step is ×1.05): in Melbourne Swanston
Street's footpath at Melbourne Central (46,340 to 51,164 a weekday) and the Inner Circle Rail Trail for riding (6,086
the same); in Sydney the Railway Colonnade Drive footway at Central (79,888 to 83,943), the Opera House's forecourt
(56,489 the same), and Pyrmont Bridge with the Union Street Cycleway for riding (6,086 the same).

### The named places

Walking links within the radius; a place's people-km a weekday sums them. The ramps, by their OSM ways' links and the
carriageways in a tunnel within 40 m of them.

| Place | People-km a weekday | What the rules closed | The largest gains about it |
|---|---|---|---|
| Eastland's ramp, Ringwood (400 m of -37.81282, 145.22998) | 11,867 to 11,281 | the ramp's links in the tunnel (7,795, 5,512, 2,622 and 2,496 a weekday, estimated); the ramp's two short links outside it stay walked and carry none | the service road at the ramp's foot by Warrandyte Road 2,496 to 8,607; Warrandyte Road's footpath 5,792 to 7,419; Ringwood Street's 70 to 1,679 and 3,359 to 4,303 |
| Westfield Doncaster's ramps (400 m of -37.78541, 145.12501) | 5,921 to 5,950 | seven links in the tunnel (3,197, 3,042, 3,042, 2,622, 2,151, 655, 655), three of them gone | Williamsons Road's footpaths 839 to 4,095, its crossing and path 243 to 3,197 and 623 to 3,709 |
| Watergardens (400 m of -37.69984, 144.77551) | 9,380 to 9,586 | the 164 m carriageway in the tunnel (4,751) and its twin (463) | a shared path beside it 231 to 5,512, three new links of 5,246 joining it; Station Street's paths 926 to 3,709 |
| By Tanner Street, Richmond (left open) | 21,873 to 22,088 | none: the walkway's three links keep 3,897 | |
| Westmead Hospital (300 m of -33.8034, 150.98996) | 2,817 to 2,638 | two carriageway links in a tunnel (1,187, 189) | Hawkesbury Road's footpath 311 to 1,447 |
| Wanderers Way, Hornsby (300 m of -33.70753, 151.0975) | 5,384 to 5,408 | four carriageway links in a tunnel (1,023, 723, 268, 231) | the Pacific Highway's footpaths 1,075 to 2,755 and 1,447 to 2,895 |
| Macarthur Square (300 m of -34.0725, 150.79755) | 4,142 to 4,221 | two carriageway links in a tunnel under Kellicar Lane (839 each) | Menangle Road's shared path 327 to 1,948 |
| Harkeith Street, Mona Vale (left open) | 8,123 to 8,118 | none: 5,512 the same | |
| Aird Street, Parramatta (60 m) | 5,176 to 5,158 | none: its two street links keep 36,178 and 34,430, estimated | |
| The Opera House forecourt (60 m) | 4,951 to 4,999 | none: the scene's link keeps 56,489, estimated | |

The line across Bennelong Point by the links' ends reads 56,769 a weekday by eight links (bake14 56,227 by nine), ×1.57
the Circular Quay East count of 36,212. One link leaves it: 153 m of a service road in a tunnel under Tarpeian Way, two
a weekday, closed to walking in the fourth bake. A 194 m footpath at -33.85975, 151.21347 (2,755) is gone, its way cut
at a new end, and the line crosses that way now on a 72 m link (3,897).

What the closed ramps carried went to the streets beside them: Eastland's people-km within 400 m fall by 5% and
Westmead's within 300 m by 6%, and the rest hold within 2%. The largest gains are the links next to what closed and are
of the size the draw alone reaches near a change, so they tell where the walkers went, not how many.

### The estimated carriageway links in tunnels

| Street and lane links, estimated | Melbourne | Sydney |
|---|---|---|
| 300 or more a weekday | 52 links (2.17 km) to six (0.13 km) | 35 (0.90 km) to 20 (0.60 km) |
| 3,000 or more | seven (0.24 km) to two (0.02 km) | three (0.08 km) to three (0.08 km) |

Melbourne keeps Tanner Street's two 8 m links (3,897, left open by decision), the Nepean Highway at -37.95832, 145.05293
(760), Bionic Ear Lane (723), Stiebel Place (688) and an unnamed service road at -37.79421, 144.98325 (344). Sydney
keeps at 3,000 or more a covered service road off Churchill Avenue by Strathfield station (-33.87266, 151.09264; two
links, 5,792 to 6,086) and Harkeith Street (5,512, left open); below it Terminus Road at Seven Hills station, the
commuter car park's covered road (1,598 to 2,260 and a second link at 1,187), Coulson Street (1,023) and Hickson Road
(760).

### Riding and the motorway rule, Sydney

Riding is written as laid. The links gone to riding or closed to it are 162, 10.92 km: 143 ids gone (10.80 km), among
them the motorway rule's 102 (10.07 km), and 19 kept ids closed (0.11 km). In bake14 the motorway rule's links carried
22.4 people-km of riding a weekday of 737,493: the Cahill Expressway's on-ramp by Macquarie Street 70 a weekday on two
links (one tied to the Macquarie and Bent Streets count), the Expressway beyond it 38, Pennant Hills Road's off-ramp six
and the Pacific Motorway's on-ramp two. Within 500 m of the Cahill's ramps riding falls from 2,272 people-km a weekday
to 2,253; the King Street and Pitt Street cycleways gain a step each (1,598 to 1,679, 1,075 to 1,130), the draw's size.
The Harbour Bridge's cycleway is as it was: 3,179 to 3,183 an average day against the State's 1,464 (×2.17), the model
alone 3,301 to 3,306, and within 300 m of its south end 1,237.7 to 1,237.1 people-km. The bridge's surplus does not come
over the Cahill's ramps. Melbourne's riding changes only by the car park rule: 106 ridden ids gone (1.53 km, 16
people-km a weekday), 24 links closed to it and 43 opened.

### For N

1. **Melbourne Airport's terminal joins only a cut-off piece.** Its cell at -37.67080, 144.85124 (639 jobs) now reaches
   only the forecourt's footpaths, cut off from the rest (N's 1.68 km): in bake14 the drop-off road in its tunnel
   ("Terminal 1, 2, 3 Drop off", 1,311 and 379 a weekday, estimated) joined them, and the car park rule closes it,
   leaving nothing between the forecourt and the rest. The workers' walks at lunch are lost (33 more lost).
2. **Three more places join only cut-off pieces:** Note Printing at Craigieburn (four cells at -37.614, 144.944, 463
   jobs; N's 2.26 km), Ravenhall (33 cells at -37.786 to -37.791, 144.740 to 144.748, 264 residents; N's 4.12 km) and
   the depot at Rooty Hill (one cell at -33.76918, 150.84562, 58 jobs; N's 0.97 km). Their trips are lost.
3. **Carriageways in tunnels still walked.** Near Strathfield station a covered service road off Churchill Avenue
   carries 6,086 a weekday as estimated. At Seven Hills station the commuter car park's covered road carries 2,260,
   taking the walkers of two short footway links the car park rule removed (4,095 a weekday in bake14). If either is a
   car park's drive, the rule may want it; if people walk it, a footway beside it may want mapping.
4. **Nothing else stops the model.** No count lost its match: Macquarie and Bent Streets loses the Cahill's on-ramp, by
   the rule, rightly. No stop is newly off the main piece, and no walking site lies on a link no longer walked.

### For the orchestrator

1. **The draw, keyed to the links.** Drawing each edge's detour from its own identity (its tile, id and direction, with
   the block's square and the batch's first origin) rather than from its place in the block's stream would let a change
   move only the routes that pass near it, and a later bake's delta would be the rules' alone. It is not built: it draws
   every route afresh once, so it needs a bake and a look of its own, and the weeks would move by about what this
   round's did.

## The review of 5bce7be

The orchestrator's four follow-ups on the review of 5bce7be, and bake14 written with them. All are built (a797fd7), each
test red first: ten new tests (`TheFollowUpsOn5bce7be`) and five brought to the new rules (the floor, `paths_walked`'s
figures, the paths' sentence, the shore by the way, sand and ways at a distance). This round's 27 mutations each turn a
test red (`mutate14.py`, on clones), and so do 32 of the 33 in the review's list whose text still stands
(`mutate14r.py`; S3, a bridge counted in its way's share, after a test that puts a bridge on a way). The last, Q7 (the
rate handed the walks sent rather than laid), shows only in a whole bake and has no test; the eleven whose text moved
have their like among this round's. Both cities are written again from fresh clones of the untouched `bake3-pristine`
into `bake14-city` (Melbourne `v` 6550772083, Sydney a0877410ca), each proved by `write.prove`, by the review's
`check_write.py` and by `validate.ts`. Nothing was tuned after the test; nothing was pushed.

### A floor under on the way

A link leaves the paths walked for their own sake only where the walking on its way to a stop or a place visitors go is
half or more of the walking laid on it and at least `ON_THE_WAY_FLOOR`, 100 people a weekday, every component at scale
one (`leisure.walked`). The figures (`t15.py`; bake13's sets the reviewer's `links-CITY.npz`, bake14's the bake's own
rules run again on its loads and checked against its record):

| | Melbourne | Sydney |
|---|---|---|
| On the way somewhere, bake13 | 407.4 km (9,491 links) | 424.0 km (8,250) |
| On the way somewhere, bake14 | 47.7 km (1,353) | 78.2 km (2,518) |
| … by kind | shared path 25.7, path 16.8, mall 2.3, street footpath 1.8, track 1.1, steps 0.1 | path 38.5, shared path 29.7, street footpath 5.4, track 2.0, mall 1.4, steps 1.3 |
| Walked again | 359.5 km | 346.1 km |
| … under a hundred on their way; under ten | 358.8; 254.6 km | 345.5; 259.2 km |
| … a thousand a weekday or more as written | four links, the busiest 4,521 a weekday, 49% on its way | one, 1,764 a weekday, 49.7% on its way |
| On the rules' paths, another source named and under ten a weekday | 244.5 to 10.9 km | 253.9 to 11.4 km |
| The paths walked for their own sake | 4,718.2 to 5,092.6 km | 3,300.7 to 3,653.6 km |
| People a weekday on them as written | 6,620,201 to 6,869,600 | 6,520,542 to 6,721,543 |

The third row from the end counts the quiet links the review found saying "Quiet on foot"; they now name the paths' source. What
stays on the way are the forecourts and the ways to stations: in Melbourne the paths of Flinders Walk and Swanston Street
at Flinders Street station (24,346 a weekday, 82% on their way), Spring Street's at Parliament (all of it), La Trobe
Street's (89%), Southbank Promenade by Queens Bridge (53%); in Sydney the Opera House's Lower Concourse (98%) and Cahill
Walk (93%, 91%), the path from Circular Quay station (89%), Hickson Road's (99%), Bradfield Park's ramp (71%),
Commissioners Steps (61%) and Manly wharf's forecourt (57%).

### The way brings a trail in, never puts one out

`choose` decides each link by itself first; then a trail within 100 m of the shore that the clear line keeps off is the
shore's where at least half of its way's length passes (`WAY_SHARE`). A link that passes by itself stays the shore's
whatever its way, and a link beyond 100 m is never brought in. In both bakes every link that passes by itself is the
shore's, and what the way brings in lies within 100 m: Melbourne 1,005 links, 11.9 km, the farthest 100.0 m from the
shore; Sydney 552 links, 8.7 km, the farthest 99.8 m.

| bake13 to bake14 | Melbourne | Sydney |
|---|---|---|
| The shore | 824.1 to 843.6 km: 66.6 in, 47.1 out | 857.0 to 865.7 km: 46.3 in, 37.5 out |
| The rules' paths | 5,125.6 to 5,140.3 km: 29.8 in, 15.1 out | 3,724.7 to 3,731.8 km: 24.7 in, 17.6 out |

Onto the shore come the stretches their way put out: in Melbourne 2,964 m of the 5,968 m cycleway (its way 49.7%
passing), Jones Creek Trail's 1,178 m, the Hobsons Bay Coastal Trail's 1,016 m (44%) and Moonee Ponds Creek Trail's
910 m; in Sydney Jerusalem Bay Track's 854 m, Lady Carrington Drive's 818 m (10%) and Prospect Creek Shared Path's 723 m.
Off it go the stretches beyond 100 m their way brought in: in Melbourne Skeleton Creek Trail's 1,311 m (and 576 m of
another of its ways), Blue Tongue Bend Track's 786 m and Kororoit Creek Trail's 751 m; in Sydney the Nepean River
Trail's 2,110 m, Harold Reid Foreshore Track's 888 m and the Nepean River Cycleway's 832 m. What lies beyond 100 m
outside a park leaves the rules' paths: 15.1 km in Melbourne, the Main Yarra Trail's 666 m and the Bay Trail's 648 m at
Sandringham the most; 17.6 km in Sydney, Miss Llewella Davies Walkway's 636 m the most.

**The named places, by link** (walking links within the radius; the Bay Trail and the Hobsons Bay trail by their way's
name, as in the review's `bay_trail.py`; metres):

| Place | The rules' paths | Walked | On the way | What moved |
|---|---|---|---|---|
| Orrs Walk, Melbourne (40 m) | 88 to 88 | 88 to 88 | 0 to 0 | nothing: its 10 m path (12,790 a weekday) is the shore's by its way (88% passing, 67 m from the shore), the 70 m beside it by itself |
| The Bay Trail at Brighton (700 m of -37.9255, 144.9860) | 1,174 to 1,241 of 1,326 | 1,171 to 1,241 | 4 to 0 | a 67 m shared path 83 m from the shore comes in, passing by itself (its way 44%); a 4 m path is walked again |
| The Bay Trail at Sandringham (700 m of -37.9520, 145.0030) | 1,408 to 1,145 | 1,407 to 1,145 | 1 to 0 | 264 m of the trail between -37.946 and -37.948, 102 to 281 m from the shore, leave: its way (72%) had brought them in |
| St Kilda at the Sea Baths (300 m) | 3,306 to 3,307 | 2,891 to 3,031 | 415 to 276 | 138 m of the Bay Trail walked again (under ten on their way); 7 m more the shore's by itself |
| The Hobsons Bay Coastal Trail (1,500 m of -37.86017, 144.90234) | 4,023 to 5,004 | 3,773 to 5,004 | 250 to 0 | 981 m come back, each link passing by itself, 6 to 97 m from the shore; 251 m walked again |
| Circular Quay's forecourt and wharves, Sydney (200 m) | 2,038 to 2,046 | 941 to 1,172 | 1,098 to 875 | 13 links by the wharves walked again (under 60 a weekday); a mall (5,246 a weekday) and a path come in by themselves; a 13 m mall 34 m from the shore (28,244 a weekday, 79% on its way) leaves |
| The Opera House forecourt and concourse (200 m) | 2,677 to 2,712 | 814 to 1,212 | 1,864 to 1,500 | the paths and steps about the forecourt walked again, none above 121 a weekday; three paths by the Lower Concourse (17,215, 3,530 and 2,622 a weekday) are the shore's by themselves and stay on the way |

### The paths' sentence

The paths' source's `how` reads, in both cities: "The counts on these paths are kept apart from the model's fit, as a
test." Only links of the walked set name that source.

### The pieces' use in the bake

The bake's use of the walked set is in named pieces, each with a test: `walked_paths` (the walked set, or the rules'
paths before it is read), `sites_on_paths` (each unseen site's `onPaths`), `week_sources` and `paths_record` (the week
names and records the walked set), `walked_and_knots` (the second knots read from the walked set, the walks about a
centre laid again where they differ) and `figures_or_stop` (a fault in the rate stops the bake). `leisure.rules` hands
the sands, the ways and the buildings to `choose`; `fit_mode` hands the bounds to `fit.choose` and sets counts apart by
the walked set. A sand 30 m from the water is not the shore, a path 20 m from a way is matched to none, and a railway in
a tunnel stands nowhere between a trail and the water.

### The rest, as bake13

No count moves between the fit and the paths' test: 22 apart in Melbourne and four in Sydney. The paths' record: the
written form within ×2 (×3) at 6 (10) of 22 in Melbourne, median ×0.27, misses 2.81 in logs (bake13 2.84); 0 (1) of
four in Sydney, ×0.15, 3.32 (3.57); none sound. The fit holds 82 of 128 sites within ×2 in Melbourne and 80 of 114 in
Sydney, written as the walks about a centre at the same knots as bake13 (Melbourne's second knots again 124,797 at 128
sites, Sydney's 53,973 at 114; the second laying moved no link). George Street between Argyle and Alfred has its path
on the walked set now, passing by itself, and half the count's links; it stays in the fit, apart taking more than half.
The line across Bennelong Point reads 56,227 by the links' ends, as before. The centre's sentence is bake13's in both
cities.

### For the orchestrator

1. **A mall is not brought in by its way.** The decision brings in a link that "fails only the clear line"; a mall is
   the shore's within 25 m and is never a clear-line trail, so a mall 25 to 100 m from the shore stays off whatever its
   way. At Circular Quay one 13 m mall of 28,244 a weekday, on its way to the station, leaves the rules' paths; it named
   the model before and names it still. Bringing malls in by their way would be a line.
2. **The Bay Trail at Sandringham loses 264 m** where it runs 102 to 281 m from the shore's line (about -37.947,
   145.001), by the rule as decided; it carries 0 to 133 people a weekday there as written.

## The review of aee8348

The orchestrator's six additions on the review of aee8348, and bake13 written again with them. All are built (425c4ed),
each test red first: eleven new tests (`TheReviewOfAee8348`) and two brought to the new words. This round's 28 mutations
each turn a test red (`mutate13.py`, on clones), and so do the 28 of the review's 37 whose text still stands
(`mutate13r.py`); of the other nine, seven are among this round's, written for the code as it now is, and two belong to
the cover rule that went last round. Both cities are written again from fresh clones of the untouched `bake3-pristine`
into `bake13-city` (Melbourne `v` 841dd670d5, Sydney 045d297668), each proved by `write.prove`, by the review's
`check_write.py` and by `validate.ts`; the first writing of bake13 is kept beside it as `bake13a-city`, its log and
report as `B13a`. Nothing was tuned after the test; nothing was pushed.

### Sand is the shore only where it touches the water

A beach (sand outside a golf course) is the shore only within `SAND_TOUCH_M`, a metre, of a water polygon of a hectare
or more or of the coastline (`leisure.shore_sands`). Real beaches share the water's line: of Melbourne's 232 sand areas
92 lie at 0 m and two more within a metre, and none between one and ten metres; of Sydney's 706, 356 at 0 m. The bake
keeps 94 of Melbourne's sand areas as shore and 363 of Sydney's. A beach is still an area people walk in for the park
rule, wherever it lies.

### The shore by the way

Each link of a way of its own is matched to its OpenStreetMap way, the bake's road-layer row of a path's class (above
the carriageways: pedestrian, paths, track) whose line passes within `WAY_M`, a metre, of the link's middle
(`leisure.ways_of`); `choose` then decides each way whole: at least half its length passing the shore's test, all of it;
under half, none. A link matched to no way is decided by itself, two such links are not one way, and a link on a bridge
never joins its way (each has a test). Of the trails the wider reach is for, 14,654 km of 15,589 in Melbourne find their
way and 10,495 of 11,137 in Sydney; the rest are decided by themselves.

### A path on the way somewhere

A link of the rules' paths leaves the paths walked for their own sake where half or more of the walking laid on it,
every walking component at scale one, is `walk.rail` (stations and wharves), `walk.tram`, `walk.bus` or `walk.visitors`
(`leisure.walked`, `model.paths_walked`, `model.day_at_one`: each component's weekday both ways as the week lays it).
That one set names the paths' source, decides which counts are apart, gives each unseen site its `onPaths`, and makes
the paths' record (`byRule` is now each rule's share of it, `byTheRules` the rules' paths before, `onTheWay` what left);
the report's `pathsWalked` holds the same, with what left by rule.

Two readings of mine, for the orchestrator to correct. **The walks for recreation are still laid on all the rules'
paths**: a stroll still goes to the nearest park path or foreshore, and a station path in a park is one it may take;
only the source a link names and the counts apart read the new set. Were the strolls to keep off the links on the way,
the strolls' attachment would read the walked set and every stroll be laid again, which also moves the set; I did not.
**The knots are read twice**: they rest on the fit's sites, which rest on the set, which rests on the walking laid. They
are read first from the rules' fit, as before, and again from the walked set's; where they differ the walks about a
centre are laid again with them. The centre's two parts sum to the same at scale one whatever the knots, so the set
cannot move, and the log says how many links differ after the second laying. Melbourne's knots moved from a lower
quartile of 85,698 people present (121 fit sites) to
124,797 (128 sites), Sydney's from 53,444 (112) to 53,973 (114); in both cities the second laying moved no link.

What leaves (`t14.py`; `pathsWalked` in each report):

| | Melbourne | Sydney |
|---|---|---|
| The rules' paths, bake13a | 5,138.9 km (114,621 links) | 3,751.1 km (76,194) |
| The rules' paths, with sand that touches the water and the shore by the way | 5,125.6 km (114,444) | 3,724.7 km (75,640) |
| Of them on the way somewhere | 407.4 km (9,491 links) | 424.0 km (8,250) |
| … of the park rule's; the shore's; a promenade's (a link may be more than one) | 382.6; 66.4; 3.7 km | 374.0; 120.8; 3.8 km |
| … by kind | path 143.0, shared path 142.9, track 92.6, street footpath 24.2, mall 3.0, steps 1.7 | track 161.4, path 149.4, shared path 73.2, street footpath 30.5, steps 6.9, mall 2.7 |
| The paths walked for their own sake | 4,718.2 km (104,953 links) | 3,300.7 km (67,390) |
| People a weekday on them as written, bake13a to bake13 | 8,092,869 to 6,620,201 | 10,962,689 to 6,520,542 |

The busiest links that leave are the ways to stations and to the places visitors go: in Melbourne the paths of Flinders
Walk and Swanston Street at Flinders Street station (24,346 a weekday as written, 82% of their walking to and from the
station and the visitors' places), Spring Street's path at Parliament station (all of it to the station), Southbank
Promenade by Queens Bridge (52%); in Sydney the Opera House's Lower Concourse and Cahill Walk (98%, the visitors'), and
the paths between Circular Quay station and Alfred Street (79 to 92%, to and from the station). On a link with almost no
walking the share is of a handful of people: the five Bay Trail links at Brighton that leave carry under thirty a
weekday each.

**The paths' record** (the counts apart, each predicted by the fit on the streets' counts without it and its neighbours;
sound if the written form beats the flat guess and the line on distance and its median lies between a half and two, set
before the test):

| | Melbourne, bake13a | Melbourne, bake13 | Sydney, bake13a | Sydney, bake13 |
|---|---|---|---|---|
| Counts apart | 29 | 22 | 6 | 4 |
| The written form within ×2 (×3) | 9 (13) | 6 (10) | 2 (3) | 0 (1) |
| Its median ratio; root mean square of the misses in logs | ×0.31; 2.51 | ×0.27; 2.84 | ×0.29; 2.97 | ×0.15; 3.57 |
| The flat guess within ×2; the line on distance | 9; 11 | 4; 5 | 3; 4 | 2; 3 |
| Sound | no | no | no | no |

Nine counts leave the paths' test for the fit, their links on the way: in Melbourne Birrarung Marr (pole 1109), the pole
by the Federation Square bridge (1120), Hamer Hall's entrance, Spencer Street at Batman Park, Princes Bridge, Princes
Walk and St Kilda Road at Alexandra Gardens; in Sydney Circular Quay East by Oz Jet (Cahill Walk, 36,212 counted) and
Prince Alfred Park's main path. Each one's ratio left out with its neighbours moves by under three per cent. With them,
Melbourne's fit holds 82 of 128 sites within ×2 left out with their neighbours (bake13a 77 of 121) and writes the walks
about a centre at 2.82 (2.72), 1.6 walks a day; Sydney's 80 of 114 (78 of 112), the centre at 1.03, seven for every ten.
Kilometres against the surveys stand at ×2.05 and ×1.59, the tied and observed links as in bake13a.

### The paths' sentence

The counts on paths through parks and along the shore are kept apart from the model's fit, as a test. Both cities, the
same words (`model.PATHS_WORDS`); nothing of what the walkers there are laid from.

### The rate's sentence

Above one: "lays 1.7 short walks a day about a centre for every job there, every visit to a shop or place to eat and
every arrival by public transport"; under one: "eight short walks a day about a centre for every ten jobs, visits to
shops and places to eat, and arrivals by public transport there". A person present was always that sum
(`loads.Inputs.centre_mass`), so the figure is unchanged and only its unit is said truly; `parameters.json`'s
`centreWalks` line says the same. The check of each figure reads the new words back.

### Five pieces with tests

Each now turns a test red: a way on a bridge within 100 m as a foreshore path (and, new, a bridge on a passing way);
parks not closed into parklands; the rate's walks taken as sent rather than laid; the rate taken over every cell; a
fault in a sentence not stopping the bake. The rate's record is now a function of its own (`loads.rate_record`), and so
is the bake's stop (`model.refuse`, which saves the report first, then stops). **The check reads the rate a second way**
(`model.rate_faults`): from the grids alone, the cells inside the city with people present whose people present within
800 m are at or above the knots' lower quartile, and their people present, against the load's record; a difference stops
the bake. On bake13a's inputs and knots it agreed to the cell and to the tenth before baking (Melbourne 572 cells,
798,769.5 present; Sydney 1,774, 2,066,172.7), and on this bake's, which wrote.

Not caught by a unit test, and said here: the one line in `load` that hands `rate_record` the walks laid, and the one in
`run` that hands the faults to `refuse`. Both need a whole bake; the second reading catches the first's cells and people
present, not its walks.

### Bake13, written again

Both cities written again from fresh clones of `bake3-pristine` (`chain22.sh`, Melbourne in 750 s and Sydney in 420 s,
the strolls laid again on the new rules' paths), each proved by `write.prove`, by the review's `check_write.py` (all
checks pass) and by `validate.ts` (a good movement file, a good parameters file). The bake wrote `parameters.json`'s
model section again: the knots, the new `pathsOnTheWay`, the shore's words in `leisurePaths`, `centreWalks`' unit, and
Melbourne's strolls (the walk to the nearest path and on along the paths) moved by a metre; the words test passes on it.

**The scenes by name** (`t14.py`, the written tiles read with the reviewer's reader; a link's figure a weekday as
written, and its walking at scale one as the rule reads it; a place's walking links within the radius given, on the
paths in each bake):

| Scene | As written, bake12 / bake13a / bake13 | On the paths | Its walking at scale one, bake13 |
|---|---|---|---|
| The Opera House forecourt, its link | 56,489 estimated, unchanged | the link on none of the rules' paths since bake13a; of the 0.61 km within 60 m, the rules' 0.51 / 0.26 / 0.23 km, walked 0.07 | 98% of 60,010 the visitors' and the stops' |
| Manly wharf's forecourt, East Esplanade | 18,088 estimated, unchanged | a shore path, now on the way; within 60 m the rules' 0.54 / 0.39 / 0.47 km, walked 0.21 | 57% of 17,945 to and from the wharf (`walk.rail` holds the wharves) |
| Bradfield Park's ramp at Milsons Point (the Harbour Bridge Cycleway Ramp) | 13,439 estimated, unchanged | a park's path, now on the way; within 120 m the rules' 0.60 / 0.53 / 0.53 km, walked 0.35 | 71% of 13,240 to and from Milsons Point station |
| St Kilda at the Sea Baths, within 150 m | 1.87 / 1.65 / 1.65 km on the rules' paths | walked 1.51: two Bay Trail links by the baths, 138 m, leave as the visitors' way | 55% of six people and 52% of ten |
| The Bay Trail at Brighton, its links within 700 m | 2.03 / 1.60 / 1.94 km | walked 1.87: 333 m of the Bay Trail behind the beach car park come back with their way, and five links, 71 m, leave | under thirty people each |
| The Bay Trail at Sandringham | 2.14 / 1.73 / 2.34 km | walked 2.25: 616 m of the Bay Trail come back with their way | |
| The Bondi to Bronte walk at Tamarama | 1.72 / 1.49 / 1.63 km | walked 1.62: 135 m beside Tamarama Marine Drive and Pacific Avenue come back with their ways | |

**The counts by name**, their links' figures as written observed and unchanged in all three bakes:

| Count | Counted | bake12 | bake13a | bake13 |
|---|---|---|---|---|
| Young Street, Alfred to Bridge | 16,846 | apart, its path a foreshore path by 83 m² of sand 262 m from the water | in the fit, off the paths | in the fit, off the paths, that sand no shore; its links' walking 85 and 93% to and from stops and visitors' places |
| George Street, Argyle to Alfred | 17,832 | apart, one link of two a foreshore path | in the fit (half is the street's) | in the fit, its path off the rules' paths |
| Alfred Street, George to Pitt | 18,994 | apart, two links of three foreshore paths | in the fit, off the paths | in the fit, off the paths |
| Elizabeth Street beside Redfern Park | 678 | apart, its shared path a park's | in the fit (half is the street's) | the same, the shared path walked for its own sake (9% of 433 on the way) |
| Melbourne's Elizabeth Street footway at the Queen Victoria Market (tied, 9,503 / 7,795 / 7,795) | | a foreshore path by 42 m² of sand 1.5 km from the water | off the paths | off the paths, that sand no shore |

**The line across Bennelong Point**, by the links' ends (the review's `bennelong_line.py`: every walking link whose
first and last vertex lie either side of the northing of the Circular Quay East count, from 260 m west of it to 700 m
east): nine links, bake11 78,380, bake12 55,348, bake13a 56,227, bake13 56,227 a weekday, ×1.55 the 36,212 counted on
one of them in 2013-14. This reading replaces the one by the links' middles in last round's table (40,640 on six links).

Walking's sentences in bake13 read, in Melbourne: "The counts on paths through parks and along the shore are kept apart
from the model's fit, as a test." and "… the model lays 1.6 short walks a day about a centre for every job there, every
visit to a shop or place to eat and every arrival by public transport; …"; in Sydney the first the same, and "… the
model lays seven short walks a day about a centre for every ten jobs, visits to shops and places to eat, and arrivals by
public transport there; …". Every figure in them is read back from the report.

### For the orchestrator

1. **My two readings of the third addition** (above): the walks for recreation still laid on all the rules' paths, and
   the knots read twice. Either is a line to change, the first at the cost of laying every stroll again.
2. **Nine counts on the ways to stations and visitors' places are now in the fit**, Circular Quay East's 36,212 and
   Princes Bridge's 23,825 among them, by the rule as decided.
3. **The paths' test is thin**: 22 counts in Melbourne and four in Sydney, none sound; Sydney's four (Sydney Park, Hyde
   Park at Park Street, Jubilee Park at Rozelle Bay, the Glebe foreshore) are too few to judge the paths by.
4. Last round's four (the named foreshores, a count named for a street, riding written as laid, doors) stand, except
   that the shore by the way gives the Bay Trail back where a car park stood between it and the water: Brighton keeps
   1.94 km of the rules' paths against bake12's 2.03, Sandringham 2.34 against 2.14.

### Left as it was

Tied at a half leaves 5,478 links in Melbourne and 1,729 in Sydney estimated where the counts move them by more than a
quarter, as the review found; no change.

## The five decisions on aee8348

The orchestrator's five decisions on the round at aee8348, and bake13. All are built (2199fb1), each test red first:
five new tests (`TheFiveDecisions`), and the paths' record test brought to the new tie. Both cities are written again
from fresh clones of the untouched `bake3-pristine` (`bake13a-city`, first written as `bake13-city`: Melbourne `v`
8cd5c584cf, Sydney 8af0ea7997),
each proved by `write.prove`, by the review's `check_write.py` and by `validate.ts`. Nothing was tuned after the test;
nothing was pushed. `tiedAt`'s standing stays `assumed`, the decision named in `why`.

### The shore: nothing built between a trail and the water

A trail (a path, shared path, cycleway, track or steps, not on a bridge) between SHORE_M (25 m) and SHORE_PATH_M (100 m)
of the shore is the foreshore's only where the straight line from its middle to the nearest point of the shore crosses
no building, no carriageway and no railway (`leisure.choose`, rule `leisure-5`). The buildings are read from the extract
near the trails the wider reach may take (`built.buildings`, a new module the roofs read too: Melbourne 23,565 of
677,400 buildings, Sydney 22,839 of 419,254, in 47 and 31 s, cached); a carriageway is the bake's classes motorway to
service not in a tunnel, as for the drives; a railway is the bake's rail layer not in a tunnel (railways, tramways,
light rail). Within 25 m the rule is as it was. A crossing is never a trail: it already was not (the network's kind
`crossing` is not a way of its own), and the test now says so.

What leaves the paths (`paths13.py`), and nothing comes in:

| | Melbourne | Sydney |
|---|---|---|
| The paths, bake12 | 5,291.6 km (126,765 links) | 3,860.0 km (84,925) |
| This round | 5,138.9 km (114,621) | 3,751.1 km (76,194) |
| The shore's rule alone | 1,036.3 km to 841.5 | 1,044.4 km to 893.0 |
| Left, by what stands between (each link by the first of a street, a railway, a building, a service road) | 152.7 km: a street 116.6, a building 19.1, a service road 14.8, a railway 2.2 | 108.9 km: a street 65.4, a building 24.4, a service road 17.4, a railway 1.7 |
| Its named ways, the longest | none within 25 m 17.4 km, the Bay Trail 3.6, Beach Road 3.6, Beaconsfield Parade 2.4, Sanctuary Lakes South Boulevard 2.0, Palm Beach Drive 2.0, Beach Street 1.5, the Nepean Highway 1.5, Lorimer Street 1.4, the Peninsula Link Trail 1.4 | none within 25 m 24.9 km, Pittwater Road 2.8, Badgerys Creek Road 0.8, Burns Bay Road 0.8, St Albans Street 0.8, Hickson Road 0.7, the Wakehurst Parkway 0.7, Bennelong Parkway 0.7, the Cahill Expressway 0.6 |

**The four named places do not keep all they had in bake12.** By the link (`paths13.py`, the same links as `check12.py`'s; what stands between from `block13.py`, over the links taken
off within the place):

| Place | bake12 | bake13 | What stands between the links taken off and the water |
|---|---|---|---|
| The Bay Trail at Brighton | 2.03 km of 3.30 | 1.60 km | a car park's service roads and aisles (394 m of links), buildings (127 m), the Esplanade (58 m) |
| The Bay Trail at Sandringham | 2.14 km of 4.56 | 1.73 km | car parks' aisles (470 m), Beach Road (314 m), service roads (63 m), a building (55 m), Jetty Road (18 m) |
| The St Kilda foreshore at the Sea Baths | 1.87 km of 3.88 | 1.65 km | Jacka Boulevard (423 m: the paths on its landward side), a building (108 m), a driveway (93 m) |
| The Bondi to Bronte walk at Tamarama | 1.72 km of 5.07 | 1.49 km | buildings (161 m), Pacific Avenue (83 m), Tamarama Marine Drive (39 m) |

Some of the Bay Trail itself leaves (`block13c.py`): 0.33 km at Brighton and 0.24 km at Sandringham, where a beach car
park lies between it and the sand. At St Kilda and Tamarama none of what leaves is on a named path: it is the paths
behind Jacka Boulevard and behind the buildings on the foreshore. Measured and not built, should the orchestrator want
the named places whole: if a service road (a car park's aisle, a driveway) did not count as built, Brighton would get
back 0.35 km of the 0.43 it loses and Sandringham 0.22 of 0.42, St Kilda and Tamarama nothing, and over the cities
Melbourne would keep 14.8 km more and Sydney 17.4; if a building under 100 m² did not, 1.3 and 1.6 km; a clear line to
any shore within 100 m rather than the nearest, 1.7 and 1.8 km. One more thing the measuring
turned up: for 8.3 km of Melbourne's links taken off and 13.7 km of Sydney's the nearest "shore" is a patch of sand
under a tenth of a hectare (natural=sand outside a golf course, which the shore takes for a beach: a sandpit or a
volleyball court, likely); the beach rule takes any such patch, and the orchestrator may want a least size for it.

At the Quay, two of the three street counts go back to the fit by this rule: Alfred Street's (two of its three links
on the paths in bake12) and Young Street's (one of two) now have none of their links on the paths. George Street's keeps one of its two, a tie, and goes back by the next rule. Their written figures are as
before (Alfred Street's link 9,985 a weekday, observed; George Street's 12,790 and Young Street's 17,215, tied): a count
corrects the week whether it is in the fit or apart. Left out with their neighbours, the fit puts Alfred Street at ×2.09
its count of 18,994, Young Street at ×1.88 of 16,846 and George Street at ×0.42 of 17,832.

A railway or a carriageway on a bridge stands between as the rule reads, since only a tunnel is excepted: the path at
Enterprize Park, 27 m from the Yarra, runs under the Flinders Street Viaduct and leaves (below). Were a road or railway
on a bridge not counted as between, 3.9 km of Melbourne's trails would come back and 3.1 km of Sydney's
(`bridges13.py`); I kept the rule as written.

### A count is apart only where more than half its links are paths

`fit.sets` takes a count apart where its share of links on the paths is more than `ON_PATHS` (0.5): half is a tie, and
the tie is the street's. I read "a count named for a street is a street's" as the reason the tie goes to the street,
not as a rule by name: the rule by name went in the review of 8 December 2026 (mend 3), and a count named for a street
standing wholly on a park's path (St Kilda Road at Alexandra Gardens) stays apart. If the orchestrator meant a rule by
name as well, it is one line in `fit.sets`. `test_the_paths_record_is_by_the_link` asserted the old tie and now asserts
the new.

What moves, from each report's `modes.walk.apart.names`:

| | Melbourne | Sydney |
|---|---|---|
| Apart, bake12 to bake13 | 31 to 29 | 10 to 6 |
| Back to the fit by the tie | none: none of Melbourne's counts stood at exactly half | Elizabeth Street, west side, Redfern to Phillip Streets (one link of two); George Street, Argyle to Alfred Streets (one of two) |
| Back to the fit by the shore | Capital City Trail, path, at Harbour Esplanade (its links 33 to 42 m from Victoria Harbour, the Esplanade's carriageway and tramway between); COM Pole 1671, Enterprize Park at Queens Bridge (the viaduct above) | Alfred Street, George to Pitt Streets (two links of three, now none); Young Street, Alfred to Bridge Streets (one of two, now none) |
| Came apart | none | none |

St Kilda Rd–Alexandra Gardens stays apart: its one link is a shared path in the gardens.

The paths' record, as each report has it (`modes.walk.apart`; within ×2 (×3), the median ratio, the root mean square of
the misses in logs):

| | Melbourne, 29 counts (bake12: 31) | Sydney, 6 counts (bake12: 10) |
|---|---|---|
| The written form | 9 (13), ×0.31, 2.51 (10 (13), ×0.30, 2.46) | 2 (3), ×0.29, 2.97 (4 (7), ×0.56, 2.35) |
| The flat guess | 9 (13), ×1.92, 1.70 | 3 (4), ×1.81, 1.08 |
| The line on distance | 11 (13), ×0.77, 1.43 | 4 (4), ×1.15, 0.80 |
| Sound | no | no |

Sydney's six are Circular Quay East at the Oz Jet (×0.72 of 36,212), Prince Alfred Park (×1.02), Hyde Park at Park
and Elizabeth Streets (×0.17), the Glebe Foreshore Walk (×0.21), Rozelle Bay at Jubilee Park (×0.001) and Sydney Park
(×0.40). The paths themselves: Melbourne 114,621 links, 5,138.9 km (the park rule 4,795.9, the shore 841.5, a promenade
28.6), 42 observed and 2,718 tied; Sydney 76,194 links, 3,751.1 km (3,320.2, 893.0, 28.7), 9 observed and 2,674 tied.

### No form written with a scale at its bound

A form any of whose fitted scales stands at its bound, a quarter or four times its laid level, is not written, and the
other forms are compared without it (`fit.at_bound`, `fit.choose`'s `bound`), in both modes and both cities. A component
left out or folded into another by the form, or held at its laid level, is not fitted, so is not at a bound. Each form's
record names its scales at the bound (`atBound`), the log too. `parameters.json`'s `fitEarnsItsPlace` records the rule
("more sites within two, smaller misses in logs; no scale at its bound").

Within ×2 (×3) of the sites left out with their neighbours, the median ratio and the root mean square of the misses in
logs; the forms' comparison is over the sites matched to a link:

| | Written in bake12 | Written now | Its record | At the bound, so not written |
|---|---|---|---|---|
| Melbourne walking | centre, 2.76 | **centre, 2.72** | 77 (99) of 121, ×0.92, 1.452 | level and beside: the walks between shops at four |
| Sydney walking | beside: the walks between shops at four, the centre 0.98 | **centre, 1.03** | 78 (100) of 112, ×1.17, 1.206 | level and beside, the same |
| Melbourne riding | fit: work 0.25, errands 1.34, recreation 4 | **laid** | 22 (31) of 50, ×0.88, 1.521 | fit: work at a quarter, recreation at four |
| Sydney riding | fit: work 0.57, errands 2.55, recreation 4 | **laid** | 68 (85) of 110, ×0.79, 1.322 | fit: recreation at four |

Sydney writes the centre alone. Beside would beat it again, by one site within ×2 and 0.001 in logs (79 (100), 1.2047),
but stands at its bound and is not compared. Melbourne's written form is as it was: beside only ties the centre within
×2 and ×3.

**Riding is now written as laid in both cities.** Each city's riding fit had recreation at four times its laid level.
The one form between, all three components at one level (Melbourne 0.93, Sydney 1.29), does not beat the model as laid:
Melbourne 21 within ×2 against 22; Sydney 64 against 68, though it misses by less in logs (1.265 against 1.322). Riding's
kilometres fall with it, Melbourne's from ×2.40 VISTA's to ×1.38 and Sydney's from ×1.89 to ×0.78 (VISTA's riding
borrowed). The far counters, never shown to the fit, do better as laid: Melbourne's 16 (18) of 28 within ×2, median
×1.15 (bake12 10 (16), ×2.17); Sydney's 7 (14) of 35, ×2.16 (5 (8), ×4.63). Melbourne's check, Super Tuesday 2017,
gives 32 (41) of 46, median ×1.05 (34 (36), ×0.69). Riding's own round has not begun: this is the bound rule applied
to it, as decided for both modes.

### A roof is a building

Within a shop=mall outline, each building half or more of whose footprint lies in the outline, touching buildings (within
`TOUCH_M`, half a metre) taken as one, is a roof, and an outline that is itself a building is one (`malls.roofs_of`,
rule `malls-3`); a walk between two cells under one roof is made indoors (`malls.unit_of`, a cell under a roof by its
middle). The covered rule of last round (`COVER`) is gone, and its test with it; the new test has an open-air centre's
street between two roofs, two touching buildings as one, a building mostly outside the outline as none, and an outline
that is a building as a roof.

| | Melbourne | Sydney |
|---|---|---|
| Outlines (shop=mall); of them buildings | 271; 157 | 291; 216 |
| Centres (outlines that touch or overlap merged) | 243 | 268 |
| Roofs | 628 | 404 |
| Roofs holding no cell's middle; one; two or more | 426; 114; 88 | 209; 113; 82 |

By name (`roofs13.py`; a cell is 100 m, so a hectare):

| Centre | Its outline | Roofs in it | The largest roof | Cells under its roofs (under the outline, last round's rule) |
|---|---|---|---|---|
| Highpoint | 27.6 ha | 8, covering 54% | 10.69 ha, 11 cells | 13 (27): indoors |
| QV | 2.2 ha | 5, covering 67% | 0.68 ha, no cell | none (3): its laneways walked outdoors |
| Chadstone | 27.4 ha site, its building 11.1 ha | 7, covering 61% | 12.39 ha, 13 cells | 17 (26) |
| Eastland | 10.2 ha, a building | 1 | 10.21 ha, 10 cells | 10 (10) |
| Rouse Hill Town Centre | 13.0 ha | 9, covering 62% | 2.26 ha, 2 cells | 7 (12): Main Street between roofs, walked outdoors |
| Westfield Parramatta | its relation 5.9 ha | 2, covering it whole | 4.38 ha, 4 cells; the other 1.56 ha, 2 cells | 6 (6): its two buildings do not touch, so two roofs |

What is made indoors (`indoor13.py`, the loads at scale one; written, Melbourne's centre is at 2.72 and Sydney's at
1.03, the walks between shops folded into it), made indoors and a cell's walk to itself, bake12 to bake13:

| | Melbourne | Sydney |
|---|---|---|
| The walks about a centre | 7,890 to 9,814; 7,588 to 8,949 | 43,022 to 49,897; 51,356 to 54,060 |
| One walk a person present | 46,966 to 66,478; 34,117 to 53,843 | 49,742 to 46,308; 60,570 to 66,751 |
| Lunch | 1,534 to 2,217; 1,667 to 2,422 | 1,725 to 1,842; 4,390 to 4,641 |
| The walks between shops | 1,054 to 1,444; 787 to 1,189 | 1,394 to 1,430; 1,528 to 1,666 |

A walk is made indoors only under a roof holding two cells' middles or more: Melbourne has 88 such roofs, where last
round's rule kept 45 centres of two cells or more; Sydney 82, against 73.

### Sydney's paths' sentence names both surveys, rightly

Sydney's walks for recreation rest on both: their number is the Household Travel Survey's walks a person in each council
times VISTA's share of walks for recreation (`components.purpose_share`), and their length VISTA's mean walk for
recreation times the HTS's mean walk over VISTA's (`components.trip_length`: 1.064 km times 0.912). The sentence keeps
"the household travel surveys of New South Wales and Victoria".

### Joining a cell's ends at doors (for a later round, no code)

Today a cell's ends join the network at the six nodes nearest the cell's middle within 150 m (`loads.ATTACH[100]`,
`assign.Graph.attach`), at the straight line's cost, whatever links those nodes are on; at Aird Street three of the six
are on the lane ending at Westfield's wall, and the cell's walks leave by it. The remedy has three parts. **The doors**:
OpenStreetMap's entrance=* nodes (main, yes, shop, secondary and the like; not emergency, garage, service or home),
read from the extract as `built.py` reads buildings. They are few: Melbourne maps 5,653 entrances against 677,400
buildings, Sydney 7,202 against 419,254, with 35 and 194 door=* nodes besides, so most cells have none and the fallback
carries most of the change. **Where a cell's ends go**: a cell's mass is its places', not its buildings', so it would be
shared among the cell's doors by what lies behind each (the shops and places to eat within the building; for jobs, the
building's footprint, a guess the hand-over would name), each door joined at its nearest node of a footpath, path,
mall or crossing, at the cost of the cell's middle to the door plus the door to the node. **The fallback**: with no door,
the six nearest nodes of footpaths, paths, malls and crossings only, a lane's or a service road's taken only where none
lies within reach; a lane is still walked where it is the way through, but no longer as the cell's front door. Done in M
(`Graph.attach` takes a mask of the nodes a cell may join at, and a door list), it changes nothing in N's network but
touches every component laid from cells, so every load is laid again, about a full bake's time; the test is the
left-out record against bake13's, with Aird Street, the Austin Hospital's footpath and Eastland's ramp by name, nothing
tuned after it. Were the doors to become nodes of the network, as N's `paths.py` already makes station entrances, every
mode and every reader of the network would have them; that is N's to weigh.

### Bake13

Both cities written again from fresh clones of `bake3-pristine` (`chain22.sh`), each proved by `write.prove`, by the
review's `check_write.py` (all checks pass) and by `validate.ts` (a good movement file, a good parameters file). After
the bake, `params.py`'s record of the paths (`leisurePaths`) was brought to the shore rule and `parameters.json`'s model
section written again from it, its text alone changing; it validates, and the words test passes on it.

**The named places** (`b13_places.py`, the written tiles read with the reviewer's reader), a weekday:

| Place | bake12 | bake13, basis |
|---|---|---|
| The Opera House forecourt | 56,489 | 56,489, estimated |
| Lower Concourse | 39,944 | 39,944, estimated |
| Cahill Walk at Circular Quay East (counted 36,212) | 24,346 | 24,346, estimated |
| Macquarie Street's footpath beside it | 12,790 | 12,790, estimated |
| The line across Bennelong Point at that count (six links, those carrying 50 or more) | 40,513 | 40,640, against 36,212 counted |
| Alfred Street at the Quay (counted 18,994) | 9,985, observed | 9,985, observed |
| George Street, Argyle to Alfred (17,832) | 12,790, tied | 12,790, tied |
| Young Street, Alfred to Bridge (16,846) | 17,215, tied | 17,215, tied |
| Elizabeth Street beside Redfern Park (678) | 2,622, tied | 2,496, tied |
| Aird Street, Parramatta (the author: 38,014) | 36,178 | 36,178, estimated |
| Bondi to Bronte at Tamarama | 268 | 180, estimated: fewer of the paths about it (above) |
| The Harbour Bridge walkway | 6,395, observed | 6,395, observed |
| The NGV, the footpath carrying most | 6,719, tied | 6,719, tied |
| The Kavanagh Street crossing | 8,607, tied | 8,607, tied |
| St Kilda Road's path by the NGV | 0, tied | 0, tied |
| Eastland, the service road in a tunnel | 7,795 | 8,191, estimated |
| Westfield Doncaster, the service road in a tunnel | 2,895 | 3,197, estimated |
| The Austin Hospital's footpath (the author: 9,044) | 6,086 | 6,086, estimated |
| Smith Street at the Otter Street pocket park | 9,503 | 9,985, estimated |
| The Bay Trail beside Beach Road, Hampton | 28 | 38, estimated |

The ten busiest walking links are bake12's in both cities, each within a class's step of its figure there: in Sydney the
Pitt Street–Eddy Avenue crossing and Railway Colonnade Drive at Central (79,888, tied), Town Hall Square and Market
Street (62,369), the forecourt (56,489, estimated); in Melbourne Collins, Swanston, Flinders Lane and La Trobe Streets
(46,340, tied). Sydney's walking links are 247 observed and 48,608 tied, as in bake12. Melbourne's are 182 observed
(177) and 38,004 tied (38,009): eleven links in the centre change between observed and tied, eight one way and three
the other, each keeping its count as its source. `observed.py` judges each counted site's hours against the classes the
clustering makes, and these move with the model's weeks. Riding's observed and tied links are as in bake12.

**Walking's sentence**, read back from the report by the bake: Melbourne 1.6 short walks a day about a centre for each
person who comes to it, 2.1 times the survey's kilometres; Sydney seven for every ten, 1.6 times. The paths' sentence
names Victoria's survey in Melbourne and both in Sydney.

**The centre after the refit** (`t13-centre.md`), within ×2 (×3) left out with their neighbours, the median ratio, the
root mean square of the misses in logs, and the scales; the written form in bold:

| Form or yardstick | Melbourne, 121 sites | Sydney, 112 sites |
|---|---|---|
| laid | 44 (66), 0.44, 1.70 | 71 (91), 0.69, 1.26 |
| level | 44 (66), 0.45, 1.68; ×4, at its bound | 73 (92), 0.70, 1.26; ×4, at its bound |
| centre | **77 (99), 0.92, 1.4522; 2.72** | **78 (100), 1.17, 1.2057; 1.03** |
| beside | 77 (99), 0.92, 1.4514; ×4, at its bound, and 2.66 | 79 (100), 1.16, 1.2047; ×4, at its bound, and 1.00 |
| the flat guess | 51 (79), 1.00, 1.15 | 44 (60), 0.94, 1.34 |
| the line on distance | 68 (95), 0.91, 0.98 | 53 (71), 1.02, 1.12 |
| the line on distance, by source | 68 (95), 1.00, 0.96 | 52 (71), 1.02, 1.13 |
| the whole model as laid at one level (never written) | 66 (92), 1.03, 1.51 | 74 (99), 0.93, 1.23 |
| held out before fitting, the written form | 9 of 19 | 2 of 8 |
| bake12's written form, on bake12's sites | 77 (99) of 119, 2.76 | 77 (96) of 108, beside |

| | Melbourne | Sydney |
|---|---|---|
| Every site the fit was not shown, but those apart | 86 (110) of 140, the baseline 51 (80), rank 0.789 | 80 (105) of 120, the baseline 45 (61), rank 0.890 |
| The knots: least; lower quartile (people present within 800 m) | 14,069; 85,698 (105,247 on bake12's 119 sites) | 17,084; 53,444 (unchanged) |
| The walks about a centre's kilometres a weekday, written | 2,080,598, 82% of the survey's walking (81%) | 1,860,344, 43% (42%, and the walks between shops 54,543 besides) |
| Walking's kilometres over the survey's, after the correction | ×2.05 (×2.05) | ×1.59 (×1.59) |
| By council, within 20% after the correction | 4 of 31, ×0.95 to ×5.58, median ×1.54 (4, ×0.95 to ×5.58, ×1.55) | 14 of 33, ×0.70 to ×3.35, median ×1.25 (14, ×0.70 to ×3.41, ×1.26) |
| Councils, from homes; with every walk but the centre; with the centre | 31; 30 (×0.94 to ×1.42); none (×1.90 to ×10.4) | 33; 31 (×0.95 to ×1.53); none (×1.70 to ×10.5) |
| Estimated links busy at their peak (600 an hour), outside the City of Melbourne or of Sydney; inside | 952 (914); 78 (82) | 2,236 (2,133); 68 (67) |
| The reviewer's 30 busiest suburban links, median a weekday | 9,055 (8,847) | 17,651 (17,215) |
| Estimated carriageway links carrying 3,000 or more a weekday | 111, 1.6 km, 7 in a tunnel (106, 1.5 km, 6) | 262, 6.7 km, 3 in a tunnel (265, 6.7 km, 3) |
| Melbourne's fit carried to Sydney | | 65 of 133 within ×2, median ×1.59 (66, ×1.61) |
| The Harbour Bridge walkway, an average day | | 6,329 against the State's 3,562 (×1.78), the model alone 780 (×0.22) |

The whole record, as `movement.json` and the page carry it (`tables_md.py`):

| Within ×2 (×3) | Sites | Model | Flat guess | Median model/count | Rank |
|---|---|---|---|---|---|
| **Melbourne walking**, left out with their neighbours | 121 | 77 (99) | 51 (79) | 0.92 | 0.72 |
| a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting | 14 | 7 (9) | 0 (0) | 0.595 | 0.629 |
| far from a centre: Casey, never shown to the fit | 5 | 2 (2) | 0 (1) | 0.686 | 0.2 |
| on the paths (more than half of its links), tested apart | 29 | 9 (13) | 9 (13) | 0.308 | 0.786 |
| every site not shown, but those tested apart | 140 | 86 (110) | 51 (80) | | 0.789 |
| **Melbourne riding**, left out with their neighbours (6 matched to no link) | 56 | 22 (31) | 33 (41) | 0.686 | 0.568 |
| Super Tuesday 2017: a check, never shown to the fit | 46 | 32 (41) | 29 (34) | 1.051 | 0.683 |
| a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting (6 matched to no link) | 9 | 0 (1) | 1 (1) | 0.0 | 0.733 |
| far from a centre: the State's counters more than 4 km out, never shown to the fit (1 matched to no link) | 28 | 16 (18) | 10 (15) | 1.145 | 0.568 |
| every site not shown, but those tested apart | 139 | 70 (91) | 73 (91) | | 0.638 |
| **Sydney walking**, left out with their neighbours | 112 | 78 (100) | 44 (60) | 1.173 | 0.879 |
| far from a centre: the State's old cycle counters, never shown to the fit | 7 | 2 (4) | 0 (0) | 2.56 | 0.5 |
| one City of Sydney automatic counter, chosen before fitting | 1 | 0 (1) | 1 (1) | 0.415 | |
| on the paths (more than half of its links), tested apart | 6 | 2 (3) | 3 (4) | 0.287 | 0.886 |
| every site not shown, but those tested apart | 120 | 80 (105) | 45 (61) | | 0.89 |
| **Sydney riding**, left out with their neighbours | 110 | 68 (85) | 60 (86) | 0.79 | 0.775 |
| far from a centre: the State's old cycle counters, never shown to the fit (3 matched to no link) | 35 | 7 (14) | 11 (19) | 2.163 | 0.664 |
| every site not shown, but those tested apart | 145 | 75 (99) | 71 (105) | | 0.683 |

### For the orchestrator

1. **The four named foreshores lose part of what bake12 gave them** (Brighton 0.43 km, Sandringham 0.42, St Kilda 0.22,
   Tamarama 0.23), by the rule as decided. Measured and not built: a service road not counted as built (Melbourne
   14.8 km back, Sydney 17.4; most of Brighton's and half of Sandringham's); a road or railway on a bridge not counted
   (3.9 and 3.1 km; Enterprize Park's path under the viaduct); a least size for a beach (8.3 and 13.7 km of what left
   have a patch of sand under a tenth of a hectare for their nearest shore).
2. **A count named for a street is a street's**: read as the reason the tie goes to the street. A rule by name is one
   line in `fit.sets`.
3. **Riding is written as laid in both cities** by the bound rule, before riding's own round; its kilometres fall to
   ×1.38 and ×0.78 the survey's.
4. **Doors** (above): a later round, M's or N's to build.

## The review of e749ea1

The orchestrator's round on walking's review of e749ea1: lay each visit once, the change that held back the sheets, and
five more mends. All six are built (e7717ad, 38696a9), each test red first. Both cities are written again from fresh
clones of the untouched `bake3-pristine` (`bake12-city`: Melbourne `v` de30beae94, Sydney f582217eff), each proved by
`write.prove`, by the review's `check_write.py` (all checks pass) and by `validate.ts` (a good movement file, a good
parameters file). Nothing was tuned after the test; nothing was pushed.

**The first bake12 was wrong, and is replaced.** The first run of both cities wrote walking's `movement.json` with no
`how`: `model.centre_rate` was handed the chosen form where it wanted the forms as `fit_mode` returns them, found no
scale, and the sentence was dropped; the new check of the figures had nothing to read and passed. The log showed it
(`the figures in each how … {'model:walks-for-their-own-sake': {}}`). Two tests now fail on it, red before the fix: the
rate read from the forms as the fit returns them, and a written centre without its sentence a fault that stops the bake
(`model.how_faults`). Both cities were then baked again from fresh clones; every figure below is that second run's. The
first run's logs and reports are kept in the scratchpad as `B12a`.

### A visit is laid once

The centre's draw (`loads.Inputs.centre_draw`) is now the visits of shops and places to eat, and nothing else. A place
visitors go draws its visitors only through `walk.visitors`, which lays each visit, at counted places and at places on
the default alike. Last round a visit was laid by `walk.visitors` and drawn again by the walks about a centre.
`parameters.json`'s `centreDraw` says so. Both cities are fitted again, since the draw moved.

At the named places (`b12_places.py`; a weekday as written, both ways; "laid by" is the parts at the written scale before
the correction):

| Place | Last round (B11) | This round (B12) | Laid by, this round |
|---|---|---|---|
| The Opera House forecourt (−33.85773, 151.21519) | 88,204, tied | 56,489, estimated | visitors 58,072, rail 1,350, the centre 887 |
| The Lower Concourse | 68,861, tied | 39,944, estimated | visitors 41,010, rail 1,350, the centre 886 |
| Cahill Walk at Circular Quay East, the count's link (36,212 counted) | 24,346, tied | 24,346, estimated | visitors 24,317, the centre 1,539 |
| Macquarie Street's footpath beside it | 34,430, tied | 12,790, estimated | visitors 11,524, rail 1,435, the centre 381 |
| **The line across Bennelong Point at the count's northing** (−33.85950; the links carrying 50 or more) | **62,324** | **40,513**, ×1.12 the count | Cahill Walk 24,346, Macquarie Street 12,790, two paths east of them 882 and 2,496 |
| The NGV, the footpath carrying most (Southbank Boulevard, −37.82331, 144.96739) | 32,767, tied | 6,719, tied | visitors 6,695, the centre 1,619, recreation 515 |
| The Kavanagh Street crossing | 36,178, tied | 8,607, tied | visitors 6,658, the centre 1,998, tram 1,241 |
| Aird Street at Parramatta station (the author: 38,014) | 36,178 | 36,178 | rail 25,797, bus 20,241, the centre 8,750 |
| The Austin Hospital's footpath (the author: 9,044) | 6,086 | 6,086 | rail 4,578, the centre at one 1,718, the centre 933 |
| Eastland's ramp, a service road in a tunnel | 7,795 | 7,795 | rail 7,077, the centre at one 2,118, the centre 1,889 |
| Westfield Doncaster's ramp | 2,895 | 2,895 | the centre at one 1,493, the centre 959 |

The forecourt and the Bennelong line now carry the Opera House's visits once. The Circular Quay East count is ×0.72
(last round ×0.73), and the four links across the point at its northing carry ×1.12 of it, where last round they
carried ×1.72. Melbourne's NGV and Kavanagh Street lose the gallery's visitors drawn a second time by the walks about a
centre.

The counts beside a place visitors go, against last round's bake (`beside.py`, its rule set before B11 was read):

| Within ×2 | Melbourne, beside (32) | Melbourne, the rest | Sydney, beside (12) | Sydney, the rest (104) |
|---|---|---|---|---|
| Last round | 15, median 0.75 | 73 of 113, median 0.86 | 7, median 1.55 | 74, median 1.14 |
| This round | 16, median 0.76 | 71 of 114, median 0.87 | 7, median 1.45 | 74, median 1.12 |

The counted sites barely move; the large changes are on links no count stands on (the forecourt, Macquarie Street's
footpath, the NGV's).

**The ten busiest walking links** (`busiest_md.py`; people on an average weekday as the page shows them, the place the
nearest count site or stop the report knows, the ten at least 150 m apart):

| | Melbourne, walking | Sydney, walking |
|---|---|---|
| 1 | Flinders La-Swanston St (West) (37 m) [footpath], 46,340 | near Central Station, Eddy Ave, Stand A, HAYMARKET (58 m) [path], 79,888 |
| 2 | 368 Elizabeth Street (7 m) [footpath], 46,340 | Market Street, Between York Street and George Street (43 m) [footpath], 62,369 |
| 3 | QV2 Apartments, 300 Swanston Street (31 m) [footpath], 46,340 | George Street, Between Park Street and Bathurst Street (21 m) [footpath], 59,357 |
| 4 | Chinatown-Swanston St (North) (47 m) [footpath], 38,014 | the Opera House's forecourt, the report naming nothing near it [path], 56,489 (last round the first, 88,204) |
| 5 | Spencer St-Collins St (North) (22 m) [footpath], 38,014 | Pitt Street Mall, Between King Street and Market Street (95 m) [mall], 53,760 |
| 6 | Flinders Ln -Degraves St (South) (55 m) [path], 36,178 | George Street, Between Martin Place and Hunter Street (43 m) [path], 48,692 |
| 7 | Town Hall (West) (11 m) [footpath], 36,178 | George Street, Between Central Street and Liverpool Street (36 m) [mall], 48,692 |
| 8 | Melbourne Central-Elizabeth St (East) (48 m) [footpath], 34,430 | Railway Square, Between Quay Street and Harris Street (117 m) [path], 46,340 |
| 9 | Lonsdale St - Elizabeth St (North) (88 m) [footpath], 32,767 | near Parramatta Station, Stand B3, PARRAMATTA (24 m) [steps], 44,101 |
| 10 | Southern Cross Station (166 m) [path], 31,184 | George Street, Between Martin Place and King Street (45 m) [footpath], 41,971 |

Melbourne's sixth last round, near City Rd and Southbank Boulevard (36,178), is the Kavanagh Street crossing above, now
8,607. Every one of the twenty is on a street of a city centre or at a station but Sydney's fourth, the
forecourt, laid by the Opera House's 10,900,000 visitors a year.

### Tied at a half

`week.TIED_AT` is 0.5: a link is `tied` where the counts' share of its correction is half or more, and `estimated`
under it, its figure keeping whatever light correction it has. `parameters.json`'s `tiedAt` records the value and why,
naming the orchestrator's decision. Its standing stays `assumed`: the contract's standings are the research report's
grades of a source (F, A, S, M, X), `computed`, `assumed` and `pending`, and none says "decided". A standing of its own
would change the contract, so that is the orchestrator's to make. The week's summary now gives, beside the tied links,
the links a tenth would have tied on the same bake (`week.tiedAtATenth`).

| Links | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| Tied, last round (at a tenth) | 70,968 | 51,190 | 78,766 | 57,017 |
| Tied at a half, this round | 38,009 | 9,897 | 48,608 | 31,805 |
| A tenth would tie, on this round's bake | 70,959 | 51,190 | 78,766 | 57,017 |
| Observed | 177 (last round 179) | 68 | 247 | 0 |

Nothing a link carries changes with the label; the links that leave `tied` are now `estimated` with the same figure.
They are counted among the estimated links busy at their peak, which rise inside the City of Melbourne from 14 to 82 and
inside the City of Sydney from 0 to 67 (below).

### The paths

**The shore, wider for trails.** A way of its own other than a mall (a path, shared path, cycleway, track or steps), not
on a bridge, is on the foreshore within 100 m of the shore (`leisure.SHORE_PATH_M`); a street's footpath and a mall
keep 25 m. The Bay Trail beside Beach Road lies 81% within 100 m of the water, its median 78 m. Measuring what came in
turned up a fault in the shore rule itself: the bake's class `beach` holds natural=sand, and most of both cities' sand is
golf courses' bunkers (Sydney 1,950 of 2,656 areas, Melbourne 3,047 of 3,279). A beach in or touching a golf course is
now no beach (`leisure.sands`), for the park rule and the shore alike; its test was written beside the fix and checked
red by mutation.

What comes in with it, on the third bakes' network (`paths12.py`, `shore12.py`):

| | Melbourne | Sydney |
|---|---|---|
| The paths walked for pleasure, last round's rules | 5,343 km (127,987 links) | 3,646 km (75,647 links) |
| This round's | 5,292 km (126,765) | 3,860 km (84,925) |
| By the park rule; the shore; a promenade | 4,796 km (5,103); 1,036 km (467); 29 km | 3,320 km (3,394); 1,044 km (478); 29 km |
| Came in | 303 km: 278 by the shore alone, 24 street footpaths on drives through parkland | 315 km: 301 by the shore alone, 14 on drives |
| The shore's, beside | untyped water 104 km, rivers 77, beaches 59, lakes 24, the coastline 14 | rivers 83 km, beaches 71, the harbour 59, untyped water 41, the coastline 28, lakes 10, lagoons 7 |
| Its named ways, the longest | the Bay Trail 20.7 km, Sanctuary Lakes South Boulevard's path 4.6, the Dandenong Creek Trail 4.1, Beach Road's path 3.5, the Hobsons Bay Coastal Trail 3.2, the Main Yarra Trail 2.7, Beaconsfield Parade's path 2.4 | Cook Park Trail 2.8 km, Pittwater Road's path 2.5, River Road's 2.2, Two Creeks Track 2.0, Hill Road's 1.8, Badgerys Creek Road's 1.6, the Bicentennial Walkway 1.5 |
| Unnamed | 69 km, median 60 m from the water | 123 km, median 58 m |
| Left | 354 km, most of them street footpaths in a park's outline | 102 km |

What comes in is mostly trails beside rivers, lakes and the bays, most of them unnamed; paths beside a road along the
water (Beach Road, Pittwater Road) come in as trails, the road's own footpaths not. In the bake the paths are as the
probe found them: Melbourne 5,291.6 km of 126,765 links, Sydney 3,860.0 km of 84,925.

**A drive through parkland.** A street's footpath is a park's only where it is a drive's: the footpath, its middle and
both ends, lies in one parkland of ten hectares or more (`DRIVE_PARK_M2`), and so does the street's carriageway, the
nearest within 25 m of the footpath's middle (a road of the bake's classes motorway to service, not in a tunnel). A
parkland is the parks with the gaps between them closed up to 20 m wide (`CLOSE_M` 10 m): Art Gallery Road runs between
the Domain's Crescent Precinct (8.7 ha) and Yurong Precinct (13.2 ha), mapped apart, and lies in neither; closed, the
Domain is one parkland of 67 ha. Redfern Park is 4.6 ha, Bradfield Park 5.0, Mashman Park 0.1, the Otter Street pocket
park 0.1. Street footpaths a park's: Melbourne 500 km to 193, Sydney 184 to 111.

By the link (`check12.py`):

| Place | Last round | This round |
|---|---|---|
| The Bay Trail at Brighton | 0.89 km of its 3.30 km on the paths | 2.03 km; off, the footpaths of Beach Road |
| The Bay Trail at Sandringham | 0.45 of 4.56 km | 2.14 km; off, Beach Road's footpaths and a shared path 72 m long more than 100 m from the water |
| The St Kilda foreshore at the Sea Baths | 1.51 of 3.88 km | 1.87 km; off, the footpaths of the streets behind it |
| The Tan, on the Alexandra Avenue side | 1.05 of 1.56 km | 1.05 km, the Tan itself; Alexandra Avenue's footpaths stay off, its reserve too wide to close |
| Albert Park, Lakeside Drive's footpaths | 1.91 of 1.91 km | 1.91 km |
| Smith Street at the Otter Street pocket park | 0.02 km | none |
| The Bondi to Bronte walk at Tamarama | 1.44 of 5.07 km | 1.72 km; off, the streets' footpaths |
| The Manly to Shelly Beach walk (Marine Parade) | 0.40 of 0.40 km | 0.40 km |
| Centennial Park, Grand Drive | 0.62 km, its footpaths and paths | 0.62 km (its other links are lanes, not footpaths) |
| Art Gallery Road | 0.88 of 1.38 km | 0.96 km |
| Lincoln Lane at Milsons Point station | the footpath on | off (Bradfield Park North, 0.8 ha) |
| Victoria Avenue at Chatswood | the footpaths on | off (Mashman Park, 0.1 ha) |
| Elizabeth Street beside Redfern Park, the count's links | the shared path in the park on, the footpath off | the same |

**Elizabeth Street's count stays apart, and not for the footpath.** The count (west side, between Redfern and Phillip
Streets, 678 a weekday) is matched to two links: the street's footpath, 8.6 m from the carriageway and outside Redfern
Park, off the paths last round and this; and a shared path 17 to 26 m from the carriageway inside Redfern Park's
outline, a park's path by the park rule, which this round leaves as it was. One link in two is "half or more"
(`fit.ON_PATHS`), so the count stays apart, as it was last round by the link. The drive rule does not reach it. Whether
a count half on a park's path beside a street is apart, or such a path is the park's, is the orchestrator's to say; I
changed neither.

**What the paths' record becomes.** The counts tested apart, never in the fit (`apart_md.py`):

| Within ×2 (×3) | Melbourne | Sydney |
|---|---|---|
| Last round | 6 (11) of 27 | 3 (4) of 7 |
| This round, the written form | 10 (13) of 31, median ×0.302, 2.46 in logs | 4 (7) of 10, median ×0.557, 2.35 in logs |
| The flat guess | 9 (14), 1.82 | 4 (6), 1.23 |
| The line on distance | 11 (13), 1.57 | 7 (7), 0.85 |
| Sound | no | no |

Melbourne's four new counts apart are by the water, as the wider shore means: Batman Park at Spencer Street (7,307),
St Kilda Road at Alexandra Gardens (7,063), the Capital City Trail (394) and Enterprize Park at Queens Bridge (172),
each wholly on paths beside the Yarra.

**Sydney's three new counts apart are street counts at Circular Quay**, and they are the orchestrator's to judge:
Alfred Street between George and Pitt Streets (18,994 a weekday; two of its three links paths), George Street between
Argyle and Alfred Streets (17,832; one of two) and Young Street between Alfred and Bridge Streets (16,846; one of two).
Each is matched in part to unnamed footways of the Quay's forecourt and its crossings (highway=footway, not a sidewalk,
so a way of its own), 50 to 71 m from Sydney Cove, which the 100 m shore now takes for trails. Out of the fit they move
Sydney's fit from 111 sites to 108 and the knots' lower quartile from 54,490 to 53,444 people present. A rule that kept
a city centre's forecourt off the shore (by its distance from a carriageway, or by the count's own setting) would bring
them back; I have built none, since the rule was set before the test and nothing is tuned after it.

Sydney's paths' record in a visitor's words is the paths' source's `fit` (10 sites, 4 within ×2, 7 within ×3) with
`paths_words`' sentence, which carries no figure:

> The model lays the walkers on these paths from the walks for recreation that the household travel surveys of New
> South Wales and Victoria record, and keeps the counts on them apart from its fit, as a test.

### Every figure in a sentence reproduces from the bake

**What the sentence says is now what the model lays.** Last round's sentence gave the written scale (2.6 in Melbourne)
as "short walks a day about a centre for each person who comes to it". The scale multiplies the walks the balance lays
at one; it is not the walks a person. The figure is now `model.centre_rate`: the scale times the walks about a centre
laid on the network (those made inside a shopping centre left out) in the cells where the counts' scale holds in full
(people present within 800 m at or above the knots' lower quartile), over the people present there. Each load of the
fitted part records it (`loads.load`, `rate`), the report gives it (`modes.walk.centreRate`):

| | Melbourne | Sydney |
|---|---|---|
| Cells where the scale holds in full | 528 | 1,774 |
| People present there, a weekday | 784,735 | 2,066,173 |
| The walks about a centre laid there at scale one (sent) | 452,230 (455,547) | 1,403,729 (1,453,551) |
| The written scale | 2.7569 | 0.9796 |
| Walks laid a person present (`walksAPerson`) | 1.589 | 0.666 |
| In the sentence | "1.6 short walks a day … for each person" | "seven short walks a day … for every ten people" |

**The check.** `model.check_how` reads each figure in each `how` back from the report it was written from: the other
councils the fit's sites lie in (`fitCouncils`), the walks laid a person (`centreRate.walksAPerson`, to a tenth) and
walking's kilometres over the survey's (`km.ratio`, to a tenth). A number it cannot name is a fault, and so is walking's
sentence missing where the walks about a centre are written (`model.how_faults`). The bake stops on any fault before it
writes, and the report keeps the figures read (`howFigures`): Melbourne `{walksAPerson: 1.6, kmRatio: 2.0}` against
1.589 and 2.048; Sydney `{councils: 2, walksAPerson: 0.7, kmRatio: 1.6}` against the fit's sites in the City of Sydney
(103), the Inner West (4) and Woollahra (1), 0.666 and 1.593. The paths' sentence and the riding fit carry no figure. Its tests, red first:
`test_each_figure_in_how_is_read_back_from_the_report` (a sentence altered in each figure, and a number the report does
not bear, are faults), `test_the_rate_is_read_from_the_forms_as_the_fit_returns_them` and
`test_a_written_centre_without_its_sentence_is_a_fault`. "More people on foot than the survey records" is a direction,
not a figure, and the check does not read it: it is the laid form's median left out, under one in both cities (Melbourne
×0.443, Sydney ×0.677: laid at the survey's level, the model lays fewer than the counts find).

The sentences as written:

> **Melbourne.** The model is fitted to walking counted on streets in the City of Melbourne. Where as many people are
> about as on most of those streets, the counts find more people on foot than Victoria's household travel survey
> records, and the model lays 1.6 short walks a day about a centre for each person who comes to it to work, to shop or
> eat, or off public transport; it lays fewer where fewer are about, and where fewer are about than on any street it
> was fitted to, the rate is an assumption. Over the whole city the model walks twice the kilometres the survey records.

> **Sydney.** The model is fitted to walking counted on streets in the City of Sydney and two other councils. Where as
> many people are about as on most of those streets, the counts find more people on foot than the New South Wales
> Household Travel Survey records, and the model lays seven short walks a day about a centre for every ten people who
> come to it to work, to shop or eat, or off public transport; where fewer are about than on any street it was fitted
> to, the rate is an assumption. Over the whole city the model walks 1.6 times the kilometres the survey records.

Sydney's carries no "it lays fewer where fewer are about": its scale, 0.98, is within 5% of one, so the rate there and
the assumption elsewhere are the same rate.

### Four pieces with tests

Each of the review's four mutations now turns a test red, run on a clone of the worktree (`mutate12.py`), as do ten
of this round's own: a walk between two different centres made indoors; a promenade by its name alone; the State's
ticket holders standing for the Opera House's visitors; a shop as a place visitors go; the visitors in the centre's
draw again; tied at a tenth; the shore at 25 m for trails; a footpath wholly in a park with no carriageway asked; a
park of any size with drives; a bunker a beach; a cell's walk to itself among the walks taken off; an open-air centre
under one roof; the sentence's rate as the scale; a figure the report does not bear passing the check. 14 of 14.
The pieces are functions of their own now: `visitors.kind` (the place visitors go a place's tags make it, or none),
`visitors.take_state` (the State's count against Wikidata's), `leisure.promenade_ways`, `leisure.carriageways`,
`leisure.sands`. Python 123 tests pass, vitest 108 (21 skipped), `tsc` clean.

### Shops under one roof

**Under one roof.** An outline of a shopping centre (shop=mall) is one place only where it is a building itself or one
building covers half or more of it (`malls.covered`, `COVER` 0.5); the buildings are read from the city's extract and
cached (`malls.roofs`). Outlines that touch or overlap are still one centre.

| | Melbourne | Sydney |
|---|---|---|
| Outlines (shop=mall) | 271, 157 of them buildings | 291, 216 |
| Kept: buildings, and covered by one building | 157 and 12 | 216 and 22 |
| Centres, last round's rule; this round's | 243; 163 | 268; 232 |
| Of this round's, holding no cell's middle; one cell; two or more | 76; 42; 45 | 84; 75; 73 |

Rouse Hill Town Centre is out (its largest building covers 13% of its 13 ha), and so is HomeCo Rouse Hill (36%). In
all 80 of Melbourne's centres and 36 of Sydney's go, and the rule cannot tell an open-air centre from an enclosed one
whose mapped outline takes in its car parks: Highpoint, a centre under one roof, goes (its largest building covers 27%
of its 27.6 ha outline), as does QV (11% of 2.2 ha, its laneways open). Chadstone stays by its building's own outline
(its 27 ha site is 40% covered), Westfield Doncaster by 60%, Melbourne Central at exactly half. The names left out are
in each report (`malls.leftOut`). Their walks between shops are laid outdoors now. If the orchestrator would rather
keep an enclosed centre, a rule that took the centre to be the footprint of its buildings within the outline would keep
Highpoint indoors and still lay Rouse Hill's Main Street outdoors; I have not built it.

**A cell's walk to itself.** A centre of one cell sends walks from the cell to itself, which never reach a link. They
are now told apart (`indoorCell`, in each load's record and the report's components) from the walks taken off the
links between two cells of one centre (`indoor`). At scale one (`indoor12.py`):

| | Melbourne: laid; made indoors between two cells; a cell's walk to itself | Sydney |
|---|---|---|
| walk.centre (the fitted part) | 842,823; 7,890; 7,588 | 2,190,287; 43,022; 51,356 |
| walk.centre.one | 3,311,804; 46,966; 34,117 | 3,353,425; 49,742; 60,570 |
| walk.amenity (the walks between shops) | 51,609; 1,054; 787 | 50,575; 1,394; 1,528 |
| walk.lunch | 148,083; 1,534; 1,667 | 223,301; 1,725; 4,390 |
| Last round, the two together, every outline a centre: centre; centre.one; amenity; lunch | 23,180; 206,884; 4,540; 6,823 | 111,345; 154,330; 3,822; 7,194 |

The 76 and 84 centres that hold no cell's middle (last round 78 and 85) make nothing indoors: their places' walks are
laid as any other. No change was asked.

### The centre after the refit

Within ×2 (×3) of the sites left out with their neighbours, the median of model over count, the root mean square of the
misses in logs, and the scales; the written form in bold:

| Form or yardstick | Melbourne, 119 sites | Sydney, 108 sites |
|---|---|---|
| laid: the model as laid, without the walks about a centre | 41 (65), 0.44, 1.71 | 68 (88), 0.68, 1.28 |
| level: the walks between shops at one level, without them | 41 (66), 0.45, 1.70; ×4 | 71 (89), 0.69, 1.27; ×4 |
| centre: the walks about a centre at one scale, the walks between shops folded in | **77 (99), 0.92, 1.4644; 2.76** | 75 (96), 1.15, 1.2197; 1.01 |
| beside: the two, each at its own scale | 77 (99), 0.92, 1.4636; ×4 and 2.70 | **77 (96), 1.15, 1.2189; ×4 and 0.98** |
| the flat guess | 51 (78), 1.01, 1.09 | 44 (60), 0.99, 1.33 |
| the line on distance | 70 (93), 0.95, 0.91 | 53 (69), 1.04, 1.13 |
| the line on distance, by source | 72 (95), 1.04, 0.89 | 52 (68), 1.03, 1.14 |
| the whole model as laid at one level (never written) | 68 (91), 1.04, 1.53 | 73 (96), 0.93, 1.24 |
| held out before fitting, the written form | 9 of 19 | 2 of 8 |
| last round's written form, on last round's sites | 82 (101) of 123, 2.61 | 78 (99) of 111, 1.05 |

Melbourne writes the centre alone, at 2.76: beside ties it within ×2 and ×3 and misses by less only in the fourth
decimal. **Sydney now writes beside**: it beats the centre alone by two sites within ×2 and by 0.0008 in logs, so the
rule (`fitEarnsItsPlace`, set before the test) writes it, and its walks between shops stand at four times their laid
level, the limit (`fitScaleWithin`). They lay 54,543 km a weekday, 1.3% of the survey's walking. Last round the two forms
tied in Sydney and the centre alone was written; it is the orchestrator's to say whether a form whose scale stands at
its limit should be written. Both written forms beat the flat guess, the line on distance and the whole model at one
level within ×2; in logs the line on distance misses by less in both, and in Melbourne the flat guess too.

| | Melbourne | Sydney |
|---|---|---|
| Every site the fit was not shown, but those apart | 86 (110) of 138, the baseline 51 (79), rank 0.782 | 79 (101) of 116, the baseline 45 (61), rank 0.890 |
| Far from a centre, never shown | Casey 2 of 5, median ×0.69 (as last round) | the State's old cycle counters, walking, 2 of 7, ×2.60 (×2.61) |
| The knots: least; lower quartile (people present within 800 m) | 14,069; 105,247 (unchanged) | 17,084; 53,444 (54,490) |
| Of the walks sent, at the fitted scale; at one | 20%; 80% | 40%; 60% |
| Walks a weekday at the written scales, sent; made indoors (both kinds) | 5.76 million; 0.12 million (5.70; 0.27) | 5.70 million; 0.20 million (5.90; 0.27) |
| The walks about a centre's kilometres a weekday, written | 2,065,972, 81% of the survey's walking (80%) | 1,813,917, 42% (44%); the walks between shops 54,543 besides |
| Walking's kilometres over the survey's, after the correction | ×2.05 (×2.03) | ×1.59 (×1.60) |
| By council, within 20% after the correction | 4 of 31, ×0.95 to ×5.58, median ×1.55 (4, ×0.96 to ×5.57, ×1.52) | 14 of 33, ×0.70 to ×3.41, median ×1.26 (14, ×0.68 to ×3.34, ×1.25) |
| Councils, from homes; with every walk but the centre; with the centre | 31; 30 (×0.94 to ×1.42); none (×1.90 to ×10.4) | 33; 31 (×0.98 to ×1.99); none (×1.74 to ×10.9) |
| Estimated links busy at their peak (600 an hour), outside the City of Melbourne or of Sydney; inside | 914 (784); 82 (14), the most of the rise the links tied at a tenth now estimated | 2,133 (2,210); 67 (0), the same |
| The reviewer's 30 busiest suburban links, median a weekday | 8,847 (8,617) | 17,215 (17,651) |
| Estimated carriageway links carrying 3,000 or more a weekday | 106, 1.5 km, 6 in a tunnel (75, 1.2 km, 5) | 265, 6.7 km, 3 in a tunnel (244, 6.3 km, 3) |
| Melbourne's fit carried to Sydney | | 66 of 133 within ×2, median ×1.61 (71, ×1.58) |
| The Harbour Bridge walkway, an average day | | 6,329 against the State's 3,562 (×1.78), the model alone 781 (×0.22) |

Riding is not refitted this round; its forms and record are as last round's but for the links tied at a half.

The whole record, as `movement.json` and the page carry it (`tables_md.py`):

| Within ×2 (×3) | Sites | Model | Flat guess | Median model/count | Rank |
|---|---|---|---|---|---|
| **Melbourne walking**, left out with their neighbours | 119 | 77 (99) | 51 (78) | 0.92 | 0.708 |
| a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting | 14 | 7 (9) | 0 (0) | 0.559 | 0.629 |
| far from a centre: Casey, never shown to the fit | 5 | 2 (2) | 0 (1) | 0.686 | 0.2 |
| on the paths (half or more of its links), tested apart | 31 | 10 (13) | 9 (14) | 0.302 | 0.787 |
| every site not shown, but those tested apart | 138 | 86 (110) | 51 (79) | | 0.782 |
| **Melbourne riding**, left out with their neighbours (6 matched to no link) | 56 | 24 (31) | 33 (41) | 0.732 | 0.552 |
| Super Tuesday 2017: a check, never shown to the fit | 46 | 34 (36) | 29 (34) | 0.692 | 0.675 |
| a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting (6 matched to no link) | 9 | 0 (0) | 1 (1) | 0.0 | 0.733 |
| far from a centre: the State's counters more than 4 km out, never shown to the fit (1 matched to no link) | 28 | 10 (16) | 10 (15) | 2.169 | 0.579 |
| every site not shown, but those tested apart | 139 | 68 (83) | 73 (91) | | 0.557 |
| **Sydney walking**, left out with their neighbours | 108 | 77 (96) | 44 (60) | 1.147 | 0.879 |
| far from a centre: the State's old cycle counters, never shown to the fit | 7 | 2 (4) | 0 (0) | 2.601 | 0.5 |
| one City of Sydney automatic counter, chosen before fitting | 1 | 0 (1) | 1 (1) | 0.418 | |
| on the paths (half or more of its links), tested apart | 10 | 4 (7) | 4 (6) | 0.557 | 0.794 |
| every site not shown, but those tested apart | 116 | 79 (101) | 45 (61) | | 0.89 |
| **Sydney riding**, left out with their neighbours | 110 | 69 (84) | 60 (86) | 0.946 | 0.76 |
| far from a centre: the State's old cycle counters, never shown to the fit (3 matched to no link) | 35 | 5 (8) | 11 (19) | 4.631 | 0.62 |
| every site not shown, but those tested apart | 145 | 74 (92) | 71 (105) | | 0.597 |

### For the orchestrator

1. **`tiedAt`'s standing.** The contract has no "decided"; the value is 0.5, its standing `assumed`, the decision named
   in `why`. A standing of its own is a change to the contract.
2. **Sydney's three street counts at Circular Quay**, now apart by the forecourt's footways within 100 m of Sydney Cove
   (above). Keep them apart, or keep a city centre's forecourt off the shore.
3. **Elizabeth Street beside Redfern Park**: a count half on a park's path beside a street stays apart.
4. **Sydney's written form**, beside, its walks between shops at their limit of four.
5. **Enclosed centres the covered rule drops** (Highpoint, QV): keep them by their buildings' footprint, or leave them
   outdoors.

## The round on the words

The orchestrator's round on the words a visitor reads, which R's sheets wait on: R shows `fit.<mode>.how`, and a source's
own `fit.how`, as a line of its own under "How this is known", so `how` has one job. All is done (793bf46); nothing was
tuned, the tiles are the same to the byte, and nothing was pushed.

- **`how` is the sentence a visitor reads and nothing else** (the contract's amendment of 8 December 2026). The record's
  terms ("Counted sites kept out of the fit…", "Rank: Spearman's…") move to `fit.<mode>.terms`, which the page does not
  show. `Fit.how` and `Fit.terms` are optional in `shapes.ts`, and `validate.ts` checks each where it is present. Walking
  carries both; riding carries `terms` alone until its round, and a form written without the walks about a centre would
  too (`model.fit_json`).
- **The paths' sentence says how their figure is made** (`model.paths_words`), the page saying the record from the
  numbers:

  > The model lays the walkers on these paths from the walks for recreation that Victoria's household travel survey
  > records, and keeps the counts on them apart from its fit, as a test.

  Sydney's names "the household travel surveys of New South Wales and Victoria", which "record": its walks are the
  Household Travel Survey's, shared among purposes as VISTA's are. "For recreation" is the surveys' purpose, and keeps
  the sentence clear of "own".
- **Numbers under ten in words unless they carry a decimal** (`model.number_words`, `model.km_words`): "two other
  councils"; "twice the kilometres" where the figure rounds to 2.0, "as many kilometres as" at 1.0, "three times" at
  3.0; a scale that rounds to a whole number under ten in words. "2.6 walks" and "1.6 times" stand.
- **Walking's sentence keeps what it says**, a person present put in a visitor's words: one who comes to a centre to
  work, to shop or eat, or off public transport, the jobs, the shops' and places to eat's visits and the people the stops
  set down that the walks about a centre are sent by; the walks are "short" (their mean 0.38 to 0.47 km, all within
  800 m). If Viveka would rather the model's own phrase, the change is the constant `model.WHO` and the word "short".

> **Melbourne.** The model is fitted to walking counted on streets in the City of Melbourne. Where as many people are
> about as on most of those streets, the counts find more people on foot than Victoria's household travel survey
> records, and the model lays 2.6 short walks a day about a centre for each person who comes to it to work, to shop or
> eat, or off public transport; it lays fewer where fewer are about, and one, an assumption, where fewer are about than
> on any counted street. Over the whole city the model walks twice the kilometres the survey records.

> **Sydney.** The model is fitted to walking counted on streets in the City of Sydney and two other councils, where the
> counts find more people on foot than the New South Wales Household Travel Survey records: it lays one short walk a day
> about a centre for each person who comes to it to work, to shop or eat, or off public transport, as many as the counts
> bear out where they are made and an assumption elsewhere. Over the whole city the model walks 1.6 times the kilometres
> the survey records.

**Tests, red first.** Python: walking's `how` is its sentence alone and `terms` the terms; a form without the centre
carries no `how`; "two other councils", "one other council", "14 other councils"; "twice", "as many kilometres as",
"three times", "three short walks"; no numeral under ten without a decimal and none of the banned words in any of the
sentences; the paths' sentence carries no figure and names each city's survey. Vitest: the good sample's riding fit
carries no `how` and passes; the bad sample's empty `terms` is "not a word". Both failed before the change and pass
after: 109 python tests, 108 vitest (21 skipped); the typecheck is clean.

**Written again** (B11): the model at 793bf46 on N's third bakes, Melbourne first, each `--stage all --parameters` in a
fresh `cp -cR` clone of the untouched `bake3-pristine` (`.geo/<city>/movement/bake11-city`), from the caches of B10.
Melbourne's city is now `v` 7d3daa594c (B10 d8f780057f), Sydney's 8aee41f352 (42d13f4007). Against B10, every tile is the same to the byte (`same_tiles.py`:
18,184 and 22,497 files compared); only `meta.json`'s `v` (and the `meta.json.gz` that carries it) and `movement.json`
change, and in `movement.json` only
`fit.walk.how`, the new `fit.<mode>.terms`, riding's `how` gone and the paths' source's `fit.how`; the classes and the
other sources are the same. `write.prove` and the review's check pass, `validate.ts` passes both files and
`parameters.json`, and `parameters.json` is as committed. Melbourne took 8 minutes, Sydney 4.

## Walking's last mends and decision 10

The orchestrator's review of walking at 9f40042 set decision 10, where the walks about a centre stop, and six mends; then
both third bakes again, the tables as before, and the hand-over. All is done (a17231c, 7d745ca). Nothing else was tuned,
the sites never shown stay never shown, and nothing was pushed; no key and no `.env*` file was read.

### Decision 10: the scale reaches as far as the counts do

The orchestrator's decision: the scale at a cell is the fitted one where the people present within 800 m are at or above
the lower quartile of the fit's sites'; it is one, the stated assumption of one such walk a person present, where they
are at or below the least of them; between the two it runs in a straight line against the logarithm of the people
present. The same rule in both cities.

- **The people present within 800 m** (`Inputs.present_within`): the walks about a centre's own mass (jobs, the people
  the stops set down, the shops' and places to eat's visits) summed over the 100 m cells whose middles lie within 800 m,
  as the reviewer measured it.
- **The knots** (`fit.centre_knots`) are read from the walking fit's sites and nothing else (the sites the left-out rule
  scores: not held out, not kept out, not on the paths), where each lies, before any load is laid. No count is spent on
  them; Casey's and the other sites never shown stay never shown. They are in `parameters.json` (`centreKnots` by city,
  computed; `centreReach`, the rule, assumed) and in the report (`centreKnots`).

| People present within 800 m | Least of the fit's sites | Lower quartile | Sites | Median | Most |
|---|---|---|---|---|---|
| Melbourne | 14,069 | 105,247 | 123 | 237,959 | 478,503 |
| Sydney | 17,084 | 54,490 | 111 | 98,267 | 733,103 |

  Last round's fit sets gave Melbourne 12,726 and 85,416 over 134 sites, Sydney 17,084 and 53,444 (the reviewer's
  working). The paths' record by the link (mend 3) moved 15 of Melbourne's sites apart and 4 back into the fit (Batman
  Park, Alexandra Gardens, Boyd Park, Enterprize Park), and one of Sydney's apart (Elizabeth Street at Redfern Street).
- **Two parts from one balance** (`walk.centre`, `walk.centre.one`, `Comp.part`). The walks about a centre are balanced
  once, as before; each cell's balanced walks are then split by f, the share laid at the fitted scale (one at or above the
  quartile, nought at or below the least, the line between), `walk.centre` laying f of them and `walk.centre.one` the
  rest (`Inputs.centre_share`). `walk.centre` takes the fitted scale; `walk.centre.one` stands at one, and goes with the
  centre in the forms: left out in the forms without it, at one in the forms with it, never scaled by the counts
  (`fit.spec`, `fit.free`, `fit.centre_one`). Every origin keeps a little of each part, so that both runs lay on the very
  costs the balance read. Of the walks sent, Melbourne lays 21% at the fitted scale and 79% at one; Sydney 40% and 60%.

### What the counts can and cannot tell

The reviewer's statement, which stands:

> the counts cannot tell this construction from more walking near shops (the shops' walks unbounded score the same), so
> the centre's account of jobs and people set down is a way of laying walkers the counts support, not an established
> cause.

### The six mends

1. **Walking's `fit.walk.how` says what is so** (`model.centre_words`, `fit_councils`). Where the counts are (the council
   with most of the fit's sites and how many others), what they find there, what is assumed elsewhere (one walk a person
   present), and the whole of the model's walking against the survey's as one figure; then the record's terms again
   (`model.TERMS`: what "within two", "under", the baseline and the rank are measured against), so that `movement.json`
   says what its figures mean. Where the written form leaves the walks about a centre out, `how` is the terms alone.
2. **Shops under one roof are one place** (`modellib/malls.py`, `assign.run`'s `indoor`). OpenStreetMap's enclosed
   shopping centres (shop=mall, closed ways and multipolygons, read from the city's extract), outlines that touch or
   overlap merged into one centre (a centre mapped as its site and its building, or in parts): Melbourne 271 outlines,
   243 centres over 961 cells (Chadstone 26, Eastland 10); Sydney 291 and 268 over 532. A 100 m cell takes the centre its
   middle lies in. The walks between two places of one centre count in what each sends and draws as any other (the
   balance is unchanged) and are made inside it: they are taken off before laying and reported (`info['indoor']`). This
   applies to the walks about a centre (both parts), the walks between shops and lunch.
   **What lets a walker onto a service road in a tunnel is the network's** (N's): `tools/bake/paths.py` lines 658 to 659,
   `walkable = c >= 2 and foot not in NO`, so a service road (class 6) carrying no sidewalk tag is walked on its
   carriageway. Eastland's ramp is OpenStreetMap way 46634104 (highway=service, tunnel=yes, layer −1, no foot or access
   tag) and Westfield Doncaster's way 1338145996 (service, tunnel, oneway): both pass the rule. For the orchestrator to ask
   N; the model lays what the network allows.
3. **The paths' record is by the link** (`fit.sets`, `fit.on_paths`). A walking count is apart, tested with the paths
   and never in the fit, when half or more of its links are paths walked for their own sake (`fit.ON_PATHS`), whatever
   its name; the rule by name is gone. The paths' source says its record in a visitor's sentence (`model.paths_words`):
   how many of the places counted there it came within half and twice, and which way it leans where its median is out
   of that range.
4. **A promenade is a path by its kind as well as its name** (`leisure.NAMED_KINDS`, rule `leisure-2`): the named way
   must be highway=pedestrian, footway, cycleway, path, steps or track; Beach Road, an estate's Saltwater Promenade or
   Boardwalk Boulevard, Port Botany's Foreshore Road and Thames Promenade's ramp are streets. Melbourne's promenade
   links fall from 224.6 km to 28.6, Sydney's from 97 to 28.7. **A street's footpath lying wholly in a park** (its middle
   and both ends inside one, as Centennial Park's drives) is the park's: Melbourne's park paths rise from 4,603 km to
   5,103, Sydney's from 3,210 to 3,394.
5. **The visitors** (`tools/movement/visitors.py`, `shared/movement/<city>/visitors.json` rebuilt):
   - Wikidata's count is the statement of the latest year the place was open (`visitors.CLOSED`: 2020 and 2021, when the
     States' public health orders closed galleries and museums for months), a preferred before a normal one, then an
     undated one, a year of closure's only where the item gives no other. The National Gallery of Victoria takes its
     3,033,134 of 2019 (its preferred 801,699 of 2021 passed over); the Art Gallery of New South Wales's Wikidata figure
     beside the State's is now its 1,289,195 of 2019 (the State's 2,369,750 of 2024-25 stays first).
   - Where the State's row counts a place's ticket holders and Wikidata counts its visitors, the walk takes the visitors
     (`visitors.TICKETED`): the Opera House takes Wikidata's 10,900,000 to the site (dated 2026, citing the House's annual
     reports) over the State's 1,963,925 ticketed performances, tours and Badu Gili, which it keeps as `ticketed`.
   - A shop is not a place visitors go: a place tagged as a shop is left out, and so is an aquarium naming no Wikidata
     item, OpenStreetMap's other aquariums being shops that sell fish (Coburg Aquarium, V and L Aquarium, All Fish 2U,
     B & C, Oceanarium, Trans Aquarium), a second point of Sea Life Melbourne, and Sydney Zoo's aquarium, part of a zoo
     counted as the zoo. The shop rule also leaves out the Queen Victoria Building (shop=mall and tourism=attraction: its
     shops draw as shops), three cellar doors and two galleries that sell (Melbourne 515 places to 508, Sydney 1,444 to
     1,437).
   - Wikidata's visitors a year has its record in both registries (`registry/<city>/culture.json`,
     `wikidata-visitors-per-year`) and in `DATA_LICENSES.md` (`shared/movement/<city>/visitors.json`).
6. **Three tests for three mutations that passed** (each mutation now fails one): a left-out site learning from itself
   and its neighbours (`test_a_site_left_out_learns_from_neither_itself_nor_its_neighbours`), the paths' counts not
   named apart in `fit_mode` (`test_the_fit_names_the_paths_counts_apart`, which runs `fit_mode` itself), and the walks
   laid from homes keeping the walks from work (`test_the_walks_laid_from_homes_leave_out_the_walks_from_work`). With the
   tests of decision 10, the shops under one roof and the closure years: 109 python tests and 108 vitest pass (21 skipped).

### The third bakes again (B10)

The model at 7d745ca on N's third bakes, Melbourne 9a69060edf first, then Sydney c2e598723d, each `--stage all
--parameters` in a fresh `cp -cR` clone of the untouched `bake3-pristine` (`.geo/<city>/movement/bake10-city`).
Melbourne's city is now `v` d8f780057f, Sydney's 42d13f4007.

- **Proved twice.** `write.prove` passed in both cities, and the review's check (`check_write.py`, against
  `bake3-pristine`) passes in full; `validate.ts` passes both `movement.json` files and `parameters.json`.
- **Time and memory.** Melbourne 6 minutes, Sydney 3, from the caches of the round's first runs (11 and 6 minutes);
  peaks 6 GB and 5 GB summed over the process tree (the first runs 11 and 8 GB).
- **The classes.** Melbourne's `movement.json` holds 255 (walking 200, 198 in use; riding 55), Sydney's 186 (162 and 24);
  seven sources each, the last the paths'.
- **The week.** Melbourne's walking: 179 links observed, 70,968 tied, 269,635,998 people a weekday summed over its links
  (last round 366,598,989); Sydney's 247, 78,766 and 329,638,490 (332,123,640). Riding is unchanged to the site.

### The forms, left out with their neighbours

Within ×2 (×3) of the sites left out with their neighbours, the median of model over count, the root mean square of the
misses in logs, and the scales; the written form in bold.

| Form or yardstick | Melbourne, 123 sites | Sydney, 111 sites |
|---|---|---|
| laid: the model as laid, without the walks about a centre | 45 (70), 0.45, 1.69 | 69 (90), 0.69, 1.27 |
| level: the walks between shops at one level, without them | 45 (70), 0.45, 1.68; ×4 | 71 (91), 0.70, 1.26; ×4 |
| centre: the walks about a centre at one scale, the walks between shops folded in | **82 (101), 0.90, 1.4634; 2.61** | **78 (99), 1.16, 1.2088; 1.05** |
| beside: the two, each at its own scale | 82 (101), 0.90, 1.4625; ×4 and 2.55 | 78 (99), 1.16, 1.2079; ×4 and 1.01 |
| the flat guess | 53 (80), 1.01, 1.15 | 44 (60), 0.96, 1.34 |
| the line on distance | 70 (96), 0.91, 0.97 | 55 (72), 1.03, 1.12 |
| the line on distance, by source | 70 (97), 1.00, 0.95 | 55 (72), 1.03, 1.12 |
| the whole model as laid at one level (never written) | 68 (94), 1.08, 1.53 | 73 (99), 0.94, 1.24 |
| held out before fitting, the written form | 9 of 19 (laid 3) | 2 of 8 (laid 3) |

In both cities the two forms with the centre tie within ×2 and ×3, and beside misses by less in logs only in the fourth
decimal, so the simpler, the centre alone, is written. Sydney's written form changes with it: last round beside beat the
centre alone by one site. Both written forms beat the flat guess, the line on distance and the whole model at one level
within ×2; in logs the line on distance misses by less in both, and in Melbourne the flat guess too.

### Where the walks about a centre now reach

| | Melbourne | Sydney |
|---|---|---|
| The written scale where the counts are, walks a person present a weekday | 2.61, the walks between shops folded in (last round 2.71) | 1.05, the walks between shops folded in (last round 1.04, beside them at ×4) |
| Of the walks sent, at the fitted scale; at one | 21%; 79% | 40%; 60% |
| Walks a weekday at the written scales, sent; made indoors | 5.70 million; 0.27 million (last round 11.55 million sent) | 5.90 million; 0.27 million (6.00 million) |
| Their kilometres a weekday, written | 2,029,365 (3,963,535) | 1,899,055 (1,941,925) |
| Over the survey's walking kilometres | 80% (156%) | 44% (45%) |
| Walking's kilometres over the survey's, after the correction | ×2.03 (×2.78) | ×1.60 (×1.61) |
| By council, within 20% after the correction | 4 of 31, ×0.96 to ×5.57, median ×1.52 (1, ×1.14 to ×5.78, median ×2.27) | 14 of 33, ×0.68 to ×3.34, median ×1.25 (12, ×0.69 to ×3.47, median ×1.27) |
| Estimated links busy at their peak (600 an hour), outside the City of Melbourne or of Sydney | 784 (2,061 as written last round; 367 at a scale of one, the reviewer's) | 2,210 (2,287) |
| The same, inside it | 14 (19) | 0 (0) |
| Estimated carriageway links carrying 3,000 or more a weekday | 75, 1.2 km, 5 in a tunnel (327, 6.8 km, 17) | 244, 6.3 km, 3 in a tunnel (263, 6.8 km, 3) |
| The 30 busiest suburban links of last round's week, median a weekday | 8,617 (14,122); median ratio 0.64 | 17,651 (17,651); median ratio 1.00 |

**The kilometres by council, the highest ten,** against the survey's (after the correction):

| Melbourne | Survey km | Last round | This round | Sydney | Survey km | Last round | This round |
|---|---|---|---|---|---|---|---|
| Melbourne | 222,787 | ×5.78 | ×5.57 | Hawkesbury | 5,389 | ×3.47 | ×3.34 |
| Greater Dandenong | 44,804 | ×5.09 | ×2.90 | Sydney | 562,415 | ×3.12 | ×3.19 |
| Melton | 13,295 | ×3.69 | ×2.33 | Burwood | 47,247 | ×2.03 | ×2.00 |
| Yarra | 152,218 | ×2.88 | ×2.24 | Liverpool | 81,233 | ×1.91 | ×1.87 |
| Hume | 55,828 | ×3.48 | ×2.00 | Parramatta | 193,548 | ×1.77 | ×1.74 |
| Stonnington | 160,312 | ×2.38 | ×1.79 | Blacktown | 202,913 | ×1.63 | ×1.59 |
| Knox | 52,057 | ×3.05 | ×1.71 | North Sydney | 174,097 | ×1.21 | ×1.20 |
| Monash | 108,854 | ×2.57 | ×1.68 | Waverley | 146,443 | ×1.07 | ×1.06 |
| Port Phillip | 153,147 | ×2.10 | ×1.58 | Inner West | 393,265 | ×1.02 | ×1.01 |
| Casey | 115,395 | ×2.05 | ×1.35 | Randwick | 216,069 | ×0.99 | ×0.98 |

**The councils' trips.** The walks about a centre are counted where they start, at the places people are present.

| Within 20% of the survey's trips by residents | Melbourne | Sydney |
|---|---|---|
| The components laid from homes, held | 31 of 31 (×0.91 to ×1.08), as last round | 33 of 33 (×0.90 to ×1.01), as last round |
| With the walks from work, the visitors and the walks between shops at their origins, without the centre | 30 of 31 (×0.94 to ×1.42) | 31 of 33 (×0.95 to ×1.53) |
| With the walks about a centre as well | 0 of 31 (×1.90 to ×10.4; last round ×3.54 to ×16.2) | 0 of 33 (×1.71 to ×10.5; last round ×1.77 to ×11.2) |

**Casey's walking counts and the State's far counters,** never shown to the fit:

| Casey's walking count | Counted | Last round | This round |
|---|---|---|---|
| Berwick Village, Adams Lane South Side | 523 | ×1.92 | ×0.74 |
| Berwick Village, Middle of High Street North (Comm Bank) | 27 | ×26.6 | ×10.4 |
| Berwick Village, Middle section of High Street North (Westpac Bank) | 2,221 | ×1.56 | ×0.69 |
| Berwick Village, West End of Blackburne Square | 627 | ×0.01 | ×0.01 |
| Narre Warren Village, Rebound Ct South Side | 769 | ×0.01 | ×0.01 |

Two of five within ×2 as before, the median from ×1.56 to ×0.69. The State's counters more than 4 km out in Melbourne
(riding, 10 of 27 within ×2, median ×2.23) and the State's old cycle counters in Sydney (riding, 5 of 32, median ×4.71)
are unchanged to the site; Sydney's walking at the old cycle counters is 2 of 7 within ×2 as before, median ×2.56 to
×2.61 (the Falcon Street footbridge ×33.2 to ×20.0).

**The sentence a visitor reads** under "How this is known" for walking (`fit.walk.how`), then the record's terms:

> The model is fitted to walking counted on streets in the City of Melbourne. Where as many people are about as on most
> of those streets, the counts find more people on foot than Victoria's household travel survey records, and the model
> lays 2.6 walks a day about a centre for each person present; it lays fewer where fewer are about, and one, an
> assumption, where fewer are about than on any counted street. Over the whole city the model walks 2.0 times the
> kilometres the survey records.

> The model is fitted to walking counted on streets in the City of Sydney and 2 other councils, where the counts find
> more people on foot than the New South Wales Household Travel Survey records: it lays one walk a day about a centre for
> each person present, as many as the counts bear out where they are made and an assumption elsewhere. Over the whole
> city the model walks 1.6 times the kilometres the survey records.

Sydney's fitted scale rounds to one, so its sentence takes the second form (`model.centre_words`). Its "2 other
councils" is a numeral where the page's prose would spell it; the words are R's and the orchestrator's to settle.

### The streets and the paths apart

Every site never shown to the fit, as before, the written form; the counts on the paths apart, never in the fit.

| Within ×2 (×3) | Sites | Model | Flat guess | Median model/count | Rank |
|---|---|---|---|---|---|
| **Melbourne walking**, left out with their neighbours | 123 | 82 (101) | 53 (80) | 0.904 | 0.718 |
| a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting | 14 | 7 (9) | 0 (0) | 0.638 | 0.594 |
| far from a centre: Casey, never shown to the fit | 5 | 2 (2) | 0 (1) | 0.686 | 0.2 |
| on the paths (half or more of its links), tested apart | 27 | 6 (11) | 7 (12) | 0.3 | 0.8 |
| every site not shown, but those tested apart | 142 | 91 (112) | 53 (81) | | 0.788 |
| **Melbourne riding**, left out with their neighbours (6 matched to no link) | 56 | 24 (31) | 33 (41) | 0.732 | 0.552 |
| Super Tuesday 2017: a check, never shown to the fit | 46 | 34 (36) | 29 (34) | 0.692 | 0.675 |
| a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting (6 matched to no link) | 9 | 0 (0) | 1 (1) | 0.0 | 0.733 |
| far from a centre: the State's counters more than 4 km out, never shown to the fit (1 matched to no link) | 28 | 10 (16) | 10 (15) | 2.169 | 0.579 |
| every site not shown, but those tested apart | 139 | 68 (83) | 73 (91) | | 0.557 |
| **Sydney walking**, left out with their neighbours | 111 | 78 (99) | 44 (60) | 1.163 | 0.881 |
| far from a centre: the State's old cycle counters, never shown to the fit | 7 | 2 (4) | 0 (0) | 2.614 | 0.536 |
| one City of Sydney automatic counter, chosen before fitting | 1 | 0 (1) | 1 (1) | 0.42 | None |
| on the paths (half or more of its links), tested apart | 7 | 3 (4) | 2 (4) | 0.397 | 0.464 |
| every site not shown, but those tested apart | 119 | 80 (104) | 45 (61) | | 0.891 |
| **Sydney riding**, left out with their neighbours | 110 | 69 (84) | 60 (86) | 0.946 | 0.76 |
| far from a centre: the State's old cycle counters, never shown to the fit (3 matched to no link) | 35 | 5 (8) | 11 (19) | 4.631 | 0.62 |
| every site not shown, but those tested apart | 145 | 74 (92) | 71 (105) | | 0.597 |

**The paths walked for their own sake, tested apart** by the link (mend 3). Melbourne's written form puts 6 (11) of its
27 within ×2, median 0.30, in logs 2.65; the flat guess 7 (12), the line on distance 9 (11) and 1.48. Sydney's 3 (4) of
7, median 0.40, in logs 2.77; the flat guess 2 (4), the line on distance 4 (4) and 0.98. Not sound in either, by the
rule set before the test. Mend 4 leaves Melbourne's paths at 5,344 km and Sydney's at 3,646 (by rule, a path
answering to more than one: park 5,103 and 3,394, shore 467 and 478, promenade 29 and 29).

| Count | Counted | Model | Ratio | Walks for their own sake | The largest other part |
|---|---|---|---|---|---|
| Southbank Promenade | 28,566 | 5,990 | ×0.21 | 219 | walk.centre 4,292 |
| Southbank Promenade | 24,831 | 6,074 | ×0.245 | 206 | walk.centre 4,388 |
| Princes Bridge | 23,825 | 25,484 | ×1.07 | 174 | walk.rail 13,232 |
| Yarra Promenade East, Path | 19,350 | 4,035 | ×0.209 | 502 | walk.centre 2,075 |
| Flinders Underpass - Walkway | 15,785 | 1,640 | ×0.104 | 352 | walk.centre 1,081 |
| Yarra Promenade West, Path | 13,939 | 8,559 | ×0.614 | 658 | walk.centre 5,331 |
| Hamer Hall Entrance (COM Pole 1584) | 10,246 | 2,194 | ×0.214 | 185 | walk.centre 997 |
| Birrarung Marr - COM - Pole 1109 | 5,026 | 1,655 | ×0.329 | 367 | walk.rail 587 |
| Princes Walk, path | 4,909 | 1,527 | ×0.311 | 285 | walk.rail 585 |
| Harbour Esplanade (West) - Pedestrian path | 4,714 | 7,136 | ×1.51 | 588 | walk.centre 3,892 |
| New Quay | 3,906 | 7,201 | ×1.84 | 564 | walk.centre 5,495 |
| Vic Harbour Promenade, path | 3,237 | 2,547 | ×0.787 | 208 | walk.centre 1,193 |
| Docklands Waterfront City Building Side | 2,748 | 1,870 | ×0.68 | 360 | walk.centre 929 |
| COM Pole 1120 - Towards the City, Near Federation Square Bridge | 2,459 | 736 | ×0.3 | 107 | walk.rail 254 |
| COM Pole 1647 - Sandridge Bridge Signal Box | 2,152 | 828 | ×0.385 | 190 | walk.centre 522 |
| Royal Parade, path, RHS | 1,781 | 509 | ×0.286 | 47 | walk.centre.one 300 |
| Pumping Station No.2, 330 Macaulay Road | 1,515 | 3,167 | ×2.09 | 156 | walk.rail 1,273 |
| Royal Parade, path, LHS | 1,277 | 54 | ×0.042 | 36 | walk.work 12 |
| Edge, Marina, path, Left | 1,000 | 0 | ×0 | 0 | walk.work 0 |
| Boathouse Dr, path | 997 | 6 | ×0.006 | 2 | walk.work 3 |
| Birrarung Marr East - Batman Ave Bridge Entry | 848 | 76 | ×0.09 | 39 | walk.centre 18 |
| Edge, Marina, path, Right | 813 | 0 | ×0 | 0 | walk.work 0 |
| Boathouse Dr, path | 388 | 74 | ×0.191 | 68 | walk.visitors 3 |
| Docklands, path | 292 | 758 | ×2.59 | 142 | walk.centre 256 |
| Royal Park, East | 277 | 0 | ×0.001 | 0 | walk.work 0 |
| Royal Park, path, 3 | 211 | 75 | ×0.357 | 40 | walk.work 24 |
| Birrarung Marr East - Batman Ave Bridge Entry | 72 | 167 | ×2.32 | 77 | walk.centre 50 |

| Count | Counted | Model | Ratio | Walks for their own sake | The largest other part |
|---|---|---|---|---|---|
| Circular Quay, By Oz Jet Boating, Circular Quay East | 36,212 | 26,466 | ×0.731 | 67 | walk.visitors 23,688 |
| Prince Alfred Park, Along main pedestrian path by tennis courts | 4,608 | 4,691 | ×1.02 | 618 | walk.rail 3,108 |
| Hyde Park, Near corner of Park Street and Elizabeth Street | 3,784 | 419 | ×0.111 | 100 | walk.centre 231 |
| Glebe Foreshore Walk, East side, opposite Griffith Place | 3,465 | 709 | ×0.205 | 241 | walk.work 155 |
| Rozelle Bay, Walking path at Jubilee Park | 3,354 | 3 | ×0.001 | 2 | walk.centre.one 1 |
| Sydney Park, Sydney Park | 1,312 | 521 | ×0.397 | 255 | walk.errands 157 |
| Elizabeth Street, West side, between Redfern Street and Phillip Street | 678 | 825 | ×1.22 | 254 | walk.work 149 |

### The walks made indoors

The walks between two places of one shopping centre (mend 2), counted in the balance and made inside it, by component at
scale one:

| | Melbourne: laid; made indoors | Sydney: laid; made indoors |
|---|---|---|
| walk.centre (the fitted part) | 863,030; 23,180 (2.6% of those sent) | 2,198,156; 111,345 (4.8%) |
| walk.centre.one | 3,183,867; 206,884 (6.1%) | 3,323,270; 154,330 (4.4%) |
| walk.amenity (the walks between shops) | 48,910; 4,540 (8.5%) | 49,675; 3,822 (7.1%) |
| walk.lunch | 144,461; 6,823 (4.5%) | 222,222; 7,194 (3.1%) |

### Eastland, Westfield Doncaster, the Austin Hospital and Aird Street

- **Eastland's ramp** (OpenStreetMap way 46634104, a service road in a tunnel, at −37.81281, 145.23011) carried 14,838 a
  weekday last round and now 7,795: the walks between Eastland's own places are made indoors, and what is left is the
  walks to and from its stops and the walks about a centre from cells outside its outline, which the network lets onto
  the ramp (decision 11). **Westfield Doncaster's** (way 1338145996, at −37.78535, 145.12501) falls from 11,584 to 2,895.
  Melbourne's estimated carriageway links in a tunnel carrying 3,000 or more fall from 17 to 5.
- **The Austin Hospital's footpath** (link 1231981940) carries 6,086 (last round 9,044); the cells' parts at the written
  scale are walk.centre.one 1,709, walk.centre 879 (last round 5,562 in all), walk.lunch 326 and walk.work 140. The
  busiest walking link within 600 m carries the same 6,086.
- **Aird Street at Parramatta station** (link 577457615) carries 36,178 (last round 38,014), walk.centre 9,457 of it at
  the written scale (11,117).

### The busiest links

People on an average weekday, both ways, as the page shows them; the place is the nearest count site or stop the report
knows, and the ten are at least 150 m apart. Riding's are as last round.

| | Melbourne, walking | Sydney, walking |
|---|---|---|
| 1 | Flinders La-Swanston St (West) (37 m) [footpath], 46,340 | the Opera House's forecourt, the report naming nothing near it [path], 88,204 |
| 2 | QV2 Apartments, 300 Swanston Street (29 m) [footpath], 46,340 | near Central Station, Eddy Ave, Stand A, HAYMARKET (58 m) [path], 79,888 |
| 3 | 368 Elizabeth Street (7 m) [footpath], 44,101 | George Street, Between Park Street and Bathurst Street (21 m) [footpath], 65,535 |
| 4 | Chinatown-Swanston St (North) (47 m) [footpath], 38,014 | Market Street, Between York Street and George Street (43 m) [footpath], 62,369 |
| 5 | Spencer St-Collins St (North) (22 m) [footpath], 36,178 | Pitt Street Mall, Between King Street and Market Street (95 m) [mall], 53,760 |
| 6 | near City Rd/Southbank Bvd (46 m) [crossing], 36,178 | George Street, Between Martin Place and Hunter Street (38 m) [path], 51,164 |
| 7 | Town Hall (West) (11 m) [footpath], 36,178 | George Street, Between Central Street and Liverpool Street (36 m) [mall], 51,164 |
| 8 | Flinders Ln -Degraves St (South) (55 m) [path], 36,178 | Railway Square, Between Quay Street and Harris Street (117 m) [path], 46,340 |
| 9 | Melbourne Central-Elizabeth St (East) (48 m) [footpath], 34,430 | near Parramatta Station, Stand B3, PARRAMATTA (24 m) [steps], 44,101 |
| 10 | Lonsdale St - Elizabeth St (North) (88 m) [footpath], 32,767 | Park Street, Between Pitt Street and Castlereagh Street (50 m) [crossing], 41,971 |

Sydney's first (link 0_1:689862906, −33.85773, 151.21519) is the forecourt below the Opera House's steps. Its 10,900,000
visitors a year (mend 5; last round the State's 1,963,925 ticket holders) send 59,726 walks a day from the House's
point, and they meet there.

### Beside the places visitors go, apart from the rest

The counts within 400 m of a place whose visitors are counted, or of the orchestrator's named places, against last
round's bake (`beside.py`, its rule as before):

| Within ×2 | Melbourne, beside (32) | Melbourne, the rest | Sydney, beside (12) | Sydney, the rest (104) |
|---|---|---|---|---|
| Last round | 15, median 0.68 | 72 of 115, median 0.87 | 6, median 1.49 | 77, median 1.15 |
| This round | 15, median 0.75 | 73 of 113, median 0.86 | 7, median 1.55 | 74, median 1.14 |

The visitors' mends move three counts. Circular Quay East comes from ×0.21 to ×0.73, its visitors' walks from 4,734 to
23,688 (the Opera House). The National Gallery of Victoria's 3,033,134 of 2019 lays more on St Kilda Road's path (×1.38
to ×1.65, its visitors' walks 1,546 to 5,621) and on the Flinders Street crossing counted as "RHS" (×4.25 to ×8.02, 113 to
5,658). Hyde Park's count at Park and Elizabeth Streets falls from ×0.48 to ×0.11: the 1,425 visitors' walks a day that
crossed the park on its link now cross 190 m away (link 1573227306, from 53 to 1,445): a route moved.

### Melbourne's fit carried to Sydney, and the Harbour Bridge

**Melbourne's fit carried to Sydney** (its written form, the centre at 2.61) puts Sydney's walking within ×2 at 71 of 133,
median 1.58 (last round 63, median 1.75). Riding as before.

**The Harbour Bridge**: the walkway 6,330 an average day against the State's 3,562 (×1.78), the model alone 777 (×0.22);
the cycleway 4,076 against 1,464 (×2.78), the model alone ×2.92, as last round.

### The finding

Decision 10 does in Melbourne what it was for. The walks about a centre's kilometres halve, from 156% of VISTA's walking
kilometres to 80%, and walking as a whole comes from ×2.78 the survey's to ×2.03. The councils where people work and
few counts stand come down: Greater Dandenong from ×5.09 to ×2.90, Hume from ×3.48 to ×2.00, Knox from ×3.05 to ×1.71.
The estimated links outside the City of Melbourne called busy fall from 2,061 to 784, between last round's figure and
the reviewer's 367 at a scale of one, and the 30 busiest suburban links of last round's week from a median 14,122 a
weekday to 8,617. The streets' record holds: 82 of 123 within ×2 left out with their neighbours. In Sydney, whose fitted
scale is near one, it changes little.

What stays high is where the counts are. The City of Melbourne's walking kilometres stand at ×5.57 VISTA's and the City
of Sydney's at ×3.19 the HTS's: the counts there find the walkers the surveys of residents miss, and the fit lays them.
Casey's five counts, never shown, now fall under (median ×0.69, two within ×2 as before); two of them, in a lane and a
square, the model all but misses (×0.01). In logs the misses stay larger than the line on distance's in both cities,
and in Melbourne larger than the flat guess's (1.46 against 1.15). The paths tested apart are not sound. The counts
cannot tell the walks about a centre from more walking near shops (above): what decision 10 bounds is how far a fitted
level is carried, not what the walkers are.

## The walks about a centre (decision 9)

The orchestrator's decision 9: one component, the walks about a centre, laid between the places of a centre and held at
both ends, fitted to the counts by one scale and chosen by the same rule as before against the model without it; lunch
held to the surveys as it is; the visitors left as they are; then both third bakes again and walking handed over. All is
done (dc75b12, 6615874, 261ccbc, 9f40042). Nothing else was tuned, and the sites never shown stay never shown.

### What it is

A street count is the truth about its street; a household survey records the walking of the people it asks, and misses
in kind the walks about a centre between one thing and the next (shop to shop, office to food, stop or car park to
door), the walks of people who live outside its area, and short trips left out of a diary. The fit of the earlier rounds
laid these walkers under lunch's name and at lunch's places; they now have a name of their own, `walk.centre`, and are
laid where they are.

**The form, in two sentences.** Each 100 m cell sends one walk a day, at scale one, for each person present there on a
weekday (its jobs, the people its stops set down, and the visits its shops and places to eat take), and draws walks by its
size as a place to go, in the same visits (a place to eat by its seats where the City of Melbourne counts them, a place
visitors go by its visitors a year over 365). The walks between two cells within 800 m follow what one sends times what
the other draws times exp(−2 d/km), balanced so that each cell sends at most what it holds and draws at most its share
of all the walks, the walks beyond a draw's share left unmade; one scale, fitted to the counts by the left-out rule, sets
how many there are.

- **The visits a shop or a place to eat takes** (`Inputs.shop_visits`, `parameters.json` `model.shopVisits`): the survey's
  trips to shop a person a weekday times the box's residents, over the box's shops and places to eat (Overture).
  Melbourne: VISTA's trips to buy something by every mode (`totals.json` `shopping`, new: 6,676 trips in the sample,
  0.3686 a person), 29.7 a place a weekday (4,308,731 residents in the box, 53,458 shops and places to eat). Sydney: the Household Travel Survey 2024/25's journeys to shop by every mode in
  Greater Sydney, 0.5619 a person, 50.3 a place a weekday (4,785,147 residents, 53,506 places).
- **A place to eat by its seats** (`Inputs.eat_places`): in the City of Melbourne its cafes' and restaurants' seats and
  its bars' patrons (CLUE 2024, CC BY 4.0, already in the trip ends), over the seats a place to eat has there,
  94.2 a place; one each elsewhere, and everywhere in Sydney, whose registry holds no seats.
- **Balanced** (`loads.balance`): one pass of the network search gives the decay between every origin and every
  destination in reach (`assign.run(..., matrix=True)`, on the very costs the laying run perturbs, so that what is
  balanced is what is laid). A factor on each destination, at first one, is lowered in turn wherever it draws more than
  its share, until none draws more by 1% or its factor reaches the floor (500 rounds at most); a factor is never raised,
  so a place whose neighbours send less than its share keeps what they send; a draw still above its share is held to it,
  and the walks beyond are unmade. The run then lays each cell's walks as balanced.
- **Equality at both ends, tried first and set aside** (dc75b12 → 261ccbc). Furness's method raises a draw below its share
  as well as lowering one above it. On Sydney's centre it ran 60 rounds without settling: 36% of the factors reached the
  ceiling of a million and 10% the floor, where a place's neighbours within 800 m send less than its share and nothing
  raising it can bring more. Held to at most their share, the draws come down to it from above: on Sydney the walks sent
  are the same within 0.1% (5,790,405 against 5,789,816 of 6,907,937), their mean length 399 m against 410 m, and the
  walks drawn within 2 km of the busiest cell the same within 0.3%. All 500 rounds run in both cities, the draws still
  above their share being those whose walkers reach nothing else (13% of Sydney's factors and 17% of Melbourne's end at
  the floor); on Sydney the walks sent change by 0.03% between the 200th round and the 500th. The change was chosen on
  how the balancing settles, before any count was compared with it; Sydney's trial with Furness's method is given beside the
  bake below (Melbourne's was stopped before its fit).
- **The reach** is the walks between shops' (Sevtsuk et al. 2021): 800 m, 2 a km. Its hours are the shops' (`retail`),
  its weekend at a weekday's level, as the walks between shops'.
- **The forms** (`fit.CENTRE_FORMS`), simplest first: the model as laid without it; the walks between shops at one level
  without it (last round's written form); the walks about a centre at one scale, the walks between shops folded into it;
  the two beside each other, each at its own scale. Lunch stays held to the survey. The rule is as before: a form is
  written if it beats every simpler one at the sites left out with their neighbours, more within two and a smaller root
  mean square of the misses in logs. Its scale lies between a quarter and four walks a person present.
- **Its choices** are in `parameters.json`: `centreWalks` (one walk a person present at scale one), `centreDraw` (a place
  draws by its visits), `centreBalance` (the draws held to at most their share), each assumed and saying so once; `shopVisits` by city, computed.

### The third bakes again (B9)

The model at 9f40042 on N's third bakes, Melbourne 9a69060edf first, then Sydney c2e598723d, each `--stage all
--parameters` in a fresh `cp -cR` clone of the untouched `bake3-pristine` (`.geo/<city>/movement/bake9-city`).
Melbourne's city is now `v` 3676a29e76, Sydney's e3636eff0a.

- **Proved twice.** `write.prove` passed in both cities, and the review's check (`check_write.py`, against
  `bake3-pristine`) passes in full; `validate.ts` passes both `movement.json` files and `parameters.json`.
- **Time and memory.** Melbourne 17 minutes, its peak 31 GB summed over the process tree; Sydney 3 minutes from the
  caches of a first run (11 minutes, 20 GB).
- **The classes.** As last round: Melbourne's `movement.json` holds 255 (walking 200, 199 in use; riding 55), Sydney's
  186 (162 and 24); seven sources each, the last the paths'.
- **The week.** Melbourne's walking: 182 links observed, 70,965 tied, 366,598,989 people a weekday summed over its links
  (last round 175,175,877); Sydney's 247, 78,766 and 332,123,640 (249,217,364). Riding is unchanged to the site.
- **Two clones set aside.** Sydney was first baked before Melbourne (`bake9-first-city`, `v` 4a715779bf); that run
  differs from the written one only in the sentence's words (below) and its `carried` score, which read last round's
  Melbourne fit, and was baked again after Melbourne. `.geo/melbourne/movement/bake9-stopped-city` is a clone whose run
  was stopped before writing, safe to delete.

### The forms, left out with their neighbours

Within ×2 (×3) of the sites left out with their neighbours, the median of model over count, the root mean square of the
misses in logs, and the scales; the written form in bold.

| Form or yardstick | Melbourne, 134 sites | Sydney, 112 sites |
|---|---|---|
| laid: the model as laid, without the walks about a centre | 47 (70), 0.43, 1.84 | 71 (91), 0.70, 1.27 |
| level: the walks between shops at one level, without them (last round's) | 48 (70), 0.44, 1.83; ×4 | 73 (92), 0.71, 1.26; ×4 |
| centre: the walks about a centre at one scale, the walks between shops folded in | **80 (104), 0.85, 1.613; 2.71** | 81 (100), 1.18, 1.208; 1.07 |
| beside: the two, each at its own scale | 80 (104), 0.86, 1.613; ×4 and 2.66 | **82 (100), 1.18, 1.207; ×4 and 1.04** |
| the flat guess | 52 (84), 1.02, 1.16 | 44 (60), 0.94, 1.34 |
| the line on distance | 73 (99), 0.94, 0.96 | 53 (71), 1.02, 1.12 |
| the line on distance, by source | 76 (100), 0.97, 0.93 | 52 (71), 1.02, 1.13 |
| the whole model as laid at one level (never written) | 72 (96), 1.09, 1.63 | 75 (98), 0.94, 1.24 |
| held out before fitting, the written form | 10 of 19 (laid 3) | 2 of 8 (laid 2) |
| Sydney's trial, equality at both ends: centre; beside | | 79 (98), 1.18, 1.214, 0.99; 79 (98), 1.212, ×4 and 0.96 |

In Melbourne the two forms with the centre tie within ×2 and beside misses by less in logs only in the fourth decimal, so
the simpler, the centre alone, is written. In Sydney beside beats the centre alone by one site and in logs, so it is
written, the walks between shops again at the bound of four. In Sydney's trial (equality at both ends) the two tied at 79
and the centre alone would have been written. Both written forms beat the flat guess and the line on distance within ×2
and ×3 in both cities; in logs the line on distance misses by less in both, and in Melbourne the flat guess too.

### What the walks about a centre add

| | Melbourne | Sydney |
|---|---|---|
| The written scale, walks a person present a weekday | 2.71, the walks between shops folded in | 1.04, beside the walks between shops at ×4 |
| People present a weekday in the box (jobs, people set down, shop visits) | 5,147,181 | 6,907,937 |
| Walks sent at scale one | 4,264,526 (83%) | 5,790,405 (84%) |
| Beyond the draws' share, unmade | 768,017 | 1,007,962 |
| With nothing within 800 m | 114,638 | 109,570 |
| Draws within 5% of their share; below half of it | 59%; 12% | 53%; 15% |
| Walks a weekday at the written scale | 11.55 million | 6.00 million |
| Mean length; median | 415 m; 412 m | 399 m; 390 m |
| Their kilometres a weekday, written | 3,963,535 | 1,941,925 |
| Over the survey's walking kilometres | 156% (VISTA, 2,541,178) | 45% (the HTS, 4,332,664) |
| Walking's kilometres over the survey's, before the correction; after | ×2.78; ×2.78 (last round ×1.24; ×1.36) | ×1.59; ×1.61 (last round ×1.14; ×1.22) |
| By council, within 20% after the correction | 1 of 31, ×1.14 to ×5.78, median ×2.27 (last round 24, median ×1.07) | 12 of 33, ×0.69 to ×3.47, median ×1.27 (last round 17, median ×0.97) |

Melbourne's highest councils are the City of Melbourne (×5.78), Greater Dandenong (×5.09), Melton (×3.69), Hume (×3.48)
and Knox (×3.05); Sydney's Hawkesbury (×3.47), the City of Sydney (×3.12), Burwood (×2.03), Strathfield (×1.93),
Liverpool (×1.91) and Parramatta (×1.77).

**The councils' trips.** The walks about a centre are counted where they start, at the places people are present.

| Within 20% of the survey's trips by residents | Melbourne | Sydney |
|---|---|---|
| The components laid from homes, held | 31 of 31 (×0.91 to ×1.08), as last round | 33 of 33 (×0.90 to ×1.01), as last round |
| With the walks from work, the visitors and the walks between shops at their origins, without the centre | 30 of 31 (×0.94 to ×1.35; last round 26, with the walks between shops at ×4) | 31 of 33 (×0.98 to ×1.99), as last round |
| With the walks about a centre as well | 0 of 31 (×3.54 to ×16.2) | 0 of 33 (×1.77 to ×11.2) |

**The sentence a visitor reads** under "How this is known" for walking (`fit.walk.how`):

> In Melbourne's centres the model lays more walking than Victoria's household travel survey records, adding 156% to the
> city's walking by the survey's measure, because the street counts find more people on foot there.

> In Sydney's centres the model lays more walking than the New South Wales Household Travel Survey records, adding 45% to
> the city's walking by the survey's measure, because the street counts find more people on foot there.

The figure is the walks about a centre's kilometres at their written scale over the survey's. A first wording said "45%
more across the city", which reads as the whole model's walking against the survey's; that stands at ×1.61 in Sydney.
It was reworded (9f40042) before the bakes written here.

### The streets and the paths apart

Every site never shown to the fit, as before, the written form; the counts named for a park, a foreshore or a promenade
apart, never in the fit.

| Within ×2 (×3) | Sites | Model | Flat guess | Median model/count | Rank |
|---|---|---|---|---|---|
| **Melbourne walking**, left out with their neighbours | 134 | 80 (104) | 52 (84) | 0.854 | 0.723 |
| a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting | 14 | 8 (9) | 0 (1) | 0.71 | 0.594 |
| far from a centre: Casey, never shown to the fit | 5 | 2 (2) | 0 (1) | 1.557 | 0.2 |
| named for a park, a foreshore or a promenade, tested apart | 16 | 7 (9) | 6 (8) | 0.507 | 0.682 |
| every site not shown, but those tested apart | 153 | 90 (115) | 52 (86) | | 0.779 |
| **Melbourne riding**, left out with their neighbours (6 matched to no link) | 56 | 24 (31) | 33 (41) | 0.732 | 0.552 |
| Super Tuesday 2017: a check, never shown to the fit | 46 | 34 (36) | 29 (34) | 0.692 | 0.675 |
| a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting (6 matched to no link) | 9 | 0 (0) | 1 (1) | 0.0 | 0.733 |
| far from a centre: the State's counters more than 4 km out, never shown to the fit (1 matched to no link) | 28 | 10 (16) | 10 (15) | 2.169 | 0.579 |
| every site not shown, but those tested apart | 139 | 68 (83) | 73 (91) | | 0.557 |
| **Sydney walking**, left out with their neighbours | 112 | 82 (100) | 44 (60) | 1.179 | 0.879 |
| far from a centre: the State's old cycle counters, never shown to the fit | 7 | 2 (4) | 0 (0) | 2.564 | 0.5 |
| one City of Sydney automatic counter, chosen before fitting | 1 | 0 (1) | 1 (1) | 0.417 | None |
| named for a park, a foreshore or a promenade, tested apart | 6 | 1 (3) | 3 (4) | 0.289 | 0.943 |
| every site not shown, but those tested apart | 120 | 84 (105) | 45 (61) | | 0.889 |
| **Sydney riding**, left out with their neighbours | 110 | 69 (84) | 60 (86) | 0.946 | 0.76 |
| far from a centre: the State's old cycle counters, never shown to the fit (3 matched to no link) | 35 | 5 (8) | 11 (19) | 4.631 | 0.62 |
| every site not shown, but those tested apart | 145 | 74 (92) | 71 (105) | | 0.597 |

**The paths walked for their own sake, tested apart.** Melbourne's written form puts 7 (9) of its 16 within ×2 (last
round 5 (8)), median 0.51, the flat guess 6 (8), the line on distance 7 (7) and in logs 1.72 against the written 2.28;
Sydney's 1 (3) of 6, median 0.29, the flat guess 3 (4), the line on distance 4 (4). Not sound in either, by the rule set
before the test. The walks about a centre now carry most of Melbourne's promenades:

| Count | Counted | Model | Ratio | Walks for their own sake | The largest other part |
|---|---|---|---|---|---|
| Southbank Promenade | 28,566 | 5,987 | ×0.21 | 275 | walk.centre 4,418 |
| Southbank Promenade | 24,831 | 5,580 | ×0.225 | 277 | walk.centre 3,984 |
| Yarra Promenade East, Path | 19,350 | 4,405 | ×0.228 | 510 | walk.centre 2,987 |
| Yarra Promenade West, Path | 13,939 | 8,548 | ×0.613 | 649 | walk.centre 5,585 |
| Mounted on Toilet - Spencer Street, Batman Park | 7,307 | 10,838 | ×1.48 | 274 | walk.centre 4,724 |
| St Kilda Rd-Alexandra Gardens | 7,063 | 8,200 | ×1.16 | 516 | walk.centre 4,764 |
| Birrarung Marr - COM - Pole 1109 | 5,026 | 1,484 | ×0.295 | 388 | walk.rail 587 |
| Harbour Esplanade (West) - Pedestrian path | 4,714 | 7,382 | ×1.57 | 568 | walk.centre 4,223 |
| New Quay | 3,906 | 7,598 | ×1.95 | 577 | walk.centre 5,953 |
| Vic Harbour Promenade, path | 3,237 | 2,646 | ×0.817 | 220 | walk.centre 1,300 |
| COM Pole 2837 - Boyd Park | 2,112 | 1 | ×0 | 1 | walk.work 0 |
| Birrarung Marr East - Batman Ave Bridge Entry | 848 | 66 | ×0.078 | 25 | walk.centre 24 |
| Royal Park, East | 277 | 4 | ×0.014 | 4 | walk.work 0 |
| Royal Park, path, 3 | 211 | 89 | ×0.42 | 53 | walk.work 24 |
| COM Pole 1671 - Enterprize Park, Queens Bridge | 172 | 187 | ×1.09 | 42 | walk.rail 54 |
| Birrarung Marr East - Batman Ave Bridge Entry | 72 | 189 | ×2.62 | 100 | walk.centre 49 |

| Count | Counted | Model | Ratio | Walks for their own sake | The largest other part |
|---|---|---|---|---|---|
| Circular Quay, By Oz Jet Boating, Circular Quay East | 36,212 | 7,463 | ×0.206 | 60 | walk.visitors 4,734 |
| Prince Alfred Park, Along main pedestrian path by tennis courts | 4,608 | 4,696 | ×1.02 | 622 | walk.rail 3,108 |
| Hyde Park, Near corner of Park Street and Elizabeth Street | 3,784 | 1,824 | ×0.482 | 98 | walk.visitors 1,404 |
| Glebe Foreshore Walk, East side, opposite Griffith Place | 3,465 | 699 | ×0.202 | 229 | walk.work 155 |
| Rozelle Bay, Walking path at Jubilee Park | 3,354 | 4 | ×0.001 | 3 | walk.centre 1 |
| Sydney Park, Sydney Park | 1,312 | 530 | ×0.404 | 262 | walk.errands 157 |

### The Austin Hospital's footpath and Aird Street

**The Austin Hospital's footpath** (link 1231981940, beside Studley Road on the hospital's campus) carried 19,007 a
weekday two rounds ago, walk.lunch 16,100 of it; last round the busiest link within 600 m carried 4,521. It now carries
9,044: walk.centre 5,562, walk.rail 2,582, walk.bus 328, walk.lunch 326. The hospital's 5,216 jobs and the people
Heidelberg station sets down are people present there, and their walks about a centre go to the shops and food within
800 m, each draw held to its share. The busiest links within 600 m carry the same
9,044 (the week's classes round them alike), walk.centre 5,562 to 7,545 of it.

**Aird Street at Parramatta station** (link 577457615, the footpath between the bus interchange and Westfield's door)
carried 51,164 two rounds ago, lunch 23,949 of it, and 26,880 last round. It now carries 38,014: walk.rail 14,435,
walk.centre 11,117, walk.bus 9,991, walk.tram 1,171.

### The busiest links

People on an average weekday, both ways, as the page shows them; the place is the nearest count site or stop the report
knows, and the ten are at least 150 m apart:

| | Melbourne, walking | Sydney, walking |
|---|---|---|
| 1 | Swanston St, path, 2 count lines (LHS, RHS) (3 m) [footpath], 46,340 | near Pitt St at Barlow St, HAYMARKET (73 m) [path], 79,888 |
| 2 | QV2 Apartments, 300 Swanston Street (29 m) [footpath], 46,340 | George Street, Between Park Street and Bathurst Street (21 m) [footpath], 65,535 |
| 3 | 368 Elizabeth Street (11 m) [crossing], 44,101 | Market Street, Between York Street and George Street (43 m) [footpath], 62,369 |
| 4 | Chinatown-Swanston St (North) (47 m) [footpath], 38,014 | Pitt Street Mall, Between King Street and Market Street (95 m) [mall], 53,760 |
| 5 | Spencer St-Collins St (North) (22 m) [footpath], 36,178 | George Street, Between Central Street and Liverpool Street (36 m) [mall], 51,164 |
| 6 | Flinders Ln -Degraves St (South) (55 m) [path], 36,178 | George Street, Between Martin Place and Hunter Street (38 m) [path], 51,164 |
| 7 | Melbourne Central-Elizabeth St (East) (48 m) [footpath], 34,430 | Railway Square, Between Quay Street and Harris Street (117 m) [path], 46,340 |
| 8 | Lonsdale St - Elizabeth St (North) (88 m) [footpath], 32,767 | near Parramatta Station, Stand B3, PARRAMATTA (24 m) [steps], 44,101 |
| 9 | Southern Cross Station (168 m) [steps], 31,184 | George Street, Between Martin Place and King Street (45 m) [footpath], 44,101 |
| 10 | near Richmond Station (91 m) [path], 29,678 | near Bondi Junction Station, Stand A, BONDI JUNCTION (7 m) [footpath], 41,971 |

| | Melbourne, riding | Sydney, riding |
|---|---|---|
| 1 | near Gadd St/St Georges Rd (stop 31) (63 m) [shared], 6,719 | Intersection of Murray Street, Union Street, Pyrmont Bridge and Darling Drive (7 m) [crossing], 7,060 |
| 2 | near St Kilda Rd/Fitzroy St (stop 131) (40 m) [shared], 6,719 | Intersection of Oxford Street, Bourke Street and Flinders Street (39 m) [shared], 5,792 |
| 3 | near Normanby Ave/St Georges Rd (stop 32) (164 m) [shared], 6,719 | Intersection of Anzac Parade, Cleveland Street and Lang Road (30 m) [crossing], 5,792 |
| 4 | near St Georges Rd/Normanby Ave (7 m) [shared], 6,395 | Intersection of Oxford Street, Bourke Street and Flinders Street (133 m) [crossing], 5,792 |
| 5 | near St Kilda Junction/St Kilda Rd (stop 30) (85 m) [cycleway], 6,395 | near Oxford St at Riley St, DARLINGHURST (43 m) [cycleway], 5,512 |
| 6 | near Union St/St Kilda Rd (stop 29) (28 m) [cycleway], 6,395 | Intersection of Murray Street, Union Street, Pyrmont Bridge and Darling Drive (158 m) [crossing], 5,512 |
| 7 | near Hutton St/St Georges Rd (stop 33) (16 m) [shared], 6,086 | near Taylor Square, Flinders St, Stand B, DARLINGHURST (130 m) [shared], 5,246 |
| 8 | near Park St/St Georges Rd (stop 23) (88 m) [shared], 6,086 | near Murray St opp Pyrmont Bay Light Rail, SYDNEY (250 m) [mall], 4,992 |
| 9 | near High St/St Kilda Rd (stop 27) (155 m) [cycleway], 6,086 | Intersection of Liverpool Street, College Street, Wentworth Avenue and Oxford Street (98 m) [cycleway], 4,751 |
| 10 | near Gladstone Ave/St Georges Rd (stop 30) (10 m) [shared], 6,086 | Intersection of Crown Street and Fitzroy Street (181 m) [crossing], 4,521 |

### Beside the places visitors go, apart from the rest

The counts within 400 m of a place whose visitors are counted, or of the orchestrator's named places, against last
round's bake (`beside.py`, its rule set before last round's bake was read):

| Within ×2 | Melbourne, beside (32) | Melbourne, the rest (115) | Sydney, beside (12) | Sydney, the rest (104) |
|---|---|---|---|---|
| Last round | 13, median 0.46 | 40, median 0.43 | 9, median 1.13 | 66, median 0.68 |
| This round | 15, median 0.68 | 72, median 0.87 | 6, median 1.49 | 77, median 1.15 |

The visitors' walks are as last round; what changed beside them is the walks about a centre. Sydney's counts beside the
visitors' places now stand over the count (Elizabeth Street at Park Street ×2.25, William Street ×2.49 and ×2.17), and
Martin Place, its busiest count at 62,960, stays under (×0.47).

### Melbourne's fit carried to Sydney, and the Harbour Bridge

**Melbourne's fit carried to Sydney** (its written form, the centre at 2.71) puts Sydney's walking within ×2 at 63 of
133, median 1.75 (last round 81, median 0.72): Melbourne's scale is more than twice Sydney's. Riding as before, 68 of
180.

**The Harbour Bridge** as last round: the walkway 6,329 an average day against the State's 3,562 (×1.78), the model alone
779 (×0.22); the cycleway 4,076 against 1,464 (×2.78).

### The finding

The walks about a centre lay the walkers the centres lacked. The streets' record, left out with their neighbours, rises
in both cities past the flat guess and the line on distance within ×2 and ×3: Melbourne's from 48 of 134 to 80, Sydney's
from 73 of 112 to 82, both past the whole model as laid at one level (72 and 75), the yardstick that last round showed
the pattern held. The median of model over count comes to 0.85 in Melbourne and 1.18 in Sydney. The trips laid from homes
stay where they were.

The price is the kilometres, and in Melbourne it is high. The counts want 2.71 walks a person present a weekday there and
1.04 in Sydney. Melbourne's counts are nearly all the City of Melbourne's; the one scale fitted to them is laid wherever
people work, set down from a stop or shop, so the job-heavy outer councils take the central city's rate: Greater
Dandenong's walking kilometres come to ×5.09 VISTA's, Hume's ×3.48, Knox's ×3.05, and the city's walking as a whole to
×2.78. The few walking counts far from a centre, never shown to the fit, are too few to settle it and lean the same
way: Casey's five go from a median ×0.12 of the count to ×1.56. Sydney's scale, near one, takes its walking to ×1.61 the Household Travel Survey's and its median council to ×1.27.
Part of the gap between the scales may be the surveys': a place takes 29.7 shop visits a weekday by VISTA and 50.3 by the
HTS, so Sydney's centres carry more people present at scale one. In logs the misses stay larger than the line on
distance's in both cities, and in Melbourne larger than the flat guess's (1.61 against 1.16): sites the model all but
misses (Boathouse Drive's path ×0.005, the Flinders Street underpass ×0.09, Hamer Hall's entrance ×0.19) and sites it
overshoots (Degraves Street's crossing ×6.9, Swanston Street's steps ×9.9) weigh there.

So the walks about a centre are the level the centres lacked, and one rate a person present is too blunt to carry it
beyond the counted streets. Where it should stop is decision 10 below. Nothing was tuned toward it.

### The six counted places' sources

| Place | Visitors a year | Dataset or page | Licence as the page states it |
|---|---|---|---|
| Art Gallery of New South Wales | 2,369,750 (2024-25) | Data.NSW, "Annual Visitation (DCITHS Cultural Institutions)", Department of Creative Industries, Tourism, Hospitality and Sport, file "Annual Visitation DCITHS Cultural Institutions.xlsx" (https://data.nsw.gov.au/data/dataset/59ca6acc-8b14-4e53-a7d1-a82af31af27f) | "Creative Commons Attribution", linked to the Open Definition's CC BY, no version given |
| Sydney Opera House | 1,963,925 (2024-25) | the same | the same |
| State Library of New South Wales | 1,160,000 (2024-25) | the same | the same |
| Australian Museum | 1,022,034 (2024-25) | the same | the same |
| National Gallery of Victoria | 801,699 (2021) | Wikidata Q1464509, visitors per year (P1174), its latest statement, dated 2021, stated in "Art's most popular: Exhibition and museum visitor figures 2021" (Q113437655); 2018's and 2019's statements give 3.2 and 3.0 million (https://www.wikidata.org/wiki/Q1464509) | CC0, as the page's footer states for its structured data |
| Heide Museum of Modern Art | 70,000 (undated) | Wikidata Q954298, P1174, one statement without a date, imported from English Wikipedia (https://www.wikidata.org/wiki/Q954298) | CC0, the same |

The State's page says the figures are those each institution's annual report gives for its onsite visits at its main
site, each counted by its own method, so they may not compare one with another. `visitors.json` now names the dataset
and states its licence as the page does (it said CC BY 4.0, a version the page does not give). Two of Wikidata's are weak:
the National Gallery's latest figure is 2021's, a year of Melbourne's lockdowns, and Heide's carries no date and
cites only Wikipedia.

## Walking's last round before decision 9: the paths' source, the visitors' counts, lunch held to the survey

After the second review the orchestrator asked for one more short walking round on the three matters it left open
(decisions 5, 7 and 8 below): the paths walked for their own sake given a source of their own, the visitors a mass, lunch
held to the survey; and two lesser ones. All are done (a5c44aa, dff08aa, 4766ff0), the third bakes are written again,
and the tables follow as before, the streets and the paths apart. Nothing was tuned after the test.

### The third bakes again (B8)

The model at 4766ff0 on N's third bakes, Melbourne 9a69060edf first, then Sydney c2e598723d, each `--stage all
--parameters` in a fresh `cp -cR` clone of the untouched `bake3-pristine` (`.geo/<city>/movement/bake8-city`).
Melbourne's city is now `v` 7ed0e80152, Sydney's 6574f3a551.

- **Proved twice.** `write.prove` passed in both cities, and the review's check (`check_write.py`, against
  `bake3-pristine`) passes in full; `validate.ts` passes both `movement.json` files and `parameters.json`.
- **Time and memory.** Melbourne 31 minutes, its peak 32 GB summed over the process tree, Sydney 17 minutes and 19 GB:
  lunch, the visitors and the walks for their own sake are laid afresh in both.
- **The classes.** Melbourne's `movement.json` holds 255 of the contract's 256 (254 last round): walking 200 (48 from the clustering, 152
  of counted sites' own; 199 in use), riding 55. Sydney's holds 186, walking 162 and riding 24. Each has seven sources,
  the last the paths'.
- **The week.** Melbourne's walking: 182 links observed, 70,965 tied, 175,175,877 people a weekday summed over its links;
  Sydney's 247, 78,766 and 249,217,364.

### The paths walked for their own sake name a source of their own (decision 5)

The one change to the contract (a5c44aa): a source in `movement.json` may carry a `fit` of its own, `{sites, withinTwo,
withinThree, median, how}`, typed in `shapes.ts` (`SourceFit`) and checked in `validate.ts` (whole numbers of sites,
within two no more than within three, within three no more than the sites, the median a ratio or null, `how` a word);
the samples carry a good one and a bad one, and `tests/movement.test.ts` the three faults the bad one has. R reads it.

The model writes it as the last of `sources` (`Sources.paths`): `model:walks-for-their-own-sake`, kind `model`, named
"walks for their own sake", its `fit` the written form's record at the counts named for a park, a foreshore or a
promenade, never in the fit, with the flat guess's and the line on distance's beside it in `how` and the verdict by
the rule set before the test. Every walking link of those paths that no count ties or observes names it in its last
byte (`link_sources`); its basis stays estimated. A tied or observed path names its count's source as before, and every
other link the model.

As written, Sydney's source records 6 sites, 1 within ×2 and 3 within ×3, the median of model over count 0.26;
Melbourne's 16, 5, 8 and 0.34. It is named by the 64,796 links of Sydney's paths no count reaches (5,352 are tied, 8
observed) and by Melbourne's 109,340 (3,731 tied, 41 observed). The walk for its own sake lays 798,740 trips a weekday
in Sydney's box, 0.98 km on average, and 477,065 in Melbourne's, 1.06 km.

**Why the survey spreads the walk thin.** The survey holds how many walks for recreation each council's residents make
and how long they are, and nothing of where they go. Laid from homes to the nearest paths and on along them, the walks
are spread over every path a city has: Sydney's 3,532 km, Melbourne's 5,029 km. That gives 29 people a weekday on a
metre of Sydney's paths on average and 16 on Melbourne's; were every kilometre the survey's walkers walk for
recreation laid on the paths, it would still give only 204 and 95. The counted paths carry 1,312 to 36,212 a
weekday in Sydney and 72 to 28,566 in Melbourne, most of them thousands. So the walkers on those paths cannot be the
survey's mean spread evenly: many walks are drawn to a few paths, the harbour's edge, the river's and the city's parks,
by visitors, by the city's workers and by residents who travel to them. The survey measures how much
people walk for its own sake; where they do it, which paths draw them, is later work, and it wants counts on many
ordinary paths, parks and foreshores, which the cities do not yet have: the counts named for such places are six in
Sydney and sixteen in Melbourne, nearly all at the busiest few in the centre.

### Visitors from an open count of their visitors (decision 8)

**The places and their counts** (`tools/movement/visitors.py`, `shared/movement/<city>/visitors.json`). The places are
those the trip ends count: OpenStreetMap's attractions, museums, galleries, zoos, aquariums, theme parks and viewpoints
(ODbL), read again from the bake's extract for the Wikidata item each names: Sydney 1,443, 90 of them naming an item;
Melbourne 515, 62. A place's visitors a year are the first of:

1. **an open government count the registry records**: the State's cultural institutions' onsite visits for 2024-25
   (`nsw-cultural-institutions-visitation`, data.nsw.gov.au, CC BY 4.0, attribute NSW Government), at the four with one
   site, placed by the trip ends at OpenStreetMap's place of that name (the Powerhouse and Museums of History have
   several sites, unsplit, and are left out). The registry holds no other open count of visitors: the national parks'
   visitation survey carries a copyright notice only and stays out;
2. **Wikidata's visitors per year** (P1174, CC0) on the place's item: the statement of the latest date, a preferred one
   before a normal one, a deprecated one never. Asked once for every item the places and S's grounds and venues name
   (188 items): it gives a figure for two in each city;
3. **its kind's default**, a guess in `parameters.json` (`model.visitorsByKind`): attraction 10,000 a year, museum 20,000,
   gallery 5,000, viewpoint 2,000, zoo and aquarium 100,000, theme park 200,000. Most of each kind are small, a lookout
   or a gallery that sells pictures.

S's grounds and venues carry Wikidata items and capacities, not counts of visitors; Wikidata gives none of them a
figure, so none is a place visitors go here: a ground's crowd comes on the days of its events.

Each visit is two walks, to the place and away from it (`model.visitorWalks`, assumed), and a weekday takes a year's
365th; the walks go, as before, to the other places, to food nearby and to the paths walked for their own sake, at
VISTA's decay for visitors. walk.visitors stands at its laid level, like the walks to stops: the counts do not scale it.

| Sydney | Visitors a year | From | Walks a weekday |
|---|---|---|---|
| Art Gallery of New South Wales | 2,369,750 (2024-25) | the State | 12,985 |
| Sydney Opera House | 1,963,925 (2024-25) | the State: ticketed performances, tours and Badu Gili, not the forecourt (Wikidata's 10,900,000 counts the site's visitors) | 10,761 |
| State Library of New South Wales | 1,160,000 (2024-25) | the State | 6,356 |
| Australian Museum | 1,022,034 (2024-25) | the State | 5,600 |
| 243 attractions, 100 museums, 127 galleries, 952 viewpoints, 8 zoos, 6 aquariums, 4 theme parks | the defaults | a guess | 50,241 |
| all 1,444 | | | 85,944 |

| Melbourne | Visitors a year | From | Walks a weekday |
|---|---|---|---|
| National Gallery of Victoria | 801,699 (2021, Wikidata's latest: a year of lockdowns) | Wikidata | 4,393 |
| Heide Museum of Modern Art | 70,000 (undated) | Wikidata | 384 |
| 103 attractions, 68 museums, 92 galleries, 239 viewpoints, 5 zoos, 4 aquariums, 2 theme parks | the defaults | a guess | 25,360 |
| all 515 | | | 30,135 |

(The whole extract. The run lays the places inside its box: Sydney's 1,229 places, 85,790 walks a weekday, 0.84 km on
average; Melbourne's 472, 29,807 walks, 0.94 km.) Last round the walks between the places visitors go
were one trip a place, 1,425 a weekday in Sydney and 504 in Melbourne, times the fit's scale.

### Lunch held to the survey (decision 7)

**The walks from work** (`endslib/survey.py`, `from_work`; `totals.json`, `fromWork`). VISTA's walks on a weekday, in
its three latest waves, from the walker's own workplace to anywhere but home or other work (`origpurp2` Own Workplace,
`destpurp1` neither At Home nor Work Related), and back to it from such a place (`destpurp2` Own Workplace, `origpurp1`
neither): lunch, a coffee, an errand in the working day. A chain from work through two places and back counts its first
and last legs.

| VISTA, a weekday | Trips in the sample | A worker | Mean | Median |
|---|---|---|---|---|
| out from work | 343 | 0.0374 | 0.629 km | 0.374 km |
| back to work | 303 | 0.0319 | 0.521 km | 0.355 km |
| both | 646 | **0.0693** | **0.579 km** | 0.365 km |

A worker is one VISTA weights as having any work (6.09 million weighted on a weekday), as its rates by council are ratios
of weighted sums. 54% of the walks start between noon and two (31% at 12, 23% at 13); their hours are walk.lunch's
rhythm. VISTA's weekends hold 14 such walks, under its thirty, so a weekend day takes walk.work's level (VISTA's walks for
work on a weekend, or the stated tenth where they are too few: a tenth). Their purposes, as VISTA gives them: work
(the walk back) 304, social 140, shopping 116, recreation 41, personal business 19, delivery 11, escort 8, other 6,
education 1.

Sydney's survey publishes no unit records, so Sydney takes VISTA's rate times the Household Travel Survey's walks a
person over VISTA's (0.6914 over 0.4602, ×1.502: 0.104 a worker), as the purposes laid from homes take the HTS's rate and
VISTA's shares, and VISTA's mean length times the HTS's mean walk over VISTA's (×0.912: 528 m).

**Laid from jobs, held.** walk.lunch lays the rate times the Census's jobs in each cell (Melbourne's 2.21 million jobs give
153,412 walks a weekday at most, Sydney's 2.23 million 232,289; the run lays those inside its box), to food and shops,
its decay found so that its walks come to the survey's mean (`tripDecay.<city>.walk.lunch`), held: the counts do not scale
it. Last round it was one trip a job times the fitted level (3.25 in Melbourne, 3.45 in Sydney), about fifty times the
survey's rate.

**None laid twice.** The walks from work are inside the walks VISTA gives each purpose, and the purposes laid from homes
took them. They are now left out of those purposes' shares (`purpose_share(..., less_work=True)`), counted as the shares
count trips: walk.errands 0.5072 → 0.4708 of a resident's walks, walk.recreation 0.2343 → 0.2291, walk.school 0.1854 →
0.1842. Walking for work is the Census's and keeps its level. (A first bake took the walks back to work out of the
purpose `work` as well, which took walk.work's weekend level below nought; it was stopped before writing, mended in
4766ff0 and run again.)

### The lesser two

**114 Flinders Street car park crossing** (544 counted against the model's 5,348) is a doorway's count by the rule
(`fit.DOOR`): a count named for a car park's crossing counts the people crossing a car park's entry, not the street's
footpath, and stays out of the fit and the test like a lift's or a forecourt's. The car park's footpath count at the
same place, 5,262, stays in: the model gives it 2,517 (5,059 last round).

### The streets and the paths apart

**The test**, the sites the fit was not shown, each in the band of volume the page will look its link up in, the flat
guess beside, scored the same way; the counts named for a park, a foreshore or a promenade in their own row, never in
the fit:

| Within ×2 (×3) | Sites | Model | Flat guess | Median model/count | Rank |
|---|---|---|---|---|---|
| **Melbourne walking**, left out with their neighbours | 134 | 48 (70) | 52 (84) | 0.44 | 0.70 |
| the Kings Domain and St Kilda Road block, chosen before fitting | 14 | 2 (9) | 0 (1) | 0.36 | 0.61 |
| Casey, far from a centre | 5 | 1 (1) | 0 (1) | 0.12 | 0.20 |
| named for a park, a foreshore or a promenade, tested apart | 16 | 5 (8) | 6 (8) | 0.34 | 0.72 |
| every site not shown but those tested apart | 153 | 51 (80) | 52 (86) | | 0.77 |
| **Melbourne riding**, left out with their neighbours (6 matched to no link) | 56 | 24 (31) | 33 (41) | 0.73 | 0.55 |
| Super Tuesday 2017, a check | 46 | 34 (36) | 29 (34) | 0.69 | 0.68 |
| the Kings Domain and St Kilda Road block (6 matched to no link) | 9 | 0 (0) | 1 (1) | 0 | 0.73 |
| the State's counters more than 4 km out (1 matched to no link) | 28 | 10 (16) | 10 (15) | 2.17 | 0.58 |
| every site not shown | 139 | 68 (83) | 73 (91) | | 0.56 |
| **Sydney walking**, left out with their neighbours | 112 | 73 (92) | 44 (60) | 0.71 | 0.86 |
| the State's old cycle counters (walkers on shared paths) | 7 | 2 (4) | 0 (0) | 2.56 | 0.50 |
| one City of Sydney automatic counter, chosen before fitting | 1 | 0 (1) | 1 (1) | 0.39 | |
| named for a park, a foreshore or a promenade, tested apart | 6 | 1 (3) | 3 (4) | 0.26 | 0.94 |
| every site not shown but those tested apart | 120 | 75 (97) | 45 (61) | | 0.88 |
| **Sydney riding**, left out with their neighbours | 110 | 69 (84) | 60 (86) | 0.95 | 0.76 |
| the State's old cycle counters (3 matched to no link) | 35 | 5 (8) | 11 (19) | 4.63 | 0.62 |
| every site not shown | 145 | 74 (92) | 71 (105) | | 0.60 |

Riding is as last round to the site: nothing of this round touches it.

**The written forms.** With lunch and the visitors held, the walks between shops are the one component the counts may
scale, so the level form and the fit form are one, and both cities' walking is written in the level form with the walks
between shops at four, the bound. Beside it, left out with their neighbours (within ×2 (×3); misses in logs, root mean
square):

| | Melbourne walking, 134 sites | Sydney walking, 112 sites |
|---|---|---|
| the model as laid | 47 (70); 1.84 | 71 (91); 1.27 |
| the level form, written | 48 (70); 1.83 | 73 (92); 1.26 |
| the flat guess | 52 (84); 1.16 | 44 (60); 1.34 |
| the line on distance from the centre | 73 (99); 0.96 | 53 (71); 1.12 |
| the line on distance from each count's source | 76 (100); 0.93 | 52 (71); 1.13 |
| the whole model as laid times one level (never written: it moves the held components off the survey) | 72 (96); 1.63 | 75 (98); 1.24 |

**The paths apart**, the written form against the yardsticks at the counts named for a park, a foreshore or a
promenade (within ×2 (×3); median model/count; misses in logs). Not sound in either city, by the rule set before the
test:

| | Sites | Model as written | Flat guess | Line on distance |
|---|---|---|---|---|
| Sydney | 6 | 1 (3); 0.26; 2.97 | 3 (4); 1.81; 1.08 | 4 (4); 1.15; 0.80 |
| Melbourne | 16 | 5 (8); 0.34; 2.52 | 6 (8); 1.19; 1.95 | 7 (7); 0.81; 1.72 |

| Count, Sydney | Counted | Model | Walks for their own sake | The largest other part |
|---|---|---|---|---|
| Circular Quay East | 36,212 | 5,409 | 60 | walk.visitors 4,734 |
| Prince Alfred Park, by the tennis courts | 4,608 | 4,618 | 622 | walk.rail 3,108 |
| Hyde Park, Park and Elizabeth Streets | 3,784 | 1,590 | 98 | walk.visitors 1,404 |
| Glebe Foreshore Walk | 3,465 | 659 | 229 | walk.work 155 |
| Rozelle Bay, Jubilee Park | 3,354 | 3 | 3 | |
| Sydney Park | 1,312 | 468 | 262 | walk.errands 157 |

| Count, Melbourne | Counted | Model | Walks for their own sake | The largest other part |
|---|---|---|---|---|
| Southbank Promenade | 28,566 | 1,961 | 275 | walk.rail 976 |
| Southbank Promenade | 24,831 | 1,885 | 277 | walk.rail 974 |
| Yarra Promenade East | 19,350 | 1,471 | 510 | walk.visitors 443 |
| Yarra Promenade West | 13,939 | 3,142 | 649 | walk.visitors 815 |
| Batman Park | 7,307 | 6,154 | 274 | walk.rail 2,842 |
| St Kilda Rd, Alexandra Gardens | 7,063 | 3,533 | 516 | walk.work 1,028 |
| Birrarung Marr (pole 1109) | 5,026 | 1,432 | 388 | walk.rail 587 |
| Harbour Esplanade West | 4,714 | 3,176 | 568 | walk.school 1,266 |
| New Quay | 3,906 | 1,672 | 577 | walk.work 296 |
| Victoria Harbour Promenade | 3,237 | 1,316 | 220 | walk.school 391 |
| Boyd Park (pole 2837) | 2,112 | 1 | 1 | |
| Birrarung Marr East, Batman Avenue bridge entry | 848 | 42 | 25 | walk.rail 8 |
| Royal Park, East | 277 | 4 | 4 | |
| Royal Park, path 3 | 211 | 89 | 53 | walk.work 24 |
| Enterprize Park, Queens Bridge (pole 1671) | 172 | 160 | 42 | walk.rail 54 |
| Birrarung Marr East, Batman Avenue bridge entry | 72 | 141 | 100 | walk.work 28 |

Rozelle Bay, Boyd Park and Royal Park East sit on paths the extract's network barely reaches (3, 1 and 4 people), as
last round.

**By band**, left out with their neighbours (within ×2 of the sites in the band):

| The page's people a day | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| under 300 | 1 of 9 | 4 of 19 | 0 of 2 | 13 of 35 |
| 300 to 1,000 | 7 of 16 | 6 of 13 | 3 of 6 | 29 of 37 |
| 1,000 to 3,000 | 10 of 37 | 12 of 19 | 21 of 38 | 18 of 26 |
| 3,000 to 10,000 | 18 of 48 | 2 of 5 | 21 of 32 | 9 of 12 |
| 10,000 to 30,000 | 11 of 22 | | 21 of 27 | |
| over 30,000 | 1 of 2 | | 7 of 7 | |

Against the literature: Sevtsuk's parameters on central Melbourne came within two at 62% of the counters. Sydney's
walking is at 65%, Melbourne's at 36%.

**What a visitor is shown at a counted site**, its own count withheld (the week corrected by every other count), by the
distance to the nearest other count that corrects the week (sites: model alone → corrected, within ×2):

| Nearest other count | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| under 100 m | 110: 40 → 60 | 29: 18 → 21 | 25: 19 → 20 | 13: 7 → 6 |
| 100 to 250 m | 44: 14 → 25 | 21: 13 → 12 | 53: 32 → 40 | 33: 21 → 21 |
| 250 to 500 m | 8: 2 → 3 | 32: 19 → 21 | 35: 22 → 26 | 52: 33 → 34 |
| 500 to 1,000 m | 1: 0 → 0 | 22: 12 → 13 | 4: 1 → 1 | 11: 8 → 8 |
| 1,000 m and over | 1: 0 → 0 | 20: 7 → 7 | | |
| all | 164: 56 → 88 (median 0.42 → 0.65) | 124: 69 → 74 (0.95 → 0.89) | 117: 74 → 87 (0.68 → 0.88) | 109: 69 → 69 (0.96 → 0.99) |

The correction does more than last round (Melbourne 81 → 100, Sydney 85 → 86): the model alone is further off, and the
counts beside a site carry more of what the page shows.

### Beside the places visitors go, apart from the rest

A walking count is beside a place visitors go if it stands within 400 m of a place with a counted mass (the State's or
Wikidata's), of the Opera House or of Federation Square, or is named for Southbank; the rule was set before this round's
bakes were read. Within ×2, the sites left out and those tested apart, last round's bake against this one:

| | Last round | This round |
|---|---|---|
| Sydney, beside | 9 of 12, median 1.32 | 9 of 12, median 1.13 |
| Sydney, the rest | 76 of 104, median 1.05 | 66 of 104, median 0.68 |
| Melbourne, beside | 16 of 32, median 0.65 | 13 of 32, median 0.46 |
| Melbourne, the rest | 59 of 115, median 0.76 | 40 of 115, median 0.43 |

The visitors' walks hold Sydney's sites beside them where they stood while the rest fall; Melbourne's, with two counted
places, fall less than the rest. The sites the orchestrator named (people a weekday; the model last round → this one;
its parts):

| Count | Counted | Model | walk.visitors | walk.lunch |
|---|---|---|---|---|
| Circular Quay East (330 m from the Opera House) | 36,212 | 2,789 → 5,409 | 7 → 4,734 | 2,175 → 69 |
| Martin Place, Castlereagh to Pitt Street (350 m from the State Library) | 62,960 | 44,423 → 19,542 | 3 → 1,604 | 23,839 → 672 |
| Hyde Park, Park and Elizabeth Streets (310 m from the Australian Museum) | 3,784 | 337 → 1,590 | 0 → 1,404 | 155 → 8 |
| Bent Street, south side (180 m from the State Library) | 6,070 | 9,131 → 8,028 | 3 → 2,843 | 3,971 → 115 |
| Southbank Promenade | 28,566 | 4,687 → 1,961 | 8 → 157 | 3,207 → 107 |
| Princes Bridge (160 m from Federation Square) | 23,825 | 22,128 → 17,478 | 24 → 1,000 | 6,352 → 256 |
| St Kilda Road's path (130 m from the National Gallery) | 9,976 | 7,883 → 6,475 | 12 → 1,546 | 3,032 → 110 |
| the counter towards the city near Federation Square (pole 1120) | 2,459 | 558 → 650 | 8 → 83 | 0 → 19 |
| Flinders Lane (320 m from Federation Square) | 20,256 | 17,609 → 5,334 | 4 → 141 | 13,376 → 360 |

No count stands on the Opera House's approach itself: the nearest are Circular Quay East and the Harbour Bridge's
southern path, 600 m off. Circular Quay East now carries 4,734 of the Opera House's walkers, and the count is still
seven times the model: the State's figure is the Opera House's ticketed visits, not the people who walk to its steps,
its bars and the Botanic Garden beyond. Federation Square has no open count and takes an attraction's default, 10,000 a
year; the promenade at Southbank has only lookouts and the Skydeck near it, all at their defaults.

### The two mends' sites

**The Austin Hospital's footpath** carried 19,007 a weekday last round, walk.lunch 16,100 of it. Held to the survey, the
hospital's 5,216 jobs make 361 walks from work a weekday (0.0693 a worker), and lunch carries at most 326 on any link
near it; the busiest link within 600 m is now 4,521, walk.rail 4,146 of it, Heidelberg station's walkers.

**Aird Street at Parramatta station** carried 51,164, lunch 23,949 of it. It now carries 26,880: walk.rail 14,435,
walk.bus 9,991, walk.tram 1,171, walk.lunch 589.

### The busiest links

People on an average weekday, both ways, as the page shows them; the place is the nearest count site or stop the report
knows, and the ten are at least 150 m apart:

| | Melbourne, walking | Sydney, walking |
|---|---|---|
| 1 | Swanston St's path at its two count lines, 46,340 | a path at Central, Eddy Avenue's stands, 76,029 |
| 2 | Flinders Lane at Degraves Street, 38,014 | Park Street, George to Pitt Street, 56,489 |
| 3 | Swanston Street at QV, 300 Swanston Street, 29,678 | Pitt Street Mall, 53,760 |
| 4 | the Southbank Promenade, 28,244 | Pitt Street Mall, its other end, 53,760 |
| 5 | Spencer Street at Collins Street, 26,880 | George Street, Martin Place to Hunter Street, 51,164 |
| 6 | Princes Bridge, 24,346 | Railway Square, Quay to Harris Street, 48,692 |
| 7 | Swanston Street at RMIT's Building 80, 24,346 | George Street, Park to Bathurst Street, 46,340 |
| 8 | Elizabeth Street at 368, 24,346 | George Street, Market to Park Street, 41,971 |
| 9 | the crossing at 368 Elizabeth Street, 23,169 | Martin Place, Castlereagh to Pitt Street, 41,971 |
| 10 | Bourke Street Mall, north side, 22,050 | George Street, Martin Place to King Street, 41,971 |

Riding's ten are much as before: St Georges Road's path and St Kilda Road's cycleway in Melbourne (6,086 to 6,719),
Pyrmont Bridge and Oxford Street in Sydney (4,521 to 7,060).

### The councils, the kilometres and the Harbour Bridge

**Walking trips by residents.** The components laid from homes, held to the survey: Melbourne 31 of 31 within 20% (×0.91
to ×1.08), Sydney 33 of 33 (×0.90 to ×1.01); they sit a little under one because the walks from work are no longer laid
from homes. With the walks from work, the visitors and the walks between shops at their origins: Melbourne 26 of 31
(×0.99 to ×1.50), Sydney 31 of 33 (×0.98 to ×1.99); last round none (×1.84 to ×11.8, ×1.76 to ×13.2).

**The kilometres a weekday.** Walking, after the correction toward the counts, ×1.36 the survey's in Melbourne and ×1.22
in Sydney (before it ×1.24 and ×1.14; last round ×2.18 and ×1.72 after it). By council, within 20% in 24 of Melbourne's
31 (×0.79 to ×3.84) and 17 of Sydney's 33 (×0.60 to ×2.59), last round 4 and 11. Riding as before: ×2.40 and ×1.89.

**The Harbour Bridge.** The walkway 6,329 an average day against the State's 3,562 (×1.78), the model alone 779 (×0.22);
the cycleway 4,076 against 1,464 (×2.78), the model alone ×2.92.

**Melbourne's fit carried to Sydney** puts Sydney's walking within ×2 at 81 of 133 (median 0.72), its riding at 68 of
180.

### The finding

Held to the survey, lunch is a fiftieth of what the fit made it (0.07 walks a worker a weekday in Melbourne, 0.10 in
Sydney, against one trip a job at 3.25 and 3.45), and the visitors' walks, now with a mass, are far too few to stand in
for it. The fitted lunch stood for walkers the components do not lay: in the centres, with the walk to the stops at its
survey's level, the counts want more people than residents, workers at lunch and visitors make. The streets' record
shows it: the model's median over the count falls to 0.44 in Melbourne and 0.71 in Sydney, the walks between shops stop
at the bound in both, and Melbourne's walking now loses within ×2 to the flat guess. The pattern the components lay still
holds: the whole model as laid times one level comes within ×2 at 72 of Melbourne's 134 sites and 75 of Sydney's 112,
one site short of the line on distance in Melbourne and past every yardstick in Sydney (in logs the line on distance
still misses by less in both). What the centres lack is a level, not a
shape. The two mends' sites show the other side: where one cell of jobs met one destination, the fitted lunch multiplied
the walkers along one footway, and the survey's lunch does not.

In exchange the model's walking comes near the survey's everywhere the surveys can speak: its trips by council within 20%
in 26 of Melbourne's 31 and 31 of Sydney's 33, its kilometres ×1.36 and ×1.22.

What lays the centres' walkers is open (decision 9 below). It is not tuned here.

## The second review: walking

The orchestrator's second review of the model asked for walking first, handed over on its own, riding to follow as a
round of its own: the walk for its own sake built and tested apart (1), the lesser walking matters (2) and the tests
(3). All three are done (06d136e, 5380bef, ac0a0cf, 360627b); the third bakes are written again and the tables follow as
before. The branch was first brought up to the plan branch (99e835d, merged at 6ab2494), which changed nothing the model
reads.

### The third bakes again

The model at 360627b on N's third bakes, Sydney c2e598723d first, then Melbourne 9a69060edf, each `--stage all
--parameters` in a fresh `cp -cR` clone of the untouched `bake3-pristine` (`.geo/<city>/movement/bake7-city`; Sydney's
`bake6-city` served only to lay the loads, `--stage loads`, and writes nothing). Sydney's city is now `v` 614ac10afd,
Melbourne's 467ab66012. Every figure is in `.geo/<city>/movement/model/report-<network>.json`.

- **Proved twice.** `write.prove` passed in both cities, and the review's independent check (`check_write.py`, against
  `bake3-pristine`) passes in full, its rule that every link a mode may use has a class of that mode among them: no link
  keeps the bake's week now. `validate.ts` passes both `movement.json` files and `parameters.json`.
- **Time and memory.** Sydney took 3 minutes from cached loads, its peak 4 GB summed over the process tree; Melbourne,
  laying the walks for their own sake and the visitors' afresh, 9 minutes and 12 GB.

### The walk for its own sake (1): built as decided, and not sound

**The paths, chosen by the path** (`modellib/leisure.py`, its rules in its docstring and in `parameters.json` as
`leisurePaths`). A walking link is one of the paths people walk for their own sake when it is:

1. **a park's**: a way of its own (the bake's path, shared path, cycleway, track, steps or mall) whose middle lies in a
   park, garden, dog park, recreation ground, village green or nature reserve, or on a beach (OpenStreetMap's
   leisure=park, garden, dog_park, nature_reserve; landuse=recreation_ground, village_green; natural=beach, sand,
   shingle). Pitches, golf courses, playgrounds, grass and woods are not parks here, and a street's footpath in a park
   is not a park's path;
2. **a foreshore's**: such a way, or a street's footpath, off any bridge, within 25 m of the coastline
   (natural=coastline, read from the city's extract, which runs round both harbours, the bays and the river mouths), of
   the edge of a river, lake, lagoon, bay or harbour mapped as water and of a hectare or more, or of a beach;
3. **a promenade's**: such a way or footpath, off any bridge, within 15 m of a way named a promenade, esplanade,
   foreshore, boardwalk, beach, coastal walk or bay run, and running along it within 30 degrees.

Crossings and a street's carriageway are never among them. Sydney has 70,156 such links, 3,532 km (park 3,210 km, shore
478, promenade 97; a link may answer to more than one rule); Melbourne 113,112, 5,029 km (park 4,603, shore 467,
promenade 225).

**The walk.** walk.recreation, held to the survey as before (VISTA's and the Household Travel Survey's trips for
recreation, by council), now goes from each home to the nearest of those paths, and from there on to another point of
them by the shortest way, for the rest of the survey's mean length of a walk for recreation. The points are the paths
gathered by 100 m cell (Sydney 22,627, Melbourne 33,032), each at the middle of its paths and weighed by their metres; a
point joins the network at the paths' own nodes, so the walk ends on the path, not on the street beside it. The
kilometres are the survey's: the walk to the paths and the walk on together come to its mean length, so the councils'
trips and the survey's kilometres for recreation hold as before.

| | Trips a weekday | To the nearest paths | On from them | The survey's mean | Decay of the walk on | Of the walk on, on the paths | Of all its kilometres, on the paths |
|---|---|---|---|---|---|---|---|
| Sydney | 816,606 | 331 m | 644 m | 971 m | 2.640 a km | 19% | 14% |
| Melbourne | 487,736 | 300 m | 764 m | 1,064 m | 2.442 a km | 22% | 17% |

Two designs were tried and set aside before any test, each for a reason in its own figures:

- **The published decay to the paths** (Iacono et al., 0.7 a km, the earlier component's) made the walk to the paths
  2,047 m on average in Sydney, twice the survey's 971 m, and left nothing to walk on.
- **The walk on kept to the paths alone** (the walking graph cut to them) reached 143 m at most against the 640 m
  wanted. The paths hold together (a metre of path lies in a piece of 7.5 km of path on average), but the paths nearest
  most homes are a small park's.

So the walk on goes by the shortest way, and where the paths run on it keeps to them; from a pocket park it takes the
streets to the next.

**Visitors reach the same paths.** walk.visitors now goes to the paths as well as to the places visitors go and the food
near them, a kilometre of path weighing as one such place (an assumption, `visitorsToPaths`). Its mass is one trip a
place: Sydney's 1,224 places lay 1,425 trips a weekday in all, Melbourne's 464 lay 504, so at any scale the fit can give
it (at most four) it carries little anywhere, the paths included. On the forecourt at Circular Quay East it lays 2 a
weekday.

**Tested apart.** The counts named for a park, a garden, a reserve, a foreshore, a promenade, an esplanade, a beach, a
boardwalk, the Bay Run or a quay (`fit.named_apart`: the word names a street when a street's kind follows it, a car park
after "car", a place beside the count when "near" comes in the three words before it) are never in the fit. Each is
predicted from the streets' counts more than 250 m from it, as the streets' are left out with their neighbours, and the
yardsticks are given the same. The test was set before it was run (`model.SOUND_IF`): the walk is sound there if the
written form beats the flat guess and the line on distance (more within ×2 and a smaller root mean square of the misses
in logs) and its median ratio lies between a half and two.

**It is not sound in either city.** Beside the streets' record (within ×2, within ×3 in brackets; the median of model
over count; the root mean square of the misses in logs):

| Within ×2 (×3); median model/count; misses in logs | Sites | The model as written | The flat guess | The line on distance |
|---|---|---|---|---|
| **Sydney**, the streets, left out with their neighbours | 112 | 84 (101); 1.12; 1.20 | 44 (60); 0.94; 1.34 | 53 (71); 1.02; 1.12 |
| **Sydney**, named for a park, a foreshore or a promenade, apart | 6 | 1 (2); 0.13; 3.17 | 3 (4); 1.81; 1.08 | 4 (4); 1.15; 0.80 |
| **Melbourne**, the streets, left out with their neighbours | 135 | 69 (95); 0.76; 1.69 | 51 (84); 1.03; 1.17 | 72 (100); 0.95; 0.98 |
| **Melbourne**, named for a park, a foreshore or a promenade, apart | 16 | 6 (9); 0.41; 2.28 | 6 (8); 1.18; 1.95 | 7 (7); 0.80; 1.72 |

In Sydney the model as written comes within ×2 at one of the six, the flat guess at three, the line on distance at four,
and its median is an eighth of the count. In Melbourne it ties the flat guess within ×2 and loses to it in logs, loses
to the line on distance on both, and its median is 0.41. Every form of the model fails alike (as laid: Sydney 1 of 6,
median 0.11; Melbourne 6 of 16, median 0.32). The record of the fifth clones, the cell rule's, at the same counts left
out with the streets: Sydney 1 of 6 (median 0.14), Melbourne 6 of 16 (median 0.46).

At each count tested apart, a weekday over its counted hours; "for its own sake" is walk.recreation's part of the model
there, the largest other part beside it:

| Count | Counted | Model | Ratio | For its own sake | The largest other part (at the written scale) |
|---|---|---|---|---|---|
| **Sydney** Circular Quay, by Oz Jet Boating, Circular Quay East | 36,212 | 2,789 | ×0.077 | 61 | walk.lunch 2,175 |
| Prince Alfred Park, the main path by the tennis courts | 4,608 | 4,713 | ×1.02 | 636 | walk.rail 3,108 |
| Hyde Park, near Park Street and Elizabeth Street | 3,784 | 337 | ×0.089 | 100 | walk.lunch 155 |
| Glebe Foreshore Walk, opposite Griffith Place | 3,465 | 690 | ×0.20 | 234 | walk.work 155 |
| Rozelle Bay, the path at Jubilee Park | 3,354 | 3 | ×0.001 | 3 | |
| Sydney Park | 1,312 | 585 | ×0.45 | 268 | walk.errands 169 |
| **Melbourne** Southbank Promenade | 28,566 | 4,687 | ×0.16 | 281 | walk.lunch 3,207 |
| Southbank Promenade | 24,831 | 4,399 | ×0.18 | 283 | walk.lunch 2,892 |
| Yarra Promenade East, path | 19,350 | 4,098 | ×0.21 | 522 | walk.lunch 3,051 |
| Yarra Promenade West, path | 13,939 | 5,681 | ×0.41 | 664 | walk.lunch 3,492 |
| Batman Park, the counter on the toilet block in Spencer Street | 7,307 | 8,499 | ×1.16 | 280 | walk.rail 2,842 |
| St Kilda Rd, Alexandra Gardens | 7,063 | 4,813 | ×0.68 | 528 | walk.lunch 2,168 |
| Birrarung Marr, pole 1109 | 5,026 | 1,238 | ×0.25 | 397 | walk.rail 587 |
| Harbour Esplanade (West), pedestrian path | 4,714 | 3,980 | ×0.84 | 581 | walk.school 1,274 |
| New Quay | 3,906 | 2,890 | ×0.74 | 590 | walk.lunch 1,240 |
| Victoria Harbour Promenade, path | 3,237 | 3,736 | ×1.15 | 225 | walk.lunch 2,236 |
| Boyd Park, pole 2837 | 2,112 | 1 | ×0.0005 | 1 | |
| Birrarung Marr East, the Batman Avenue bridge entry | 848 | 111 | ×0.13 | 26 | walk.lunch 68 |
| Royal Park, east | 277 | 4 | ×0.015 | 4 | |
| Royal Park, path 3 | 211 | 89 | ×0.42 | 55 | walk.work 24 |
| Enterprize Park, Queens Bridge, pole 1671 | 172 | 404 | ×2.35 | 43 | walk.lunch 250 |
| Birrarung Marr East, the Batman Avenue bridge entry | 72 | 135 | ×1.87 | 102 | walk.work 28 |

**What the figures say.** The walks for their own sake are the survey's, and the survey's kilometres, spread over a
city's paths, are thin: Sydney's walk.recreation puts 30 people a weekday on a metre of path on average (median 6, one
metre in ten over 77, one in a hundred over 313); Melbourne's 17 (median 5, one in ten over 42, one in a hundred over
166). Were every one of its kilometres on the paths it would put 209 people a weekday on a metre of Sydney's paths and
98 on Melbourne's. The counted paths carry 1,312 to 36,212 in Sydney and 72 to 28,566 in Melbourne. What carries the
model where it comes near is another walk: at Prince Alfred Park the walks to Central and Redfern stations (3,108 of
4,713, at their laid level), at Batman Park the walks to Southern Cross (2,842 of 8,499), on Docklands' promenades the
lunch walks (2,236 of Victoria Harbour Promenade's 3,736). At Jubilee Park on the Bay Run the counted link, a shared
path in the park beside the foreshore path, carries 3 a weekday where the foreshore's links beside it carry 85 to 88
walks for their own sake; the count is 3,354. Boyd Park's counted link and Royal Park's east carry 1 and 4 against 2,112
and 277.

**On the paths the model's own figure is written,** estimated (or tied or observed where a count reaches), with the
classes of every other link: Sydney's paths carry 64,796 estimated links, 5,352 tied and 8 observed; Melbourne's 109,340
estimated, 3,731 tied and 41 observed. Summed over their links the paths carry 9.0 million people a weekday in Sydney
and 8.1 million in Melbourne, where the bake's week on the 42,173 and 76,861 links left as baked last round carried 9.3
and 19.7 million. The words a visitor reads there are the orchestrator's to decide with R.

### The streets' record, and the tables as before

**The test**, the sites the fit was not shown, each in the band of volume the page will look its link up in; the flat
guess beside, scored the same way. The counts tested apart are in their own row, never in the fit:

| Within ×2 (×3) | Sites | Model | Flat guess | Median model/count | Rank |
|---|---|---|---|---|---|
| **Melbourne walking**, left out with their neighbours | 135 | 69 (95) | 51 (84) | 0.76 | 0.67 |
| the Kings Domain and St Kilda Road block, chosen before fitting | 14 | 4 (7) | 0 (1) | 0.38 | 0.63 |
| Casey, far from a centre | 5 | 2 (2) | 0 (1) | 0.69 | 0.20 |
| named for a park, a foreshore or a promenade, tested apart | 16 | 6 (9) | 6 (8) | 0.41 | 0.81 |
| every site not shown but those tested apart | 154 | 75 (104) | 51 (86) | | 0.73 |
| **Melbourne riding**, left out with their neighbours (6 matched to no link) | 56 | 24 (31) | 33 (41) | 0.73 | 0.55 |
| Super Tuesday 2017, a check | 46 | 34 (36) | 29 (34) | 0.69 | 0.68 |
| the Kings Domain and St Kilda Road block (6 matched to no link) | 9 | 0 (0) | 1 (1) | 0 | 0.73 |
| the State's counters more than 4 km out (1 matched to no link) | 28 | 10 (16) | 10 (15) | 2.17 | 0.58 |
| every site not shown | 139 | 68 (83) | 73 (91) | | 0.56 |
| **Sydney walking**, left out with their neighbours | 112 | 84 (101) | 44 (60) | 1.12 | 0.89 |
| the State's old cycle counters (walkers on shared paths) | 7 | 2 (4) | 0 (0) | 2.63 | 0.39 |
| one City of Sydney automatic counter, chosen before fitting | 1 | 0 (1) | 1 (1) | 0.46 | |
| named for a park, a foreshore or a promenade, tested apart | 6 | 1 (2) | 3 (4) | 0.13 | 0.66 |
| every site not shown but those tested apart | 120 | 86 (106) | 45 (61) | | 0.90 |
| **Sydney riding**, left out with their neighbours | 110 | 69 (84) | 60 (86) | 0.95 | 0.76 |
| the State's old cycle counters (3 matched to no link) | 35 | 5 (8) | 11 (19) | 4.63 | 0.62 |
| every site not shown | 145 | 74 (92) | 71 (105) | | 0.60 |

The forms written: Sydney's walking the level form, lunch, the walks between shops and visitors together at 3.45 (3.62
last round); Melbourne's walking now the fit form, lunch 3.25, the walks between shops and visitors at four (last round
the level form at four, the bound). With the counts named apart out of the fit, Melbourne's fit form beats the level
form and the model as laid on both counts; it still loses to the line on distance (72 of 135 within ×2, its misses 0.98
in logs against the model's 1.69), as Sydney's model loses to it in logs only (1.12 against 1.20). Riding is as last
round but for South Bank under Punt Road Bridge, back in Melbourne's fit (below).

By band, left out with their neighbours (within ×2 of the sites in the band):

| The page's people a day | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| under 300 | 0 of 9 | 4 of 19 | 0 of 2 | 13 of 35 |
| 300 to 1,000 | 4 of 10 | 6 of 13 | 3 of 5 | 29 of 37 |
| 1,000 to 3,000 | 14 of 34 | 12 of 19 | 23 of 33 | 18 of 26 |
| 3,000 to 10,000 | 29 of 48 | 2 of 5 | 29 of 34 | 9 of 12 |
| 10,000 to 30,000 | 21 of 31 | | 23 of 29 | |
| over 30,000 | 1 of 3 | | 6 of 9 | |

Against the literature: Sevtsuk's parameters on central Melbourne came within two at 62% of the counters (the first
test, below). Sydney's walking is at 75%, Melbourne's at 51%.

**What a visitor is shown at a counted site**, its own count withheld (the week corrected by every other count, a
weekday over the hours the site counted), by the distance to the nearest other count that corrects the week (sites:
model alone → corrected, within ×2):

| Nearest other count | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| under 100 m | 112: 54 → 65 | 29: 18 → 21 | 25: 17 → 18 | 13: 7 → 6 |
| 100 to 250 m | 43: 26 → 30 | 21: 13 → 12 | 53: 42 → 42 | 33: 21 → 21 |
| 250 to 500 m | 8: 1 → 5 | 32: 19 → 21 | 35: 25 → 25 | 52: 33 → 34 |
| 500 to 1,000 m | 1: 0 → 0 | 22: 12 → 13 | 4: 1 → 1 | 11: 8 → 8 |
| 1,000 m and over | 1: 0 → 0 | 20: 7 → 7 | | |
| all | 165: 81 → 100 (median 0.74 → 0.79) | 124: 69 → 74 (0.95 → 0.89) | 117: 85 → 86 (1.05 → 1.10) | 109: 69 → 69 (0.96 → 0.99) |

**The Harbour Bridge**, as last round: the walkway 6,327 an average day against the State's 3,562 (×1.78), the model
alone 759 (×0.21), what the page shows being the correction by the counts beside the bridge; the cycleway 4,076 against
1,464 (×2.78), the model alone ×2.92, outside the plan's ×2.

**The councils.** Walking trips by residents, the components held to the survey: Melbourne 31 of 31 within 20% (×0.95 to
×1.12), Sydney 33 of 33 (×0.94 to ×1.06), an identity. With the fitted walks at their origins, none (Melbourne ×1.84 to
×11.8, Sydney ×1.76 to ×13.2). The kilometres a weekday after the correction toward the counts: walking Melbourne ×2.18
the survey's, Sydney ×1.72; riding ×2.40 and ×1.89. By council, walking within 20% in 4 of Melbourne's 31 (×0.92 to
×5.57) and 11 of Sydney's 33 (×0.68 to ×3.55); riding 2 of 31 (×0.94 to ×6.94) and 1 of 33 (×1.05 to ×3.19).

**The classes.** Melbourne's `movement.json` holds 254 classes, two under the contract's 256: walking 200 (48 from the
clustering, 152 of counted sites' own; 197 in use), riding 54 (24 and 30). A counted site past the room left is written
tied (`place_own`), so a few more counts would cost classes of their own, not the contract.

**The busiest links**, people on an average weekday, both ways, as the page shows them; the place is the nearest count
site or stop the report knows, and the ten are at least 150 m apart:

| | Melbourne, walking | Sydney, walking |
|---|---|---|
| 1 | Swanston St's path at its two count lines, 46,340 | Market St, York St to George St, 76,029 |
| 2 | Spencer St at Collins St, 38,014 | a path near Pitt St at Barlow St (Central), 72,357 |
| 3 | Flinders La at Degraves St, a path, 38,014 | Park St, George St to Pitt St, 65,535 |
| 4 | Elizabeth St at 124, 36,178 | Pitt Street Mall, 62,369 |
| 5 | Elizabeth St at Melbourne Central, 32,767 | George St, Martin Pl to King St, 56,489 |
| 6 | Lonsdale St at Elizabeth St, 31,184 | Aird St at Parramatta Station's bus stands, 51,164 |
| 7 | Swanston St at QV, 300 Swanston St, 29,678 | Railway Square, Quay St to Harris St, a path, 48,692 |
| 8 | Swanston St at Chinatown, 28,244 | Martin Place, Castlereagh St to Pitt St, 48,692 |
| 9 | the Southbank Promenade, 28,244 | George St, Martin Pl to Hunter St, 48,692 |
| 10 | Lonsdale St, south side, 24,346 | Pitt Street Mall, 48,692 |

Riding's ten are Sydney's of last round, to the person, and in Melbourne St Georges Road's path and St Kilda Road's
cycleway again, 6,086 to 6,719.

### Lesser, walking (2), and the tests (3)

**A count across its link (ac0a0cf).** The rule now keeps out only a count whose direction is a way it names: a street,
or across it for a crossing. A compass label is nominal and keeps nothing out. Four counts return: the State's South
Bank under Punt Road Bridge (riding, left out: 1,261 counted, the model 2,059, ×1.63) and Ann Trail No. 3 (riding, far
from a centre: 183, the model 555, ×3.03), and the City of Melbourne's Melbourne Convention and Exhibition Centre
(13,916, the model 1,951, ×0.14) and 114 Flinders Street car park crossing (544, the model 5,348, ×9.8). The last is
labelled north and south where Flinders Street runs east and west, and the car park footpath count at the same place
counts 5,262: set against the footpath, it misses by ten. The Darebin Creek pair (the State's 34315, "northbound and
southbound", and 9079, "eastbound and westbound") stand 0.4 m apart and share their nearest link: two loops at one
junction, one per arm, which the nearest link cannot tell apart. Both stay out by the shared-link rule.

**"Intersection of" (ac0a0cf).** A City of Sydney survey named "A, Intersection of A and B" counts A's walkers at the
point, as "A, Between ..." does: A's footpaths, both sides, crossings out. The City's published method says no more of
these sites than that each is counted ten minutes in every hour, six hours, twice a year. `ways.said()` did not read the
form at all, which is why such a count fell to its nearest link in the first round. Chalmers Street at Devonshire Street
and George Street at Wynyard Street are now set against their street's footpaths. George Street at Liverpool Street
shares a footpath link with George Street between Goulburn and Liverpool Streets, and both stay out by the shared-link
rule. The neighbours do not settle what an intersection count counts: George at Wynyard counts 34,476 against the blocks
beside it, 55,833 and 64,812; George at Liverpool 92,408 against 71,895 and 54,094.

**Observed as written (5380bef).** A site's links are observed only where the page's hours, each link's volume rounded
to the byte it is written in, come within 25% in nine of ten hours of 20 or more, on every kind of day the count speaks
of: a weekday, and a Saturday and a Sunday where it counted them.

**The Austin Hospital footpath, explained, not mended.** The footpath beside Studley Road on the hospital's campus
carried 23,169 a weekday at the fifth clones, walk.lunch 19,841 of it: 4,960 laid, times the level of four. With the
counts named apart out of the fit Melbourne's walking is written in the fit form, lunch at 3.25, and the footpath
carries 19,007, walk.lunch 16,100. The Census puts 5,216 jobs in the hospital's one 100 m cell, and the food the lunch
walk goes to lies off the campus (one place to eat within 100 m, 57 within 800 m), so 95% of the cell's lunch walks
leave by the six nodes its centre joins the network at, on that footway. Heidelberg station's walkers add 2,582 and the
bus stops' 328.

**Aird Street at Parramatta station, 51,164, explained, not mended.** The walks to the station, the bus stands and the
light rail carry 25,597 at their laid level: Parramatta station has 142,083 alightings and boardings a weekday by S's
figures, its ten bus stands within 400 m 87,476, and Aird Street, between the bus interchange and Westfield's door,
takes a tenth of the station's and of the stands'. The lunch walks carry 23,949 (6,948 laid, times the level, 3.45):
10,106 jobs lie in one cell 113 m away, and the shops and food of the cells at 21 m and 113 m are the nearest anywhere
round it.

Both are the fitted scale on walk.lunch. The lunch walk is laid as one trip a job; at 3.25, every worker of the hospital
walks out three times a day. In the centre, where the fit learns its level, lunch spreads over many streets and the
level stands for walks the components do not lay (through-walking, visitors, workers between offices). Where one cell of
jobs meets one destination the level is multiplied along one footway. A bound on lunch from what a survey says a worker
walks at midday would mend it; that is a change to the fit, and nothing is tuned after the test, so it waits for a
decision.

**Tests (06d136e).** The model's tests skip on a python3 without scipy, so `npm test` passes with this branch merged;
the two guards the second review found missing are added: the suite fails with the walks to stops made fittable, and
with the yardsticks shown each site's neighbours.

## The review of c82caf4: the mends, and the third bakes again

The orchestrator's review of c82caf4 decided eight matters. The branch was first brought up to the plan branch (a26eef6,
merged at 87ceef7); the merge changed nothing the model reads but `byWeekday` and the sources' `spread` in Melbourne's
`counts.json`, one line of `stations.json` and the ends manifests' names, and the fit stage on the third bakes gave the
same test, site for site, as c82caf4. Each mend below has its own commit and a test that fails before it.

### The third bakes again (the record)

The model at 4192d7a on N's third bakes, Melbourne 9a69060edf first, then Sydney c2e598723d, each `--stage all
--parameters` in a fresh `cp -cR` clone of the untouched `bake3-pristine` (`.geo/<city>/movement/bake5-city`).
Melbourne's city is now `v` da001aff0c, Sydney's 160690a2e7; a first run in other fresh clones (`bake4-city`), before
4192d7a mended the report, wrote the same versions and the same `movement.json`. Every figure is in
`.geo/<city>/movement/model/report-<network>.json`.

- **Proved twice.** `write.prove` passed in both cities. The review's independent check (`check_write.py`, against
  `bake3-pristine`) found only `w` and `r` changed in the `p` tiles, `meta.json` changed only in `v` and `movement`, the
  version hashing `stations.json`, and the report's links, classes, observed and tied links and people a weekday equal to
  what the tiles hold. It fails one rule of its own, that every link a mode may use has a class of that mode: the paths
  left as baked keep the bake's class 0, as decision 6 asks, which the page draws with its default for the kind
  (`people-plan.ts`, `rhythmOf`). `validate.ts` passes both `movement.json` files and `parameters.json`.
- **Time and memory.** From cached loads Melbourne took 5.5 minutes and Sydney 3 (ten processes). Sampled every two
  seconds, the process tree's resident memory summed peaked at 6 GB and 4 to 5 GB over two runs each; the review
  measured about 20.5 GB by that sum. A run from nothing cached, which lays the loads, was not measured again.

**The test**, the sites the fit was not shown, each in the band of volume the page will look its link up in; the flat
guess beside, scored the same way:

| Within ×2 (×3) | Sites | Model | Flat guess | Median model/count | Rank |
|---|---|---|---|---|---|
| **Melbourne walking**, left out with their neighbours | 149 | 76 (106) | 59 (91) | 0.79 | 0.71 |
| the Kings Domain and St Kilda Road block, chosen before fitting | 14 | 3 (7) | 0 (1) | 0.35 | 0.64 |
| Casey, far from a centre | 5 | 2 (2) | 0 (1) | 0.83 | 0.20 |
| every site not shown | 168 | 81 (115) | 59 (93) | | 0.75 |
| **Melbourne riding**, left out with their neighbours (6 matched to no link) | 55 | 23 (30) | 32 (40) | 0.71 | 0.56 |
| Super Tuesday 2017, a check | 46 | 34 (36) | 30 (35) | 0.69 | 0.68 |
| the Kings Domain and St Kilda Road block (6 matched to no link) | 9 | 0 (0) | 1 (1) | 0 | 0.73 |
| the State's counters more than 4 km out (1 matched to no link) | 28 | 10 (16) | 10 (15) | 2.17 | 0.56 |
| every site not shown | 138 | 67 (82) | 73 (91) | | 0.55 |
| **Sydney walking**, left out with their neighbours | 120 | 85 (103) | 48 (66) | 1.05 | 0.87 |
| the State's old cycle counters (walkers on shared paths) | 7 | 2 (4) | 0 (0) | 2.82 | 0.50 |
| one City of Sydney automatic counter, chosen before fitting | 1 | 0 (1) | 1 (1) | 0.47 | |
| every site not shown | 128 | 87 (108) | 49 (67) | | 0.88 |
| **Sydney riding**, left out with their neighbours | 110 | 69 (84) | 60 (86) | 0.95 | 0.76 |
| the State's old cycle counters (3 matched to no link) | 35 | 5 (8) | 11 (19) | 4.63 | 0.62 |
| every site not shown | 145 | 74 (92) | 71 (105) | | 0.60 |

By band, left out with their neighbours (within ×2 of the sites in the band):

| The page's people a day | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| under 300 | 0 of 12 | 4 of 19 | 0 of 3 | 13 of 35 |
| 300 to 1,000 | 3 of 12 | 6 of 13 | 3 of 8 | 29 of 37 |
| 1,000 to 3,000 | 17 of 33 | 11 of 18 | 24 of 34 | 18 of 26 |
| 3,000 to 10,000 | 34 of 53 | 2 of 5 | 26 of 33 | 9 of 12 |
| 10,000 to 30,000 | 21 of 36 | | 23 of 30 | |
| over 30,000 | 1 of 3 | | 9 of 12 | |

Against the literature: Sevtsuk's parameters on central Melbourne came within two at 62% of the counters (the first
test, below). Sydney's walking is at 71%, Melbourne's at 51%.

**What a visitor is shown at a counted site**, its own count withheld (the week corrected by every other count, a
weekday over the hours the site counted; "the model alone" is the written form before the correction), by the distance
to the nearest other count that corrects the week (sites: model alone → corrected, within ×2):

| Nearest other count | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| under 100 m | 111: 54 → 65 | 29: 18 → 21 | 27: 19 → 20 | 13: 7 → 6 |
| 100 to 250 m | 43: 26 → 30 | 21: 13 → 12 | 53: 42 → 42 | 33: 21 → 21 |
| 250 to 500 m | 8: 1 → 5 | 30: 17 → 19 | 35: 24 → 25 | 52: 33 → 34 |
| 500 to 1,000 m | 1: 0 → 0 | 22: 13 → 14 | 4: 1 → 1 | 11: 8 → 8 |
| 1,000 m and over | 1: 0 → 0 | 21: 7 → 7 | | |
| all | 164: 81 → 100 (median 0.79 → 0.81) | 123: 68 → 73 (0.94 → 0.88) | 119: 86 → 88 (1.06 → 1.09) | 109: 69 → 69 (0.96 → 0.99) |

**The Harbour Bridge.** The walkway: the page shows 6,395 a weekday, 6,328 an average day, against the State's 3,562
(×1.78); the model alone lays 764 a weekday, 756 an average day (×0.21). What the page shows is the correction by the
counts beside the bridge (the City's survey at its south end counts 6,236), not the model. The cycleway: the page shows
4,095 a weekday, 4,076 an average day, against the State's 1,464 (×2.78), the model alone 4,278 (×2.92): outside the
plan's ×2. The bounded fit takes riding for recreation to four times its laid level, and the bridge's cycleway carries
it; at c82caf4 it stood at ×1.41.

**The councils.** Walking trips by residents, the components held to the survey: Melbourne 31 of 31 within 20% (×0.95
to ×1.12), Sydney 33 of 33 (×0.94 to ×1.06), an identity (mend 8). With the fitted walks at their origins, none
(Melbourne ×2.02 to ×14.2, Sydney ×1.80 to ×13.8). The kilometres a weekday after the correction toward the counts:
walking Melbourne ×2.36 the survey's, Sydney ×1.73; riding ×2.41 and ×1.89. By council, walking within 20% in 3 of
Melbourne's 31 (×0.92 to ×5.93) and 11 of Sydney's 33 (×0.66 to ×3.62); riding 2 of 31 (×0.94 to ×6.94) and 1 of 33
(×1.05 to ×3.19). A council's kilometres here are those on its links, the survey's its residents'.

**Carried over.** Sydney's sites scored with Melbourne's written fit, before any was let in: walking 92 of 133 within
×2 (median 1.12), riding 68 of 180 (0.84).

**The busiest links**, people on an average weekday, both ways, as the page shows them; the place is the nearest count
site or stop the report knows, and the ten are at least 150 m apart:

| | Melbourne, walking | Sydney, walking |
|---|---|---|
| 1 | Swanston St's path at its two count lines, 46,340 | Market St, York St to George St, 76,029 |
| 2 | Elizabeth St at 124, 41,971 | a path near Pitt St at Barlow St (Central), 72,357 |
| 3 | Spencer St at Collins St, 39,944 | Park St, George St to Pitt St, 68,861 |
| 4 | Flinders La at Degraves St, a path, 36,178 | Pitt Street Mall, 62,369 |
| 5 | Elizabeth St at Melbourne Central, 36,178 | George St, Martin Pl to King St, 56,489 |
| 6 | Swanston St at Chinatown, 32,767 | a street at Parramatta Station's bus stands, 51,164 |
| 7 | a path by QV, 300 Swanston St, 32,767 | Pitt Street Mall, 48,692 |
| 8 | Lonsdale St at Elizabeth St, 32,767 | Martin Place, Castlereagh St to Pitt St, 48,692 |
| 9 | the Southbank Promenade, 28,244 | George St, Martin Pl to Hunter St, 46,340 |
| 10 | Lonsdale St, south side, 28,244 | George St at Liverpool St, 46,340 |

| | Melbourne, riding | Sydney, riding |
|---|---|---|
| 1 | St Georges Rd's path at Normanby Ave, 6,719 | Pyrmont Bridge at Murray St, a crossing, 7,060 |
| 2 | St Georges Rd's path at Gladstone Ave, 6,719 | Oxford St at Bourke St, 5,792 |
| 3 | St Georges Rd's path at Gadd St, 6,719 | Anzac Pde at Cleveland St, a crossing, 5,792 |
| 4 | a crossing at St Kilda Junction, 6,719 | Oxford St at Bourke St, a crossing, 5,792 |
| 5 | St Georges Rd's path at Normanby Ave, 6,395 | Oxford St at Riley St, 5,512 |
| 6 | St Kilda Rd's cycleway at Union St, 6,395 | Pyrmont Bridge at Murray St, a crossing, 5,512 |
| 7 | St Georges Rd's path at Park St, 6,086 | Flinders St at Taylor Square, 5,246 |
| 8 | St Georges Rd's path at Hutton St, 6,086 | Murray St at Pyrmont Bay, 4,992 |
| 9 | St Georges Rd's path at Merri Pde, 6,086 | Liverpool St's cycleway at College St, 4,751 |
| 10 | St Kilda Rd's cycleway at High St, 6,086 | Crown St at Fitzroy St, a crossing, 4,521 |

Each is a place a resident would name. Melbourne's riding is St Georges Road's path and St Kilda Road's cycleway, at
recreation's four times its laid level: the Capital City Trail, first at c82caf4, is not among them.

### 2. A link written observed carries its own count (91d0857)

A link touching another counted link was carried in full by that count too, and the two counts' logs were averaged (RMIT
Building 14 counts 12,993 a weekday and was written 2,895; Arden Station's steps, 1,080, were written 5). Only a count's
own links are carried in full now; a link touching a count is pulled toward it and never carried. In the same function a
count of more than one kind of day was blended against its own correction of another day (0.70 of its ratio in logs at
200 m, where the hand-over said 0.45): a day borrows only from counts silent on it. The fade runs on metres along the
network, as the hand-over says, not on the route's cost.

The page shows a link's hour as its volume times its class's share. A counted site's links are written with its count
over the hours it counted, and observed only where the page's weekday hours come within 25% of the counted hours in nine
of ten hours of twenty or more people (`modellib/observed.py`). In order: the classes the clustering gave, rescaled to
the count; else whichever class of the mode passes; else a class made from the site's counted profile, while there is
room under 256 (sites alike share one when there is not); else tied. A site that gives daily means only is tied.

| What the counted sites' links were written | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| Counted sites whose links carry their count | 168 | 38 | 113 | none |
| in the class the clustering gave | 8 | 5 | 0 | |
| in another class of the mode | 24 | 1 | 1 | |
| in a class of their own | 136 | 32 | 112 | |
| tied | 0 | 0 | 0 | |
| Counted hours of 20 or more within 25% on the page, before | 1,480 of 2,919 | 193 of 481 | 874 of 1,998 | |
| and after | 2,898 of 2,919 | 481 of 481 | 1,996 of 1,998 | |
| Links written observed | 187 | 68 | 242 | 0 |
| Links written tied | 70,709 | 50,886 | 78,771 | 57,017 |

The classes number 240 in Melbourne (48 and 24 from the clustering, 168 of the counted sites' own) and 184 in Sydney
(72 and 112), under the contract's 256. Sydney's riding has no link observed: its counts in the fit are junctions,
tied at most (mend 3), and the State's old counters, more than a year older than the newest count, correct only part way.

### 3. A junction's count never makes an arm observed (878caa3)

722 of Sydney's riding links were written observed, every one an arm of one of the 110 junction counts, each with the
junction's ratio uncapped (the Cahill Expressway's on-ramp at Macquarie Street read 760 riders a weekday "counted here",
the model's 36 times 21). A junction's count is of the riders through it, which no arm carries alone: its arms are pulled
toward its ratio within four, never past its count, and tied at most, the page's words for them the model's.

### 4. Matching: the rule mended, not the sites (a15940b)

| Rule | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| A survey named "Intersection of …" is a junction, set against its arms (it fell through to the nearest link) | | | 3 of 120 (Chalmers and Devonshire, George and Wynyard, George and Liverpool) | |
| A count of a doorway, a lift, a barrier or a forecourt, or a line across a station's entrance, is kept out | 4 (Flinders Street underpass's Myki barriers, Arden Station's two entrances, Swanston Street's lift entrance) | | 1 (Customs House forecourt) | |
| Two halves of one path (LHS and RHS, left and right; one source and period) are summed | 1 pair (Swanston Street's path, 28,167 and 17,437) | | | |
| Any other site sharing a link is kept out | 39 | 9 | 4 | 2 |
| A count whose link runs across the way it counts is kept out | 2 (the Convention and Exhibition Centre; 114 Flinders Street's car park crossing) | 11 | | |
| A cross-section takes one piece of each line over its count lines together | | 13 sections changed | | |

The 39 Melbourne walking sites sharing a link are count lines a few metres apart on one camera: the six of the Shrine's
paths, four arms each of the Inner Circle Rail Trail's and Powlett Park's junctions, Royal Park's, Batman Avenue's three,
Flinders Lane at Degraves Street north and south. Where more than two share a link, or two share one without being its
halves, none of them is set against it. The review counted 8 of 52 riding sections holding pieces in series; taking one
piece of each line over the section's count lines together changes 13 (Grattan Street's five lines from 8 links to 4,
La Trobe Street's six from 6 to 2).

### 5. Riders counted on crossings are riding (59aabdb)

The City of Melbourne's count lines of riders on crossings (15 in the fit's sites) count the street's or its lane's
riders where the street crosses. They are out of the riding fit, the test and the correction until each is set against
the riding link beside the crossing, where the geometry is plain; that is not done this round. The push stays priced at
four times a ride. A link the bake marks for riders walking their bicycles is never written observed for riding: sixteen
said riders walked there "as counted".

The test before and after the two mends, on the third bakes with the fit as c82caf4 had it, left out with their
neighbours (the flat guess in brackets):

| Within ×2 | c82caf4, merged | Matching mended (a15940b) | And the crossing riders out (59aabdb) |
|---|---|---|---|
| Melbourne walking | 48 of 187 (63) | 47 of 149 (59) | 47 of 149 (59) |
| Melbourne riding | 19 of 79 (26) | 16 of 55 (31) | 15 of 49 (32) |
| Sydney walking | 75 of 123 (47) | 73 of 120 (48) | 73 of 120 (48) |
| Sydney riding | 64 of 110 (60) | 64 of 110 (60) | 64 of 110 (60) |

The sites fall because those the rule keeps out leave the test with the fit; Melbourne riding's 55 count its six sites
matched to no link as misses (mend 7).

### 7. The record (c4c55fe)

- `fit.by_volume` put a site where the model lays nobody in no band (20 of Melbourne riding's 159): it is in the lowest
  band now, a miss.
- The sites matched to no link (23 in Melbourne's riding, 7 in Sydney's) are misses in the record, in the set they
  belong to.
- The test is given again once the week is made, each site in the band of what the page will show on its busiest link
  with its count withheld, the volume the page looks the record up by. `movement.json`'s `fit` is that table
  (`bandsBy: page`).

### 8. Lesser (45ff158)

- `write.version` hashes `stations.json`, as `tools/bake/codec.py` and `paths.py` do.
- The Harbour Bridge's report gives the model alone beside the week the page shows, each against the State's figure.
- The councils' check is an identity for the held components: they are laid from each cell's residents at the survey's
  trips a resident, so each council's ratio is one but for the cells the run's box cuts and the survey's rates by council
  against the rate its cells were given. Only the fitted walks can tell the fit from the survey.
- Tests for the three mutations the review's run left alive: a junction's count set against every link within 30 m in
  `match`; `on_routes` taking a graph's spurs and islands; the predecessors left int32 in a block of more than 46,341
  nodes. Each fails with its mutation.

### 1. The fit earns its place (0786414)

"The survey holds what it measures and no more." The components laid from homes (to school, errands, recreation, work)
stay held to it. The walks to and from stops lie outside its budget and stand at their laid level, S's alightings and
boardings at the street share. The others take one scale each over the whole week, a component's hours its rhythm's,
between a quarter and four times its laid level: walking from work to lunch, between shops and between the places
visitors go; riding all three. The misses are measured in logs, each site weighing alike but for its age and the bands
of the day it counted. The city's
kilometres against the survey's are reported beside each form, not held.

Three forms, simplest first: the model as laid; its scalable components at one level; each at its own. A form is
written only if, at the sites left out with their neighbours, it beats every simpler form: more sites within two, and a
smaller root mean square of the misses in logs (log of the model plus one over the count plus one, so a site where the
model lays nobody is a miss of the log of its count). Beside them, left out the same way: the flat guess; a line in logs
on distance from the centre; each source's level with that line's slope; and the whole model as laid times one level,
which moves the held components off the survey and so is never written. The rule was set before any form was scored,
and nothing was tuned toward the test; the sites never shown stayed never shown.

Left out with their neighbours: sites within ×2 (×3), and the root mean square of the misses in logs; the held-out
sites within ×2; the city's kilometres on a weekday over the survey's, before the correction toward the counts.

| Melbourne walking, 149 sites | Within ×2 (×3) | RMS log | Held out, 19 | km / survey | Scales |
|---|---|---|---|---|---|
| as laid | 61 (97) | 1.862 | 3 | ×1.49 | |
| as laid × one level | **76 (106)** | **1.7746** | 5 | ×2.37 | 4, the bound |
| bounded fit | 76 (106) | 1.7751 | 5 | ×2.37 | lunch 4, between shops 4, visitors 4 |
| flat guess | 59 (91) | 1.268 | | | |
| a line on distance from the centre | 80 (108) | 1.069 | | | |
| each source's level, the line's slope | 80 (109) | 1.062 | | | |
| the whole model × one level | 79 (104) | 1.734 | | | |

| Melbourne riding, 49 sites | Within ×2 (×3) | RMS log | Held out, 76 | km / survey | Scales |
|---|---|---|---|---|---|
| as laid | 21 (30) | 1.534 | 47 | ×1.41 | |
| as laid × one level | 20 (29) | 1.572 | 47 | ×1.32 | 0.94 |
| bounded fit | **23 (30)** | **1.432** | 44 | ×2.44 | to work 0.25, errands 1.35, recreation 4 |
| flat guess | 32 (40) | 1.024 | | | |
| a line on distance from the centre | 27 (41) | 1.018 | | | |
| each source's level, the line's slope | 29 (40) | 1.021 | | | |
| the whole model × one level | 21 (33) | 1.551 | | | |

| Sydney walking, 120 sites | Within ×2 (×3) | RMS log | Held out, 8 | km / survey | Scales |
|---|---|---|---|---|---|
| as laid | 84 (101) | 1.456 | 2 | ×1.28 | |
| as laid × one level | **85 (103)** | **1.4183** | 2 | ×1.72 | 3.62 |
| bounded fit | 86 (103) | 1.4186 | 2 | ×1.71 | lunch 3.54, between shops 4, visitors 4 |
| flat guess | 48 (66) | 1.348 | | | |
| a line on distance from the centre | 58 (75) | 1.123 | | | |
| each source's level, the line's slope | 57 (75) | 1.126 | | | |
| the whole model × one level | 82 (100) | 1.439 | | | |

| Sydney riding, 110 sites | Within ×2 (×3) | RMS log | Held out, 32 | km / survey | Scales |
|---|---|---|---|---|---|
| as laid | 68 (85) | 1.322 | 7 | ×0.77 | |
| as laid × one level | 64 (87) | 1.265 | 3 | ×1.00 | 1.29 |
| bounded fit | **69 (84)** | **1.203** | 5 | ×1.89 | to work 0.57, errands 2.55, recreation 4 |
| flat guess | 60 (86) | 0.896 | | | |
| a line on distance from the centre | 61 (85) | 0.878 | | | |
| each source's level, the line's slope | 61 (85) | 0.878 | | | |
| the whole model × one level | 54 (82) | 1.253 | | | |

Written, in bold: walking in both cities at one level, the bounded fit coming no closer in logs (in Melbourne every
scale at the bound in both forms; in Sydney the fit puts one site more within two); riding in both cities the bounded
fit, which beats both simpler forms on both counts.

- **Against the yardsticks.** Melbourne's walking is beaten within ×2 by the line on distance (80 of 149 against 76),
  and its riding by the flat guess (32 of 49 against 23). Sydney's walking (85 of 120) and riding (69 of 110) come
  within two at more sites than any yardstick. In all four the yardsticks miss by less in logs: the model's misses
  are fewer and larger.
- **The bound binds.** Melbourne's walking stands at four times its laid level, and its riding to work at a quarter;
  riding's recreation is at four in both cities. Sydney's walking stands inside it.
- **Why a street count sees more than the survey.** The components held to the survey keep its kilometres; the city's
  kilometres after the correction toward the counts are ×2.36 the survey's for Melbourne's walking and ×2.41 for its
  riding, ×1.73 and ×1.89 for Sydney's. The survey counts its residents' trips by their main mode: a walk to a train is
  part of a train trip, outside its walking. Here the walks to stops lie outside its budget, and with them and the rest
  as laid the model's walking is ×1.49 the survey's in Melbourne and ×1.28 in Sydney. A street counts everyone on it:
  people from beyond the city, visitors, workers walking between their errands at midday, and the short walks a
  respondent leaves out of a travel diary. Each city's centre holds most of those, and its counters stand there.
  Riding has no walks to stops: as laid it is ×1.41 the survey's in Melbourne and ×0.77 in Sydney, and the fit,
  recreation at four, takes it to ×2.44 and ×1.89.

### 6. Walking for its own sake (b885d30)

walk.recreation is held to the survey (VISTA's and the Household Travel Survey's purpose recreation). It lays each walk
from a home to the parks, beaches, shore and tracks within reach, a metre of shore or track weighing as 20 m² of park,
decaying as Iacono's; so each walk ends where the ground begins. A walk round a park or along a shore, out and back to
the same door, is not laid.

The recreation walks against the counts in that ground (sites whose 100 m cell holds 5,000 m² of park, beach, or shore
and tracks counted as above), apart from the rest, the model as written:

| Within ×2 | In the ground | The rest |
|---|---|---|
| Melbourne walking, left out with their neighbours | 2 of 13 (median 0.25) | 74 of 136 (0.85) |
| Melbourne walking, held out | 0 of 8 (0.21) | |
| Sydney walking, left out with their neighbours | 6 of 9 (0.76) | 79 of 111 |

In Melbourne's ground the recreation walks are 0.078 of the counts. The counted paths there are the Kings Domain's
(the Shrine, the Legacy Garden, the Man with the Donkey, the Garden Courtyard), Royal Park's, Birrarung Marr's, Princes
Walk and Boathouse Drive: paths people walk along and round, where the model's walks to the park stop at its edge.

The mend proposed: a walk within the ground. Each walk to it would carry on along its paths for the survey's length of
a recreational walk, laid between the ground's own cells, and be tested against these counts before anything is fitted.
It is not sound this round. So an estimated path, shared path, track or flight of steps in a 100 m cell where that
ground covers half the cell keeps the bake's week: representative, which the page words "Not yet modelled: the people
walking follow a default for a path", rather than "quiet". Melbourne leaves 76,861 walking links so (2,884 km), Sydney
42,173 (1,716 km). The bake's week there carries 19.7 million people a weekday in Melbourne and 9.3 million in Sydney,
where the model laid 3.3 million and 2.9 million.

The second review replaced this with the walk for its own sake, chosen by the path and tested apart (above); no path
keeps the bake's week since.

## N's third bake, as the review of c82caf4 found it (the record)

The model at 25f4a2d (every mend of the round before the review) on N's third bakes, cloned with `cp -cR` from N's worktree
(`web/public/<city>/city`) into `.geo/<city>/movement/bake3-city`: Melbourne 9a69060edf, Sydney c2e598723d. Melbourne
was run first, then Sydney, each `--stage all --parameters`. The weeks were written into the clones: Melbourne's city
became `v` 0a9fcdb1c2 (network 3e57552e56), Sydney's 1349bbd43d (network bff7efaae5). Every figure is in
`.geo/<city>/movement/model/report-<network>.json`.

- **Riders walking their bicycles** are the bake's bit 7, link for link: 586,176 links in Melbourne and 360,118 in
  Sydney (`pushGaps.by` is `bake`), so the model's own rule did not run. A push is priced at four times a ride.
- **Every counter was matched again** on the new link ids. Sites matched: Melbourne walking 227, riding 186 (169 on the
  second bake: count lines on crossings the bake opens to riders now find a riding link); Sydney walking 133, riding 182.
- **Proved twice.** `write.prove` passed in both cities. An independent check against an untouched second clone
  (`bake3-pristine`) found only `w` and `r` changed in the `p` tiles (every tile's head and other sections equal),
  `meta.json` changed only in `v` and `movement`, `movement.json` and its `.gz` added, and no other file changed.
  `validate.ts` passes both `movement.json` files and `parameters.json`.
- **The Harbour Bridge's cycleway** is joined at both ends now (N: the north end is a ramp).

| Left out with their neighbours, within ×2 (×3) | Second bake, every mend | Third bake | Flat guess, third bake |
|---|---|---|---|
| Melbourne walking, 187 sites | 47 (74) | 48 (82) | 63 (91) |
| Melbourne riding | 23 of 66 (34) | 19 of 79 (33) | 26 (45) |
| Sydney walking, 123 | 72 (99) | 75 (100) | 47 (65) |
| Sydney riding, 110 | 63 (80) | 64 (79) | 60 (86) |

Ranks on the third bake: Melbourne walking 0.70, riding 0.68; Sydney walking 0.85, riding 0.75. Medians, model over
count: 0.32, 0.21, 0.64, 0.63.

**What a visitor is shown at a counted site**, its own count withheld (the week corrected by every other count, a
weekday over the hours the site counted; "the model alone" is the fitted model before the correction):

| Within ×2 | Model alone | Corrected week |
|---|---|---|
| Melbourne walking, 208 sites | 66 (median 0.38) | 115 (0.69) |
| Melbourne riding, 139 | 43 (0.40) | 57 (0.53) |
| Sydney walking, 122 | 77 (0.66) | 93 (0.97) |
| Sydney riding, 109 | 64 (0.63) | 70 (0.72) |

By the distance to the nearest other count that corrects the week (sites: model alone → corrected):

| Nearest other count | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| under 100 m | 160: 52 → 89 | 49: 12 → 22 | 32: 19 → 25 | 13: 5 → 7 |
| 100 to 250 m | 41: 12 → 22 | 21: 5 → 5 | 51: 33 → 40 | 33: 21 → 23 |
| 250 to 500 m | 6: 2 → 4 | 30: 5 → 8 | 35: 24 → 27 | 52: 29 → 31 |
| 500 to 1,000 m | | 19: 9 → 10 | 4: 1 → 1 | 11: 9 → 9 |
| 1,000 m and over | 1: 0 → 0 | 20: 12 → 12 | | |

On the first round this was 61 to 102 of 209 for Melbourne's walking; it is 66 to 115 of 208 now.

**The Harbour Bridge**: the walkway 6,719 a weekday, 6,478 an average day, against the State's 3,562 (×1.82); the
cycleway 2,375 a weekday, 2,067 an average day, against the State's 1,464 (×1.41). Both within ×2. The City's survey
at the walkway counts about 6,200 a day, which is itself 1.7 times the State's figure.

**The councils.** Walking trips by residents, the components held to the survey: Melbourne 31 of 31 within 20% (×0.95
to ×1.12), Sydney 33 of 33 (×0.94 to ×1.06). Weekday kilometres after the correction toward the counts: walking
Melbourne ×1.17, Sydney ×1.11 the survey's; riding ×1.02 and ×1.02.

**Melbourne's walking without counts is below the flat guess.** Left out with their neighbours, 48 of 187 sites come
within ×2, against the flat guess's 63, at a median of 0.32 the count. The model as laid before the fit, every component
at scale one, does better than the fitted model: 71 within ×2, a median of 0.48. So the fit itself pulls the level
down. What I think the cause is (not tested, and nothing was tuned toward it):

- The fit is a least squares on the counts in people, so the largest misses rule it. The walks to and from trains are
  57% of the model at the left-out sites at scale one, and at a few sites by the stations they over-state the count many
  times: the Flinders Lane crossing at Degraves Street counts 6,111 over its hours where the walks to trains at scale one
  are 39,840; State Library's lift entrance on Swanston Street counts 630 against 11,491.
- The fit answers by taking the walks to trains down to between a tenth and a quarter (0.10 to 0.28 by band), the
  walks to trams to almost none, and making up the centre with the components that lie where the busy counters stand
  (the visitors' walks at a thousand to two thousand times their laid level, lunch at up to twice). Every site whose
  walkers are mostly train passengers, away from those few, is then left at a fraction.
- Sydney's fit keeps its trains at 0.27 to 0.42 of their laid level by day and its sites at 0.64 of their counts, with
  75 of 123 within ×2 against the flat guess's 47. Sydney's counts are surveys along streets; Melbourne's are counters at the
  centre's busiest corners and count lines at crossings, beside the stations.

A fit that weighs each site's miss by its count would not let a few stations' crossings set the trains' scale. The
report's log form is such a fit: it puts 99 of 187 within ×2, and lays 16 times the survey's kilometres, so the model
keeps the sum form, which holds them. How to weigh the misses is the fit's choice, for the orchestrator.

**Riders on Melbourne's crossings.** The City of Melbourne counts riders on crossings: 21 count lines in the fit
(Swanston Street's south crossing 1,047 on a weekday) and two in the Kings Domain block. On the second bake 6 of them
were in the fit, set against the carriageway beside them (a median of 2.69 the count), and the rest found no riding
link within reach. On the third the bake opens the crossings to riders on foot (bit 7), the lines find them, and the
model lays almost no one there: a push costs four times a ride, and a rider going on along the street stays on the
carriageway. All 23 are at a model of nought or one rider, and 18 carry their counts on their links in the model's
place. They take Melbourne's riding from 23 of 66 within ×2 to 19 of 79, and its median from 0.47 to 0.21; the
other 58 sites are at 19 within ×2 and a median of 0.43 (60 sites: 23 and 0.46 on the second bake). Whether a count of
riders on a crossing is a rider pushing, a rider riding across where the law allows it, or one leaving a separated lane,
the count does not say; how the push is priced is the orchestrator's, and nothing was tuned.

**Sites where the model lays nothing, their links carrying their counts.** Melbourne walking 6 (among them Southern
Cross Bridge's path, matched to a crossing 23 m off since the first round, and the Myki barriers at Flinders Street's
underpass, now on a path the compass names); Melbourne riding 20 (the crossings above, and two more); Sydney walking 2
(St James Road's north side, now on its footpath, where the model lays nobody, and Craigend Road); Sydney riding 2.

### The third bake's tables

#### Melbourne (network 3e57552e56, city 9a69060edf)

Riders walk their bicycles on 586,176 links, those the bake marks.

**Walking.** Kept: the sum form. Sites matched 227, in the fit 187, held out 36, thin 13.

| Sites the fit was not shown | Sites | Within ×2 | Baseline within ×2 | Within ×3 | Baseline within ×3 | Rank | Median model/count |
|---|---|---|---|---|---|---|---|
| left out with their neighbours | 187 | 48 of 187 (26%) | 63 of 187 (34%) | 82 of 187 (44%) | 91 of 187 (49%) | 0.70 | 0.32 |
| a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting | 22 | 12 of 22 (55%) | 0 of 22 (0%) | 18 of 22 (82%) | 5 of 22 (23%) | 0.38 | 0.61 |
| far from a centre: Casey, never shown to the fit | 5 | 0 of 5 (0%) | 1 of 5 (20%) | 2 of 5 (40%) | 1 of 5 (20%) | 0.20 | 0.18 |
| every site the fit was not shown | 214 | 60 of 214 (28%) | 64 of 214 (30%) | 102 of 214 (48%) | 97 of 214 (45%) | 0.72 | 0.36 |

| Left out, by the model's people an average weekday | Sites | Within ×2 | Within ×3 | Over-stated |
|---|---|---|---|---|
| under 300 | 27 | 2 | 4 | 3 |
| 300 to 1,000 | 41 | 12 | 19 | 12 |
| 1,000 to 3,000 | 67 | 19 | 33 | 11 |
| 3,000 to 10,000 | 47 | 15 | 25 | 9 |
| 10,000 to 30,000 | 1 | 0 | 1 | 0 |

| Form | Left out within ×2 | Held out within ×2 | All within ×2 | Median | Weekday km against the survey |
|---|---|---|---|---|---|
| sum | 48 of 187 (26%) | 12 of 27 (44%) | 60 of 214 (28%) | 0.36 | ×1.00 |
| log | 99 of 187 (53%) | 18 of 27 (67%) | 117 of 214 (55%) | 0.82 | ×16.34 |

Scales (sum form), by band: `walk.rail` night 0.102, am 0.108, mid 0.245, pm 0.208, eve 0.189, saturday 0.282, sunday 0.252; `walk.tram` night 0, am 0.076, mid 0, pm 0, eve 0, saturday 0, sunday 0; `walk.bus` night 0, am 0, mid 0, pm 0, eve 0, saturday 0, sunday 0; `walk.lunch` night 0, am 1.89, mid 0.487, pm 0.0202, eve 0, saturday 0, sunday 0; `walk.amenity` night 0, am 0, mid 0, pm 0, eve 0, saturday 11.1, sunday 18.8; `walk.visitors` night 2.45e+03, am 1.74e+03, mid 1.01e+03, pm 1.62e+03, eve 1.01e+03, saturday 1.31e+03, sunday 1.1e+03

Kilometres on an average weekday: survey 2,541,178, model 2,982,735 (×1.17; before the correction toward the counts ×1.00). By council, within 20%: 22 of 31; lowest Glen Eira ×0.73, highest Melbourne ×3.87.

The week: 3,523,637 links, 48 classes, observed 214, tied 75,385. Sites where the model laid nothing, their links carrying their count: Flinders Underpass - Myki Barriers (24,591); Southern Cross Bridge, path (43,674); Edge, Marina, path, Left (2,837); Edge, Marina, path, Right (2,327); St Kilda Rd, crossing (420); Berwick Village, West End of Blackburne Square: West End of Blackburne Square (2,187).

What a visitor is shown at a counted site, its own count withheld (a weekday over its counted hours): the model alone 66 of 208 (32%) within ×2, median 0.38; the week corrected by the other counts 115 of 208 (55%), median 0.69.

| Walking: the nearest other count | Sites | Model alone within ×2 | Corrected week within ×2 |
|---|---|---|---|
| 0 to 100 m | 160 | 52 | 89 |
| 100 to 250 m | 41 | 12 | 22 |
| 250 to 500 m | 6 | 2 | 4 |
| 1,000 m and over | 1 | 0 | 0 |

| Walking: the ten busiest links | People an average weekday | Kind | Nearest named place |
|---|---|---|---|
| 1 | 36,178 | footpath | Town Hall (West) (11 m) |
| 2 | 34,430 | footpath | Flinders La-Swanston St (West) (19 m) |
| 3 | 29,678 | footpath | QV2 Apartments, 300 Swanston Street (2 m) |
| 4 | 25,581 | footpath | Spencer St-Collins St (North) (22 m) |
| 5 | 24,346 | path | Princes Bridge (7 m) |
| 6 | 24,346 | footpath | Building 80 RMIT (2 m) |
| 7 | 23,169 | footpath | 368 Elizabeth Street (7 m) |
| 8 | 22,050 | footpath | 124 Elizabeth Street (73 m) |
| 9 | 22,050 | path | Bourke Street Mall (North) (14 m) |
| 10 | 19,971 | footpath | Melbourne Central-Elizabeth St (East) (14 m) |

| Walking: worst sites the fit was not shown | Set | Count a weekday | Model | Model/count | Links |
|---|---|---|---|---|---|
| COM Pole 2837 - Boyd Park | left out | 2,112 | 0 | 0.00 | footpath |
| Flinders Underpass - Myki Barriers | left out | 10,734 | 0 | 0.00 | path |
| Southern Cross Bridge, path | left out | 17,033 | 0 | 0.00 | crossing |
| Arden Station, path, steps | left out | 1,080 | 0 | 0.00 | path |
| Edge, Marina, path, Left | left out | 1,000 | 0 | 0.00 | path |
| Edge, Marina, path, Right | left out | 813 | 0 | 0.00 | path |
| St Kilda Rd, crossing | a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting | 93 | 0 | 0.00 | crossing |
| Berwick Village, West End of Blackburne Square: West End of Blackburne Square | far from a centre: Casey, never shown to the fit | 627 | 0 | 0.00 | path |
| Capital City Trail, path | left out | 394 | 1 | 0.00 | path |
| Arden Station, entrance, south | left out | 1,105 | 4 | 0.00 | path, path |
| Arden Station, path, split1 | left out | 1,073 | 4 | 0.00 | path, path |
| Boathouse Dr, path | left out | 997 | 5 | 0.01 | path |
| Royal Park, East | left out | 277 | 3 | 0.01 | path |
| Arden Station, entrance, north | left out | 320 | 4 | 0.01 | path |
| Narre Warren Village, Rebound Ct South Side: People moving from Rebound Ct toward Webb street | far from a centre: Casey, never shown to the fit | 769 | 11 | 0.01 | footpath |

**Riding.** Kept: the sum form. Sites matched 186, in the fit 79, held out 81, thin 27.

| Sites the fit was not shown | Sites | Within ×2 | Baseline within ×2 | Within ×3 | Baseline within ×3 | Rank | Median model/count |
|---|---|---|---|---|---|---|---|
| left out with their neighbours | 79 | 19 of 79 (24%) | 26 of 79 (33%) | 33 of 79 (42%) | 45 of 79 (57%) | 0.68 | 0.21 |
| Super Tuesday 2017: a check, never shown to the fit | 46 | 6 of 46 (13%) | 28 of 46 (61%) | 13 of 46 (28%) | 41 of 46 (89%) | 0.62 | 0.23 |
| a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting | 5 | 0 of 5 (0%) | 1 of 5 (20%) | 1 of 5 (20%) | 2 of 5 (40%) | 0.62 | 2.39 |
| far from a centre: the State's counters more than 4 km out, never shown to the fit | 29 | 19 of 29 (66%) | 14 of 29 (48%) | 22 of 29 (76%) | 18 of 29 (62%) | 0.64 | 1.13 |
| every site the fit was not shown | 159 | 44 of 159 (28%) | 69 of 159 (43%) | 69 of 159 (43%) | 106 of 159 (67%) | 0.55 | 0.32 |

Matched to no link: 23 sites: William St, Crossing (nearest 55 m); La Trobe St, East, Crossing (nearest 42 m); La Trobe St, West, Crossing (nearest 69 m); Southern Cross Bridge, path (nearest 90 m); Powlett Park, gym West (nearest 51 m); Powlett Park, gym North (nearest 49 m); Powlett Park, gym East (nearest 43 m); Swanston St, road, crossing (nearest 74 m); St Kilda Rd, crossing (nearest 42 m); Countline 1 (nearest 113 m); Flinders Ln, crossing (nearest 90 m); Koonung Trail 44 m Ne Of Clifton St (nearest 56 m); Powlett Park, 2 count lines (path, path) (nearest 49 m); Docklands, path (nearest 50 m); Arts Centre, path (nearest 149 m); Man With The Donkey, 4 count lines (path, path, path, path) (nearest 70 m); Garden Courtyard, 3 count lines (path, path, path) (nearest 82 m); Legacy Garden Of Aprecciation, 4 count lines (path, path, path, path) (nearest 23 m); Shrine Of Remembrance, 4 count lines (path, path, path, path) (nearest 114 m); Shrine Of Remembrance, path, southwest (nearest 120 m); Shrine Of Remembrance, 2 count lines (path, path) (nearest 116 m); Shrine Of Remembrance, 2 count lines (path, path) (nearest 144 m); St Kilda Rd, cycle (nearest 17 m).

| Left out, by the model's people an average weekday | Sites | Within ×2 | Within ×3 | Over-stated |
|---|---|---|---|---|
| under 300 | 29 | 1 | 7 | 1 |
| 300 to 1,000 | 20 | 9 | 15 | 4 |
| 1,000 to 3,000 | 13 | 9 | 11 | 4 |

| Form | Left out within ×2 | Held out within ×2 | All within ×2 | Median | Weekday km against the survey |
|---|---|---|---|---|---|
| sum | 19 of 79 (24%) | 25 of 80 (31%) | 44 of 159 (28%) | 0.32 | ×1.00 |
| log | 39 of 79 (49%) | 34 of 80 (42%) | 73 of 159 (46%) | 0.70 | ×4.96 |

Scales (sum form), by band: `ride.work` night 0.177, am 0.0221, mid 0, pm 0.033, eve 0.386, saturday 0, sunday 0; `ride.errands` night 0, am 0, mid 0, pm 0, eve 0, saturday 0, sunday 0; `ride.recreation` night 1.19, am 4.28, mid 2.24, pm 2.06, eve 1.4, saturday 2.07, sunday 2.07

Kilometres on an average weekday: survey 852,301, model 870,490 (×1.02; before the correction toward the counts ×1.00). By council, within 20%: 8 of 31; lowest Cardinia ×0.36, highest Melbourne ×3.00.

The week: 1,533,141 links, 24 classes, observed 108, tied 55,151. Sites where the model laid nothing, their links carrying their count: Swanston, crossing (926); Albert St, corssing, west (262); Claredon St, crossing, north (597); Albert St, corssing, west (107); Swanston St, crossing, top (433); La Trobe St, crossing (266); Exhibition St, crossing (618); Swanston St, crossing, south (2,473); Franklin St, crossing, west (583); Abbotsford St, crossing, east (221); Abbotsford St, crossing, north (154); Domain Rd, crossing (507); St Kilda Rd, crossing (38); Swanston St, crossing (148); Victoria St, crossing (591); Elizabeth St, crossing (790); Arden St, crossing (26); Leveson St, crossing (23); Moreland Street, Footscray 6 m From Napier Street (334); Edge, 2 count lines (path, path) (195).

What a visitor is shown at a counted site, its own count withheld (a weekday over its counted hours): the model alone 43 of 139 (31%) within ×2, median 0.40; the week corrected by the other counts 57 of 139 (41%), median 0.53.

| Riding: the nearest other count | Sites | Model alone within ×2 | Corrected week within ×2 |
|---|---|---|---|
| 0 to 100 m | 49 | 12 | 22 |
| 100 to 250 m | 21 | 5 | 5 |
| 250 to 500 m | 30 | 5 | 8 |
| 500 to 1,000 m | 19 | 9 | 10 |
| 1,000 m and over | 20 | 12 | 12 |

| Riding: the ten busiest links | People an average weekday | Kind | Nearest named place |
|---|---|---|---|
| 1 | 5,512 | cycleway | La Trobe [E], Capital City Trail/Harbour Esp [S], Capital City Trail/Harbour Esp [N] (16 m) |
| 2 | 4,992 | shared | Capital City Trail, 3 count lines (path, road, cycle lane) (130 m) |
| 3 | 3,709 | shared | Moonee Pondscreek, 3 count lines (path, path, path) (25 m) |
| 4 | 3,709 | shared | ICR Trail, 4 count lines (path, path, path, path) (16 m) |
| 5 | 3,042 | crossing | near Dudley St/Footscray Rd (55 m) |
| 6 | 2,895 | shared | near Lygon St/Brunswick Rd (145 m) |
| 7 | 2,755 | shared | ICR Trail, 4 count lines (path, path, path, path) (174 m) |
| 8 | 2,755 | shared | Capital City Trail Footscray Rd Se Of Exit Ramp From City Link (137 m) |
| 9 | 2,622 | shared | near Gadd St/St Georges Rd (stop 31) (24 m) |
| 10 | 2,622 | shared | near Park St/Rathdowne St (49 m) |

| Riding: worst sites the fit was not shown | Set | Count a weekday | Model | Model/count | Links |
|---|---|---|---|---|---|
| Swanston, crossing | left out | 353 | 0 | 0.00 | crossing |
| Albert St, corssing, west | left out | 126 | 0 | 0.00 | crossing |
| Claredon St, crossing, north | left out | 309 | 0 | 0.00 | crossing |
| Albert St, corssing, west | left out | 51 | 0 | 0.00 | crossing |
| Swanston St, crossing, top | left out | 190 | 0 | 0.00 | crossing |
| La Trobe St, crossing | left out | 87 | 0 | 0.00 | crossing |
| Exhibition St, crossing | left out | 304 | 0 | 0.00 | crossing |
| Swanston St, crossing, south | left out | 1,047 | 0 | 0.00 | crossing |
| Franklin St, crossing, west | left out | 197 | 0 | 0.00 | crossing |
| Abbotsford St, crossing, east | left out | 96 | 0 | 0.00 | crossing |
| Abbotsford St, crossing, north | left out | 75 | 0 | 0.00 | crossing |
| Domain Rd, crossing | a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting | 168 | 0 | 0.00 | crossing |
| St Kilda Rd, crossing | a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting | 10 | 0 | 0.00 | crossing |
| Swanston St, crossing | left out | 72 | 0 | 0.00 | crossing |
| Victoria St, crossing | left out | 189 | 0 | 0.00 | crossing |

Walking trips by residents, the components held to the survey against the survey's total: 31 of 31 councils within 20% (lowest 0.95, highest 1.12). With the fitted walks between shops, to lunch and between the places visitors go, at their origins: lowest ×1.18, highest ×3.06.

#### Sydney (network bff7efaae5, city c2e598723d)

Riders walk their bicycles on 360,118 links, those the bake marks.

**Walking.** Kept: the sum form. Sites matched 133, in the fit 123, held out 10, thin 0. Bands borrowed from Melbourne: night.

| Sites the fit was not shown | Sites | Within ×2 | Baseline within ×2 | Within ×3 | Baseline within ×3 | Rank | Median model/count |
|---|---|---|---|---|---|---|---|
| left out with their neighbours | 123 | 75 of 123 (61%) | 47 of 123 (38%) | 100 of 123 (81%) | 65 of 123 (53%) | 0.85 | 0.64 |
| far from a centre: the State's old cycle counters, never shown to the fit | 9 | 5 of 9 (56%) | 0 of 9 (0%) | 6 of 9 (67%) | 0 of 9 (0%) | 0.41 | 1.79 |
| one City of Sydney automatic counter, chosen before fitting | 1 | 0 of 1 (0%) | 1 of 1 (100%) | 0 of 1 (0%) | 1 of 1 (100%) |  | 0.16 |
| every site the fit was not shown | 133 | 80 of 133 (60%) | 48 of 133 (36%) | 106 of 133 (80%) | 66 of 133 (50%) | 0.86 | 0.66 |

| Left out, by the model's people an average weekday | Sites | Within ×2 | Within ×3 | Over-stated |
|---|---|---|---|---|
| under 300 | 1 | 0 | 0 | 0 |
| 300 to 1,000 | 9 | 2 | 5 | 1 |
| 1,000 to 3,000 | 38 | 23 | 30 | 10 |
| 3,000 to 10,000 | 38 | 27 | 32 | 7 |
| 10,000 to 30,000 | 22 | 12 | 20 | 7 |
| over 30,000 | 13 | 11 | 13 | 4 |

| Form | Left out within ×2 | Held out within ×2 | All within ×2 | Median | Weekday km against the survey |
|---|---|---|---|---|---|
| sum | 75 of 123 (61%) | 5 of 10 (50%) | 80 of 133 (60%) | 0.66 | ×1.00 |
| log | 87 of 123 (71%) | 1 of 10 (10%) | 88 of 133 (66%) | 0.98 | ×15.92 |

Carried over before Sydney's sites were let in (Melbourne's fit, fit-3e57552e56.json): sum form 55 of 133 (41%) within ×2, median 0.49; log form 78 of 133 (59%) within ×2, median 0.91.

Scales (sum form), by band: `walk.rail` night 0.102, am 0.398, mid 0.273, pm 0.423, eve 0.155, saturday 0.0681, sunday 0; `walk.tram` night 0, am 0.789, mid 3.53, pm 3.41, eve 6.07, saturday 4.82, sunday 5.62; `walk.bus` night 0, am 0.364, mid 0, pm 0, eve 0, saturday 0, sunday 0; `walk.lunch` night 0, am 0, mid 0.425, pm 0, eve 0, saturday 0, sunday 0; `walk.amenity` night 0, am 125, mid 57.7, pm 30.4, eve 0, saturday 68.4, sunday 74.6; `walk.visitors` night 2.46e+03, am 525, mid 0, pm 0, eve 0, saturday 0, sunday 0

Kilometres on an average weekday: survey 4,332,664, model 4,800,520 (×1.11; before the correction toward the counts ×1.00). By council, within 20%: 19 of 33; lowest Wollondilly ×0.59, highest Sydney ×2.57.

The week: 2,020,874 links, 48 classes, observed 256, tied 74,779. Sites where the model laid nothing, their links carrying their count: St James Road, North side, between Hospital Road and Macquarie Street (14,565); Craigend Road, South side, between Nimrod Street and Surry Street (1,692).

What a visitor is shown at a counted site, its own count withheld (a weekday over its counted hours): the model alone 77 of 122 (63%) within ×2, median 0.66; the week corrected by the other counts 93 of 122 (76%), median 0.97.

| Walking: the nearest other count | Sites | Model alone within ×2 | Corrected week within ×2 |
|---|---|---|---|
| 0 to 100 m | 32 | 19 | 25 |
| 100 to 250 m | 51 | 33 | 40 |
| 250 to 500 m | 35 | 24 | 27 |
| 500 to 1,000 m | 4 | 1 | 1 |

| Walking: the ten busiest links | People an average weekday | Kind | Nearest named place |
|---|---|---|---|
| 1 | 72,357 | footpath | George Street, Intersection of George Street and Liverpool Street (15 m) |
| 2 | 68,861 | path | Foveaux Street, Between Terry Street and Elizabeth Street (115 m) |
| 3 | 53,760 | crossing | George Street, Between Goulburn Street and Liverpool Street (51 m) |
| 4 | 51,164 | footpath | Park Street, Between George Street and Pitt Street (44 m) |
| 5 | 51,164 | mall | Pitt Street Mall, Between King Street and Market Street (95 m) |
| 6 | 48,692 | footpath | Market Street, Between York Street and George Street (52 m) |
| 7 | 46,340 | path | near Pitt St at Barlow St, HAYMARKET (73 m) |
| 8 | 44,101 | crossing | George Street, Between Park Street and Bathurst Street (69 m) |
| 9 | 39,944 | path | George Street, Intersection of George Street and Wynyard Street (45 m) |
| 10 | 39,944 | footpath | George Street, Intersection of George Street and Liverpool Street (147 m) |

Harbour Bridge, walking: the model 6,719 a weekday, 6,478 an average day; the State 3,562 (walkway: "1.3 million pedestrians" a year (TfNSW page; research-sydney.md), over 365 days): ×1.82.

| Walking: worst sites the fit was not shown | Set | Count a weekday | Model | Model/count | Links |
|---|---|---|---|---|---|
| St James Road, North side, between Hospital Road and Macquarie Street | left out | 6,045 | 0 | 0.00 | footpath |
| Craigend Road, South side, between Nimrod Street and Surry Street | left out | 582 | 0 | 0.00 | footpath |
| Rozelle Bay, Walking path at Jubilee Park | left out | 3,354 | 0 | 0.00 | shared |
| Falcon St Pedestrian Bridge , Cammeray | far from a centre: the State's old cycle counters, never shown to the fit | 18 | 685 | 38.03 | path |
| Circular Quay, By Oz Jet Boating, Circular Quay East | left out | 36,212 | 1,388 | 0.04 | mall |
| Hyde Park, Near corner of Park Street and Elizabeth Street | left out | 3,784 | 292 | 0.08 | shared |
| M4 Cycleway Holroyd (Western approach @Fox Street) | far from a centre: the State's old cycle counters, never shown to the fit | 13 | 143 | 11.01 | shared |
| Harbour Bridge, South end, pedestrian path | left out | 6,236 | 750 | 0.12 | path |
| Ridge St Bridge, North Sydney | far from a centre: the State's old cycle counters, never shown to the fit | 242 | 1,989 | 8.22 | footpath |
| Market Street, Between York Street and George Street | left out | 30,761 | 3,957 | 0.13 | footpath |
| Victoria Street, Between Challis Avenue and Hughes Street | left out | 5,168 | 667 | 0.13 | footpath, footpath |
| Glebe Foreshore Walk, East side, opposite Griffith Place | left out | 3,465 | 523 | 0.15 | shared |
| Argyle Street, Between Harrington Street and George Street | left out | 14,438 | 2,273 | 0.16 | mall |
| Elizabeth Street, Between Market Street and Park Street | one City of Sydney automatic counter, chosen before fitting | 9,298 | 1,485 | 0.16 | footpath |
| Victoria Street, Between Orwell Street and Earl Place | left out | 8,712 | 1,393 | 0.16 | footpath, footpath |

**Riding.** Kept: the sum form. Sites matched 182, in the fit 110, held out 72, thin 0. Bands borrowed from Melbourne: night, mid, eve, saturday, sunday.

| Sites the fit was not shown | Sites | Within ×2 | Baseline within ×2 | Within ×3 | Baseline within ×3 | Rank | Median model/count |
|---|---|---|---|---|---|---|---|
| left out with their neighbours | 110 | 64 of 110 (58%) | 60 of 110 (55%) | 79 of 110 (72%) | 86 of 110 (78%) | 0.75 | 0.63 |
| far from a centre: the State's old cycle counters, never shown to the fit | 34 | 8 of 34 (24%) | 12 of 34 (35%) | 17 of 34 (50%) | 20 of 34 (59%) | 0.53 | 2.53 |
| every site the fit was not shown | 144 | 72 of 144 (50%) | 72 of 144 (50%) | 96 of 144 (67%) | 106 of 144 (74%) | 0.60 | 0.68 |

Matched to no link: 7 sites: Ridge St Bridge, North Sydney (nearest 90 m); Western Sydney Parklands cycleway, near Darling Street, Abbotsbury (nearest 63 m); Parramatta Valley Cycleway, Elizabeth Street Bridge, Parramatta (nearest 50 m); Bike shed, Liverpool Station (Bigge St) (nearest 50 m); Bike shed, Seven Hills Station (Terminus Rd) (nearest 73 m); Bike shed, Sydenham Station, Northern Plaza (nearest 40 m); Bike shed, West Ryde Station (West Parade) (nearest 50 m).

| Left out, by the model's people an average weekday | Sites | Within ×2 | Within ×3 | Over-stated |
|---|---|---|---|---|
| under 300 | 45 | 10 | 20 | 4 |
| 300 to 1,000 | 39 | 31 | 36 | 10 |
| 1,000 to 3,000 | 19 | 17 | 17 | 12 |
| 3,000 to 10,000 | 6 | 6 | 6 | 4 |

| Form | Left out within ×2 | Held out within ×2 | All within ×2 | Median | Weekday km against the survey |
|---|---|---|---|---|---|
| sum | 64 of 110 (58%) | 8 of 34 (24%) | 72 of 144 (50%) | 0.68 | ×1.00 |
| log | 84 of 110 (76%) | 9 of 34 (26%) | 93 of 144 (65%) | 1.22 | ×5.01 |

Carried over before Sydney's sites were let in (Melbourne's fit, fit-3e57552e56.json): sum form 31 of 180 (17%) within ×2, median 0.24; log form 92 of 180 (51%) within ×2, median 1.05.

Scales (sum form), by band: `ride.work` night 0.3, am 0.23, mid 0, pm 0.529, eve 0.659, saturday 0, sunday 0; `ride.errands` night 0, am 1.52, mid 0, pm 3.83, eve 0, saturday 0, sunday 0; `ride.recreation` night 2.01, am 3.35, mid 3.64, pm 0, eve 2.39, saturday 3.36, sunday 3.36

Kilometres on an average weekday: survey 946,540, model 963,342 (×1.02; before the correction toward the counts ×1.00). By council, within 20%: 26 of 33; lowest Wollondilly ×0.55, highest Sydney ×2.10.

The week: 977,090 links, 24 classes, observed 722, tied 54,040. Sites where the model laid nothing, their links carrying their count: Intersection of George Street, Margaret Street and Curtin Place (205); Falcon St Pedestrian Bridge , Cammeray (11).

What a visitor is shown at a counted site, its own count withheld (a weekday over its counted hours): the model alone 64 of 109 (59%) within ×2, median 0.63; the week corrected by the other counts 70 of 109 (64%), median 0.72.

| Riding: the nearest other count | Sites | Model alone within ×2 | Corrected week within ×2 |
|---|---|---|---|
| 0 to 100 m | 13 | 5 | 7 |
| 100 to 250 m | 33 | 21 | 23 |
| 250 to 500 m | 52 | 29 | 31 |
| 500 to 1,000 m | 11 | 9 | 9 |

| Riding: the ten busiest links | People an average weekday | Kind | Nearest named place |
|---|---|---|---|
| 1 | 9,044 | cycleway | Intersection of Murray Street, Union Street, Pyrmont Bridge and Darling Drive (38 m) |
| 2 | 5,512 | shared | Intersection of Anzac Parade, Cleveland Street and Lang Road (108 m) |
| 3 | 4,303 | shared | Intersection of Oxford Street, Bourke Street and Flinders Street (19 m) |
| 4 | 3,709 | cycleway | near Harris St after Pyrmont Bridge Rd, PYRMONT (169 m) |
| 5 | 3,709 | shared | Intersection of Oxford Street, Bourke Street and Flinders Street (184 m) |
| 6 | 3,530 | cycleway | Intersection of Oxford Street, Bourke Street and Flinders Street (176 m) |
| 7 | 3,530 | cycleway | Intersection of Liverpool Street, College Street, Wentworth Avenue and Oxford Street (48 m) |
| 8 | 3,530 | mall | near Murray St opp Pyrmont Bay Light Rail, SYDNEY (250 m) |
| 9 | 3,359 | crossing | Intersection of Oxford Street, Moore Park Road, Carrington Drive, Parkes Drive and Lang Road (39 m) |
| 10 | 3,359 | shared | near Oxford St at Riley St, DARLINGHURST (36 m) |

Harbour Bridge, riding: the model 2,375 a weekday, 2,067 an average day; the State 1,464 (cycleway, average day of 2019 (TfNSW permanent counter; research-sydney.md)): ×1.41.

| Riding: worst sites the fit was not shown | Set | Count a weekday | Model | Model/count | Links |
|---|---|---|---|---|---|
| Intersection of George Street, Margaret Street and Curtin Place | left out | 205 | 0 | 0.00 | street, street |
| Falcon St Pedestrian Bridge , Cammeray | far from a centre: the State's old cycle counters, never shown to the fit | 11 | 0 | 0.00 | street |
| Intersection of Missenden Road and King Street | left out | 215 | 1 | 0.01 | street, street, street |
| Crestwood Reserve cycleway, near Merindah Road, Baulkham Hills | far from a centre: the State's old cycle counters, never shown to the fit | 2 | 168 | 84.02 | shared |
| Intersection of Ultimo Road and Thomas Street | left out | 155 | 2 | 0.01 | street, street, street |
| Captain Cook Bridge cycleway, near Taren Point Road, Taren Point | far from a centre: the State's old cycle counters, never shown to the fit | 144 | 4 | 0.03 | street, cycleway, shared |
| Intersection of Riley Street and Devonshire Street | left out | 238 | 7 | 0.03 | shared, street, street |
| Intersection of Parramatta Road and Mallett Street | left out | 158 | 6 | 0.04 | street, street, street |
| Sydney Olympic Park to Parramatta cycleway, near Wigram Street, Harris Park | far from a centre: the State's old cycle counters, never shown to the fit | 28 | 643 | 22.95 | shared |
| Intersection of Macquarie Street and Bent Street | left out | 399 | 19 | 0.05 | street, street, street |
| Intersection of Hickson Road and Towns Place | left out | 276 | 13 | 0.05 | street, street, street |
| Iron Cove Bridge cycleway, near King George Park, Rozelle | far from a centre: the State's old cycle counters, never shown to the fit | 487 | 27 | 0.06 | shared |
| Intersection of Anzac Parade, Alison Road and Dacey Avenue | left out | 1,041 | 73 | 0.07 | street, street, street |
| Intersection of Pyrmont Bridge Road and Harris Street | left out | 596 | 46 | 0.08 | street, street, street |
| Intersection of Bay Street, William Henry Street, Wentworth Park entrance and Wentworth Park Road | left out | 169 | 15 | 0.09 | street, street, street |

Walking trips by residents, the components held to the survey against the survey's total: 33 of 33 councils within 20% (lowest 0.94, highest 1.06). With the fitted walks between shops, to lunch and between the places visitors go, at their origins: lowest ×1.35, highest ×7.34.

## Results

These tables are the first round's code (4dd0d10) on N's second bakes, kept for the record. The third bakes', run with
the review of c82caf4's mends, are in the sections above, and replace them.

On N's second bakes: Melbourne network df09d54cbc (city 30281ba2ee, written ba0e060720), Sydney f7047bcaf9 (city
7eae6431e1, written 6e5a7571cb). Every figure is in `.geo/<city>/movement/model/report-<network>.json`.

**The two bakes.** N's second bakes laid the malls down their middles at their width and gave the stations their nodes;
46 of Sydney's tiles and 37 of Melbourne's changed. The test moved little:

| Left out with their neighbours, within ×2 (×3) | First bakes (e7c44749e1, d99ae04c25) | Second bakes |
|---|---|---|
| Melbourne walking, 187 sites | 52 (81) | 55 (87) |
| Melbourne riding, 63 | 25 (33) | 23 (32) |
| Sydney walking, 123 | 63 (88) | 63 (87) |
| Sydney riding, 110 | 48 (67) | 48 (67) |
| Harbour Bridge cycleway, an average day | 1,608 (×1.10) | 1,600 (×1.09) |
| Harbour Bridge walkway | 5,349 (×1.50) | 5,284 (×1.48) |

### The test

Sites the fit was not shown, people on an average weekday. "Left out" are the fitted sites, each predicted by a fit that
left it out together with its neighbours within 250 m; the other rows were never shown to any fit.

| Melbourne, walking (sum form kept) | Sites | Within ×2 | Within ×3 | Median model/count |
|---|---|---|---|---|
| left out with their neighbours | 187 | 55 (29%) | 87 (47%) | 0.35 |
| Kings Domain and St Kilda Road, chosen before fitting | 22 | 7 (32%) | 15 (68%) | 0.42 |
| Casey, far from a centre | 6 | 1 (17%) | 2 (33%) | 0.51 |

| Melbourne, riding (sum form kept) | Sites | Within ×2 | Within ×3 | Median |
|---|---|---|---|---|
| left out with their neighbours | 63 | 23 (37%) | 32 (51%) | 0.56 |
| Super Tuesday 2017, a check | 46 | 24 (52%) | 29 (63%) | 0.51 |
| the State's counters more than 4 km out | 29 | 20 (69%) | 23 (79%) | 1.16 |
| Kings Domain and St Kilda Road | 2 | 0 | 0 | 8.67 |

| Sydney, walking (sum form kept) | Sites | Within ×2 | Within ×3 | Median |
|---|---|---|---|---|
| left out with their neighbours | 123 | 63 (51%) | 87 (71%) | 0.79 |
| the State's old cycle counters (walkers on shared paths) | 9 | 2 (22%) | 4 (44%) | 4.35 |
| one City of Sydney automatic counter, chosen before fitting | 1 | 0 | 0 | 0.22 |

| Sydney, riding (sum form kept) | Sites | Within ×2 | Within ×3 | Median |
|---|---|---|---|---|
| left out with their neighbours | 110 | 48 (44%) | 67 (61%) | 0.54 |
| the State's old cycle counters | 34 | 6 (18%) | 13 (38%) | 3.61 |

**By band of volume**, left out with their neighbours: sites, within ×2, within ×3, and how many the model over-states.
The bands are people a day at the site on an average weekday.

| Walking | Melbourne | Sydney |
|---|---|---|
| under 300 | 16, 5, 8, 12 | |
| 300 to 1,000 (Sydney: under 1,000) | 26, 12, 17, 9 | 10, 1, 2, 9 |
| 1,000 to 3,000 | 40, 16, 20, 11 | 17, 9, 15, 8 |
| 3,000 to 10,000 | 56, 15, 29, 6 | 47, 26, 34, 16 |
| 10,000 to 30,000 | 47, 7, 12, 1 | 25, 17, 23, 9 |
| over 30,000 | 2, 0, 1, 0 | 24, 10, 13, 4 |

| Riding | Melbourne | Sydney |
|---|---|---|
| under 300 | 14, 1, 5, 7 | 43, 13, 21, 9 |
| 300 to 1,000 | 19, 10, 10, 7 | 46, 21, 28, 14 |
| 1,000 to 3,000 | 27, 10, 15, 3 | 20, 14, 18, 8 |
| 3,000 to 10,000 | 3, 2, 2, 0 | 1, 0, 0, 0 |

**The two forms against the survey's kilometres.** The plan asks for the sum and the log form to be compared on the
sites left out. The log form is the closer to the counts in three of the four, and lays 2 to 26 times the kilometres the
survey's residents walk or ride; the model keeps the sum form (`KM_WITHIN`, fault 5).

| | Sum: left out within ×2 | Sum: weekday km / survey | Log: left out within ×2 | Log: weekday km / survey |
|---|---|---|---|---|
| Melbourne walking | 55 of 187 (29%) | ×1.00 | 85 of 187 (45%) | ×19.5 |
| Melbourne riding | 23 of 63 (37%) | ×1.00 | 20 of 63 (32%) | ×2.21 |
| Sydney walking | 63 of 123 (51%) | ×1.00 | 83 of 123 (67%) | ×25.8 |
| Sydney riding | 48 of 110 (44%) | ×1.00 | 83 of 110 (75%) | ×3.77 |

**Carried over.** Sydney's sites scored with Melbourne's fit, before any was let in: walking, sum form 58 of 133 (44%)
within ×2 (median 0.64), log 63 of 133 (47%); riding, sum 52 of 180 (29%, median 0.50), log 88 of 180 (49%). Sydney's own
fit then takes Melbourne's scales only for the bands its counts do not reach (walking: night; riding: night, midday, late,
Saturday, Sunday).

**Against the literature.** Sevtsuk's own parameters on central Melbourne, left out the same way, came within a factor of
two at 62% of the counters in the log form and 71% in the linear (the first test, below). Sydney's walking (51%, and 71%
within three) is near that; Melbourne's (29%) is not, and the gap is in the busy centre: of the 49 sites counting more
than 10,000 a day, 7 are within a factor of two and 48 are under-stated. That is a finding, not a reason to tune (below).

### The busiest links

People on an average weekday, both ways, after the correction toward the counts; the place is the nearest count site or
stop the report knows, and the ten are at least 150 m apart.

| | Melbourne, walking | Sydney, walking |
|---|---|---|
| 1 | Swanston St at the Town Hall, 38,014 | Park St, George St to Pitt St, 62,369 |
| 2 | Swanston St at QV, 34,430 | Pitt Street Mall, 62,369 |
| 3 | Collins St at Spencer St, 28,244 | Market St, York St to George St, 44,101 |
| 4 | the Yarra Promenade, east, 25,581 | Circular Quay East, 44,101 |
| 5 | Bourke Street Mall, 24,346 | George St, Barlow St to Hay St, 41,971 |
| 6 | Elizabeth St at 124, 23,169 | George St, Goulburn St to Liverpool St, 39,944 |
| 7 | the Yarra Promenade, west, 23,169 | Druitt St, Clarence St to York St, 34,430 |
| 8 | Swanston St at Flinders La, 19,007 | George St, Barlow St to Hay St, 29,678 |
| 9 | Bourke St at Spencer St, 18,088 | Martin Place, Castlereagh St to Pitt St, 28,244 |
| 10 | Melbourne Central, 17,215 | George St at Park St, crossing, 28,244 |

| | Melbourne, riding | Sydney, riding |
|---|---|---|
| 1 | the Capital City Trail, 4,751 | Pyrmont Bridge at Murray St, 4,992 |
| 2 | Footscray Rd's path at Dudley St, 3,197 | Liverpool St's cycleway at George St, 3,897 |
| 3 | the Capital City Trail at Harbour Esplanade, 2,755 | Pyrmont Bridge, 3,359 |
| 4 | St Georges Rd's path at Gadd St, 2,622 | Moore Park at Oxford St, 3,197 |
| 5 | near Lygon St and Brunswick Rd, 2,496 | Anzac Pde at Moore Park Rd, 3,042 |
| 6 | St Georges Rd's path at Bird Ave, 2,496 | Pyrmont Bay, 2,895 |
| 7 | St Georges Rd's path at Gladstone Ave, 2,496 | Anzac Pde at Cleveland St, 2,755 |
| 8 | St Georges Rd's path at Normanby Ave, 2,496 | Liverpool St at George St, 2,755 |
| 9 | near Nicholson St and Holden St, 2,375 | Oxford St at Bourke St, 2,622 |
| 10 | near Park St and Amess St, 2,375 | Liverpool St at College St, 2,375 |

### Where the model is worst

The maps colour every site the fit was not shown by the model over its count, from deep blue (an eighth of the count or
less) through white (right) to red (eight times or more), and name the fifteen furthest off. Grey lines are the streets.

| | Whole city | Within 4 km of the centre |
|---|---|---|
| Melbourne, walking | ![](model-maps/melbourne-walk.png) | ![](model-maps/melbourne-walk-centre.png) |
| Melbourne, riding | ![](model-maps/melbourne-ride.png) | ![](model-maps/melbourne-ride-centre.png) |
| Sydney, walking | ![](model-maps/sydney-walk.png) | ![](model-maps/sydney-walk-centre.png) |
| Sydney, riding | ![](model-maps/sydney-ride.png) | ![](model-maps/sydney-ride-centre.png) |

What the maps show:

- **Both centres are blue.** Nearly every counter in Melbourne's Hoddle Grid and along Swanston Street is under-stated,
  most by a half to an eighth; the busiest are the worst: Bourke Street Mall counts 21,860 a day, the fit that left it
  out laid 1,169. Sydney's core is the same on a smaller scale (George Street at Park Street 67,071 against 3,373;
  Circular Quay 36,212 against 1,741), and the ring round it, from Glebe and Newtown to Surry Hills, is mostly red:
  over-stated.
- **Sites the model lays nothing on.** Six walking sites in Melbourne read zero: the Southern Cross Bridge's crossing
  (17,033 a day), Swanston Street's path on the right-hand side (17,437), Arden Station's steps, the Edge at the marina
  (two), a crossing of St Kilda Road (93); in Sydney, Craigend Road's south side (582) and the walking path at Jubilee
  Park (3,354). Each lies on a way beside another that carries the route (a path beside an inferred footpath, steps
  beside a ramp). A route takes the cheaper of two parallels, the noise of 15% does not move it to one a few metres
  dearer, and the counter counts the one carrying nothing. Riding: Swanston Street's road at the top (1,329), Moreland
  Street in Footscray (137) and two quiet crossings.
- **Quiet sites over-stated, far ones most.** The State's old cycle counters on outer cycleways (the M4 Cycleway at
  Holroyd, 7 a day; Crestwood Reserve, 2; the Olympic Park to Parramatta cycleway, 28) are over-stated 40 to 125 times;
  the model's riding is nearly all recreation (below), and recreation goes to parks and shore. Casey's Cranbourne
  counter counted under one person a day over its year and the model lays 2,228 there. Under 300 a day, 12 of
  Melbourne's 16 walking sites are over-stated, and under 1,000, 9 of Sydney's 10: as in every published model, the
  quiet links are where it is least sure.
- **Riding into the city from the west.** The Capital City Trail at Footscray Road counts 2,006 riders a day; the fit
  that left it out laid 6. Its riders come from the west to the city, which is riding to work, and the fit gives riding
  to work no weight (below). The Captain Cook Bridge's cycleway counts 144 and the model lays 6 on it, carrying the
  route on the shared path beside it (fault 11).

### Findings

1. **Melbourne's walking is worse than the literature, and the survey's kilometres are why.** Held to VISTA's
   kilometres over the whole city, the fit cannot raise the walks in the centre without raising them everywhere their
   component reaches (the walks between shops run along every strip in the suburbs), so the centre stays at a third of
   its counts. Unheld, the log form reaches 45% within ×2 and lays 20 times the survey's kilometres. The plan says the
   survey totals "hold the suburbs"; held on the suburbs' councils alone, the centre's walks could rise to its counts.
   That is a change to the constraint the plan sets and is left for the orchestrator or Viveka. Why Sydney's walking,
   under the same constraint, comes near the literature was not established.
2. **Riding fits only recreation.** Melbourne's fit gives riding to work and to shops a scale of zero in every band and
   carries all riders as recreation (scales 1.4 to 4.3); Sydney's the same, but for riding to shops in the evening. G's
   journeys to work (simulated until TableBuilder's table arrives) lay at scale one 10 to 20 times the counts on the
   centre's streets and too few on the trails into it, so any weight on them costs the fit more than it gains. The
   riding week's shape through the day comes from the scales by band (morning heavy in Melbourne, evening in Sydney),
   and its `daylight` share is about one in most riding classes. TableBuilder's pairs may change this.
3. **Links that carry nobody.** Within 1.5 km of the centre, 32% of Melbourne's walking links (19% of their length) and
   26% of Sydney's (16%) carry fewer than one person in twenty weekdays (volume byte 0); for riding 56% (49%) and 34%
   (32%). Most lie beside a parallel that carries the route (the sites that read zero, above). A route model with noise
   does not spread people across a street's several mapped ways; a crowd does.
4. **Quiet sites over-stated** (the bands above), as in the literature.
5. **Riding dead ends.** Sydney's network has 6,910 links where riding stops and walking goes on, Melbourne's 8,462. The
   model lets a rider walk a bicycle up to 30 m (fault 8); N may prefer to open the Harbour Bridge's south end in the
   bake (tile −1_1, links 872803810, 1203589280, 422073145). With fault 10 mended the State's old counter on the bridge's
   cycleway reads 3,259 against 1,802 (×1.81) and the City's count at Upper Fort Street 964 against 1,214.

## What was built

All of it is in `tools/movement/`, beside G's and S's code and touching none of it, and in nothing of N's:

| File | What |
|---|---|
| `model.py` | the command: loads, fit, week and write, for one city (`--box` for the centre alone, which never writes) |
| `modellib/network.py` | the baked city's `p` tiles read into arrays: links by tile and id, nodes by key and point |
| `modellib/assign.py` | the bounded searches and the sums over their trees (`_accum.c`, compiled once into `.geo/`) |
| `modellib/trips.py` | G's trip ends and S's stops as masses |
| `modellib/components.py` | the components: what each carries, its decay, reach and rhythm, held to the survey or fitted |
| `modellib/loads.py` | each component laid on the network, cached under a hash of what it depends on; the stops' decays |
| `modellib/counts.py` | C's counts matched to the links they count |
| `modellib/fit.py` | the three forms and the yardsticks, the test with neighbours left out together, the held-out sites, the bands of volume, the record |
| `modellib/observed.py` | whether a counted site's links may be written observed: the page's hours against the counted ones; the counted sites' own classes |
| `modellib/week.py` | each link's hours, the correction toward the counts, the classes, the tide, the bytes |
| `modellib/write.py` | the step after the bake: `w` and `r` replaced, `movement.json`, `meta.json`, and the proof |
| `modellib/report.py` | the busiest places, the councils against the survey, the kilometres against the survey, the Harbour Bridge, the maps of the worst sites |
| `modellib/params.py` | the model's lines in `shared/movement/parameters.json` (`model`): the decays it found and the choices it made |
| `sevtsuk.py` | the first test: Sevtsuk's parameters on central Melbourne |
| `tests/test_model.py` | 59 tests on networks made in the test |

### The model

**Components.** Each is a mass of trips at origins, sent to destinations in reach in proportion to their weight times
exp(−βd) (production-constrained, as Sevtsuk spreads his), and laid along the routes. Searches are scipy's Dijkstra, bounded
by the component's reach, on the mode's network: walking on Tobler's cost of slope with steps at their own speed, riding on
time at the slope's speed times a preference for the kind of way (`parameters.json` `model.ridePreference`, assumed). Each
batch of origins draws every link's cost times a factor between 1 and 1.15, so routes spread over those up to 15% longer than
the shortest, which approximates Sevtsuk's enumeration of them (`model.routeNoise`).

| Component | From → to | β per km, reach | Held or fitted |
|---|---|---|---|
| `walk.school` | residents × VISTA's walks a person (by council; Sydney the HTS) × the share for education and escort → enrolments | found: VISTA's mean 784 m (Melbourne 11.97; the mean cannot fall below about 800 m, everyone's nearest school being that far), 3 km | held to the survey |
| `walk.errands` | the same, shopping, personal business, social, delivery, other → shops and food | found: VISTA's mean 815 m (Melbourne 3.42), 2.5 km | held |
| `walk.recreation` | the same, recreation → parks, beaches, shore and tracks (a metre counted as 20 m² of park, assumed) | found: VISTA's mean 1,064 m (Melbourne 2.32), 4 km | held |
| `walk.work` | the Census's walkers to work by home, twice → work cells, by G's journeys between 500 m units | 1.19 (VISTA) within a unit pair, 4 km | held |
| `walk.rail`, `.tram`, `.bus` | S's alightings and boardings by band of the day, at the street share → homes and jobs, and back | found: each city's survey's walking legs next to a service (on the third bakes Melbourne 2.18, 4.36, 4.00 a km; Sydney 1.73, 3.36, 2.83), 2 km from a station, 1 km from a stop | as laid, outside the survey's budget |
| `walk.lunch` | jobs → food and shops | 2 (Sevtsuk), 800 m | one scale, ¼ to 4 |
| `walk.amenity` | shops and food → shops and food | 2 (Sevtsuk), 800 m | one scale, ¼ to 4 |
| `walk.visitors` | the places visitors go → one another, and food at a tenth | 1.05 (VISTA, G), 2 km | one scale, ¼ to 4 |
| `ride.work` | the Census's riders to work by home, twice → work, by G's journeys between 1 km units | 0.2 (Iacono), 15 km | one scale, ¼ to 4 |
| `ride.errands` | residents × VISTA's rides a person × the share for errands → shops and food | found: VISTA's mean 3.30 km (Melbourne 0.563), 8 km | one scale, ¼ to 4 |
| `ride.recreation` | the same, recreation → parks, shore and tracks | found: VISTA's mean 5.53 km (Melbourne 0.337, giving 5.43; the reach stops it), 15 km | one scale, ¼ to 4 |

Every component has its survey's rhythm through the day (VISTA's trips by hour for its purposes; the retail rhythm for the
stops and the walks from work) and its weekend level against a weekday. Sydney's riding borrows VISTA's rates, since the
Household Travel Survey keeps bicycles inside `other`.

**Scales.** A held component's scale is one: the components laid from homes (to school, errands, recreation, work) keep
the survey's trips, and the walks to and from stops stand at their laid level, S's alightings and boardings at the
street share, outside the survey's budget. Each other component takes one scale over the whole week, between a quarter
and four times its laid level, its hours its rhythm's: walking from work to lunch, between shops and between the places
visitors go; riding to work, for errands and for recreation. The fit is least squares on the misses in logs, the log of
the model plus one over the count plus one, over the hours each site counted; each site weighs alike, less by two
thirds for each year of its count's age and by one over the square root of the bands of the day it counted. Three
forms, simplest first: as laid; the scalable components at one level; each at its own. A form is written only if, at
the sites left out with their neighbours, it puts more within ×2 than every simpler form and misses by less in logs
(`fit.choose`). Sydney fits its own; its sites are first scored with Melbourne's written fit (`carried`).

**The test.** Each fitted site is predicted by a fit that left out every site within 250 m of it, itself included
(`fit.training`): no neighbour vouches for it. Sites chosen before fitting are predicted by the fit on all the others:
Casey's, the State's bicycle counters more than 4 km from Melbourne's centre, all of Sydney's old State cycle counters, a
block of Melbourne's count lines south of the river (Kings Domain and St Kilda Road), one City of Sydney automatic counter,
and Super Tuesday 2017 as a check. Bike sheds count bicycles parked, not a flow, and are never compared. Out of the fit and
the test alike (`fit.thin`): count lines of fewer than 60 days, cross-sections counted in part, a pedestrian counter
recording fewer than ten people an average weekday, which was not counting (Casey's Cranbourne High Street, 0.46; the next
fewest of either city's walking sites is 27), and the sites the matching keeps out (mend 4: doorways, lifts, barriers,
counts across their link, other sites sharing a link) and the riders counted on crossings (mend 5). A site matched to no
link is a miss. Beside every score stand a baseline, the other sites' median count (in logs) scored the same way, left
out the same way (`fit.baseline`), and Spearman's rank correlation of model and count. The bands
of volume are the page's: what the page will show on the site's busiest link with its count withheld, the volume it
looks the record up by. Beside the forms stand the yardsticks, left out the same way: the flat guess, a line in logs on
distance from the centre, each source's level with that line's slope, and the whole model as laid times one level.

**The week.** Each link's hours, each way, for a weekday, a Saturday and a Sunday: the fitted scales on the components'
loads, spread over the band's hours by the component's rhythm (the stops' by S's hourly alightings and boardings). Then the
correction toward the counts (`week.correct`), from the counts the fit would take (not thin, not a bike shed or the
check; a site held out for the test is a count all the same). Each count has a strength, its weight in the fit by its age
(a third less a year), in full within a year of the newest count (`fit.strength`). At each site the ratio of count to
model over the hours it counted pulls the links within 1 km along the network toward it, in logs, as strongly as the
strength times exp(−d/250 m), the distance in metres along the network: its own links carry its count, the links
round them are pulled toward the ratio held between ¼ and 4 and moved toward the count, never past it. A link touching
a count is pulled, never carried; a junction's count pulls its arms within four, never past it, and ties them at most.
Where several counts reach a link their pulls blend as odds against the model's one, whatever their order: the newer
and nearer weigh more, and the correction runs on without a jump from one counter to the next. Where counts carry a link
in full they alone decide it, the newer weighing more. A counted site whose links the model laid nothing on carries its
count all the same, in the shape of the mode's week (`week.lay`). Basis tied where the counts' share of a link's figure
is at least 0.1. Links are clustered by their week (k-means on the three days' shares and the weekend levels;
48 classes for walking, 24 for riding). A counted site's own links are written observed only where the page's weekday
hours come within 25% of the counted hours in nine of ten hours of twenty or more (`modellib/observed.py`): in the class
the clustering gave, else another of the mode's, else a class of the site's own while there is room under 256; else
tied. A path, shared path, track or flight of steps that the model estimates, in a 100 m cell half covered by parks,
beaches, shore and tracks, keeps the bake's week (`week.left_as_baked`). A class's tidal values are the slope of each hour's share heading along a link on
the share in the morning peak, over its members, so that R's `0.5 + (tide − 0.5) × tidal[h]` gives the hour's split.

### How to run it

```
.geo/venv/bin/python tools/movement/model.py melbourne --stage all --parameters
.geo/venv/bin/python tools/movement/model.py sydney --stage all --parameters
.geo/venv/bin/python tools/movement/sevtsuk.py                  # the first test, Melbourne only
npx tsx tools/movement/validate.ts web/public/<city>/city/movement.json shared/movement/parameters.json
```

On this Mac, from nothing cached: Melbourne about 25 minutes, Sydney about 15 (ten processes); from cached loads, on
the third bakes, Melbourne 5.5 minutes and Sydney 3, the process tree's resident memory summed at most 6 GB and 5 GB
(sampled every two seconds; the review measured about 20.5 GB by that sum); Melbourne laying the walks for their own
sake and the visitors' afresh, 9 minutes and 12 GB. `--parameters` writes the decays the model
found and the choices it made into `shared/movement/parameters.json`'s `model` section, leaving every other line as it
was.

Melbourne first: Sydney is scored with Melbourne's fit (`carried`) before its own sites are let in. `--city-dir` points at a baked city elsewhere (default `web/public/<city>/city`).
`--stage loads` lays the trips only, `fit` fits and tests, `week` makes the weeks and `movement.json` into
`.geo/<city>/movement/model/` without touching the city, and `write` (or `all`) writes them into the city.

**After a rebake** the same command is enough. A link is known by its tile and its id; two link ends are one node only when
their keys are equal and their end vertices are the same point (N's rule). Every cached load and decay is named by a hash of
the network's version, the component, the decay, the trip ends' files (their sizes and times and both manifests' dates),
what the mode's routes cost (its graph: every constant of walking's and riding's costs and of the pushes) and the survey
totals the origins and the decays' targets come from (both cities' `totals.json`; `loads.inputs_key`), so a new bake, a new
run of `ends.py` or of `stops.py`, a changed cost or a changed survey makes them again and nothing stale is read. The network's version is
a hash of what the model reads of the tiles (every section but `w` and `r`), not the city's `v`, which the write step
changes: a rerun on a city the model has written reads its caches. The paths walked for their own sake are chosen from
the bake's OpenStreetMap layers (`.geo/<city>/osm/layers.pkl`) and the coastline of the city's extract (`city.osm.pbf`,
read with osmium), and cached by the network's version, both files' sizes and times and every constant of the rules
(`leisure.paths`); the loads that reach them are named by those paths too.

**When TableBuilder's table arrives** (G's hand-over, "For Viveka"): rerun `tools/movement/ends.py` for the city, then the
model. Walking and riding to work are laid on G's journeys between units (`od_walk_500m`, `od_ride_1000m`): each home cell
sends its walkers to the work cells of each unit in proportion to the unit pair's journeys, whatever the distance (the
`pair` columns of `assign.run`). Until the table is saved those journeys are G's gravity model's (simulated); once it is
saved they are the Census's own pairs (observed), and the model takes them in with no change of code. What changes then:
the work component's load, its share in each class, and the test's figures for walking to work; the report names the
journeys' source and standing (`components[].load.pairs`).

### The step after the bake

The model does not change `tools/bake/paths.py`. It reads the baked `p` tiles, replaces sections `w` and `r` only, through
the bake's own codec, and writes `movement.json` and `movement.json.gz` beside the tiles, naming the first in `meta.json`
as `movement`. Links a mode may not use keep the bake's zero week. It recomputes the city's version as `codec.py` does, over
the same files with `movement.json` after them, so the page fetches the new tiles. Every write is proved before it is kept
(`write.prove`): in every `p` tile the decompressed bytes outside `w` and `r` are the bytes that were there, header
included; no other file of the city changes; `meta.json` changes only in `v` and `movement`.

The bake should call it after `codec.py`:

```
.geo/venv/bin/python tools/movement/model.py <city> --stage write
```

and `codec.py`'s `extra` list should take `movement.json` beside `trees.json`, so that a later run of `codec.py` keeps it in
the version.

## The first test: Sevtsuk's parameters on central Melbourne

`tools/movement/sevtsuk.py`, before anything was tuned: the paper's components (homes to jobs, amenities to amenities,
jobs to food, homes and jobs to parks, stations to jobs, tram stops to jobs and homes), its decay (exp(−2d) per km, 1 from
stations), its reach (800 m) and its detour (15%), laid on the baked network round the City of Melbourne's 100 pedestrian
counters, and both of the paper's forms regressed on the counts by band. "Left out" predicts each counter from a fit
that left out its group: groups of counters within 250 m of one another (complete linkage, 44 groups). The whole-city
model's test leaves out instead every site within 250 m of the one predicted (above). Network version d869a81180; the table is in
`.geo/melbourne/movement/model/sevtsuk.json`.

| Band | Log R² | left out | within ×2 | within ×3 | Linear R² | left out | within ×2 | within ×3 |
|---|---|---|---|---|---|---|---|---|
| Morning, 7–10 | 0.37 | 0.17 | 56% | 82% | 0.51 | 0.18 | 66% | 80% |
| Midday, 10–16 | 0.58 | 0.45 | 65% | 91% | 0.73 | 0.65 | 72% | 86% |
| Evening, 16–19 | 0.53 | 0.38 | 61% | 85% | 0.66 | 0.53 | 64% | 83% |
| Late, 19–24 | 0.53 | 0.40 | 55% | 78% | 0.64 | 0.52 | 54% | 74% |
| Saturday | 0.59 | 0.48 | 58% | 81% | 0.65 | 0.53 | 57% | 75% |
| Sunday | 0.57 | 0.46 | 54% | 80% | 0.63 | 0.51 | 58% | 74% |
| Average weekday | 0.55 | 0.40 | 62% | 90% | 0.70 | 0.60 | 71% | 84% |

The paper's R² were about 0.53 in the morning, 0.57 at midday and 0.55 in the evening, in-sample, on Melbourne's counters
of its years. The model matches it at midday and in the evening and falls short in the morning (0.37 in logs), where the
paper's components have no walks from homes to stations and to schools; the morning's walks are those. So the components
and the network were taken as sound, and the whole-city model added what the morning lacks (walks to and from all three
kinds of stop, both ways, and to school).

This test ran before fault 9 below was found and mended: three of its counters (Boyd Park, Monash Road at Swanston
Street, the Flinders Street underpass at the barriers) were matched to links no route passes, and the paper's components
lay nothing on them. It was not run again after the mend.

Left out with their neighbours, the R² falls by a quarter to a half: the counters stand in clusters along a few streets,
and an in-sample R² on them says more about the streets than about the model. That is why the plan's test is the left-out
one, and why the whole-city fit is judged by it above.

## Faults found, and mended before any tuning

The plan asks for a fault to be looked for before anything is tuned. Eleven were found; each is mended in the code, named
where it is mended, and none was mended by changing a value to suit the counts.

1. **Loads lost to 32-bit sums** (`assign.py`). scipy's Dijkstra returns its predecessors as 32-bit integers, and the
   edge lookup multiplied a parent by the block's node count: past 46,341 nodes the product overflowed, the tree's edges
   were not found, and most trips were never laid (the walks to school carried 3.6% of their person-kilometres). The
   predecessors are now widened first; the test `test_every_trip_is_laid_along_its_route` checks that the person-metres
   on the links are the trips' lengths.
2. **Riding count lines set against the wrong part of a street** (`counts.py`, `sections`). A City of Melbourne count line
   counts one part of a street, its road or its bicycle lane or its path, while the network carries a street's riders on
   whichever parallel link they route by. "Exhibition St, road" counted 44 riders in traffic beside a separated lane;
   "Swanston St, road, top" the reverse. The lines of one place on one street in one period are now summed into its
   cross-section, set against every riding link across the street there; a section whose lines leave part of the street
   uncounted is kept out of the fit and the test alike (25 of 80 in Melbourne). Riders on a crossing are set against the
   crossing only. (A junction's count is now set against its arms: the review's fault 4, below.)
3. **Riders' preference counted twice against paths** (`assign.py`, `ride_costs`). The route cost was the time at each
   kind's speed (16 km/h on a shared path) times Broach's preference for the kind; Broach states the preferences on
   distance, so a shared path's 0.8 times 20/16 came to 1.0, no better than a residential street. Now length, stretched
   by the slope, times the preference. From Coburg to Flinders Street the route took Sydney Road's painted lanes for 5.9
   km and the Upfield path not at all; it now takes the path for 2.1 km.
4. **Trips 75% too long** (`loads.py`, `calibrate_cells`). The decays of the components held to the survey were one over
   the survey's mean trip length, which gives that mean only where destinations lie evenly round every origin. Where shops
   cluster in strips and parks lie far apart, Melbourne's held walks came out at 1.48 km a trip against VISTA's 0.85, and
   laid 3.0 million km a weekday where VISTA's residents walk 1.7 million (2.5 million with their walks to and from
   transit). Each held component's decay is now found, as the stops' are, so that its trips have the survey's mean length
   for its purposes (`parameters.json` `model.tripDecay`), and the same for riding to shops and for recreation.
5. **The survey totals were not a constraint** (`fit.py`, `fit_sum`; `model.py`, `choose_form`). The plan sets the survey
   totals as constraints; the model held four components to the survey's trips and left the fitted ones free, and the
   fit used the freedom: amenity walks scaled ×180, visitors' up to ×2,000, to reach the centre's counts. Over the whole
   city the sum form laid 2.4 times the survey's walking kilometres and the log form 21 times (Melton 190 times), since
   the paper's regression gives every link with any load a floor of some hundreds a day. Now the sum form holds each
   band's kilometres over the city to the survey's (VISTA's walking with the walks to transit; the HTS's in Sydney), and a
   form is kept only if its weekday kilometres come within a factor of two of the survey's. VISTA's trip distance
   (`cumdist`, and `dist1`…`dist9` for the legs) is taken as the distance travelled along the route, as the model's
   kilometres are. That reading was not checked against VISTA's documentation; were the distance the straight line, the
   constraint would be too tight by the network's detour over it.
6. **Bike sheds scored as flows** (`model.py`, `test_table`; `fit.py`, `SHED`). The plan keeps Sydney's bike sheds out of
   the fit and out of the comparison (they count bicycles parked, not riders passing), and the fit left them out; but the
   test's table scored them as a held-out set, and `movement.json`'s `fit` would have counted their 38 sites among those
   the model was tested on. Now they are in neither.
7. **Writing the weeks made the city look rebaked** (`network.py`, `network_version`). Every cached load and decay was
   named by the city's version (`meta.json` `v`), which the write step changes with the weeks; so a second run on a city
   the model had written recomputed everything, and a cache could not tell a new bake from new weeks. The network's
   version is now a hash of what the model reads of the tiles, everything but `w` and `r`; the test
   `test_only_weeks_change` checks that a write leaves it as it was. Each decay is cached on its own, so a change to
   riding leaves walking's decays be.
8. **Riders could not walk a bicycle across a gap** (`assign.py`, `push_gaps`). The bake opens a link to riding only
   where OpenStreetMap's `bicycle` tag says so (N's rule), and an untagged crossing or connecting footway closes the way.
   The Harbour Bridge's cycleway meets Upper Fort Street by 18 m of crossing, footway and path, none open to riding
   (tile −1_1, links 872803810, 1203589280, 422073145), so the cycleway was reachable from North Sydney and led nowhere:
   a ride from North Sydney to Wynyard went 37.4 km round by the Gladesville Bridge rather than over the harbour, and
   riding to work laid one rider a day on the bridge. Sydney's network has 6,910 riding dead ends where walking goes on,
   Melbourne's 8,462. A rider now walks a bicycle, at walking pace (four times a level ride's cost a metre), along any walk
   of up to 30 m between riding links (`parameters.json` `model.pushAcross`, assumed); the same ride goes 4.3 km over the
   bridge. Those links carried no riders in `r`, since the bake did not open them to riding. Decision (b): the bake now
   opens them and marks them (below, for N).
9. **Counters matched to links no route passes** (`counts.py`, `through`). A counter was matched to the nearest link of
   the kinds it may count, wherever it lay; sixteen of Melbourne's walking sites fell on a dead-end spur of a few metres
   or on an island of the network, and the model laid nothing there: a count line on Swanston Street's path of 17,437
   a day, the Southern Cross Bridge's of 17,033 (on a crossing in an island of 21 nodes), the Flinders Street underpass
   at the barriers (10,734), Grattan Street's steps (7,452), Monash Road at Swanston Street (4,798). A site is now matched
   only to links on a through-route of its mode: the network its routes run on with its dead-end spurs pruned away, leaf
   by leaf, and that core's largest part; and not to a link the mode's graph merged into a cheaper one between the same
   two nodes, since no route takes it. The test `test_counts_meet_only_through_routes` checks a spur and an island are
   passed over.

   That mend changed nothing in the tiles: the sites had moved to links on routes that still carried nothing. The network
   can hold two alignments of one footway, a mapped path beside an inferred footpath a few metres off, and a route takes
   the cheaper of the two; the noise of up to 15% on a link's cost does not move it to a parallel only slightly dearer.
   A walking counter now takes every walking link along its side of the street within 8 m of its point, parallel to the
   nearest and of its kind (footway, crossing or carriageway), each once (`counts.py`, `SIDE_M`). Melbourne's walking
   sites left out within ×2 went from 44 to 52 of 187. Six still read zero on the second bakes (above, where the model is worst).
10. **The Harbour Bridge's cycleway pruned as a spur** (`counts.py`, `on_routes`). Fault 9's through-routes were found on
   the links open to riding, without the walks a rider pushes along (fault 8); the bridge's cycleway, closed to riding at
   its south end, was a spur of that network, pruned whole, and the State's counter on it near Upper Fort Street (1,802 a
   day) was set against a street 23 m away. The through-routes are now found on the mode's graph, pushes included, and a
   count is still set only against links open to its mode. The test `test_a_cycleway_closed_by_a_gap_is_no_spur` checks
   a ring of cycleway closed by an 18 m crossing.
11. **The correction raised links past their count** (`week.py`, `toward`). Round a counted site every link took the
   site's ratio of count to model, held between ¼ and 4 and fading with distance. Where the counter stands on one of two
   parallel ways and the routes keep to the other, the ratio is large and the busy parallel was raised by it: the State's
   counter on the Captain Cook Bridge's cycleway counted 144 a day where the model laid 6, and the shared path beside it
   went from about 620 to 2,496, the tenth-busiest riding link in Sydney. A link round a site now moves toward the site's
   count and never past it; its own links still take the count in full. The test `test_toward_the_count_never_past_it`
   checks both ways. The test of the fit is untouched by this, since it scores the fits, not the corrected week.

### Found by the review of 8 December, and mended

An independent review of 4dd0d10 found the following; each is mended in a commit of its own with a test that fails before
it (`tools/movement/tests/test_model.py`, 30 tests).

1. **The record banded by what the page cannot know** (fdfe2f0). `fit.bands` was banded by each site's count, while the
   page looks a link's record up by the model's volume. The bands are now the model's people on an average weekday at the
   site, every hour of it, in one unit with the page (`fit.by_volume`, `Table.day`).
2. **Corrections from counts the fit refuses** (3bc5ce0). The correction took counts the fit kept out (counted in part,
   or on too few days), gave age no weight, and asked no count whether it was plausible: Casey's Cranbourne High Street
   counter, 0.46 people a weekday, emptied its link and cut those round it by up to four. A count now corrects only where
   the fit would take it, as strongly as the fit weighs it by its age (`fit.strength`; in full within a year of the
   newest count, `parameters.json` `model.countAge`); a pedestrian counter recording fewer than ten people a weekday is
   thin (`model.notCounting`). A link is observed only where a count corrects it in full: the State's riding counters in
   Melbourne, two and a half to four years old, now tie their links rather than set them.
3. **The nearer count decided, and the file's order** (c2631f1). Where two counts reached a link the nearer decided
   outright (a jump of 0.4 in logs half way between two counters), and two counts on one link went by the order of the
   file. They now blend (above, the week); the order of the sites changes nothing.
4. **A junction's riders counted two or three times** (768172b). A junction's count was set against every riding link
   within 30 m, halved where one ended there; where the network cut a junction's ways short of it, each rider counted two
   or three times. It is now set against its arms, the links that cross a ring of 30 m round it, a half for each crossing
   (`counts.arms`). Sydney's riding, left out with its neighbours, rose from 48 to 63 of 110 within ×2 on the second bake.
5. **Counts the model missed went unshown, and unmatched sites unremarked** (30ee619). A counted site whose links the
   model laid nothing on kept nothing. Its links now carry its count (`week.lay`), and the report lists every site matched
   to no link, with how far its nearest candidate lay (`counts.unmatched`; below, with the results).
6. **The test said "complete linkage" and left out less than the words** (cdf3460). The test left out a cluster of sites
   (complete linkage at 250 m), so a site's neighbour 200 m off in another cluster vouched for it. Each site is now
   predicted by a fit that left out every site within 250 m of it (`fit.training`), and every score has the baseline and
   the rank beside it, here and in `movement.json`'s `fit` (`baseline`, `rank`). `fit.how` says what the code does.
7. **The write** (25f0518). A failed proof now stops the command with a non-zero status (`write.require`); every tile is
   written beside itself and proved before any is swapped in, and a write first removes what a killed one left
   (`write.strays`); `--mode walk` alone no longer writes (a write renumbers the classes of both modes); `movement.json`'s
   `asof` is the inputs' month (the latest count source's), so the city's version changes only when they do.
8. **Lesser** (62c665c). The pool summed the blocks' float32 loads in the order its workers finished, so two runs
   differed in their last bits: they are summed in the order they were set. The caches' keys now hold the routes' costs
   and the survey totals (above, after a rebake). The City of Melbourne's count lines end on 17 November 2026, C's cut:
   from 2 pm on 18 November every line holds about a twelfth of its usual count (handoff-counts.md, "The count lines fell
   to a twelfth"). A rerun on counts past that day must keep the cut or learn why; `counts.py` says so where it reads them.
9. **Words** (d31fff1). The `why` of each choice in `parameters.json` says what the value is and that it is assumed,
   once.

## Decision (a): the walks from stations, looked at before anything is tuned

The orchestrator's decision: the survey's kilometres stay held over the whole city; look for the fault behind Melbourne's
centre first, by component. On the second bakes, the walking fit (sum form) gives the walks to and from trains a scale
near nothing in every band of the day (Melbourne 0 to 0.22, Sydney 0 to 0.32), and those to trams and buses little more.
What the look found (`.geo/<city>/movement/model/`; the scripts were the session's own, nothing written to the city):

- **The survey's kilometres are not what holds them down in Melbourne.** Fitted with the kilometres free, the train walks'
  scale stays 0 to 0.23 (Sydney 0.03 to 0.81, highest at night). The counts decide it.
- **Which sites pull the scale down.** The gradient of the fit's weighted error in the train walks' scale, site by site:
  in Melbourne four count lines at station mouths hold three quarters of the downward pull in the morning: a lift's door
  on Swanston Street at Franklin Street (86 counted in the morning against 6,487 at scale one; it is State Library
  station's, not Melbourne Central's, as decision 1 below found), the Swanston Street crossing beside it (364 against 5,439), the crossing at the Flinders Street car park (82 against 1,785) and
  Little Bourke Street in Chinatown (278 against 3,744). In Sydney: George Street at Wynyard Street (5,631 against 53,933), Elizabeth
  Street between Park and Bathurst Streets, George Street at Liverpool Street, Chalmers Street at Central, Bridge, Erskine and King Streets, Customs House.
- **How far they reach against the counts.** The train walks at scale one over the count, median by distance from the
  nearest station: Melbourne 0.26 within 200 m, 0.22 to 400 m, 0.13 to 800 m, nought beyond; Sydney 0.90, 0.62, 0.30,
  0.03. They over-state the count at 30 of Melbourne's 215 sites and 36 of Sydney's 133, half of them within 400 m of a
  station.
- **Laid from the stations' nodes, by streetShare: yes.** Every Melbourne station joins the walking network at the nodes
  N's second bake marks (216 of 216; Sydney 245 of 253, eight by the nearest links), and each walk leaves by the marked
  entrance nearest its destination. Melbourne's figures are multiplied by S's `streetShare` (60 stations below one, Flinders
  Street 0.41, Richmond 0.34); Sydney's are one throughout. The busiest stations have their entrances: Flinders Street 27
  marked nodes within 400 m, Southern Cross 8, Melbourne Central 6; Wynyard 24, Town Hall 17, Central 13.
- **Two faults, by component.** (i) *The entrances weigh alike.* A walk leaves by whichever marked entrance is nearest
  its destination, a lift as readily as the main stairs, so a lift entrance takes a station's walks to that side of it:
  Melbourne Central's walks leave by State Library station's Franklin Street doors, 270 m north, and lay 25,567 a weekday
  at scale one at the lift's count line, against a count of 630. (ii) *The walks are long
  against the survey.* The decay is held to the published median walk to a train (749 m, Daniels and Mulley), and its
  tail gives a mean of 0.82 km in Melbourne and 0.85 in Sydney. With the walks to trams and buses (held to the
  published mean of 480 m), the model's walks to and from every stop average 0.63 km in Melbourne and 0.68 in Sydney,
  where VISTA's walking legs to and from public transport average 0.50 km and the Household Travel Survey's 0.6. At scale one the walks to stations alone lay more of a weekday morning's
  kilometres than the survey leaves once the held components are laid: Melbourne 274,000 km against 190,000, Sydney
  436,000 against 402,000.
- **What differs in Sydney.** Its walking comes near the literature with the same near-nothing train scale, so the walks
  to stations do not give it that. Its fit puts the weight on the walks to buses and light rail (scales up to 1.6 and
  1.1) and on two small components scaled far up: between shops (to 85 times) and between the places visitors go (to
  3,500 times in the morning), which lay a few hundred kilometres at scale one. Its stations have many marked entrances
  and its survey counts are of whole streets (both footpaths, the model's reading), so a station's mouth weighs less in
  any one count. Melbourne's fit scales the same two components up as far (to 41 and 576 times).

Neither fault was mended and nothing was tuned: (i) wants a weight for each entrance (its stairs, gates or lifts), a change
to S's or N's data; (ii) is a choice of target between a published median and the survey's mean. The level is left as it
is.

## Decision 2: the walk to a stop, held to each city's survey

The orchestrator's decision: Melbourne's walks to and from stops average VISTA's leg, Sydney's the Household Travel
Survey's, keeping the published proportion between the walk to a train and to a tram or bus, unless VISTA's unit records
give the walking legs by mode. They do (`modellib/legs.py`, 9f40e6a): each trip's legs carry a mode and a distance, so a
walking leg next to a leg by train, tram or bus can be told. Over the three recent waves (2022-23 to 2024-25), weekdays,
by the trips' weights, with walks between two services (changes) left out:

| Walking legs next to a leg by | Legs in the sample | Mean | Median |
|---|---|---|---|
| train | 2,126 | 695 m | 576 m |
| tram | 1,169 | 391 m | 291 m |
| bus | 1,333 | 424 m | 305 m |
| (a change between two services) | 505 | 185 m | 125 m |

Melbourne's three kinds of stop take these means. Their proportion, train against tram or bus, is 1.7 where the
published one is 1.56, and with the changes left out they average 0.53 km where VISTA's walking legs of every trip
average 0.50. Sydney's take the Household Travel Survey's 600 m (walk linked, Greater Sydney, 2024/25) over all its
stops, each kind weighed by the people its stops take on and set down on a weekday, with a walk to a train 749/480 times
a walk to a bus or tram: 712 m to a train or wharf and 456 m to a bus or light rail. They were the published median of
749 m to a train and mean of 480 m to a tram or bus, in both cities. Every target is now a mean, and the calibration's
cache key carries it. Where VISTA's unit records are not on disk (`.geo/dl/ends/vista`, G's downloads) Melbourne is held
as Sydney is, to VISTA's mean leg of 495 m in `totals.json`.

The walks reach their targets: Melbourne 698, 391 and 425 m (train, tram, bus) against 695, 391 and 424; Sydney 713,
458 and 453 against 712, 456 and 456. They were 734, 481 and 480 in Melbourne and 739, 487 and 479 in Sydney.

**The test, decision 2 on top of the mend** (the mend's code, then 9f40e6a's on it; N's second bakes; walking only, since
riding has no walks to stops):

| Left out with their neighbours | Sites | Within ×2 | Flat guess within ×2 | Within ×3 | Flat guess within ×3 | Rank | Median model/count |
|---|---|---|---|---|---|---|---|
| Melbourne walking | 187 | 45 → 45 | 63 | 77 → 77 | 91 | 0.64 → 0.64 | 0.29 → 0.29 |
| Sydney walking | 123 | 69 → 70 | 47 | 92 → 93 | 65 | 0.78 → 0.78 | 0.65 → 0.63 |

- Every site the fit was not shown, within ×2: Melbourne 56 → 57 of 214, Sydney 74 → 75 of 133.
- At scale one the shorter walks lay a little less at most sites: 158 of Melbourne's 201 lower and 12 higher, a changed
  site's median ×0.92; Sydney 101 of 126 lower, ×0.93.
- The fit's scale for the walks to trains moves little:
  - Melbourne: am 0.07 → 0.07, mid 0.18 → 0.16, pm 0.21 → 0.21.
  - Sydney: am 0.39 → 0.46, mid 0.29 → 0.30, pm 0.43 → 0.45.
  - Melbourne's trams rise in the morning (0.40 → 0.52) and at midday (0 → 0.14).
- Observed and tied links do not change. The Harbour Bridge walkway: 11,780 → 11,816 an average day.
- Decision 2 does not lift the walks from stations toward the counts: the shorter walks lay less at the station mouths,
  and the fit scales them about as before.

## Decision 1: the stations' entrances, stopped where the orchestrator asked

The orchestrator's decision: share a station's walks among its entrances in reach by a weight read from what
OpenStreetMap maps at each (a lift, steps, an escalator, a gate), unless OpenStreetMap cannot tell the counted lift on
Swanston Street from stairs. It cannot, so nothing was built. What was found (read from N's kept `city.osm.pbf` and the
marked nodes of N's second bakes; the scripts were the session's own):

- **The counted lift is not Melbourne Central's.** The count line `S2_SwanstonSt_elevatorEntrance_bn003` (the City's
  camera 4604, counting since March 2026) is a line 3 m long at a lift's door at Swanston and Franklin Streets: the
  Franklin Street entrance of State Library station, on the Metro Tunnel, 270 m north of Melbourne Central. The model
  sends Melbourne Central's walks out through it because the bake marks its entrances and the model takes any marked
  node within 400 m of a station.
- **What OpenStreetMap maps there.** Two entrance nodes, both "Franklin Street", ref 2 (node 13313520956: `bicycle=yes`,
  `wheelchair=designated`; node 13332803561: `entrance=subway_entrance`, `wheelchair=yes`), 4 m apart; two lifts to the
  street (`highway=elevator`, `level=0;-2`), 11 and 13 m from the count line; and three escalators. Both entrance nodes
  have the same two lifts and three escalators within 15 m, and neither says which way in it is. OpenStreetMap tells the
  lift from the escalators as things, then, but not as entrances: a weight read from what is mapped at each entrance
  would give the two the same. The kind has to come through S or N.
- **The bake's kept layers drop the lifts.** `osm_extract.py` keeps a stop's own tags (`STOP_TAGS`) and steps and
  escalators as ways (`conveying` is among `PATH_TAGS`), but no `highway=elevator` node; the PBF has them.
- **How many marked entrances could be told as lifts.** A marked station node with a lift to the street
  (`highway=elevator` whose level includes 0, or has none) within 15 m, on N's second bakes:

| | Melbourne | Sydney |
|---|---|---|
| Station nodes the bake marks (byte 6, kind 1) | 347 | 385 |
| of which on a mapped entrance (within 3 m) | 76 | 203 |
| with a lift to the street within 15 m | 25 | 66 |
| with a lift and no steps or escalator within 15 m | 7 | 6 |
| with steps within 15 m | 35 | 126 |
| with an escalator within 15 m | 26 | 67 |
| with none of the three | 18 | 55 |

  Melbourne's seven are Parkville's Grattan Street and Royal Parade entrances and the Bourke Street footbridge at
  Southern Cross. The marked nodes not on a mapped entrance are stations with no entrance mapped, placed at the station.
- **A larger gap.** S's table has none of the Metro Tunnel's five stations (State Library, Town Hall, Parkville, Arden,
  Anzac): its train figures are Transport Victoria's of 2024-25. The bake marks those stations' entrances from
  OpenStreetMap, so the walks of the stations beside them leave by their doors, and the walks of their own passengers
  are not laid. Two of the four count lines that pull the walks to trains down stand at State Library's Franklin Street
  entrance.

## Three count lines that pull the walks to trains down, looked at and left as they were

The orchestrator asked what three of the four count lines count, which links each is matched to, and whether the
model's thousands lie on that link or on the street it stands for. Nothing was changed. Figures are a weekday morning
(the fit's band), the walks to and from trains at scale one, both ways, on N's second bake with the second round's code
(47d0f02).

| Count line | What it counts | Matched to | Walks to trains at scale one |
|---|---|---|---|
| Swanston, crossing (`s2_Swanston_crossing_bn001`, the City's camera 4604; 364 counted) | one crossing at Franklin Street, by State Library station's Franklin Street entrance: a line 7 m long across it, people walking north or south | three pieces of that one crossing, end to end (0.8, 5.2 and 3.0 m) | 1,806 to 1,828 on each piece, 5,439 summed; on the piece that spans the line, 1,806 |
| 114 Flinders Street Car Park Crossing (the City's sensor 118, `Fli114C_T`; 82) | people walking north or south over a crossing; its partner, sensor 117 (`Fli114F_T`), counts the footpath beside it east and west (943 in the morning hours) | two pieces of the Flinders Street footpath, the links sensor 117 is matched to: a pedestrian sensor is never set against a crossing | 893 on each piece, 1,785 summed. On the crossing it counts, 3 m from its point: none, and 122 walks to trams |
| Chinatown-Lt Bourke St (South) (sensor 20, `LtB170_T`; 278) | Little Bourke Street's south footpath in Chinatown, east and west | six pieces of that footpath, end to end (38.8 m to 0.5 m) | 532 to 808 on each piece, 3,744 summed; on the two that meet at the point, 808 and 532 |

So the thousands lie on the counted links themselves, or on the footpath beside the crossing, and they are thousands
because a site's links are summed. **The fault is the matching's**: a site takes every walking link parallel to its
nearest within 8 m of its point (Sydney's surveys every one within 25 m, a riding section every one within 15 m), to
catch two alignments of one footway side by side. The bake cuts a footway into short pieces at every node, so pieces
before and after the point along the same footway are taken too, and the people passing are counted once on each. On a
piece that spans the point, the walks to trains at scale one are about five times the Swanston crossing's count (1,806
against 364) and two to three times Little Bourke Street's, and the car park's crossing has none on it at all.

How widely, on N's second bakes: a link counts once only if it spans the site's point along the way. At 93 of
Melbourne's 227 matched walking sites some links lie before or after the point (171 links), and at 68 of them the links
add to twice the spanning ones or more (45 ×2 to ×3, 19 ×3 to ×5, 4 above). Sydney: 83 of 133 walking sites (330 links;
58 at ×2 or more). Riding: 53 of Melbourne's 79 sections, 5 of its 44 other sites, 25 of Sydney's 72 (the Harbour
Bridge cycleway's counter among them, two pieces). The fit's scales and every score in the test rest on these sums. The
orchestrator called it a fault in what the model is measured against, not a tuning, and had it mended (next section).

The fourth line, the lift's door at Franklin Street (86), is matched to the footpath that runs into State Library's
Franklin Street entrance node (two pieces, 2,591 and 3,244) and a path beside it (653): the walks there are Melbourne
Central's, leaving by that entrance (decision 1), and the line counts only those who take the lift.

## The mend: one piece of each line (e59d10f, ded89be, 50ffdfb)

What a site is set against now (`counts.one_piece`):

- The links parallel to the site's nearest within its reach (8 m on its side of the street; 25 m across for a survey of
  the City of Sydney; 15 m for a line of a riding section) fall into lines. Pieces are of one line when they lie end to
  end along the way, overlapping by no more than a metre, and share a node or lie within 1.5 m of each other across the
  way. A line never overlaps itself, so lines side by side stay apart and are still summed: both footpaths a survey
  counts, the road and lane of a riding section, a mapped path beside an inferred footpath.
- Each line that passes the point gives one piece: the piece that holds the point. A point on the node between two
  pieces takes the one further east (further north on a way due north), whatever the order of the file. A line broken
  at the point, with pieces on both sides of it (a footway cut by a crossing of a side street, or by a gap in the
  mapping), gives its piece nearest the point. A line that ends short of the point gives none. A site that no line
  passes keeps its nearest piece, whether matched alone or as a line of a section.
- The tests that fail before each step:
  - e59d10f: a footway in three pieces in series past a counted point, beside a second footway in one piece, gives one
    piece of each; and a point on the node gives the same pieces in three orders of the file.
  - ded89be: a footway broken at the point by a crossing, beside another, gives its nearest piece, and a third footway
    that ends short of the point gives none.
  - 50ffdfb: a riding line just past its path's end at a T keeps the path.
- e59d10f alone kept only pieces that reached the point, and so dropped any line broken there:
  - George Street between Park and Bathurst Streets kept its two emptiest paths (0 and 19 a weekday at scale one)
    and lost the footpath, whose piece nearest the point carries 4,068.
  - Bourke Street between Portman Street and Botany Road lost its far footway.
- ded89be mends that, and the figures below are its own. 50ffdfb changes no site's links on the second bakes: there,
  another line of the same section held the piece.
- **The ring had no such fault.** A junction's count is set against the links that cross a ring of 30 m round it, each
  counted a half for every crossing (768172b). A piece is taken only where it crosses the ring, so of an arm's pieces in
  series only the one across the ring counts. No junction's links changed: 46 in Melbourne, 110 in Sydney.

**The sites that changed** (links before and after the mend, N's second bakes):

| Sites | Matched | Links changed | To half the links or fewer | Links |
|---|---|---|---|---|
| Melbourne walking | 227 | 90 | 83 | 437 → 261 |
| Melbourne riding, sections of a street | 79 | 51 | 36 | 328 → 170 |
| Melbourne riding, other sites | 44 | 5 | 3 | 66 → 56 |
| Melbourne riding, junctions | 46 | 0 | | 392 → 392 |
| Sydney walking | 133 | 84 | 62 | 603 → 272 |
| Sydney riding, other sites | 72 | 25 | 16 | 155 → 115 |
| Sydney riding, junctions | 110 | 0 | | 944 → 944 |

The look before the mend counted 93 and 83 walking sites, 53 sections and 25 of Sydney's other riding sites with links
before or after the point. It measured along the longest link's way, where the mend measures along the nearest's, so the
two differ by a few sites each way.

The model at each site at scale one on a weekday (every fitted component at one, the held ones as held):

- Melbourne walking: 73 of 201 sites lower, 52 of them to half or less and 18 to a third or less.
- Melbourne riding: 31 of 135 lower, 12 to half.
- Sydney walking: 78 of 126 lower, 42 to half and 20 to a third.
- Sydney riding: 13 of 142 lower, 10 to half.
- None is higher. A changed site's median is ×0.48 and ×0.47 in walking (Melbourne, Sydney), and ×0.51 and ×0.50 in
  riding: about half, as most of these sites had been counted on two pieces in series.

**The test, the mend alone** (47d0f02's code and the mend's, on N's second bakes; sum form kept in all four):

| Left out with their neighbours | Sites | Within ×2 | Flat guess within ×2 | Within ×3 | Flat guess within ×3 | Rank | Median model/count |
|---|---|---|---|---|---|---|---|
| Melbourne walking | 187 | 56 → 45 | 63 | 88 → 77 | 91 | 0.63 → 0.64 | 0.35 → 0.29 |
| Melbourne riding | 63 → 65 | 23 → 17 | 30 → 24 | 32 → 31 | 45 → 44 | 0.39 → 0.39 | 0.56 → 0.42 |
| Sydney walking | 123 | 63 → 69 | 47 | 88 → 92 | 65 | 0.73 → 0.78 | 0.81 → 0.65 |
| Sydney riding | 110 | 63 → 63 | 60 | 80 → 80 | 86 | 0.75 → 0.75 | 0.61 → 0.61 |

| Every site the fit was not shown | Sites | Within ×2 | Flat guess within ×2 |
|---|---|---|---|
| Melbourne walking | 214 | 64 → 56 | 64 |
| Melbourne riding | 140 → 143 | 48 → 42 | 74 → 68 |
| Sydney walking | 133 | 65 → 74 | 48 |
| Sydney riding | 144 | 68 → 72 | 72 |

The flat guess is the median of the other counts, and the rank is Spearman's. Two of Melbourne's riding sections came
into the fit: with fewer links, no part of their street goes uncounted. Melbourne's walking falls further below its flat
guess, and Sydney's walking rises above its own. Sydney's sites far from a centre (the State's old counters) come down
from ×4.35 the count to ×1.89. Walking was where pieces in series were summed most.

**What the fit gives the walks from stations** (sum form, scale by band; night, am, mid, pm, eve, Saturday, Sunday):

| | Before | After |
|---|---|---|
| Melbourne, trains | 0.22, 0, 0.003, 0.07, 0.14, 0.06, 0.03 | 0.08, 0.07, 0.18, 0.21, 0.18, 0.22, 0.20 |
| Melbourne, trams | am 0.32, else 0 | am 0.40, else 0 |
| Melbourne, buses | am 1.03, else 0 | 0 |
| Sydney, trains | 0.23, 0, 0, 0.05, 0.20, 0.04, 0.03 | 0.09, 0.39, 0.29, 0.43, 0.10, 0.002, 0 |
| Sydney, light rail | 0, 0.13, 0.28, 0.57, 1.09, 0.63, 0.80 | 0, 0.73, 3.59, 3.29, 6.06, 4.92, 5.57 |
| Sydney, buses | 0, 1.07, 1.59, 0.49, 0, 0.14, 0.04 | 0, 0.16, 0, 0, 0, 0, 0 |

- The walks to trains are no longer near nothing through the day, but they stay at a fifth (Melbourne) to two fifths
  (Sydney) of their level at scale one.
- Sydney's fit moves its weight from the walks to buses onto those to light rail, scaled three to six times from midday
  on. The light rail runs along George Street, where the City's surveys are thickest.

**The correction toward the counts and the links called observed** use the same matching, so they changed with it:

- A count now carries its own links in full on one piece of each line, where it carried every piece within reach.
  Observed walking links: Melbourne 346 → 220, Sydney 576 → 252. Observed riding links: Melbourne 170 → 108, Sydney
  706 → 706.
- Links tied to a count change little: Melbourne walking 76,007 → 74,710, Sydney 74,700 → 73,946, riding within 0.3%.
- A count's ratio (the count over the model on its links) rises where pieces fell away, and the pull round it carries
  the rise, held between a quarter and four. Weekday walking kilometres after the correction: Melbourne 2.90 → 2.96
  million (survey 2.54), Sydney 4.65 → 4.82 million (survey 4.33).
- Sites where the model laid nothing, and whose links carry the count in the model's place: Melbourne walking 6 → 8,
  Sydney walking 1 → 6, Melbourne riding 4 → 3, Sydney riding 0 → 1.

**The Harbour Bridge walkway: 5,065 an average day before the mend, 11,780 after, against the State's 3,562.** The
correction, not the mend, puts it over:

- The figure is the busiest deck link's. The City's survey at the walkway's south end counts 6,236 on a weekday from
  7 am to midnight, and 6,165 on a weekend day.
- Before the mend it was set against two pieces in series. Now one piece carries all of it.
- The correction scales a link's whole week by one factor: the count over the model at it, over every hour counted,
  weekend included.
- On the walkway the model lays 99 people a weekend day in those hours against 755 a weekday. The survey counts the
  weekend as busy as the weekday. The one factor, 18,566 over 953, is 19.5, so:
  - the weekday comes out at 2.5 times its count (15,592 a weekday);
  - a weekend day comes out at a third of its own.
- Before the mend the factor was 7.1 over the two pieces, and each piece's weekday came to about the count by chance.
- Every count with a weekend day is corrected this way. Where the model's weekend differs from the count's, the weekday
  overshoots or falls short.
- The test is untouched by it: the test sets the model against the weekday.
- Mended since: each kind of day is corrected by its own counts ("A count corrects the days it counted", below).
- The City's survey and the State's "1.3 million pedestrians" a year differ by themselves: about 6,200 a day against
  3,562.

**A fault the mend laid bare, mended since** ("A count runs along the street its source names", below). A site was
matched along the way of its nearest link. Where that link runs across the counted street, the site was matched along
the wrong way: a side street's end, steps, or a path into a plaza. Before the mend, summing every parallel piece within
25 m caught some walkers by chance. One piece of each line along the wrong way catches none. In Sydney (counts a weekday, 6 am to midnight):

- William Street between College and Yurong Streets (9,276): the nearest link is the side street's carriageway,
  12.7 m off, and the footpaths that carry the walkers run across it.
- St James Road, north side, between Hospital Road and Macquarie Street (6,196): the nearest are steps, and the shared
  path carrying 9,258 at scale one runs across them.
- City Road between Broadway and Myrtle Street (6,966); Moore Park Road between Cook and Lang Roads (2,841); Oxford
  Street between Greens and Verona Roads (5,265).
- These five are in the fit, and the model laid nothing on their links, so their links now carry their counts.
- George Street between Argyle and Alfred Streets (17,946) has 15 at scale one, where it had 2,617; George Street itself
  runs across its nearest path.
- At 10 of Sydney's walking sites and 33 of Melbourne's (most of them count lines at a path's bend or end), no line along
  the nearest's way passes the point, and the nearest piece stands alone.


**What this morning's figures become:**

- *"Centres under-stated to a third."* Melbourne's walking sites left out are now at a median of 0.29 the count, where
  they were at 0.35. With decision 2 (above) they stay at 0.29: under-stated to below a third. Sydney's are at 0.65,
  where they were at 0.81.
- *"A flat guess matching the model's level in three of four tests"* still holds. Within ×2:
  - Melbourne walking: the flat guess 63, the model 45 (was 56).
  - Melbourne riding: the flat guess 24, the model 17 (was 23).
  - Sydney riding: the flat guess 60, the model 63 (unchanged).
  - Sydney walking: the model beats the flat guess, 69 against 47 (was 63).
- In Melbourne the gap is wider than this morning.
- The ranks change little (Sydney walking 0.73 → 0.78), and the model still orders the sites, which a flat guess does
  not.

## A count runs along the street its source names (14b2097)

A site was matched along the way of its nearest link. At a corner that link can be a side street's carriageway, steps,
or a path into a plaza running across the counted street. Now a site is matched along what its source says of it, and
along its nearest link only where the source says nothing (`modellib/ways.py`, `counts.match`; `s.way` records which,
and the report's `unseen` carries it):

- **The City of Sydney's surveys and automatic counters** ("Harris Street, Between Allen Street and Fig Street"): the
  street named, at its bearing where it passes the point. The street comes from OpenStreetMap's named ways, which the
  bake read into `.geo/<city>/osm/layers.pkl`, within 40 m of the point. Where the street is not mapped by that name
  within 40 m, the line from the first street the survey lies between to the second (within 300 m). A side named ("St
  James Road, North side") keeps that footpath alone.
- **The City of Melbourne's count lines** ("Swanston St, cycle Lane"): the street that begins the name, along it for a
  road, lane or path, across it for a crossing.
- **The City of Melbourne's pedestrian counters, Casey's, and the State's counters**: the directions they count (east and
  west, north and south), else the street that begins the State's name.
- **A junction's count and a bike shed**: no way. A junction is counted on its arms, and a shed is not a flow.

A link runs along a street's way within 25°, and along a compass direction within 40°. Where no link of the site's kind
runs that way within its reach, the site keeps its nearest link, and `s.way` says so.

**A compass direction is nominal.** The first run (S3 below) took the directions as bearings. Melbourne's grid streets
gained by it: Lonsdale St (South), 231 Bourke St, the Convention Centre, Monash Rd–Swanston St, the counter at
Flinders Street's Myki barriers, all set before against the cross street's footpath. But a bridge or a trail is
labelled by the road it serves, however it runs:

- Sandridge Bridge (7,468 a weekday) runs 43° off north and counts "north and south". The first run set it against
  steps 42 m off, where the model lays nothing.
- Birrarung Marr's bridge entry, the Darebin Creek Trail and the State's Rouse Hill to Parramatta cycleway went the same
  way.

So a compass direction now chooses only between the ways that pass the point, a street and its cross street at a
corner: links within 10 m of the nearest of its kind (`ways.NOMINAL_M`). Beyond that it keeps its nearest link. The
10 m was set by looking at these sites, the corners (a footpath and its cross street's, 1 to 8 m apart) and the bridges
(14 to 32 m apart). It is a matching rule, not a fit, and it is the one figure here chosen by looking at sites.

The tests that fail before (`test_a_survey_runs_along_the_street_it_names`):

- a survey on Main Street beside Side Street's corner takes Main Street's footpaths, not the side street's;
- naming its north side, it takes that footpath alone;
- a counter labelled north and south at a corner takes the cross street's footpath, and mid-block, 12 m from the cross
  street, keeps its own (this part fails on the first run's rule).

**What told each site its way** (the second bakes; sites, by mode):

| | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| the street it names | 31 | 49 | 106 | 7 |
| across the street it names (a crossing) | 24 | 13 | | |
| the two streets it lies between | | | 7 | |
| the directions it counts | 104 | 44 | | 25 |
| nothing: its nearest link | 68 | 90 (13 junctions with none) | 20 | 157 |

The sites told a way that no link of their kind runs within reach keep their nearest link: in Melbourne 6 pedestrian
counters (Sandridge Bridge, Birrarung Marr's bridge entry, the Flinders Street car park crossing, Boyd Park, 61-67 Power
Street, the Convention Centre), 4 of the State's trail counters and 11 riding crossings, whose count line crosses the
street's riding lane where the network has no riding link across it; in Sydney Craigend Road (no footway along the line
between Nimrod and Surry Streets within 40 m) and 4 of the State's counters.

**Every site whose links changed**, against the mend's matching (S1):

Sydney, 18:

| Site | Links before → after | What told it its way |
|---|---|---|
| William Street, between College and Yurong Streets | 1 → 2 | the street it names |
| St James Road, north side, between Hospital Road and Macquarie Street | 2 → 1 | the street it names, its north side |
| City Road, between Broadway and Myrtle Street | 1 → 2 | the street it names |
| Moore Park Road, between Cook and Lang Roads | 1 → 2 | the street it names |
| Oxford Street, between Greens and Verona Roads | 2 → 4 | the street it names |
| George Street, between Argyle and Alfred Streets | 2 → 2 | the street it names |
| George Street, between Park and Bathurst Streets | 3 → 5 | the two streets it lies between (George Street is not mapped by name within 40 m there) |
| Bent Street, south side, between Macquarie and Phillip Streets | 2 → 1 | the street it names, its south side |
| Elizabeth Street, west side, between Redfern and Phillip Streets | 3 → 2 | the street it names, its west side |
| Druitt Street, between Clarence and York Streets | 2 → 3 | the street it names |
| Hay Street, between Parker Lane and Parker Street | 2 → 3 | the street it names |
| Margaret Street, between George and Carrington Streets | 1 → 2 | the street it names |
| South Dowling Street, between Crescent and Maddison Streets | 1 → 3 | the street it names |
| Darlinghurst Road, between Baroda Street and Barncleuth Square | 1 → 1 | the two streets it lies between |
| Ridge St Bridge, North Sydney (walking) | 1 → 1 | the street it names (Ridge St) |
| Iron Cove Bridge cycleway, near King George Park (riding) | 2 → 1 | the directions it counts (north and south) |
| Liverpool to Parramatta Rail Trail, Broomfield Street (riding) | 2 → 2 | the directions it counts |
| M4 Cycleway Holroyd, western approach at Fox Street (riding) | 1 → 1 | the directions it counts |

Melbourne, 43:

- Walking, by the directions it counts (7): 231 Bourke St, Lonsdale St (South), Monash Rd–Swanston St (West), I-Hub 526
  La Trobe Street (Crossing), Flinders Underpass – Myki Barriers, Birrarung Marr East – Batman Ave Bridge Entry, COM Pole
  1671 – Enterprize Park.
- Walking, by the street it names (14): Capital City Trail, Collins St, Elizabeth St, Grattan St and Gratton St (the
  source's two spellings; three lines), Leveson St, Swanston St (three lines: path, steps, elevator entrance); across the
  street it names: Abbotsford St, Franklin St, Grattan St and Swanston crossings.
- Riding, by the street it names (21 sections and lines): Abbotsford St, Albert St, Batman Ave, Claredon St,
  Collins St, Elizabeth St, Exhibition St (two), Flinders St, Franklin St, Gratton St, La Trobe St (three), Royal Parade,
  Swanston St (four), Victoria St; across it: Leveson St crossing.
- Riding, by the directions it counts (1): the State's Moonee Ponds Creek Trail counter.

**Where it may still be wrong.** The Iron Cove Bridge cycleway counter, "near King George Park", counts north and south.
The bridge's cycleway runs 50° off north and the park's path 34° off, 1 m further from the point. It now takes the park's
path, where the model lays 27 riders a day against the count's 487. Which the counter stands on, the State's label
cannot say. It is far from a centre and was never shown to the fit.

## A count corrects the days it counted (f6614ac, 25f4a2d)

The correction scaled a link's whole week by one factor: the count over the model at it, over every hour counted,
weekend days included. Where the model's weekend differs from the count's, the weekday overshot or fell short. Now
(`week.correct_days`, `model.site_counts`, `site_model` by day):

- **Each kind of day is corrected by its own counts.** A count's ratio is taken for each day it counted, over that day's
  counted hours: a weekday count corrects weekdays, a survey's weekend day corrects Saturday and Sunday (the City of
  Sydney's surveys give one weekend day, which the fit lays on both), a counter that counts all week corrects each day.
  The pulls, the fade, the limits and the weights are the correction's as before, day by day.
- **The State's counters** give daily means for a weekday, a Saturday and a Sunday, not hours: each corrects its day,
  against the model's whole day (25f4a2d; f6614ac read their weekday alone).
- **A day no count speaks of** at a link keeps the model's shape, scaled by the nearest evidence: the link's correction
  on the other day whose counts weigh most at it (the weekday before the weekend where they weigh alike). That
  correction takes the place of the model's one that the day's own pulls, if any, blend against. So the weekend round a
  weekday-only counter follows the weekday's correction, as before; a link that a weekday counter carries in full and a
  weekend survey reaches faintly takes the weekday's correction nudged toward the survey's.
- **The class is chosen on the corrected week** (`week.relevel`). A link's bytes hold its weekday; its weekend reaches a
  visitor only through its class's levels. The clustering now sees each link's weekend levels after the correction, so a
  link whose counts make its weekend busy falls among links busy at the weekend. The days' shares within the day are
  unchanged by a day's factor.
- The withheld test (what a visitor is shown at a counted site, its own count withheld) uses the same correction.

The test that fails before (`test_a_count_corrects_the_days_it_counted`): a site counting 6,236 on a weekday and 6,165
on each weekend day, against a model of 755 and 99 (13%), comes out at its counts on all three days. One factor put its
weekday at 14,709, 2.4 times its count. A weekday counter's link and the links round it take the weekday's factor on the
weekend. `relevel` gives the features of the scaled week.

### The two mends' before and after

On N's second bakes, Melbourne run first each time. Before: decision 2 for walking, the mend for riding (above).

| Left out with their neighbours, within ×2 (×3) | Before | The street named (14b2097) | Each day by its counts (f6614ac) | Flat guess |
|---|---|---|---|---|
| Melbourne walking, 187 sites | 45 (77) | 47 (74) | 47 (74) | 63 (91) |
| Melbourne riding, 65 then 66 | 17 (31) | 23 (34) | 23 (34) | 24 (44), then 27 (46) |
| Sydney walking, 123 | 70 (93) | 72 (99) | 72 (99) | 47 (65) |
| Sydney riding, 110 | 63 (80) | 63 (80) | 63 (80) | 60 (86) |

- Ranks: Melbourne walking 0.64 → 0.69, riding 0.39 → 0.44; Sydney walking 0.78 → 0.84, riding 0.75.
- Medians, model over count: Melbourne walking 0.29 → 0.28, riding 0.42 → 0.47; Sydney walking 0.63 → 0.65.
- Melbourne's riding takes one more site into the fit: a count line now matched to riding links where it had none.
- The first run of the street mend read a compass direction as a bearing. Its left-out figures within ×2 were the same;
  a site or two moved within ×3. It set Sandridge Bridge, Birrarung Marr's bridge entry and two trail counters against a
  way their labels named and they did not run along, so the 10 m rule above was added before the commit.
- The test sets the model against the weekday, so the correction by day leaves it as it was, as it should.

**What a visitor is shown at a counted site** (the report's `week.withheld`): the week corrected by every other count,
the site's own withheld, a weekday over the hours the site counted, against its count. "The model alone" is the fitted
model before the correction, every site in the fit. Sites the model laid nothing on, sheds and thin sites are left aside.

| Within ×2 | Model alone | Corrected, one factor (14b2097) | Corrected by day (f6614ac) |
|---|---|---|---|
| Melbourne walking, 207 sites | 59 | 111 | 119 |
| Melbourne riding, 142 | 44 | 55 | 57 |
| Sydney walking, 122 | 77 | 88 | 90 |
| Sydney riding, 110 | 63 | 72 | 72 |

By the distance to the nearest other count that corrects the week (f6614ac; model alone → corrected):

| Nearest other count | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| under 100 m | 159 sites: 47 → 92 | 51: 12 → 23 | 32: 20 → 25 | 13: 4 → 9 |
| 100 to 250 m | 41: 10 → 24 | 22: 5 → 4 | 51: 34 → 38 | 35: 23 → 24 |
| 250 to 500 m | 6: 2 → 3 | 30: 5 → 6 | 35: 22 → 26 | 51: 27 → 30 |
| 500 to 1,000 m | | 20: 10 → 12 | 4: 1 → 1 | 11: 9 → 9 |
| 1,000 m and over | 1: 0 → 0 | 19: 12 → 12 | | |

Near another counter the corrected week is what a visitor sees and it is better than the model by itself. Beyond
250 m it is the model: the pull fades by e every 250 m.

**The Harbour Bridge walkway**, on the day mend (f6614ac): 6,395 a weekday (the survey counts 6,236 from 7 am to
midnight), 6,314 an average day, against the State's 3,562 (×1.77). One factor had made it 15,592 and 11,791. Its class
now has weekend days nearly as busy as its weekday (0.96 of it, on average), as the survey has them. The cycleway: 2,260
a weekday, 1,969 an average day, against the State's 1,464 (×1.35).

**The State's daily means by day** (25f4a2d) change neither test, nor Melbourne's week (its State counters give hours).
In Sydney riding's people fall 0.1%; the walkway's average day is 6,087 (×1.71) and the cycleway's 1,963 (×1.34), as
the classes move a little. The cycleway's counter has Saturday and Sunday at 0.39 and 0.47 of its weekday; its link's
class has them at 0.54 each on average, a class being the mean of many links.

## For N: the push-gap rule, as the model applies it

`assign.push_gaps`, at 4dd0d10 and since. A riding node is either end of any link with the RIDE bit (byte 1 of `d`, bit
1). Take the walk-only links (WALK set, RIDE clear) of length at most 30 m (`PUSH_M`), each weighing its length plus
0.01 m (`EPS`), as an undirected graph over the network's nodes. From every riding node at once find each node's distance
d along that graph (Dijkstra, stopping at 31 m; a riding node is at 0). A walk-only link u–v of length l is a push gap when
d(u) + l + d(v) ≤ 30.03 m. Nothing else enters: not the kind of way, not the tags, not bridge or tunnel, not one-way (a gap
is ridden both ways). Two consequences: d(u) and d(v) may come from the same riding node, so a walk-only spur off a riding
node is a gap where twice its length is within 30 m (a 10 m dead end off a cycleway is one); and a chain of walk-only links
is a gap only where the whole walk from riding node to riding node is within 30 m. A gap costs its length times four
(`PUSH`, walking pace against 20 km/h on the level), both ways, with no slope or preference.

Since 510a20f the model reads bit 7 of byte 1 (`network.PUSHED`, "riders walk their bicycles here"), set by the bake with
RIDE on these links: it costs a marked link as a gap and writes riders' weeks on it (it has the RIDE bit). On a bake that
marks any link the model's own rule does not run (`assign.gaps`, since 82148e5): the marked links' ends are
riding nodes, and the rule run again would open walks beyond the marked ones, as N found. The rule serves only bakes made
before bit 7. The run's report says which gave the gaps and how many links (`pushGaps`).

## What R must know (the drawing)

- **The bytes are the contract's.** `w` and `r`: volume `round(14 log2(1 + people))`, people both ways on an average
  weekday; class, an index into `movement.json`'s `classes` (0 where the mode may not go, and those links keep the bake's
  zero week); tide, the share heading along the link from 6 to 10 am on a weekday (128 even); basis and source.
- **An hour.** People in hour h of a weekday = volume × `class.weekday[h]`; of a Saturday or Sunday, volume ×
  `class.level.saturday` (or `.sunday`) × that day's share. The split each way is R's `0.5 + (tide/255 − 0.5) ×
  tidal[h]`, and on a weekday the classes' `tidal` values are fitted to exactly that (the slope, over a class's links, of
  each hour's share heading along on the morning's). Weekend tides were not fitted: R's 0.3 on a weekend is R's.
- **Basis.** `observed` only on a counted site's own links, where its count corrects in full (counted within a year of
  the newest count) and the page's weekday hours, volume times the class's shares, come within 25% of the counted hours
  in nine of ten hours of twenty or more (`modellib/observed.py`); `tied` on the links of a site that fails that, of an
  older count, of a junction's arms, and where the counts' share of a link's figure is at least 0.1; `estimated`
  everywhere else, the paths of parks, foreshores and promenades among them (no path keeps the bake's week since the
  second review: the walk for its own sake, above). A link the
  bake marks for riders walking their bicycles is never observed for riding. The source of an observed or tied link is
  the count's source (its index into `movement.json`'s `sources`, which lists `counts.json`'s sources after the
  model's); of an estimated link, the model.
- **Truth labels.** Following the plan's rule, a tied or observed link may be given as a range with the record in
  `movement.json`'s `fit` (the share within two by band of volume); an estimated link with no count in reach is given as a
  word, never a number. The quiet links are where the model is least sure (the bands of volume, above).
- **Classes.** `walk.<row>.<nn>` and `ride.<row>.<nn>`, the row being the weather's (commute, utility, recreation) that
  carries most of the class's weekday people; `<mode>.counted.<nn>` for a counted site's own class, made from its
  counted hours (Melbourne 168, Sydney 112). Walking classes carry `children` (the walks to school's share by hour);
  riding classes carry `scooter` with `scooterBasis`: in Melbourne the City's count lines' share of riders on scooters on
  that kind of way (observed), in Sydney the same borrowed (representative).
- **The file.** `movement.json` (and `.gz`) beside the tiles, named in `meta.json` as `movement`; the city's version `v`
  changes with it, so a page fetches it as `movement.json?v=<v>`.
- **Riders pushing.** A rider walks a bicycle along up to 30 m of walk-only way between riding links (fault 8). Where the
  bake marks such a link (bit 7 of byte 1, "riders walk their bicycles here", with the RIDE bit) its riders are in `r`,
  and R may draw them on foot beside their bicycles. A gap the bake leaves out keeps `r`'s zero week, and a drawn stream
  of riders breaks there.
- **One footway mapped twice carries its people on one alignment.** Within 1.5 km of the centre about a third of the
  walking links carry volume 0 (Melbourne 32%, Sydney 26%; a sixth to a fifth of their length), most beside a parallel that carries
  the route. Decision (c): N's bake merges them (N measuring first). Until it does, where a counter stands on the empty
  one of two, its count is carried on it (`week.lay`) and the route's people on the other: both are drawn full.
- **Riding classes.** Of the clustering's 24: Melbourne 15 recreation, 7 utility, 2 commute; Sydney 11 recreation, 10
  utility, 3 commute. The fit takes riding for recreation to four and Melbourne's riding to work to a quarter, so the
  row in `weather` and the `daylight` share lean to recreation.
- `fit.bands[].under` is people a day on an average weekday, as R reads it.
- **The paths' source.** An estimated link's source may now be the paths' (`model:walks-for-their-own-sake`, the last of
  `movement.json`'s sources), which carries its own record (`sources[].fit`, its `how` a visitor's sentence) and takes
  no word.
- **`fit.<mode>.how` and `terms`.** `how` is the sentence a visitor reads under "How this is known", and nothing else:
  walking's says where the counts are and what the walks about a centre add; riding carries none until its round, and R
  shows nothing there. `terms`, which the page does not show, is the record's terms (what "within two", "under", the
  baseline and the rank are measured against). The page says the record itself from the numbers.

## What L must know (the present hour)

- The week is a typical week of the counts' years, weighted toward the latest (two thirds for each year of age). Where L's
  field from counters scales the week near a counter by live over usual, the week there is already the count's own level:
  the correction made it so, in full on the links of a count within a year of the newest, and fading over a kilometre
  along the network. An older count (the State's riding counters in Melbourne, two and a half to four years) moves its
  links only part way.
- The tiles hold the total of all components, not each one. L's pulses and its field from vehicles, which act on the walks
  to and from stops, cannot take that component apart from the tiles; the components' loads are in
  `.geo/<city>/movement/model/loads/` (one file each, by link) if L comes to need them.
- `children` in a walking class is the share of its weekday hours that is walks to school: on a school holiday L may take
  it out.
- `daylight` is the share of a class's people on walks or rides that keep to daylight (recreation in full, the places
  visitors go at half): after dark L may scale that share down.
- `weather` names the row of `parameters.json`'s `weather` that suits the class best; a class mixes rows, and the row is
  only the largest.
- **`daylight` on riding.** The median of the clustering's riding classes is 0.54 in Melbourne and 0.38 in Sydney, the
  fit carrying many riders as recreation; the counts it was fitted to include the morning's and evening's commuters.
  Dimming riding after dark by `daylight` would take some of them out too.
- **One scale over the week.** A fitted component has one scale in every band; the hours' shape is its rhythm's, and
  near a count the count's. Nothing is borrowed from the other city.

## The feed sentences the model supports

By the site's words (Viveka, 8 December): each statement once, no disclaimer after it, each truth label once. The figures
below are Melbourne's walking record; the page reads them from `movement.json`'s `fit`.

- **Estimated** (basis 1, no count within reach): a word, never a number. *"Busy at this hour. Estimated by the model."*
  (or *Steady*, *Quiet*, by the hour's people). The record does not support a figure here: at the quiet end the model is
  over the count at most sites, at the busy end under it.
- **Tied** (basis 2, a count's correction within reach): a range, its source and, unfolded, the record for its band of
  volume. *"120 to 480 people an hour. The model, corrected to the City of Melbourne's pedestrian counter 240 m north."*
  Unfolded: *"At 22 of 56 counted sites carrying 1,000 to 3,000 people a day, kept out of its fit, the model came within a
  factor of two."* The range runs from half to twice the model's figure for the hour: the span the record measures.
- **Observed** (basis 3, the counted site's own links): the count, its hours within a quarter of the counted ones. *"About 900 people an hour
  on a weekday. Counted by the City of Melbourne's pedestrian counters."* L's live reading replaces it where the
  counter reports.

## Not done

- Nothing was tuned after the test, by the plan's rule; the findings stand as found.
- The first test (Sevtsuk's parameters) was not rerun after faults 9 to 11.
- Footways mapped twice wait on N's merge (decision c); `SIDE_M` stays until it is measured.
- The stations' entrances weigh alike: decision 1 stopped where OpenStreetMap cannot tell the counted lift from the
  escalators beside it (above). The Metro Tunnel's stations are not in S's table.
- Weekend tides are not fitted (R's 0.3 holds).
- TableBuilder's table is not in; riding and walking to work rest on G's simulated journeys.
- Sydney's `carried` score reads the Melbourne fit last written in Melbourne's work folder, whichever bake it came from:
  run Melbourne first on the same bake.
- Riding's part of the second review (the fit going, the route weights and the ends, the weekend's shape by kind of
  route, the riders counted on crossings set against the riding link beside each, Pyrmont Bridge's steps) is the next
  round; the riders counted on Melbourne's crossings stay out until then.
- Melbourne ran first in this round as in the last, so Sydney's `carried` score reads Melbourne's fit of the same round.
- Each network cache (`.geo/<city>/movement/model/net-<v>.npz`, 230 MB for Sydney, 370 MB for Melbourne) is named by the
  city's version, and writing the weeks makes a new one, so a rerun on a written city caches the network again. Old ones
  are safe to delete by hand.

## Decisions for the orchestrator or Viveka

Decided: the survey's kilometres stay held over the whole city (a), and since the review of c82caf4 are reported, not
held (decision 1); N's bake opens the push gaps and marks them (b); N's bake merges footways mapped twice (c); the walks
to stops stand at their laid level, outside the survey's budget (decision 1, which replaces decision 2's hold); the
stations' entrances are weighted by what OpenStreetMap maps (decision 1 of the first round, stopped, above); a count is
set against one piece of each line, along the street its source names, and corrects the days it counted (done); how
the fit weighs its misses, the riders counted on crossings and walking for its own sake (the review of c82caf4, done as
decided, above); the walk for its own sake built for its own sake, chosen by the path and tested apart (the second
review, done, not sound: above); the paths' own source with its record, the visitors' mass and lunch held to the survey
(walking's last round, done: above); what lays the centres' walkers, the walks about a centre (decision 9, done: above);
where the walks about a centre stop (decision 10, done: above). What is left open:

1. **The kind of each entrance, and the Metro Tunnel's stations.** Where OpenStreetMap maps a lift and escalators at one
   entrance it does not say which entrance node is which. The kind would come from S (a table of each station's ways in)
   or N (an entrance per lift, stair and escalator, from the PBF's lifts, steps and `conveying` ways). S's table has none
   of the Metro Tunnel's five stations; their figures would come with the next train counts.
2. **The bound of four binds in riding.** Both cities' walking now folds the walks between shops into the walks about
   a centre (last round Sydney's stood beside them at four, the bound). Riding for recreation stands at four in both
   cities, and Melbourne's riding to work at a quarter. Whether a bound moves is the orchestrator's.
3. **Where the model loses to a yardstick.** Both cities' walking now beats the flat guess and the line on distance
   within ×2 and ×3. In logs the line on distance misses by less in both (Melbourne 0.97 against the written 1.46, Sydney
   1.12 against 1.21), and in Melbourne the flat guess too (1.15). Melbourne's riding loses to the flat guess within ×2.
   Nothing was tuned toward them.
4. **Riders counted on crossings, set against the riding link beside each.** Decision 5 keeps them out until each is set
   where the geometry is plain; no rule for that is written yet.
5. **The words on the paths walked for their own sake.** The walk is not sound at the counts on the paths (half or
   more of a count's links, mend 3); its paths now name a source of their own, which carries that record (walking's last
   round, above), and their figure stays estimated where no count reaches. The words a visitor reads there are the
   orchestrator's, with R. Where people walk for its own sake is later work, wanting counts on ordinary paths, parks and
   foreshores.
6. **The Harbour Bridge's cycleway** stands at ×2.78 the State's figure, with riding for recreation at the bound; at
   c82caf4 it was ×1.41. The plan's test asks ×2.
7. **Lunch**, done as decided: held to VISTA's walks from work, laid from jobs (walking's last round, above). The
   Austin Hospital's footpath and Aird Street come down with it.
8. **The visitors' mass**, done as decided: the State's counts and Wikidata's where one exists, a default by kind of
   place where none does (`model.visitorsByKind`, a guess), at the laid level. Federation Square, the Arts Centre and
   most of what the visitors go to take the default; an open count for any of them would replace it.
9. **What lays the centres' walkers**, done as decided: the walks about a centre, held at both ends, one scale fitted,
   chosen by the left-out rule in both cities (above). Equality at both ends gave way to the draws held to at most
   their share, on how the balancing settles (261ccbc).
10. **Where the walks about a centre stop**, done as decided: the fitted scale where the people present within 800 m
    are at or above the lower quartile of the fit's sites', one at or below the least of them, a straight line against
    the logarithm between; the knots read from the fit's sites alone (above).
11. **A service road in a tunnel is walked on its carriageway.** N's rule (`tools/bake/paths.py` lines 658 to 659,
    `walkable = c >= 2 and foot not in NO`) lets walkers onto any service road without a sidewalk tag, Eastland's and
    Westfield Doncaster's ramps among them (ways 46634104 and 1338145996, neither tagged for foot or access). The walks
    between a centre's own places are now made indoors, and Eastland's ramp still carries 7,795 a weekday; whether a
    walker may use such a ramp is the network's to settle, for the orchestrator to ask N.
