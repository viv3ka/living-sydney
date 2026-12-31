#!/usr/bin/env python3
"""
A short recording of each bird in the calendars (shared/nature/calendar) that sings from trees, from iNaturalist: what the
page plays from the trees near the viewer (web/src/live/birdsong.ts).

    python3 tools/nature/birdsong/build.py --cache DIR [--sheet FILE.png]

Takes research-grade Australian observations whose sound is CC0, CC BY or CC BY-SA, no other licence. Up to three
recordings a bird (most favourited, then most agreed) are downloaded into the cache, about 440 MB in all; the eight
seconds whose calls stand furthest above their own background are cut from the best of them, the background is turned
down, and the clip levelled. Writes
shared/nature/birdsong/songs.json and clips/<species>.m4a. Needs numpy and ffmpeg; --sheet also needs Pillow.

The choice is made by measurement, which knows a clear recording from a noisy one and not one bird from another. A clip
that turns out to hold a voice or the wrong bird is refused by adding its observation to REJECT and running this again.
"""
import argparse, collections, concurrent.futures as cf, json, os, pathlib, subprocess, time, urllib.parse, urllib.request
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = ROOT / 'shared/nature/birdsong'
OPEN = {'cc0': 'CC0 1.0', 'cc-by': 'CC BY 4.0', 'cc-by-sa': 'CC BY-SA 4.0'}
AUSTRALIA, AVES, TRIES, RATE, SECONDS = 6744, 3, 3, 32000, 8
# the Atlas's name: iNaturalist's, where neither the scientific nor the common name agrees
NAMES = {'Threskiornis moluccus': 'Threskiornis molucca'}
REJECT = {69768337, 68209781, 145936067, 194624822, 304643785, 333270945, 367955091}  # wind, or another bird louder
# Where and when a bird is heard from a tree. A bird in none of these is left out: water birds, birds of prey, birds of
# grass and reeds, birds that call on the wing.
STREET = """Australasian Figbird|Australian King-parrot|Australian Magpie|Australian Raven|Black-faced Cuckoo-shrike|Blue-faced
Honeyeater|Brown Thornbill|Channel-billed Cuckoo|Common Myna|Common Starling|Crested Pigeon|Crimson Rosella|Dollarbird|Eastern
Koel|Eastern Rosella|Eastern Spinebill|Eurasian Blackbird|European Goldfinch|European Greenfinch|Galah|Grey Butcherbird|Grey
Fantail|House Sparrow|Laughing Kookaburra|Little Corella|Little Raven|Little Wattlebird|Long-billed Corella|Magpie-lark|
Mistletoebird|New Holland Honeyeater|Noisy Friarbird|Noisy Miner|Olive-backed Oriole|Pied Currawong|Rainbow Lorikeet|Red
Wattlebird|Red-rumped Parrot|Red-whiskered Bulbul|Sacred Kingfisher|Scaly-breasted Lorikeet|Silvereye|Spangled Drongo|Spotted
Pardalote|Spotted Turtle-dove|Striated Pardalote|Sulphur-crested Cockatoo|Superb Fairy-wren|Weebill|White-plumed Honeyeater|
Willie Wagtail|Yellow Thornbill|Yellow-tailed Black-cockatoo"""
BUSH = """Bar-shouldered Dove|Bassian Thrush|Bell Miner|Black-faced Monarch|Brown Cuckoo-dove|Brown Gerygone|Brown Honeyeater|
Brown-headed Honeyeater|Brush Bronzewing|Brush Cuckoo|Buff-rumped Thornbill|Chestnut-rumped Heathwren|Cicadabird|Common
Bronzewing|Crescent Honeyeater|Crested Shrike-tit|Dusky Woodswallow|Eastern Whipbird|Eastern Yellow Robin|Fan-tailed Cuckoo|
Flame Robin|Fuscous Honeyeater|Gang-gang Cockatoo|Glossy Black-cockatoo|Green Catbird|Grey Currawong|Grey Shrike-thrush|
Horsfield's Bronze-cuckoo|Jacky Winter|Large-billed Scrubwren|Leaden Flycatcher|Lewin's Honeyeater|Olive Whistler|Pallid
Cuckoo|Peaceful Dove|Pilotbird|Rainbow Bee-eater|Red-browed Finch|Red-browed Treecreeper|Red-capped Robin|Restless Flycatcher|
Rose Robin|Rufous Fantail|Rufous Songlark|Rufous Whistler|Satin Bowerbird|Satin Flycatcher|Scarlet Honeyeater|Scarlet Robin|
Shining Bronze-cuckoo|Singing Honeyeater|Spiny-cheeked Honeyeater|Striated Thornbill|Superb Lyrebird|Swift Parrot|Variegated
Fairy-wren|White-bellied Cuckoo-shrike|White-browed Scrubwren|White-cheeked Honeyeater|White-eared Honeyeater|White-headed
Pigeon|White-naped Honeyeater|White-throated Gerygone|White-throated Treecreeper|White-winged Chough|White-winged Triller|
Wonga Pigeon|Yellow-faced Honeyeater|Yellow-rumped Thornbill|Yellow-throated Scrubwren|Yellow-tufted Honeyeater"""
NIGHT = "Australian Owlet-nightjar|Powerful Owl|Southern Boobook|Tawny Frogmouth|Eastern Barn Owl"
ALWAYS = "Eastern Koel|Channel-billed Cuckoo|Willie Wagtail"  # by day, and through the night in their season
LOW = """Bar-shouldered Dove|Brown Cuckoo-dove|Brush Bronzewing|Common Bronzewing|Crested Pigeon|Peaceful Dove|Powerful Owl|
Southern Boobook|Spotted Turtle-dove|Superb Lyrebird|Tawny Frogmouth|White-headed Pigeon|Wonga Pigeon"""  # call below 500 Hz
STREET, BUSH, NIGHT, ALWAYS, LOW = ({n.replace('\n', ' ').strip() for n in s.split('|')} for s in (STREET, BUSH, NIGHT, ALWAYS, LOW))
AGENT = {'User-Agent': 'bird-calendar/1.0'}


