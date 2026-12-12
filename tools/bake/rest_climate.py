"""The share of hours as warm as people at rest seek shade, by month and hour, for a city: shared/movement/<city>/rest-climate.json.

  python tools/bake/rest_climate.py <city> <lat> <lon> <time zone>

From Open-Meteo's Historical Weather API (ERA5 reanalysis, CC BY 4.0): the hourly air temperature at 2 m at the city's
centre over the ten years 2016 to 2025, and for each month and local hour the share of those hours at or over WARM_C. The
page uses it when it has no live reading (rest-plan.ts shadeWanted). WARM_C is Klemm et al.'s tipping point: resting park
visitors prefer sun-exposed places below an air temperature of 26 °C and shaded ones above (Klemm, Van Hove, Lenzholzer and
Kramer 2017, "Towards guidelines for designing parks of the future", Urban Forestry & Urban Greening 21: 134-145; 11,048
resting visitors in two Dutch parks, July 2013, the temperature of the national weather service's reference stations).
"""
import json, os, sys, time, urllib.parse, urllib.request

WARM_C = 26.0
city, lat, lon, tz = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
q = {'latitude': lat, 'longitude': lon, 'start_date': '2016-01-01', 'end_date': '2025-12-31', 'hourly': 'temperature_2m', 'timezone': tz}
url = 'https://archive-api.open-meteo.com/v1/archive?' + urllib.parse.urlencode(q)
for k in range(4):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'living-bake/0.1'}), timeout=120) as r: d = json.load(r); break
    except Exception as e:
        print('retrying:', e, file=sys.stderr); time.sleep(10 * (k + 1))
else: raise SystemExit('Open-Meteo did not answer')
n = [[0] * 24 for _ in range(12)]; warm = [[0] * 24 for _ in range(12)]; mean = [[0.0] * 24 for _ in range(12)]
for t, v in zip(d['hourly']['time'], d['hourly']['temperature_2m']):
    if v is None: continue
    m, h = int(t[5:7]) - 1, int(t[11:13]); n[m][h] += 1; mean[m][h] += v; warm[m][h] += v >= WARM_C
out = {
    'about': 'For each month (January first) and local hour (midnight first), the share of the hours in 2016 to 2025 whose air temperature at 2 m was at or over warmC, and their mean (degrees C), at the city centre. People at rest seek shade at or over warmC (rest-plan.ts shadeWanted), when the page has no live reading.',
    'source': {'id': 'open-meteo-era5', 'name': "Open-Meteo Historical Weather API (ERA5, Copernicus Climate Change Service)", 'licence': 'CC BY 4.0', 'url': 'https://open-meteo.com/en/docs/historical-weather-api',
               'at': [d['latitude'], d['longitude']], 'years': [2016, 2025], 'fetched': time.strftime('%Y-%m-%d')},
    'warmC': WARM_C,
    'warmFrom': 'Klemm, Van Hove, Lenzholzer and Kramer 2017, Urban Forestry & Urban Greening 21: 134-145, the tipping point (25.98 C, the air temperature at the reference stations)',
    'warm': [[round(warm[m][h] / n[m][h], 3) if n[m][h] else None for h in range(24)] for m in range(12)],
    'meanC': [[round(mean[m][h] / n[m][h], 1) if n[m][h] else None for h in range(24)] for m in range(12)],
}
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared', 'movement', city)
json.dump(out, open(f'{here}/rest-climate.json', 'w'), indent=1)
print(city, 'hours', sum(map(sum, n)), '; warm share at 3 pm by month:', [out['warm'][m][15] for m in range(12)])
