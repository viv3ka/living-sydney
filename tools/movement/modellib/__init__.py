"""The model of people on foot and on wheels (docs/ACTIVE_TRAVEL_PLAN.md, "The design", part 2; workstream M).

tools/movement/model.py runs it; each module here is one step:

  network   the baked p tiles read into one graph: links known by tile and id, nodes by key and point
  ends      the trip ends (G's arrays and S's stops) as masses on the 100 m grid and at stops
  assign    each component's load on every link: bounded searches from every origin, trips spread by distance decay
  fit       counts matched to links, scales fitted by band of the day, and the test on sites left out
  week      a link's typical week: volume, class, tide, basis and source, corrected toward counts
  write     the weeks written into the p tiles (sections w and r only) and movement.json beside them
"""