def fetch(url, tries=4):
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as r:
                return r.read()
        except OSError:
            if n == tries - 1:
                raise
            time.sleep(4 * (n + 1))


def listing(cache):
    """Every openly licensed sound, one row each."""
    f = cache / 'inat.json'
    if f.exists():
        return json.loads(f.read_text())
    rows, last = [], 0
    while True:
        q = dict(taxon_id=AVES, place_id=AUSTRALIA, sounds='true', sound_license=','.join(OPEN), quality_grade='research', per_page=200, order_by='id', order='asc', id_above=last)
        page = json.loads(fetch('https://api.inaturalist.org/v1/observations?' + urllib.parse.urlencode(q)))['results']
        if not page:
            break
        for o in page:
            for s in o['sounds']:
                if s.get('license_code') in OPEN and s.get('file_url') and not s.get('hidden') and not s.get('flags'):
                    rows.append(dict(obs=o['id'], sci=o['taxon']['name'], name=o['taxon'].get('preferred_common_name'), lic=s['license_code'], by=s['attribution'], who=o['user'].get('name') or o['user']['login'], url=s['file_url'], agree=o.get('num_identification_agreements'), faves=o.get('faves_count')))
        last = page[-1]['id']
        time.sleep(1)
    f.write_text(json.dumps(rows))
    return rows


def plain(s):
    return (s or '').lower().replace('-', ' ').replace('grey', 'gray').replace('australian ', '').strip()


def candidates(rows):
    sci, common = collections.defaultdict(list), collections.defaultdict(list)
    for r in rows:
        if r['obs'] in REJECT or '×' in r['sci'] or ' x ' in r['sci'].lower():
            continue
        sci[' '.join(r['sci'].split()[:2])].append(r)
        common[plain(r['name'])].append(r)
    birds = {b['species']: b['name'] for f in sorted((ROOT / 'shared/nature/calendar').glob('*.json')) for b in json.loads(f.read_text())['species']}
    out = {}
    for s, name in sorted(birds.items()):
        if name not in STREET | BUSH | NIGHT:
            continue
        found = sci.get(NAMES.get(s, s))
        if not found and (found := common.get(plain(name))):
            print(f'  by common name: {name} ({s}) = {found[0]["sci"]}')
        if found:
            out[s] = (name, sorted(found, key=lambda r: (-(r['faves'] or 0), -(r['agree'] or 0), r['obs']))[:TRIES])
    if lost := (STREET | BUSH | NIGHT) - set(birds.values()):
        print('  in no calendar:', sorted(lost))
    return {s: n for s, n in birds.items() if n in STREET | BUSH | NIGHT}, out


