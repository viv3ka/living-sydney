"""Summarise a city's council trees by taxon, for the trait table (shared/nature/trees.json) to choose its rows from.

  CITY=melbourne python tools/bake/trees/taxa.py .geo/melbourne [report.json]

Writes docs/natural-world/<city>-tree-taxa.csv: every accepted name the city's inventories give a tree inside the map, its
common name, genus, rank, the trait table's key for it, the number of trees and the councils that list it, commonest first.
Reads only the cache (cities/<city>_trees.build with nothing fetched). With a second argument, also writes the figures the
hand-over reports (trees by council, by rank, heights by method, drops) as JSON.
"""
import collections, csv, importlib, json, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B)
from cities.tree_inventory import genus, load_names, trait_key


def main(geo, report=None):
    from geo import CITY_ID
    mod = importlib.import_module(f'cities.{CITY_ID}_trees')
    t, rep = mod.build(geo, fetch=False, check=True)
    rank = {n: r for n, c, r in load_names().values() if n}
    by = collections.Counter(); common = {}; councils = collections.defaultdict(set)
    for n, c, s in zip(t['name'], t['common'], t['src']):
        if not n: continue
        by[n] += 1; common.setdefault(n, c); councils[n].add(mod.TREE_SOURCES[s]['id'])
    out = os.path.join(B, '..', '..', 'docs', 'natural-world', f'{CITY_ID}-tree-taxa.csv')
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['name', 'common', 'genus', 'rank', 'key', 'trees', 'councils'])
        for n, k in sorted(by.items(), key=lambda x: (-x[1], x[0])):
            w.writerow([n, common[n], genus(n), rank.get(n, ''), trait_key(n), k, ' '.join(sorted(councils[n]))])
    print('taxa', len(by), 'written to', os.path.normpath(out))
    if report:
        gen = collections.Counter()
        for n in t['name']:
            if n: gen[genus(n)] += 1
        r = dict(trees=len(t['lon']), kept=rep['kept'], total=rep['total'], drops={k: dict(v) for k, v in rep['drops'].items()},
                 across=rep['across'], within=rep['within'], rank=rep['rank'], heights=rep['heights'],
                 heights_by={f'{a}|{b}': v for (a, b), v in rep['heights_by'].items()}, rank_by={f'{a}|{b}': v for (a, b), v in rep['rank_by'].items()},
                 utd=rep['utd'], refused=rep['refused'], taller=rep['taller'], spellings=rep['spellings'],
                 missing=dict(rep['missing'].most_common()), taxa=len(by), top=by.most_common(60), genera=gen.most_common(60),
                 all_median=rep['all_median'], genus_medians=rep['genus_medians'], fits=rep.get('fits'), vicmap=rep.get('vicmap'))
        json.dump(r, open(report, 'w'), indent=1, default=str, ensure_ascii=False)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
