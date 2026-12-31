# syntax=docker/dockerfile:1
# Application only, for the city CITY names (docker build --build-arg CITY=melbourne; sydney when unset). The baked city
# (about 400 MB) is mounted at /app/web/public/<id>/city so it survives rebuilds.
FROM node:22-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends python3 make g++ && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY package.json package-lock.json ./
RUN PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm ci
# after the dependencies, so every city's image shares them
ARG CITY=sydney
# the commit a benchmark report names (web/src/engine/bench.ts); the build has no git to ask
ARG COMMIT=
COPY tsconfig.json ./
COPY shared shared
COPY registry registry
COPY server server
COPY tests tests
COPY web web
RUN CITY=$CITY COMMIT=$COMMIT npm run build && npm prune --omit=dev

FROM node:22-slim
ARG CITY=sydney
WORKDIR /app
# DATA_DIR=data: the history is in the volume mounted at /app/data, one volume per city
ENV NODE_ENV=production CITY=$CITY DATA_DIR=data NODE_OPTIONS=--max-old-space-size=640
COPY --from=build --chown=node:node /app/package.json ./
COPY --from=build --chown=node:node /app/node_modules ./node_modules
COPY --from=build --chown=node:node /app/dist/$CITY ./dist/$CITY
COPY --chown=node:node server server
COPY --chown=node:node shared shared
COPY --chown=node:node registry registry
RUN mkdir -p data web/public/$CITY/city && chown -R node:node data web
USER node
EXPOSE 8787
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=30s --timeout=5s --start-period=45s --retries=3 CMD ["node", "-e", "fetch('http://127.0.0.1:8787/api/health').then(r=>r.ok?r.json():process.exit(1)).then(h=>process.exit(h.ok?0:1),()=>process.exit(1))"]
CMD ["node", "--import", "tsx", "server/src/main.ts"]
