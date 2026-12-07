# Non-car movement: methods, parameters and national data

Research notes for the plan to model people walking, running and riding across each city's whole map. Read on 7 December 2026.
The Sydney and Melbourne sources are in `research-sydney.md` and `research-melbourne.md`; this file covers method, and data that
serves both cities. Its records were in `national.records.json`; workstream A put them in both `registry/sydney/` and `registry/melbourne/` on 7 December 2026 (`handoff-groundwork.md`).

## How to read the citations

Every source carries a mark for how it was read:

- **[F]** the full text was opened and the relevant part read
- **[A]** only an abstract or a catalogue record was opened (publisher page, Crossref, RePEc, Semantic Scholar)
- **[S]** the number comes from a secondary source that was read, named beside it
- **[M]** recalled from memory and not verified: do not build on it without checking
- **[X]** could not be opened (paywall, bot wall, dead link); nothing is reported from it

Three research agents did most of the reading for sections 1 to 5 and 8. I re-opened and checked these myself: Sevtsuk, Basu and
Chancey (2021); the walking-distance table in Daniels and Mulley (2013); the decay coefficients in Iacono, Krizek and El-Geneidy
(2008); the abstract of Parkin and Rotheram (2010); the abstract of Saberi and Lilasathapornkit (2024); and the definition of GEH.
Everything in sections 6 and 7 is from requests made for this report. Two results are my own computation and are marked so: the
weather effect on Melbourne's pedestrian counters (section 3) and the cycling speed table (section 5).

## The method in one page

**Walking.** Build the estimate in two layers.

1. *Structure, from the network and land use.* For every pair of trip ends that people walk between (homes and jobs, stations and
   jobs, stops and homes, shops and shops, jobs and food, homes and parks), send trips from each origin to the destinations within
   walking range, weighted by size and by distance decay, spread over all routes up to 15% longer than the shortest, and sum what
   passes along each link. This is Sevtsuk's "patronage betweenness", and it is the only method that has been fitted to Melbourne's
   counters and published with its parameters (800 m radius, detour ratio 1.15, decay 0.002 per metre). It needs no counts to run,
   so it reaches the suburbs.
2. *Level, from counts.* Regress the counters on those typed flows, in logs, once per time band (morning peak, midday, evening
   peak, late evening, weekend). The coefficients are in effect trip rates by type and hour. Fit them on Melbourne's hundred
   sensors, score them by leaving each sensor out in turn, carry them to Sydney, and let Sydney's twice-yearly counts set one
   scale factor per time band and serve as an independent test. Outside the counted centres, scale each small area so that the
   walking it implies matches the travel survey's walking per resident.

A link's hourly profile then falls out of its mix of trip types, so no site has to be classified by hand.