def sound(cache, r):
    f = cache / 'audio' / urllib.parse.urlparse(r['url']).path.rsplit('/', 1)[1]
    if not f.exists():
        assert urllib.parse.urlparse(r['url']).hostname == 'static.inaturalist.org', r['url']
        body = fetch(r['url'])
        f.with_suffix('.part').write_bytes(body)
        f.with_suffix('.part').rename(f)
    return f


def decode(f):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', f, '-t', '600', '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(p.stdout, np.float32)


def spectrum(x, n=1024, hop=512):
    if len(x) < n:
        return np.zeros((0, n // 2 + 1))
    i = np.arange(0, len(x) - n + 1, hop)
    w = np.hanning(n).astype(np.float32)
    return np.concatenate([np.abs(np.fft.rfft(x[i[k:k + 2000, None] + np.arange(n)] * w)) ** 2 for k in range(0, len(i), 2000)])


def best(x, low):
    """(score, first sample, background) of the stretch whose calls stand furthest above the recording's own background."""
    p = spectrum(x)
    if len(p) < 40:
        return -1, 0, None
    band = slice(int(low / RATE * 1024), 320)  # to 10 kHz
    floor = np.percentile(p, 20, axis=0) + 1e-12
    over = np.clip(10 * np.log10(p[:, band] / floor[band] + 1e-9), 0, 40)
    # the dozen strongest frequencies less the middling one: a call is narrow; a click, a gust and a fumbled phone are not
    call = np.clip(np.sort(over, axis=1)[:, -12:].mean(axis=1) - 1.6 * np.median(over, axis=1), -10, 30)
    # the phone is handled as a recording starts and stops
    if len(p) > 4 * RATE / 512:
        call[:int(0.6 * RATE / 512)] = call[-int(1.2 * RATE / 512):] = -10
    n = min(len(call), int(SECONDS * RATE / 512))
    mean = np.convolve(call, np.ones(n) / n, 'valid')
    at = int(mean.argmax())
    clipped = float((np.abs(x[at * 512:(at + n) * 512]) > 0.985).mean())
    return float(mean[at]) - min(20, clipped * 4000) - (6 if n < 3 * RATE / 512 else 0), at * 512, floor


def quieten(x, floor, n=1024, hop=256):
    """The steady background (hiss, traffic, insects) turned down by up to 20 dB, frequency by frequency, and clicks with it."""
    w = np.sqrt(np.hanning(n + 1)[:n])
    pad = np.pad(x, n)
    i = np.arange(0, len(pad) - n + 1, hop)
    f = np.fft.rfft(pad[i[:, None] + np.arange(n)] * w)
    over = 10 * np.log10(np.abs(f) ** 2 * 0.75 / floor + 1e-9)  # 0.75: this window's power against spectrum()'s
    gain = np.clip((over - 5) / 10, 0, 1)
    k = np.ones(5) / 5
    gain = np.apply_along_axis(np.convolve, 0, gain, k, 'same')
    gain = np.apply_along_axis(np.convolve, 1, gain, np.ones(3) / 3, 'same')
    f *= 0.1 + 0.9 * np.clip(gain * 1.3, 0, 1)
    y, t = np.zeros(len(pad)), np.zeros(len(pad))
    for j, fr in zip(i, np.fft.irfft(f, n) * w):
        y[j:j + n] += fr
        t[j:j + n] += w ** 2
    return (y / np.maximum(t, 1e-3))[n:n + len(x)]


def level(x, at, floor, low):
    x = quieten(x[at:at + SECONDS * RATE].astype(np.float64), floor)
    f = np.fft.rfft(x)
    hz = np.fft.rfftfreq(len(x), 1 / RATE)
    x = np.fft.irfft(f * np.clip(hz / low - 0.2, 0, 1) ** 3, len(x))  # wind and handling below the lowest call
    loud = np.sqrt(np.percentile(np.convolve(x ** 2, np.ones(3200) / 3200, 'same'), 90)) + 1e-9
    x *= min(0.12 / loud, 0.84 / (np.abs(x).max() + 1e-9), 30)
    a, z = int(0.05 * RATE), min(int(0.6 * RATE), len(x) // 3)
    x[:a] *= np.linspace(0, 1, a)
    x[-z:] *= np.linspace(1, 0, z)
    return x


def encode(x, f):
    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-', '-c:a', 'aac', '-b:a', '56k', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-movflags', '+faststart', f], input=x.astype(np.float32).tobytes(), check=True)


def recordist(r):
    """The name in '(c) Name, some rights reserved (CC BY)', or the observer's where a CC0 sound names nobody."""
    by = r['by'].removeprefix('(c) ')
    return by.rsplit(', some rights reserved', 1)[0].strip() if ', some rights reserved' in by else r['who']


def one(job):
    cache, s, name, rows = job
    low, tried = 180 if name in LOW else 600, []
    for r in rows:
        x = decode(sound(cache, r))
        score, at, floor = best(x, low)
        tried.append((score, at, r, x, floor))
    score, at, r, x, floor = max(tried, key=lambda t: t[0])
    if floor is None:
        return s, None, None, score
    y = level(x, at, floor, low)
    f = s.lower().replace(' ', '-') + '.m4a'
    encode(y, OUT / 'clips' / f)
    return s, dict(name=name, file=f, where='bush' if name in BUSH else 'any', when='night' if name in NIGHT else 'always' if name in ALWAYS else 'day', by=recordist(r), licence=OPEN[r['lic']], observation=r['obs']), y, score


def sheet(done, path):
    """A spectrogram of every clip, to look for voices (stacked bars below 4 kHz) and empty clips."""
    from PIL import Image, ImageDraw
    w, h, cols = 300, 150, 6
    done = [d for d in done if d[1]]
    for page in range(0, len(done), 36):
        part = done[page:page + 36]
        im = Image.new('L', (w * cols, (h + 14) * -(-len(part) // cols)))
        d = ImageDraw.Draw(im)
        for i, (s, m, y, score) in enumerate(part):
            p = 10 * np.log10(spectrum(y)[:, :320].T[::-1] + 1e-9)
            top = np.percentile(p, 99.7)
            a = Image.fromarray((np.clip((p - top + 50) / 50, 0, 1) * 255).astype(np.uint8)).resize((w - 4, h))
            X, Y = i % cols * w, i // cols * (h + 14)
            im.paste(a, (X, Y + 14))
            d.text((X + 2, Y + 1), f'{m["name"]} {score:.0f}', fill=255)
        im.save(path.with_name(f'{path.stem}-{page // 36 + 1}.png'))


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--cache', type=pathlib.Path, required=True)
    a.add_argument('--sheet', type=pathlib.Path)
    a = a.parse_args()
    (a.cache / 'audio').mkdir(parents=True, exist_ok=True)
    (OUT / 'clips').mkdir(parents=True, exist_ok=True)
    birds, found = candidates(listing(a.cache))
    with cf.ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda r: sound(a.cache, r), [r for _, rows in found.values() for r in rows]))
    with cf.ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as pool:
        done = list(pool.map(one, [(a.cache, s, n, r) for s, (n, r) in found.items()]))
    songs = {s: m for s, m, _, _ in done if m}
    for f in (OUT / 'clips').glob('*.m4a'):
        if f.name not in {m['file'] for m in songs.values()}:
            f.unlink()
    (OUT / 'songs.json').write_text('{\n' + ',\n'.join(f'  {json.dumps(s)}: {json.dumps(m, ensure_ascii=False)}' for s, m in songs.items()) + '\n}\n')
    size = sum(f.stat().st_size for f in (OUT / 'clips').glob('*.m4a'))
    print(f'{len(songs)} of {len(birds)} birds, {size / 1e6:.1f} MB; licences', dict(collections.Counter(m['licence'] for m in songs.values())))
    print('least clear:', [(m['name'], round(q)) for _, m, _, q in sorted((d for d in done if d[1]), key=lambda d: d[3])[:12]], 'unusable:', [s for s, m, _, _ in done if not m])
    if a.sheet:
        sheet(done, a.sheet)


if __name__ == '__main__':
    main()
