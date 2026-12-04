# Sourced by the shell tools, from the repository's root: picks the city CITY names (sydney when unset) and says where its
# files are (docs/CITIES.md). shared/cities/chosen.ts, tools/bake/geo.py and web/vite.config.ts choose the same way.
CITY=${CITY:-sydney}
case $CITY in [a-z]*) ;; *) echo "CITY=$CITY is not a city id" >&2; exit 1;; esac
case $CITY in *[!a-z0-9-]*) echo "CITY=$CITY is not a city id (lowercase letters, digits and hyphens)" >&2; exit 1;; esac
[ -f "shared/cities/$CITY.json" ] || { echo "CITY=$CITY: there is no shared/cities/$CITY.json" >&2; exit 1; }
export CITY
# the baked city, served at city/; its packed form's pin; its bake caches (beside the shared .geo/dl and .geo/venv); its data
CITY_PUBLIC=web/public/$CITY
CITY_BAKED=$CITY_PUBLIC/city
CITY_PIN=deploy/cities/$CITY.env
CITY_GEO=.geo/$CITY
CITY_DATA=data/$CITY