**Cycling.** Assign origin-destination demand (Census journey to work, the travel surveys' other purposes) along routes chosen for
distance, slope and kind of path, and scale the result to the permanent counters. Add recreation as a separate layer on waterfront
and park paths. Without Strava this is weaker than walking: say "busy, average, quiet" outside counted corridors rather than a number.

**The fit to expect.** At a counted street, after calibration, R² above 0.9. At an uncounted street in the centre of Melbourne,
R² of about 0.55 on the same sensors a year later without sensor effects (Sevtsuk), and a typical error of a factor of two when
sites are truly held out (Utah, Berlin). Carried to another city or out to the suburbs, expect about half of streets within a
factor of two and three quarters within a factor of three, the quiet ones over-stated and the busiest under-stated.

---

## 1. Estimating link volumes from sparse counts

### Direct-demand models

A direct-demand model regresses counts on what surrounds each count site. The models differ little in form; they differ in how
many sites they have and in whether they were tested on sites they had not seen.

| Study | Where and how many | Predictors that carried the fit | Fit |
|---|---|---|---|
| Schneider, Arnold and Ragland 2009, TRR 2140:13–26, doi:10.3141/2140-02 **[A]** | Alameda County, 50 intersections, weekly volumes | Population within 0.5 mi, jobs within 0.25 mi, commercial properties within 0.25 mi, a regional rail station within 0.1 mi | Adjusted R² 0.897, in-sample only |
| Schneider et al. 2012, TRR 2299:65–78, escholarship.org/uc/item/8cs2g40c **[A]** | San Francisco, 50 intersections, log-linear | Households, jobs, high-activity zones, slope (negative), a university nearby, signal control | Adjusted R² 0.804, in-sample |
| Miranda-Moreno and Fernandes 2011, TRR 2264:74–82, doi:10.3141/2264-09 **[A]** | Montreal, signalised intersections (1,018 **[S]**), 8-hour counts | Doubling population density raises flow 23–37%; doubling commercial space 11–12%; days above 30 °C cut flow by up to 22% | Elasticities only; sites not random |
| Hankey et al. 2012, Landscape and Urban Planning 107:307–316, doi:10.1016/j.landurbplan.2012.06.005 **[F, companion report CTS 12-24]** | Minneapolis, 259 sites, 12-hour counts, tested on 85 sites a later year | Bicycles: off-street path +332%, on-street lane +37%, −18% per km from the centre. Pedestrians: −15% per km from the centre | Adjusted R² 0.38 (bicycles), 0.30 (pedestrians); negative binomial pseudo-R² 0.48 and 0.42 |
| Hankey and Lindsey 2016, TRR 2586:48–58, doi:10.3141/2586-06 **[A]** | Minneapolis, 471 sites, 954 counts, 4–6 pm | Population density and industry at a large scale; bicycle facilities, retail, open space and transit stops within 100–400 m | Adjusted R² about 0.5 |
| Hankey et al. 2021, Transportation Research D 90:102651, doi:10.1016/j.trd.2020.102651 **[A]** | 4,145 sites in 20 US cities, machine learning | Street-view features, points of interest, Census | 10-fold R² 0.82–0.88, but folds are random, not by place |
| Griswold et al. 2019, TRR 2673(4):941–950, doi:10.1177/0361198119837235 **[F, Caltrans report CA18-2452]** | California state highways, 1,270 intersections, annual crossings | ln jobs within ¼ mi 0.390; ln street segments within ½ mi 0.302; walk-commute share 2.84; principal arterial 0.457; four-way 0.413 | Adjusted R² 0.714; coefficient of variation of the estimates 1.5 |
| Singleton, Park and Lee 2021, Utah DOT UT-21.32, rosap.ntl.bts.gov/view/dot/60875 **[F]** | Utah, 1,494 signals, daily volumes from push-button data (median 110, mean 270) | ln population density within ½ mi 0.326; ln job density within ¼ mi 0.124; each transit stop 0.068; major road 0.242 | 10-fold RMSE 0.933 and MAE 0.701 in log units: a typical error of a factor of two. Under-estimates the busiest places |
| Munira and Sener 2017, TTI/Safe-D review **[F]** | Review of direct-demand models | Population and job density, transit, the centre and universities recur; signs vary between cities | Negative binomial beats Poisson and OLS; few studies validate |

NCHRP Report 770 **[X]** was not opened.

What these say together: with fifty sites a model fits almost anything (R² 0.8–0.9) and proves little; with hundreds to thousands
of sites the honest figure is R² 0.3–0.7 and an error of about a factor of two.

### Network models

- **Hillier et al. 1993**, Environment and Planning B 20:29–66, doi:10.1068/b200029 **[X; citation confirmed through Crossref]**.
  The founding claim, that the street grid alone explains much of where people walk, is from memory **[M]**.
- **Dhanani, Tarkhanyan and Vaughan 2017**, Transportation Research A 103:54–69, doi:10.1016/j.tra.2017.05.020 **[F]**. London.
  The target is not counts but walking intensity from 300,000 routed travel-survey walk stages in 15,477 hexagons of 350 m.
  Angular closeness at 2,000 m is the best single measure (R² 0.76; betweenness at 2,000 m 0.72; junction density 0.66). The
  final model reached R² 0.92 on a random 40% of hexagons, with weights of 2.89 for transit accessibility, 2.30 for closeness,
  0.82 for land-use intensity and 0.57 for population density. Optimistic: neighbouring hexagons fall on both sides of the split.
- **Cooper 2017**, J. Transport Geography 58:157–165, doi:10.1016/j.jtrangeo.2016.12.003 **[A]**. Cardiff cyclists: betweenness
  with a hybrid cost of distance, angular change, motor traffic and slope; 121 sites, R² 0.61 **[S, Bhowmick 2023]**.
- **Cooper 2018**, Int. J. Sustainable Transportation 12:714–724, doi:10.1080/15568318.2018.1432730 **[A]**. Several betweenness
  runs at different radii combined by cross-validated ridge regression, which in effect fits the distance decay; r² 0.78 **[S]**.
- **Cooper, Harvey, Orford and Chiaradia 2021**, Transportation 48:643–672, doi:10.1007/s11116-019-10072-0 **[A; F of the GISRUK
  2018 short paper]**. Cardiff's centre, 1 km²: flows from everywhere to shops, shop to shop, stations to shops and car parks to
  shops, weighted by retail floor area, trips of 200 m up to a 1.2 km catchment; calibrated on 2007, validated on 2010–11.
- **Sevtsuk 2021**, J. American Planning Association 87:512–526, doi:10.1080/01944363.2020.1864758 **[A]**. Kendall Square, about
  60 segments, detour ratio 1.15. The method paper for the next one.
- **Sevtsuk, Basu and Chancey 2021**, PLOS ONE 16(9):e0257534, doi:10.1371/journal.pone.0257534 **[F, re-opened]**. The one study
  that fits a network model to Melbourne's counters.
  - 32 sensors active throughout 2014–18; the City's property census (CLUE) for trip ends.
  - Ten origin-destination pairs kept out of 36 tried, among them train stations and jobs, tram stops and jobs, tram stops and homes, homes
    and jobs, car parks and jobs, amenities and amenities, jobs and places to eat, homes and parks, jobs and parks.
  - Routing by metric distance within 800 m, detour ratio 1.15, decay exp(−βd) with β = 0.002 per metre (0.001 between stations
    and jobs; car parks to jobs limited to 400 m).
  - With a dummy for every sensor: R² 0.92, 0.96 and 0.93 for the morning, lunch and evening hours in the calibration year, and
    0.78, 0.82 and 0.74 predicting the next year.
  - Without sensor dummies, which is the only form that can be carried to an uncounted street: 0.53, 0.57 and 0.55. Weather, day
    and season alone give 0.07, 0.08 and 0.06. Even this is the same sensors a year later, not sensors held out.
  - Stations to jobs carries about 60% of the morning fit and 40% of the evening; amenities to amenities over 60% at lunch.
  - Error drifts up about 12% over four years as the city changes.
- **Sevtsuk et al. 2026**, Nature Cities 3:136–145, doi:10.1038/s44284-025-00383-y **[A]**. The same method over all New York,
  about 1,000 weekday and 450 weekend count segments. Fit not seen.

*Radii.* Walking: 800 m metric with exponential decay (Sevtsuk); 200–400 m for shop-to-shop trips (Cooper); 2,000 m angular for
intensity over an area (Dhanani). Cycling: no single radius was verified; Cooper fits it by mixing radii.

### Demand models on a grid

- **MoPeD**: Clifton, Singleton, Muhs and Schneider 2016, J. Transport Geography 52:111–122, doi:10.1016/j.jtrangeo.2016.03.009
  **[X; F of the authors' slides]**. Portland on 80 m cells: trip generation, a walk/not-walk choice, then destination choice. Its
  Pedestrian Index of the Environment scores each cell 20–100 from six things: people and jobs, transit access, everyday shops and
  services, block size, footpath extent, comfortable facilities. It assigns no routes and was validated on trip length, not counts.
- **MoPeD 2.0**: Zhang, Moeckel and Clifton, Transportation 51(4), doi:10.1007/s11116-022-10365-x **[slides]**. Replaces the index
  with people plus jobs within 800 m and assigns routes in MATSim. No fit to counts seen.

### Origin-destination assignment

- **Propensity to Cycle Tool**: Lovelace et al. 2017, J. Transport and Land Use 10(1), jtlu.org/index.php/jtlu/article/view/862
  **[F]**. Census commute pairs (7,201 zones), a logistic model on distance and hilliness, fastest routes summed onto the network.
  Commuting only, no trips within a zone, not validated against counts.
- **Broach, Dill and Gliebe 2012**, Transportation Research A 46:1730–1740, doi:10.1016/j.tra.2012.07.005 **[A]**. Route choice of
  164 riders over 1,449 trips in Portland. An off-street path is worth about a quarter less distance and a bicycle boulevard about a
  sixth less; each turn costs about 7% **[S, search snippet]**. Upslope penalties of roughly +37% (2–4%), +120% (4–6%) and +320%
  (over 6%) are **[M]**.
- **TfL's Cynemon**: **[S]** only; no validation report found.

### Machine learning and crowdsourced data

- **Jestico et al. 2016**, doi:10.1016/j.jtrangeo.2016.03.006 **[A]**. Victoria BC: Strava against counts r² 0.40–0.58, one Strava
  rider for every 51.
- **Nelson et al. 2021**, Transportation Research C 125:102981, doi:10.1016/j.trc.2021.102981 **[F]**. 1,209 sites in five cities:
  a model shared between cities fits R² 0.08–0.80, a city's own model 0.68–0.92. How well the counts represent the network decides
  the accuracy.
- **Lee and Sener 2021**, Transport Reviews 41:27–47, doi:10.1080/01441647.2020.1798558 **[F]**. Strava is 1–5% of riders.
- **Kaiser, Klein and Kaack 2025**, Environmental Data Science, arXiv:2406.18454 **[F]**. Berlin, 20 permanent and 12 short-count
  stations, each left out in turn. Error (SMAPE) 41% daily at the permanent stations, but 67–71% at the twelve independent sites,
  no better than a baseline. Ten days of counting at a site halves its error.
- **Chen et al. 2020**, doi:10.1016/j.compenvurbsys.2020.101481 **[A]**. Counting pedestrians in street-view images agrees
  moderately with field counts (α 0.70–0.80), best on busy streets.

### Australian work

- **Bhowmick et al. 2023**, Transport Reviews 43:622–651, doi:10.1080/01441647.2022.2147240 **[F]**. A review of 41 studies of
  link-level cycling volumes: 29 direct-demand, the rest network, four-step, agent-based or matrix estimation. Of those that
  validated, R² 0.19–0.88 and error (MAPE) 29–38%; ten reported no accuracy at all. No study compared methods in one city.
- **Bhowmick et al. 2024**, ATRF, "Modelling link-level bike riding volumes in Greater Melbourne" **[F]**. Travel-survey trips,
  route choice fitted to 19,782 GPS trips by 673 riders on OpenStreetMap, then matrix estimation against 48 counted links:
  error 25%, R² 0.86. That is the fit after calibrating on those same links, most of them near the centre.
- **Gupta, Bhowmick, Saberi and Beck 2024**, arXiv:2410.08522 **[F, part]**. City of Melbourne: 15,933 links, 141 counters. A
  graph network degrades sharply when 98.9% of links have no count, which is our case; a random forest is steadier.
- **Saberi and Lilasathapornkit 2024**, arXiv:2404.00162 **[F; abstract re-opened]**. The NSW Six Cities: 188,999 walking links
  and 114,885 cycling links, 634 walking and 160 cycling count sites. The main inputs are link-level mobile-phone walking counts
  and Strava, neither of which is open. Tested on sites split by place: walking R² 0.83 (mean error 2,847 a day where the median
  site carries 616); cycling R² 0.87 (mean error 45 a day, median site 120). It over-estimates quiet links: a tenth of walking
  links come out at more than eight times the phone count.
- **Asher, Oswald and Malleson 2025**, Environment and Planning B 52:1994–2017, doi:10.1177/23998083251319058 **[F]**. Melbourne's
  counters, a random forest by the hour: R² 0.88 on later dates. Knowing only which sensor it is does nearly as well as every
  spatial feature, and betweenness of the nearest road added nothing. Leakage between neighbouring sensors is unresolved.
- **Jafari et al. 2021**, arXiv:2112.12071 **[F, part]**. A MATSim model of Melbourne checked against 48 bicycle and 48 pedestrian
  sensors: cycling error is high all day because its route choice ignores paths and slope.
- **Conrow et al. 2018**, Applied Geography 92:21–30, doi:10.1016/j.apgeog.2018.01.009 **[S]**. Sydney: Strava against Super
  Tuesday counts at 122 sites, R² 0.79; Strava over-represents the northern suburbs.
- **Walkability index** (AURIN, Australian Urban Observatory) **[S]**: dwelling density, street connectivity and everyday
  destinations within 1,600 m. Tested against surveys, not against counts.
- **Not found**: any report of expansion factors by CDM Research, a link-level model behind Victoria's strategic cycling corridors,
  or a Transport for NSW method note. The model Saberi built for Transport for NSW has not been published as data.

### What carries the weight

- **Pedestrians**: jobs within about 400 m and people within about 800 m; shops and food; rail stations weighted by service;
  street density and road class; distance from the centre; universities. Which of them matters depends on the hour: stations and
  jobs at the peaks, shops and food at lunch.
- **Cyclists**: the kind of facility (an off-street path far above a painted lane), slope, traffic, distance from the centre.
  Where Strava is to hand it outweighs all of them.

### What this means for the design

Use typed origin-destination betweenness for structure and the counters for level, because that pairing is the only one fitted to
Melbourne's sensors with published parameters and the only one that reaches streets with no count near them. Do not train a
free-form machine-learning model on a hundred clustered sensors: the Melbourne study that did found it learned the sensors, not
the streets. Report fit only from sensors left out, and expect a factor of two.

---

## 2. Temporal profiles and factoring

### Standard practice

- **National Bicycle and Pedestrian Documentation Project, Count Adjustment Factors** (Alta/ITE, 2009) **[F]**,
  bikepeddocumentation.org. A short count is divided by the share of the day its hours hold, then by the day's share of the week,
  then the month's share of the year. It tabulates hourly shares for paths and for dense pedestrian districts, and day shares of
  Monday 14%, Tuesday 13, Wednesday 12, Thursday 12, Friday 14, Saturday 18, Sunday 18. It advises averaging two or three counts
  taken Tuesday to Thursday.
- **FHWA Traffic Monitoring Guide**, chapter 4 of the 2013 edition **[F, read through a summariser]** and the 2022 edition
  **[F, searched]**, fhwa.dot.gov/policyinformation/tmguide. Three factor groups: commuter (two peaks, weekdays above weekends),
  recreational (one midday peak, weekends above weekdays) and mixed. Sites are grouped by eye from continuous counts; with none,
  borrow from a similar site. Three to five continuous counters a group; a short automatic count should run seven days, fourteen
  for preference. Its reference accuracy for motor traffic is ±28–34% at 95%.
- **Miranda-Moreno, Nosal, Schneider and Proulx 2013**, TRR 2339:68–79, doi:10.3141/2339-08 **[F, preprint]**. Two indices: weekend
  over weekday daily volume (WWI) and 7–9 am over 11 am–1 pm (AMI). **The paper gives no thresholds**; it reports the ranges its
  four classes fell in:

  | Class | WWI mean (range) | AMI mean (range) |
  |---|---|---|
  | Utilitarian | 0.65 (0.53–0.82) | 1.97 (1.26–2.97) |
  | Mixed utilitarian | 1.08 (0.84–1.59) | 1.64 (1.16–2.17) |
  | Mixed recreational | 1.26 (0.96–1.51) | 0.54 (0.32–0.88) |
  | Recreational | 1.97 (1.77–2.26) | 0.28 (0.24–0.33) |

  In the preprint's table of hourly factors the column headed "Utilitarian" has one afternoon peak and looks like a weekend
  profile; check the published version before copying it.
- **Johnstone, Nordback and Lowry 2017**, WSDOT WA-RD 875.1 **[F]**. The only explicit thresholds found. Commute: weekend peak hour
  below the weekday's and the 7–9 am mean more than 1.5 times the 11 am–1 pm mean. Non-commute: weekend peak above 1.8 times the
  weekday's, or 1.0–1.8 with a morning ratio below 1.5. Mixed: the rest. Applying the wrong group adds more than 25% error.
- **Nordback et al. 2013**, TRR 2339:90–97, doi:10.3141/2339-10 **[F, preprint]**. Boulder. Error of an annual average estimated
  from one short count: 54% from one hour, 46% from two evening hours, 30% from twelve hours midweek, 22% from a week, 15% from
  four weeks. Count in the busy season: 16–24% then against 63–70% in winter.
- **Hankey, Lindsey and Marshall 2014**, TRR 2468:64–73, doi:10.3141/2468-08 **[F, preprint]**. Factors for each day of the year
  halve the error of day-of-week by month factors (20% against 40% from a one-day count).
- **Phung and Rose 2007**, ATRF 30 **[F, archived copy]**. Thirteen VicRoads loop sites in Melbourne over a year. Weekday over
  weekend volume splits them cleanly: commuter trails 1.25–2.55, recreational 0.59–0.72. Share of a weekday:

  | Trail | 7–9 am | 9 am–4 pm | 4–7 pm | 7 pm–7 am |
  |---|---|---|---|---|
  | Commuter | 28.4% | 25.9% | 33.7% | 11.9% |
  | Recreational | 19.0% | 41.9% | 29.9% | 9.1% |

  So a 7–9 am count on a commuter trail times 3.5 is about the weekday total: the nearest thing found to a Super Tuesday factor.
  Summer is about 65% above winter on commuter trails and 130% above on recreational ones. Public holidays cut commuter trails by
  19–52% and lift recreational ones by up to 37%.
- **ATAP M4 Active Travel 2023** **[F]**, atap.gov.au. Days a year by purpose only: work 230, education 220, recreation 104–114.
- **NCHRP 797** **[X]**. No Austroads, Transport for NSW or Victorian expansion factors were found.

### Melbourne's sensors, sorted by the two indices

- **Liddle, Jiang and Malleson 2025**, J. Geographical Systems 27:425–453, doi:10.1007/s10109-025-00469-0 **[F, through a
  summariser]**. Three components explain about 95% of the daily variation across 94 sensors: how busy, how much of a commuter
  rush, and lunchtime against evening. It tabulates no hourly shares.
- **Computed for this report** from the City of Melbourne's hourly counts, December 2025 to November 2026:

  | Sensor | WWI | AMI | Largest weekday hour |
  |---|---|---|---|
  | Southern Cross Station | 0.16 | 2.09 | 15.9% at 8 am |
  | Collins Place | 0.27 | 1.85 | 18.1% at 8 am |
  | Bourke Street Mall | 1.16 | 0.17 | 11.3% at 1 pm |
  | Town Hall | 1.16 | 0.25 | 9.3% at 1 pm |
  | Chinatown, Little Bourke Street | 1.57 | 0.18 | 11.0% at 7 pm |
  | Lygon Street | 1.59 | 0.24 | 10.1% at 8 pm |

  The two indices separate commuter streets from the rest for people on foot as they do for bicycles, but retail and nightlife
  look alike on both. A third index is needed: the share of the day after 6 pm. Chinatown carries 24% of its weekend volume
  between 10 pm and 5 am.

### Default profiles

Share of the day in each hour from midnight; each row sums to 1. All eight rows were built for this report, not copied from one
source. Commuter: the mean of the Southern Cross and Collins Place sensors. Retail: Bourke Street Mall, Town Hall and Collins
Street. Nightlife: Chinatown and Lygon Street. Recreational weekend: Miranda-Moreno's recreational class (Quebec trails, so no
dawn peak). Recreational weekday: Miranda-Moreno's mixed-recreational shape rescaled to Phung and Rose's shares.

```
hour          0    1    2    3    4    5    6    7    8    9    10   11   12   13   14   15   16   17   18   19   20   21   22   23
commuter wd  .002 .001 .000 .000 .000 .002 .014 .057 .168 .100 .048 .044 .071 .063 .051 .060 .105 .128 .044 .016 .009 .007 .006 .004
commuter we  .010 .006 .004 .003 .003 .003 .008 .018 .029 .048 .064 .075 .091 .084 .083 .082 .083 .073 .068 .051 .033 .026 .032 .023
recreat. wd  .003 .002 .002 .002 .003 .005 .012 .096 .094 .040 .055 .055 .051 .073 .078 .068 .108 .100 .091 .028 .016 .008 .006 .004
recreat. we  .000 .000 .000 .000 .000 .002 .011 .015 .026 .064 .114 .118 .104 .111 .120 .093 .067 .051 .045 .037 .016 .004 .001 .001
retail   wd  .004 .002 .001 .001 .000 .002 .005 .013 .033 .037 .049 .069 .100 .106 .089 .085 .085 .096 .070 .051 .040 .031 .020 .011
retail   we  .012 .007 .005 .003 .002 .002 .002 .004 .010 .025 .047 .073 .090 .100 .108 .105 .098 .082 .063 .052 .039 .031 .024 .016
nightlife wd .009 .005 .003 .002 .002 .001 .003 .009 .017 .022 .032 .047 .072 .074 .060 .056 .054 .075 .090 .099 .096 .084 .058 .030
nightlife we .040 .019 .011 .007 .003 .002 .002 .003 .007 .014 .026 .042 .058 .067 .064 .061 .058 .068 .081 .091 .088 .079 .064 .045
```

Weekend over weekday volume: 0.16–0.27 for commuter streets in the centre, 0.4–0.8 for Melbourne's commuter bicycle trails, about
0.9–1.2 for retail, about 1.6 for nightlife, 1.5 (Phung and Rose) to 2.0 (Miranda-Moreno) for recreational riding.

### What this means for the design

Give each trip type its own profile and let a link's profile be the mix of the types that use it; this replaces classifying
streets by hand and extends to streets with no counter. Use the three indices (weekend ratio, morning ratio, evening share) to
check the mix against real counters. Fit the profiles from Melbourne's sensors and Sydney's hourly survey days rather than from
North American tables, which have no nightlife and no dawn.

---

## 3. Weather

### Cycling, mostly from Melbourne

- **Phung and Rose 2007**, ATRF 30 **[F, archived copy]**. Thirteen Melbourne sites, daily volumes, log-linear.

  | Condition | Commuter trails | Recreational trails |
  |---|---|---|
  | Light rain, 0.2–10 mm in the day | ×0.84–0.92 | ×0.81–0.90 |
  | Heavy rain, 10 mm or more | ×0.76–0.87 | ×0.75–0.86 |
  | Strong wind, 40–62 km/h | ×0.79–0.89 | ×0.71–0.84 |
  | Each hour of sunshine | +1.6–3.7% | +3.6–5.0% |

  The best air temperature is about 28 °C, and the fall is steeper above it than below. Recreational trails are 1.3 to 2 times as
  sensitive as commuter trails to temperature, sunshine and season, but **not to rain**, where the two are alike. Light rain with
  strong wind on the Bay Trail: −48%.
- **Ahmed, Rose and Jacob 2010**, ATRF 33 **[F, archived copy]**. Four Melbourne commuter sites, peak periods: light rain about
  −13%, heavy rain about −40%, strong wind −12 to −20%; best apparent temperature 25–28 °C.
- **Ahmed, Rose and Jakob 2013**, 13th WCTR **[F]**, wctrs-society.com. Weekday 6–9 am counts with rain measured in those hours:

  | Effect | Melbourne, St Georges Road | Brisbane, Normanby |
  |---|---|---|
  | Light rain in the period | ×0.79 | ×0.73 |
  | Heavy rain in the period | ×0.54 | ×0.47 |
  | Rain the day before | −1% per mm | −1% per mm |
  | Best apparent temperature | about 20 °C | about 25 °C |
  | Public holiday | −75% | −77% |

  Melbourne's temperature term is ln Q = 0.05·AT − 0.0013·AT², that is a multiplier of exp(−0.0013·(AT − 20)²).
- **Tin Tin et al. 2012**, Environmental Health 11:12, doi:10.1186/1476-069X-11-12 **[A]**. Auckland, hourly: −10.6% per mm of
  rain, +3.2% per °C, −1.4% per km/h of gust, +26% in an hour with sunshine.
- **Wu, Yoo, Pettit and Lee 2024**, J. Transport and Land Use 17(1):1–21 **[F, part]**. Sydney, hourly Strava: rain now, rain in
  the last two hours and wind all deter; it takes 13–26 °C as Sydney's comfortable band. No simple multipliers.
- **Miranda-Moreno and Nosal 2011**, TRR 2247:42–52, doi:10.3141/2247-06 **[A]**. Montreal: rain in the last three hours counts as
  well as rain now; heat above 28 °C with humidity above 60% turns negative.
- Richardson 2000, Nankervis 1999 (doi:10.1016/S0965-8564(98)00022-6) and Keay 1992 are **[S]** through the papers above.
  Corcoran et al. 2014 (Brisbane CityCycle), Thomas et al. 2013 and Böcker et al. 2013 are **[A]** with no coefficients seen.

### Walking

The literature gave no Australian coefficient. Abroad: precipitation −13% by the hour in Montpelier, Vermont (Aultman-Hall et al.
2009 **[S]**); about −32% on rain days across nine cities (de Montigny et al. 2012 **[S, press report]**); rain significant at
only a few of 49 Utah signals (Runa 2020 **[A]**). Asher et al. 2025 **[F]** found rain the most important weather feature for
Melbourne's sensors but far below hour and weekday, and gave no coefficient.

**So I measured it.** Fourteen City of Melbourne sensors (CC BY 4.0), every hour from December 2025 to November 2026, against
hourly rain, temperature and gusts for the centre of Melbourne from Open-Meteo's archive (CC BY 4.0). Each hour's count is divided
by the median of the same sensor, weekday and hour in dry, mild hours within four weeks either side. Public holidays and
20 December to 10 January are left out. 62,480 sensor-hours; 7 am to 10 pm unless said.

| Condition | All 14 | Commuter (3) | Retail (6) | Evening streets (2) | River promenade and bridges (3) |
|---|---|---|---|---|---|
| Rain 0.1–0.5 mm in the hour | ×0.93 | ×0.93 | ×0.94 | ×0.91 | ×0.87 |
| Rain 0.5–2 mm in the hour | ×0.77 | ×0.75 | ×0.84 | ×0.78 | ×0.58 |
| Rain 2 mm or more in the hour (26 days) | ×0.65 | ×0.65 | ×0.71 | ×0.69 | ×0.41 |
| Dry now, 0.5 mm or more in the last two hours | ×0.91 | | | | |

- Rain of 0.5 mm or more: ×0.79 on weekdays, ×0.67 at weekends.
- Temperature, dry hours, 10 am to 7 pm: no effect from 8 to 28 °C (0.99–1.01); ×0.93 at 28–32 °C; ×0.87 at 32–36 °C (7 days);
  ×0.59 at 36 °C and over, but that rests on two days either side of the Australia Day holiday and should not be trusted.
- Evening streets and the promenade from 6 to 10 pm: ×0.91 below 12 °C, ×1.04 from 18 to 30 °C.
- Gusts up to 60 km/h: no effect.

Cautions. The rain is from a weather model's reanalysis, not a gauge, so its hours are smeared and the true effect is probably
stronger. A counter on an open footpath loses people to arcades, trams and covered ways when it rains, so these are multipliers
for footfall on the street, not for trips. One year, one city.

### Darkness

**Uttley and Fotios 2017**, J. Environmental Psychology 53:1–10 **[F]**, eprints.whiterose.ac.uk/140125. Counters in Arlington,
Virginia, compared either side of the clock change: at the same clock hour, daylight has 1.62 times the pedestrians and 1.38 times
the cyclists that darkness has. As multipliers for darkness: ×0.62 and ×0.72.

### What this means for the design

Apply weather by trip type, not by street: recreation loses about half in steady rain, commuting and shopping a quarter. Use the
Melbourne rain multipliers above for walking in both cities until Sydney has hourly counts of its own, and Ahmed's period
multipliers for cycling. Leave pedestrian wind and mild-temperature effects at one; apply heat only above 28 °C, and label it weak.

---

## 4. Transit as a source of people on foot

### How far people walk

- **Daniels and Mulley 2013**, J. Transport and Land Use 6(2):5–20, doi:10.5198/jtlu.v6i2.308 **[F, table re-checked]**. Sydney
  Household Travel Survey 2006–09, 1,906 walks from home to public transport, network distance.

  | Metres | n | Mean | Lower quartile | Median | Upper quartile |
  |---|---|---|---|---|---|
  | Train | 667 | 805 | 539 | 749 | 1,018 |
  | Bus | 1,084 | 461 | 162 | 364 | 655 |

  Train in inner Sydney: median 688; outer Sydney: 829. From home, 50% reach the train on foot and 89% the bus. Who the person is
  explains almost nothing (R² 0.02 or less); the mode decides.
- **Victoria Walks (Eady and Burtt) 2019**, "Walking and transport in Melbourne suburbs" **[F]**. From VISTA: median walk from home
  721 m to a train, 390 m to a bus, 360 m to a tram. From home 48% walk to the train; from all origins 66%. To bus and tram
  stops 94%.
- **Burke and Brown 2007**, Road and Transport Research **[S]**. Brisbane: median 600 m and 85th percentile 1.3 km from home to a
  stop.
- **El-Geneidy et al. 2014**, Transportation 41:193–210, doi:10.1007/s11116-013-9508-z **[A]**. Montreal, 85th percentile: 524 m to
  a bus, 1,259 m to commuter rail.
- **O'Sullivan and Morrall 1996**, TRR 1538 **[S]**. Calgary light rail: mean 649 m in the suburbs but 326 m in the centre.
- **Guerra, Cervero and Tischler 2012**, TRR 2276, doi:10.3141/2276-12 **[F, working paper]**. Across 1,449 US stations the choice
  of catchment radius hardly changes how well ridership is predicted; weak support for 400 m for jobs and 800 m for homes.
- **Iacono, Krizek and El-Geneidy 2008**, MnDOT report 2008-11 **[F, coefficients re-checked]**. Decay exp(βx), x in km:

  | Trip | β per km |
  |---|---|
  | Walk to work | −1.68 |
  | Walk to shops | −2.11 |
  | Walk to a restaurant | −1.40 |
  | Walk for recreation | −0.69 to −0.77 |
  | Walk to a local bus | −2.15 |
  | Walk to light rail | −1.93 |
  | Cycle to work | −0.20 |
  | Cycle to shops | −0.51 |
  | Cycle for recreation | −0.23 to −0.38 |

- **Larsen, El-Geneidy and Yasmin 2010**, Canadian J. Urban Research 19(1):70–88 **[F]**. Montreal: walk trips median 653 m, cycle
  trips median 2.2 km.
- No source was found for ferries, metro or Sydney's light rail.

A curve fitted for this report to Daniels and Mulley's quartiles: the share of train walkers who come from beyond d is
exp(−(d/870 m)^2.5); for bus it is close to a plain exponential with a mean of about 480 m.

### From train door to street

- **Molyneaux, Hänseler and Bierlaire 2014**, STRC **[F, draft]**, strc.ch/2014/Molyneaux_EtAl.pdf; and **Hänseler, Molyneaux and
  Bierlaire**, EPFL report 2015 **[F]**, the preprint of their 2017 Transportation Science paper. Lausanne station. After a train
  stops nothing leaves the platform for a dead time (30 to 38 s in the draft, standard deviation 13 s), then people flow out at a
  steady rate until all have gone. The rate rises with the number alighting to a ceiling set by the exits (4.5 a second through
  four 2.7 m ways). The pulse lasts under a minute for up to 333 people and was never seen to pass two. 91% leave the station;
  the rest change trains.
- **Metrolinx DS-12 Pedestrian Flow Modelling Design Standard 2024** **[F]**. Design values after Fruin and TCRP 165: people clear
  a platform at 1.5 m/s; an escalator carries 100 a minute per metre of width; a fare gate 25 a minute; stairs 28–35 a minute per
  metre.
- Not opened: TCRP 165 itself, London Underground's station standards, Daamen and Hoogendoorn. **No measured time from train to
  street was found for any Sydney or Melbourne station.**

### What this means for the design

Treat every arrival in the live feed as a pulse: alighting passengers leave the gates from about 40 seconds after the doors open
plus the walk through the station, at no more than the exits allow, and spread along nearby links with a time lag of distance
over 1.34 m/s and a weight that decays with distance. Use a mean of about 330 m in the centre and the Sydney survey's curve at
the home end. The lag through each station is a guess until someone times it; say so.

---

## 5. Speeds and behaviour

### Walking

- **Weidmann 1993** (ETH, IVT-Bericht 90) **[X]**. Mean free speed 1.34 m/s is confirmed in Seyfried et al. 2005 (arXiv
  physics/0506170 **[F]**); its standard deviation of 0.26 m/s is **[S]**.
- **Bohannon and Williams Andrews 2011**, Physiotherapy 97:182–189, doi:10.1016/j.physio.2010.12.004 **[A; table read from a
  university sheet]**. 23,111 people in 41 studies, normal pace: men 1.36–1.43 m/s from 20 to 59, 1.34 in their sixties, 1.26 in
  their seventies, 0.97 over 80; women 1.31–1.39, then 1.24, 1.13 and 0.94.
- **Knoblauch, Pietrucha and Nitzburg 1996**, TRR 1538:27–38, doi:10.3141/1538-04 **[A]**. Crossing a road, 15th percentile:
  1.25 m/s under 65, 0.97 m/s at 65 and over.
- **FHWA-RD-98-107** (Rouphail et al. 1998) **[F]**. Design speed 1.2 m/s; 1.0 m/s where more than a fifth are elderly.
- **Finnis and Walton 2008**, Ergonomics 51:827–842 **[A]**. New Zealand streets: means of 1.33–1.58 m/s.
- Austroads Guide to Traffic Management Part 9 **[X]**; its 1.2 m/s design value is **[S]**.
- **Gradient**: Tobler's hiking function, W = 6·exp(−3.5·|S + 0.05|) km/h, confirmed in **Campbell et al. 2019**, Applied Geography
  106:93–107 **[F]**, who fitted the same shape to 29,928 Strava users. Fastest on a 5% descent. Rescaled to a flat speed:
  ×1.19 at −5%, ×1.00 at −10%, ×0.84 at +5%, ×0.70 at +10%, ×0.50 at +20%.
- **Stairs**: 0.40–0.53 m/s along the ground (FHWA-RD-98-107, after Fruin **[F]**); Weidmann's 0.44 **[S]**.

### Running

Strava's 2024 average run was 6:22 a kilometre, 2.62 m/s **[S, news report]**. parkrun's average 5 km takes just over 32 minutes
worldwide, 2.6 m/s **[S, snippet]**. No source gave a spread.

### Cycling

- **Boufous, Hatfield and Grzebieta 2018**, Accident Analysis and Prevention 110:171–176, doi:10.1016/j.aap.2017.09.017 **[A]**.
  5,421 riders on twelve Sydney shared paths: median 16 km/h, mean 18.4, about 80% at or under 20, 7.8% over 30. Slower where
  there are more than twenty pedestrians an hour.
- **Queensland TMR 2020**, "Speed management on shared paths" **[F]**. Permanent counters in south-east Queensland average 20 km/h.
- **Parkin and Rotheram 2010**, Transport Policy 17:335–341, doi:10.1016/j.tranpol.2010.03.001 **[A, re-opened]**. The 85th
  percentile is 22 km/h on the flat and 25 km/h down a 3% slope; a descent adds less than a climb takes away. Riders put out
  about 150 W on the flat and 250 W climbing. Design for 25 km/h below 3% and up to 35 km/h on steeper descents. The open copy
  refused the request, so its per-cent coefficients are not quoted here.
- **Flügel et al. 2019**, Transportation 46:1395–1419, doi:10.1007/s11116-017-9841-8 **[A]**. Oslo: speed rises with descent only
  to −6%, then falls.
- **Derived for this report.** A steady-speed power balance, P = m·g·(s + 0.008)·v + ½·1.2·0.55·v³ with rider and bicycle 90 kg,
  100 W on the flat rising to 170 W on climbs of 3% and more and easing to 30 W on descents, capped at 35 km/h. The powers are
  Parkin and Rotheram's scaled so that the flat speed matches the 20 km/h the Queensland counters see.

  | Gradient | −6% | −4% | −2% | 0 | +2% | +4% | +6% | +8% | +10% |
  |---|---|---|---|---|---|---|---|---|---|
  | Bicycle, km/h | 35 | 35 | 26 | 20 | 17 | 13 | 10 | 8 | 6 |
  | E-bike (250 W to 25 km/h), km/h | 35 | 35 | 31 | 25 | 25 | 21 | 16 | 13 | 11 |

  The e-bike row is what the motor allows, not what riders do: see the next entry.

### E-bikes and e-scooters

- **Schleinitz et al. 2017**, Safety Science 92:290–297, doi:10.1016/j.ssci.2015.07.027 **[S, abstract snippet]**. Ninety riders
  followed in Germany: e-bikes averaged about 2 km/h faster than bicycles (17.4 km/h **[S]**), fast e-bikes about 9 km/h faster.
- **Almannaa et al. 2021** (Austin) **[S]**. Averaged over whole trips with stops: e-scooters 8–10 km/h, e-bikes 11–12 km/h.
- No measured Australian e-scooter speed was found.
- **Rules, from the regulators' pages.**

  | Where | Rule | Read |
  |---|---|---|
  | NSW e-bikes | Up to 200 W power-assisted, or up to 500 W with assistance ending at 25 km/h; the cap is to fall to 250 W | nsw.gov.au **[F]** |
  | NSW e-scooters | Private ones may not be ridden in public. Shared ones in trial areas: 10 km/h on shared paths, 20 km/h on bicycle paths and roads signed 50 or less, no footpaths | nsw.gov.au **[F]**; still so in August 2026 per AIHW **[S]** |
  | Victoria e-scooters | 20 km/h; no footpaths; shared paths and roads signed 60 or less; riders 16 and over | Victoria Police **[F]** |
  | Victoria e-bikes | 250 W with assistance ending at 25 km/h | **[S]** |
  | Queensland | 12 km/h on footpaths; 25 km/h on bicycle paths and local streets | qld.gov.au **[F, through a summariser]** |

### From a flow to a crowd one can draw

The number of people on a link at an instant is flow × length ÷ speed. A street carrying 3,000 an hour has 64 people on each
100 m; one carrying 20 an hour has one person on 200 m most of the time and nobody some of it.

- **Weidmann's relation**, as given in Duives et al. 2019 (arXiv 1908.07208 **[F]**): v = 1.34·[1 − exp(−1.913·(1/D − 1/5.4))]
  m/s at D people per m². Walking is free below about 0.3 per m²; speed is 1.06 m/s at 1 per m²; flow peaks near 73 a minute
  per metre of width at 1.5–2 per m².
- **Levels of service for walkways.**

  | Level | Fruin, m² a person | Fruin, people a minute per metre | Highway Capacity Manual 1994, people a minute per metre |
  |---|---|---|---|
  | A | over 3.25 | under 23 | 7 or fewer |
  | B | 2.32–3.25 | 23–33 | 7–23 |
  | C | 1.39–2.32 | 33–49 | 23–33 |
  | D | 0.93–1.39 | 49–66 | 33–49 |
  | E | 0.46–0.93 | 66–82 | 49–82 |
  | F | under 0.46 | over 82 | variable |

  Fruin as tabulated in Metrolinx DS-12 **[F]**; the manual's column from FHWA-RD-98-107 **[F]**.
- **TfL Pedestrian Comfort Guidance** **[F]**, content.tfl.gov.uk. Bands in people a minute per metre of clear width: A below 9,
  B 9–17, C 18–26, D 27–35, E over 35, each of A to C split in three.

### Crossings and signals

- Mean wait at a signal with cycle C and effective green g is (C − g)²/(2C), and the chance of having to wait is (C − g)/C
  (FHWA-RD-98-107 **[F]**, which notes it matches Akçelik's formula). In Brisbane people treated about 69% of the flashing
  clearance time as green, and with that allowance the formula matched eighteen crossings within 1%. People start crossing
  against the signal as waits pass about 30 seconds.
- **Sydney**: Transport for NSW cut most signal cycles in the centre from 110 s to 90 s; pedestrians wait about half as long again
  as vehicles; automatic pedestrian phases run only by day (City of Sydney Council resolution, 17 September 2018 **[F]**).
- **Melbourne**: no cycle length was found.
- Gehl's 2007 figure for the share of a Sydney walk spent waiting was not verified.

### Which side

The Australian Road Rules **[F]** require riders on a footpath or shared path to keep left and give way to people walking (rule
250; rule 242 for scooters and skateboards). No rule tells people on foot which side to keep; keeping left is custom. On
escalators the custom is to stand on the left **[S]**. **Moussaïd et al. 2009**, Proc. Royal Society B 276:2755–2762,
doi:10.1098/rspb.2009.0405 **[F]**, show that the side is a learned convention that interaction amplifies, and that it need not
follow the driving side.

### What this means for the design

Draw every figure at a speed from its own distribution and the slope under it; that alone makes a street read as walkers, runners
and riders. Almost every link is at level A, where people do not interact, so no crowd dynamics are needed outside a few malls and
station exits, and there a cap on density at Weidmann's curve is enough. Keep figures left, and hold them at kerbs for a wait
drawn from the signal formula.

---

## 6. Drawing tens of thousands of figures in the browser

### How this app already draws cars

`web/src/engine/ground.ts` draws cars in the fragment shader of the road ribbon. Each road vertex carries distance along the way
and position across it; the shader cuts each lane into cells, hashes each cell to decide whether it holds a car (`r < den`, with
`den` set by observed traffic), and slides the cells by speed × time. There is no car object, no buffer and no per-frame work on
the CPU. People can be drawn the same way, with one difference: a car is flat enough to paint on the road, and a person is not.

### Options

| Approach | What it costs | Verdict |
|---|---|---|
| Dots and shadows painted on the footpath ribbon in the fragment shader, as cars are | Nothing beyond a density per link | Right for the middle distance, where a person is a pixel or two |
| Instanced upright figures placed by the vertex shader: one instance per slot along a link, its position `fract(hash + time × speed ÷ length)`, present if `hash < density` | Two triangles a figure; 40,000 figures are 80,000 triangles | Right for close views; stateless like the cars |
| Particle state kept in textures and advanced on the GPU each frame | Float render targets, two passes a frame, no picking without a read-back | Works (below) but buys interaction this scene does not need |
| Agents simulated on the CPU or in a worker, sent to instances each frame | A worker and a transfer every frame; thousands, not tens of thousands | Only for the few places where behaviour matters |
| Continuum crowd fields | A grid solve every frame | For dense crowds; almost no link here is dense |

### Sources

- **three.js `InstancedMesh`** **[F]**, threejs.org/docs/pages/InstancedMesh.html: one geometry and material drawn many times with
  a per-instance transform and colour, to cut draw calls. The app's trees are already drawn this way.
- **Vladimir Agafonkin, mapbox/webgl-wind** **[F, README]**, github.com/mapbox/webgl-wind, ISC licence: up to a million particles
  at 60 frames a second, following **Chris Wellons, "A GPU approach to particle physics"** **[F]**, nullprogram.com/blog/2014/06/29:
  positions live in a pair of textures, a fragment shader advances them, a vertex shader reads them back to place points; he
  reports four million particles at 60 frames a second, and warns that some mobile GPUs allow no texture reads in the vertex shader.
- **Treuille, Cooper and Popović 2006**, "Continuum crowds", ACM Transactions on Graphics 25(3):1160–1168,
  doi:10.1145/1141911.1142008 **[A; project page read]**: one potential field steers a whole crowd and avoids collisions without
  agent-to-agent tests, at interactive rates.
- **Beacco, Pelechano and Andújar 2016**, "A survey of real-time crowd rendering", Computer Graphics Forum 35(8):32–50,
  doi:10.1111/cgf.12774 **[A]**: level of detail by polygons, points and images (impostors), with culling, is the standard recipe.
  The impostor papers it builds on, Tecchia et al. 2002 (doi:10.1109/38.988745), Dobbyn et al. 2005 (doi:10.1145/1053427.1053443)
  and Kavan et al. 2008 (doi:10.1145/1342250.1342273), are confirmed through Crossref only.
- **A/B Street** **[F]**, a-b-street.github.io/docs/tech/trafficsim/discrete_event, Apache 2.0, runs in the browser: its walkers
  follow footpaths and crossings exactly, wait at signals, move at a fixed speed set by preference and slope, and pass through one
  another. A serious planning tool chose not to model collisions between people.
- **deck.gl `TripsLayer`** **[F]**, deck.gl/docs/api-reference/geo-layers/trips-layer: animated trails along timestamped paths. It
  draws trails, not figures, and wants a path per trip.
- **Mini Tokyo 3D** **[F, README]**, github.com/nagix/mini-tokyo-3d, MIT: live trains and aircraft over a 3D map; no people or cars.
- **Madina** **[repository record]**, github.com/City-Form-Lab/madina, MIT, last pushed August 2026: the City Form Lab's Python
  library for the betweenness model of section 1. cityseer and pandana are AGPL-3.0. The bake already has scipy, which is enough
  for bounded shortest paths if a dependency is unwelcome.

### A shape for this app

1. **Bake** each link's flow by trip type into the ground tile, beside the road's existing along and across coordinates, as a few
   bytes: a base flow on a log scale and the mix of types. The hour, the weekday and the weather are uniforms or a small texture.
2. **Far** (a pixel is more than 2 m): nothing, or a faint warmth on busy links.
3. **Middle**: dots with shadows in the ground shader, exactly as cars, with speed from the type and slope.
4. **Near**: instanced figures, a few tens of thousands at most around the camera, each a quad with a figure drawn by the fragment
   shader (a capsule body, a swinging stride, a wheel pair for riders) or a small sprite atlas. Positions come from the same hash as
   the middle distance so a dot becomes a figure in place.
5. **Pulses** from live arrivals: the client keeps a small texture of the last arrival time and load at each station; a link near a
   station adds a term that depends on time since arrival and its baked distance from the exit.

### What this means for the design

Draw people as the app draws cars: stateless, hashed along the ribbon, with density from the baked estimate, and promote them to
instanced figures only near the camera. Nothing in the scene needs agents that remember or avoid each other, and the one browser
tool that simulates walkers city-wide lets them pass through one another. Because no figure is a real person, the panel must say
"simulated, density from the estimate" as it does for cars.

---

## 7. National and global data

Every row was requested on 7 December 2026 without a key or an account. The project takes CC0, CC BY, CC BY-SA or equally open
data; ODbL is already accepted for OpenStreetMap and Overture.

### Open and worth using

| Source | What it gives | Request and result | Licence | Freshness |
|---|---|---|---|---|
| **ABS Data API, Census 2021 table G62** | Method of travel to work by where people live, SA2 and up: walked only, bicycle, train and the rest of 36 categories | `https://data.api.abs.gov.au/rest/data/ABS,C21_G62_SA2,1.0.0/10+232+_T.3..SA2.1` with `Accept: application/vnd.sdmx.data+csv`: 200, 644 NSW SA2s. 1,228 dataflows listed | CC BY 4.0 (the ABS copyright page) | Census of 10 August 2021 |
| **ABS Data API, Census 2016 table G59** | The same, before the pandemic | `…/ABS,ABS_C16_G59_SA,1.0.0/3.10+232+TOT..GCCSA.1GSYD+2GMEL`: 200 | CC BY 4.0 | Census of 9 August 2016 |
| **Census DataPacks, General Community Profile, SA1** | G62 and every other community table at SA1 (a few hundred people) | `…/datapacks/download/2021_GCP_SA1_for_NSW_short-header.zip`: HEAD 200, 125 MB; Victoria 101 MB. Not downloaded | CC BY 4.0 (the pack's own readme) | 2021 |
| **Census DataPacks, Working Population Profile, SA2 of work** | Tables W21 and W22: method of travel by where people **work**, with occupation, age and sex | `…/2021_WPP_SA2_for_NSW_short-header.zip`: 200, 10.3 MB, downloaded and read. 644 SA2s; Sydney (North) – Millers Point had 3,305 who walked and 862 who cycled to work there | CC BY 4.0 | 2021 |
| **ABS population grid** | Estimated residents in every 1 km cell | `…/regional-population/2024-25/GEOTIFF.zip`: 200, 1.1 MB, read. EPSG:3577, 1,000 m cells. Sydney's box holds 5.28 million people in 3,850 cells, Melbourne's 4.99 million in 3,653; Haymarket's cell 24,016, central Melbourne's 36,975 | CC BY 4.0 | June 2025, released 31 March 2026 |
| **Census mesh block counts 2021** | People and dwellings in every mesh block (30–60 dwellings), with its land-use category: residential, commercial, industrial, parkland, education, hospital, transport | `…/mesh-block-counts/2021/Mesh Block Counts, 2021.xlsx`: 200, 15.1 MB, read | CC BY 4.0 | 2021 |
| **ASGS boundaries** | Mesh block, SA1 and destination-zone shapes | `MB_2021_AUST_SHP_GDA2020.zip`, `SA1_2021…`, `DZN_2021_AUST_GDA2020_SHP.zip`: HEAD 200 | CC BY 4.0 | 2021 edition |
| **Overture places** | Points of interest with a category tree, as trip ends | Release 2026-11-18.0 read with DuckDB over S3: 241,367 places in Sydney's box, 224,942 in Melbourne's; 23,715 in 4 km² of central Sydney (10,272 services and offices, 3,007 food and drink, 2,642 shops) | CDLA-Permissive-2.0 (Meta, Microsoft), Apache-2.0 (Foursquare), CC0 (AllThePlaces), row by row | Monthly; newest record 9 November 2026 |
| **Overture transportation** | Segments with class (footway, steps, cycleway, pedestrian, path), subclass (sidewalk, crosswalk), surface, level and connectors | Same release: Sydney 63,846 footway, 23,644 sidewalk, 17,048 crosswalk, 10,118 cycleway, 9,723 steps; Melbourne 76,916, 75,928, 12,385, 16,340, 3,974 | ODbL | Monthly, some weeks behind OpenStreetMap |
| **WorldPop** | People per 100 m cell, modelled, 2015–2030 | `https://hub.worldpop.org/rest/data/pop/G2_CN_POP_R25A_100m?iso3=AUS`: 200, 16 years; the 2025 file is 143 MB (HEAD 200) | CC BY 4.0 (its licence file) | Release R2025A, September 2025 |
| **Open-Meteo archive** | Hourly rain, temperature and wind for any point since 1940, for fitting weather effects | `https://archive-api.open-meteo.com/v1/archive?latitude=…&hourly=precipitation,…`: 200, 8,760 hours | Data CC BY 4.0; the free API is for non-commercial use, under 10,000 calls a day | Reanalysis, days behind |

### The Census was taken in lockdown

From the same API, the share of employed people by how they got to work on Census day:

| | Greater Sydney 2016 | Greater Sydney 2021 | Greater Melbourne 2016 | Greater Melbourne 2021 |
|---|---|---|---|---|
| Walked only | 4.0% (91,577) | 2.3% (56,206) | 3.0% (63,214) | 2.0% (48,326) |
| Bicycle | 0.72% (16,471) | 0.37% (8,990) | 1.4% (29,712) | 0.74% (18,099) |
| Train | 10.9% | 2.5% | 7.2% | 2.1% |
| Worked at home | 4.4% | 38.9% | 4.2% | 28.9% |

Use 2016 for levels and 2021 only for where things are. The 2026 Census was held on 11 August 2026; the ABS plans to publish
employment topics, which include travel to work, in October 2027 (abs.gov.au/statistics/research/2026-census-topics-and-data-release-plan
**[F]**).

### Origin to destination

No open file gives it. The Data API has no place-of-work dataflow, the Working Population Profile stops at SA2 (a destination-zone
pack answers 404), and pairs of home and workplace by mode come only from Census TableBuilder, which is free but needs a
registered account, so it was not tried. Its output is CC BY 4.0 like the rest. Without it, a doubly constrained gravity model
between G62's origins and the Working Population Profile's destinations, both by mode, stands in.

### OpenStreetMap tags that matter, and how complete they are

Counted over each city's box through Overpass (data of 7 December 2026); lengths for Sydney from the bake's own extract.

| | Sydney | Melbourne |
|---|---|---|
| Streets (residential to primary), ways and km | 113,772; 18,553 km | 174,901; 23,632 km |
| …with any `sidewalk=*` tag | 15% of ways | 9% of ways |
| …with a `sidewalk` tag naming a side | 1,144 km (6%) | 785 km (3%) |
| Footpaths mapped as their own ways, `footway=sidewalk` | 54,775 ways; 8,534 km | 96,400 ways; 18,307 km |
| Sidewalk length against street length (2.0 would be both sides of every street) | 0.46 | 0.77 |
| `footway=crossing` ways | 43,815 | 31,433 |
| Crossing nodes; with `crossing=*`; signalised | 75,665; 87%; 13,631 | 155,947; 73%; 14,436 |
| `highway=cycleway` | 18,900 ways; 2,334 km | 22,759 ways; 3,946 km |
| Streets with a cycle lane or track tagged | 401 km | 1,408 km |
| Footways and paths with `bicycle=yes` or `designated` | 482 km | 909 km |
| `surface=*` on footways and paths; on cycleways | 39%; 79% | 36%; 64% |
| `lit=*` on footways and paths; on cycleways; on streets | 5%; 14%; 10% | 4%; 9%; 17% |
| `incline=*` on footways and paths | 0.6% | 0.5% |
| `width=*` on footways and paths | 0.8% | 1.3% |
| `highway=steps`; with `incline`; with `step_count` | 10,081; 50%; 23% | 4,057; 53%; 21% |
| `foot=*` on cycleways (shared or not) | 93% | 93% |
| `segregated=*` on cycleways | 43% | 45% |

What to take from it. Paths, cycleways, steps and crossings are mapped well enough to route on. Footpaths beside streets are not:
mapped footpath length is 0.46 of street length in Sydney and 0.77 in Melbourne, so at best half of Sydney's streets and
three quarters of Melbourne's have even one side mapped, and the model must assume a footpath on each side of an urban street unless a tag says otherwise. Whether a cycleway is shared with
walkers is nearly always tagged. Slope, width and lighting are almost never tagged: take slope from the ground model, width from
road class, and lighting from the app's own lamp rules. Overture's release holds fewer sidewalk and crosswalk segments in Sydney
than OpenStreetMap does today (23,644 against 54,775): read OpenStreetMap directly, as the bake already does.

### Checked and not usable

| Source | What was found | Why not |
|---|---|---|
| **GBFS catalogue** (MobilityData `systems.csv`) | 200; 1,287 systems, last changed 30 November 2026; no row for Australia | Nothing to use. The catalogue itself is CC BY 3.0 |
| **parkrun** | `robots.txt` asks that automated scraping not take place and limits results to personal, non-commercial use; the terms forbid scraping and use of content without express permission. A public `events.json` lists 557 Australian events with coordinates | All rights reserved. That a parkrun happens in a park at 7 or 8 on a Saturday is a fact one may know; their files are not ours to take |
| **Strava Metro** | Free, but for public agencies and planners by application, behind a login | Closed to this project; partners may not pass the data on |
| **Strava heatmap** | Updated monthly from the last year's public activities | The terms forbid automated collection by any means |
| **Google Community Mobility Reports** | The page says updates ended 2022-10-15; the archive (98 MB) still downloads | Ended; under Google's terms of service, not an open licence |
| **Apple Mobility Trends** | The page says Apple stopped providing them on 14 April 2022 | Ended, withdrawn |
| **OpenStreetMap public GPS traces** | `…/api/0.6/trackpoints?bbox=…&page=0`: 200, 5,000 points a page, 2023 to April 2026 in central Sydney; ten of twelve tracks carried a user's name | No mode, mappers and ferries mixed with walkers, no licence stated on the pages read, personal names. A sanity check at most |
| **Mapillary** | The API answers "Invalid OAuth 2.0 Access Token" without a token; its terms put contributors' images under CC BY-SA | Needs an account. Its use would be counting people in street images, which is a research project of its own |
| **Eco-Counter** | The API answers 401 "Missing Credentials"; the developer documentation is behind a password | Keys go to each counter's owner. Where a council republishes its counters as open data, use the council's copy |
| **Meta high-resolution population** | HDX: 200; CC BY; 30 m cells from 2019; the record says the maps have not been updated since 2024 | Open but stale; mesh blocks are better here |
| **National Walking and Cycling Participation Survey** (CWANZ) | Reports for 2021, 2023 and 2025 as PDF, national and by state; 2025 had 4,796 respondents, 700 in NSW. Cycling in the past week: Sydney 14.2%, Melbourne 15.5%; past year 33.1% and 37.4% (appendix tables; a chart in the NSW report gives 11.5% for Sydney's week). Walking: 82% of NSW residents walked ten minutes or more in the past week | PDF only, no tables, no licence stated; the site footer reserves copyright. Cite its figures as a check on totals; there is nothing to load |

### What this means for the design

Mesh block counts give homes at the grain of a street block, the Working Population Profile and Overture places give jobs and
shops, and the 2016 Census gives how many walk and ride from each small area: together they are every trip end the betweenness
model needs, for both cities, under CC BY and ODbL. Nothing national measures flow; counts come only from the cities. Ask for a
TableBuilder account before building the cycling model, since true home-to-work pairs by bicycle would replace a gravity guess.

---

## 8. Validation and honesty

### How such models are tested

- **Hold sites out, by place.** Random folds flatter a model when counters sit in clusters: the 20-city model's R² of 0.82–0.88
  (Hankey 2021) and London's 0.92 (Dhanani 2017) both come from random splits. Berlin's leave-one-station-out error of 41% rose to
  about 70% at twelve sites that were independent of the training set (Kaiser 2025). Asher et al. 2025 tried to block Melbourne's
  sensors by place and gave up because they are too clustered. That is a warning about what a hundred sensors in four square
  kilometres can prove.
- **GEH**, √(2(M − C)²/(M + C)) on hourly flows, with the rule that 85% of links score under 5. **DfT TAG Unit M3.1** **[F]**
  gives the rule with an alternative by flow band (within 100 an hour below 700). The formula and its origin with Geoffrey Havers
  in 1970s London are from Wikipedia **[F]**. Transport for NSW's and Austroads' wording could not be opened **[X]**. GEH was
  scaled for motor traffic and is lax at walking volumes: a model saying 30 an hour where 10 were counted scores 4.5 and passes.
- **Error by volume band.** StreetLight's bicycle validation, v2.0, July 2023 **[F]**, learn.streetlightdata.com, 308 US counters:

  | Daily volume | Median error | 95th percentile |
  |---|---|---|
  | 25–150 | 57% | 289% |
  | 150–500 | 40% | 126% |
  | 500–1,000 | 35% | 116% |
  | Over 1,000 | 45% | 84% |

- **What a count itself is worth.** An annual average from a week of counting is good to 10–30%; from two hours, within ±60% only
  four times in five (Johnstone et al. 2017; Nordback et al. 2013). Sydney's survey days are of the second kind.
- Saberi and Lilasathapornkit 2024 flag 6–10% of their link estimates as outliers and say uncertainty bounds are still to come.
  The Propensity to Cycle Tool, Cynemon, Replica and Strava Metro's own statements on uncertainty were not opened.

### How to say it

Three tiers, each shown in the panel in words:

1. **Counted here.** A sensor or survey on this street. Show the count, its date, and "the usual for this hour".
2. **Estimated, checked nearby.** A modelled figure in an area with counters. "About 400 an hour; at counted streets nearby the
   estimate is within a factor of two at about two thirds of them." Fill in the fraction from the leave-one-out test, whatever
   it turns out to be.
3. **Representative.** A modelled figure where no count exists within the city. Say "busy", "steady" or "quiet", not a number,
   and say that no count has checked it.

Show a range, never a bare number, for tiers 2 and 3. Publish the leave-one-out table by volume band beside the model. Say
separately that the hourly shape and the weather response come from a few Melbourne streets, that the Sydney level rests on two
days a year, and that night hours and event days are the least sure.

### What this means for the design

Carry the tier in the baked data, as tree tiles carry how each tree's species is known, so the panel can never show an estimate as
a measurement. Score the model only on sensors it has not seen, by volume band, and print that table in the docs. Treat Sydney's
counts as a test first and a calibration second.

---

## Recommended defaults

| Parameter | Default | Source and standing |
|---|---|---|
| Walking speed, adults | Normal, mean 1.34 m/s, sd 0.26, limits 0.6–2.2 | Weidmann 1993; mean confirmed in Seyfried 2005 **[F]**, sd **[S]** |
| Walking speed, 65 and over | Mean 1.15 m/s; 15th percentile 0.97 | Bohannon and Williams Andrews 2011; Knoblauch 1996 **[A]** |
| Walking speed, with a pram or small children | 1.0 m/s | Assumption; FHWA's slow design value |
| Walking on a slope | flat speed × exp(−3.5·\|S + 0.05\|) ÷ 0.84 | Tobler, as in Campbell 2019 **[F]** |
| Stairs | 0.5 m/s along the ground | FHWA-RD-98-107 after Fruin **[F]** |
| Running | Mean 2.6 m/s, sd 0.5, limits 1.9–4.2 | Strava and parkrun averages **[S]**; spread assumed |
| Cycling on the flat | 20 km/h on cycleways (sd 5); 16–18 km/h on shared paths | Queensland TMR 2020 **[F]**; Boufous 2018 **[A]** |
| Cycling on a slope | −6%: 35, −4%: 35, −2%: 26, 0: 20, +2%: 17, +4%: 13, +6%: 10, +8%: 8 km/h | Derived here from Parkin and Rotheram's powers **[A]**; cap from the same |
| E-bike | Bicycle + 2 km/h on the flat; holds 20 km/h or more up to +4%; assistance ends at 25 km/h | Schleinitz 2017 **[S]**; regulators **[F]** |
| E-scooter | 15–18 km/h; capped at 20 in Victoria, 10 on NSW shared paths (shared scooters only) | Regulators **[F]**; cruising speed assumed |
| People on a link | flow × length ÷ speed | Identity |
| Speed in a crowd | 1.34·[1 − exp(−1.913·(1/D − 1/5.4))] m/s | Weidmann, as in Duives 2019 **[F]** |
| Crowding bands | Fruin's A to F: 23, 33, 49, 66, 82 people a minute per metre | Fruin via Metrolinx DS-12 **[F]** |
| Walk-trip distance decay | exp(−βd): work 1.7 per km, shops 2.1, food 1.4, recreation 0.7 | Iacono et al. 2008 **[F]** |
| Betweenness for walking | Radius 800 m, detour ratio 1.15, β 2.0 per km (1.0 between stations and jobs) | Sevtsuk, Basu and Chancey 2021 **[F]** |
| Cycle-trip distance decay | Work 0.20 per km, shops 0.51, recreation 0.3 | Iacono et al. 2008 **[F]** |
| Walk to a train, home end | Share beyond d: exp(−(d/870 m)^2.5); median 750 m, three quarters within 1,020 m; limit 2 km | Fitted here to Daniels and Mulley 2013 **[F]** |
| Walk to a bus or tram | Exponential, mean 480 m (2.1 per km); median 360–390 m; limit 1 km | Daniels and Mulley 2013; Victoria Walks 2019 **[F]** |
| Walk to light rail, metro, ferry | Light rail 1.9 per km; metro and ferry as train | Iacono 2008 **[F]** for light rail; the rest assumed |
| Walk from a station in the centre | Mean 330 m | O'Sullivan and Morrall 1996 **[S]** |
| Share reaching a train on foot | 50% from home; 65% from all origins; bus and tram 90–94% | Daniels and Mulley 2013; Victoria Walks 2019 **[F]** |
| Arrival pulse | Starts 40 s after doors open (sd 13 s) plus the walk through the station; lasts 1–2 minutes at the exit; 91% leave | Molyneaux et al. 2014 **[F]**; station walk assumed |
| Hourly profiles | The eight rows in section 2, mixed by trip type | Built here from Melbourne's sensors and the sources named |
| Weekend over weekday | Commuter streets 0.2; retail 1.0–1.2; nightlife 1.6; commuter cycle routes 0.4–0.8; recreational paths 1.5–2.0 | Melbourne sensors (computed); Phung and Rose 2007 **[F]** |
| Walking in rain | 0.1–0.5 mm an hour ×0.93; 0.5–2 mm ×0.77; over 2 mm ×0.65; recreation ×0.87, ×0.58, ×0.41; after rain ×0.91 | Computed here from Melbourne's sensors; one year |
| Walking in heat | ×0.93 at 28–32 °C; ×0.87 at 32–36 °C; no effect from 8 to 28 °C | Computed here; few hot days |
| Cycling in rain | In the period: light ×0.79, heavy ×0.54. Over a day: light ×0.84–0.92, heavy ×0.76–0.87 | Ahmed et al. 2013; Phung and Rose 2007 **[F]** |
| Cycling and temperature | exp(−0.0013·(AT − 20)²) on apparent temperature; recreational riding 1.3–2 times as sensitive | Ahmed et al. 2013; Phung and Rose 2007 **[F]** |
| Cycling in strong wind (40–62 km/h) | Commuter ×0.79–0.89; recreational ×0.71–0.84 | Phung and Rose 2007 **[F]** |
| Darkness at the same clock hour | Walking ×0.62; cycling ×0.72 | Uttley and Fotios 2017 **[F]**; United States |
| Public holiday | Commuter cycling ×0.25 at the peak; recreational paths up to ×1.37 | Ahmed et al. 2013; Phung and Rose 2007 **[F]** |
| Signal wait | Chance (C − g)/C, mean (C − g)²/(2C), g = walk + 0.69 × clearance; C = 90 s in central Sydney | FHWA-RD-98-107 **[F]**; City of Sydney 2018 **[F]**; Melbourne unknown |
| Side | Keep left | Australian Road Rules 250 and 242 for riders **[F]**; custom for walkers |

## Gaps

- Not opened: Weidmann 1993, Hillier 1993, NCHRP 770 and 797, TCRP 165, Austroads' guides, Transport for NSW's modelling
  guidelines, Parkin and Rotheram's full text, Fitzpatrick et al. 2006.
- Not found: a measured time from train to street at any Sydney or Melbourne station; Melbourne's signal cycle lengths; a measured
  Australian e-scooter speed; Australian expansion factors for short counts; anything on how far people walk to a ferry.
- Weak: the pedestrian heat effect (two days over 36 °C); the spread of running speeds; every decay constant, which comes from
  Minnesota or from one Sydney survey of 2006–09.
- Worth a request by the owner: a Census TableBuilder account for home-to-work pairs by mode.
