/**
 * The volumetric clouds on this GPU (docs/VOLUMETRIC_CLOUDS_PLAN.md), through the city's own Post pipeline (HDR, MSAA, AO,
 * bloom, grade, sharpen) over a lit ground plane, with today's sun and sky from sky.ts and the city's camera rig. The city
 * itself is not loaded. It measures the cloud map and stills, fits the deck's thinning to cover, and leaves `bench` on
 * window for looking: bench.show(pose, 'flat' | 'shadows' | 'still').
 *
 * Open /clouds-bench.html on the dev server. Query: ?w=2560&h=1600 the internal resolution; ?hour=15 the local hour of light;
 * ?cover=0.5 the cloud cover.
 */
import * as THREE from 'three';
import { COMMON_FRAG, U, makeNoise } from './engine/env.ts';
import { Post } from './engine/post.ts';
import { CameraRig, type Pose } from './engine/camera.ts';
import { applySky } from './engine/sky.ts';
import { CITY } from '../../shared/city.ts';
import { toX, toZ } from '../../shared/geo.ts';
import { VolumeClouds, THIN_TABLE } from './engine/clouds/clouds.ts';

const q = new URLSearchParams(location.search), W = +(q.get('w') ?? 2560), H = +(q.get('h') ?? 1600), COVER = +(q.get('cover') ?? 0.5), out = document.getElementById('out')!;
const say = (s: string) => { out.textContent = s; };
const canvas = document.getElementById('c') as HTMLCanvasElement;
const r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: false, preserveDrawingBuffer: true });
r.autoClear = false; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.setPixelRatio(1); r.setSize(W, H, false);
canvas.style.width = '960px'; canvas.style.height = `${Math.round((960 * H) / W)}px`;
const gl = r.getContext() as WebGL2RenderingContext, dbg = gl.getExtension('WEBGL_debug_renderer_info'), gpu = String(gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER));
U.uNoise.value = makeNoise(); U.uShadowOn.value = 0;
const post = new Post(r); post.samples = W * H > 3.3e6 ? 2 : 4; post.size(W, H, W, H);

// a ground lit as the city's surfaces are (env.ts lit(), so cloudShadow() shades it), and the city's sky behind it
const scene = new THREE.Scene();
const ground = new THREE.Mesh(new THREE.PlaneGeometry(300000, 300000).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
  uniforms: { ...U }, vertexShader: 'varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
  fragmentShader: COMMON_FRAG + 'varying vec3 vW; void main(){ vec2 g=abs(fract(vW.xz/400.)-.5); float l=step(.47,max(g.x,g.y)); vec3 a=mix(vec3(.16,.17,.15),vec3(.35),l); gl_FragColor=vec4(lit(a,vec3(0.,1.,0.),vW,1.)+cloudCover(vW.xz)*1e-6,1.); /* cloudCover(): compiled here as the flat clouds use it */ }',
}));
ground.frustumCulled = false; scene.add(ground);
const sky = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: { ...U, ip: { value: new THREE.Matrix4() } }, depthTest: false, depthWrite: false,
  vertexShader: 'varying vec3 vD; uniform mat4 ip; void main(){ vec4 a=ip*vec4(position.xy,1.,1.); vD=a.xyz/a.w-cameraPosition; gl_Position=vec4(position.xy,1.,1.); }',
  fragmentShader: 'precision highp float; varying vec3 vD; uniform vec3 uHorizon,uZenith,uFogCol,uSunDir,uSunCol; void main(){ vec3 d=normalize(vD); vec3 c=mix(uFogCol,mix(uHorizon,uZenith,1.-exp(-max(d.y,0.)*4.)),smoothstep(-.02,.10,d.y)); c+=uSunCol*pow(max(dot(d,uSunDir),0.),24.)*.12; gl_FragColor=vec4(c,1.); }' }));
sky.frustumCulled = false; sky.renderOrder = -100; sky.onBeforeRender = (_r, _s, cam) => { (sky.material as THREE.ShaderMaterial).uniforms.ip.value.multiplyMatrices(cam.matrixWorld, (cam as THREE.PerspectiveCamera).projectionMatrixInverse); }; scene.add(sky);

const rig = new CameraRig(canvas, () => null, () => 5); rig.resize(W, H);
const O = CITY.opening, focus = { x: toX(O.lon), z: toZ(O.lat) };
const POSES: [string, Pose][] = [
  ['opening', { ...focus, dist: O.dist, az: O.az, tilt: O.tilt }],
  ['opening, higher', { ...focus, dist: 6400, az: O.az, tilt: 42 }],
  ['district, steep', { ...focus, dist: 12000, az: O.az, tilt: 60 }],
  ['regional', { ...focus, dist: 40000, az: O.az, tilt: 50 }],
];
// the light: today, at the hour asked for (local to the city, taken as UTC+11), and the cover asked for
const hour = +(q.get('hour') ?? 15), day = new Date(); const ms = Date.UTC(day.getUTCFullYear(), day.getUTCMonth(), day.getUTCDate(), 0, 0) + (hour - 11) * 3600e3;
applySky(ms, { cloud: COVER, visibilityM: 20000 }, { leaf: 1, autumn: 0, spring: 0, grass: 1, snow: 0, wet: 0 });

const sync = new Uint8Array(4), wait = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, sync);
function frame(t: number) {
  rig.update(0); const cam = rig.cam; U.uFocusDist.value = rig.pose.dist; U.uTime.value = t;
  post.render(scene, cam, { night: 0, soft: 0, dist: rig.pose.dist, time: t, expo: 1.2, flash: 0, mask: null });
  r.setRenderTarget(null); wait();
}
const median = (a: number[]) => { const s = [...a].sort((x, y) => x - y); return s[s.length >> 1]; };
const timed = (f: () => void, n: number, sync = wait) => { const a: number[] = []; for (let i = 0; i < n; i++) { sync(); const s = performance.now(); f(); sync(); a.push(performance.now() - s); } return median(a); };
/** wait for the cloud map: reading the canvas alone does not wait for work drawn into another framebuffer */
const mapWait = (vc: VolumeClouds) => () => { const fb = (r.properties.get(vc.map) as any).__webglFramebuffer; gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, sync); r.resetState(); };

/** the map, read back: share of texels under cloud (cover > .5), mean sunlight through, and a picture of both side by side */
function readMap(vc: VolumeClouds, draw = false) {
  const n = vc.mapSize, px = new Uint8Array(n * n * 4); r.readRenderTargetPixels(vc.map, 0, 0, n, n, px);
  let under = 0, sun = 0; for (let i = 0; i < n * n; i++) { if (px[i * 4 + 1] > 127) under++; sun += px[i * 4] / 255; }
  if (draw) {
    const s = 256, c = (document.getElementById('map') as HTMLCanvasElement) ?? document.body.appendChild(Object.assign(document.createElement('canvas'), { id: 'map', width: s * 2, height: s }));
    const g = c.getContext('2d')!, img = g.createImageData(s * 2, s);
    for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) { const i = (((s - 1 - y) * n) / s | 0) * n + ((x * n) / s | 0); for (const [k, ch] of [[0, 0], [1, 1]]) { const o = (y * s * 2 + x + k * s) * 4, v = px[i * 4 + ch]; img.data[o] = img.data[o + 1] = img.data[o + 2] = ch ? 255 - v : v; img.data[o + 3] = 255; } }
    g.putImageData(img, 0, 0);
  }
  return { under: under / (n * n), sun: sun / (n * n) };
}

async function run() {
  say('Building the cloud volumes…');
  const vc = await VolumeClouds.create(r, 'clouds/cells.dat');
  const lines = [`GPU: ${gpu}`, `internal ${W}×${H}, MSAA ${post.samples}, light at ${hour}:00 local, cover ${COVER}`, `density bake ${vc.stats.fieldMs.toFixed(0)} ms (once per form)`, ''];
  vc.cover = COVER; post.clouds = vc; let t = 10;
  // the cloud map
  const whole = timed(() => vc.update((t += 0.1), true), 10, mapWait(vc)), band = timed(() => vc.update((t += 0.1)), 24, mapWait(vc));
  lines.push(`cloud map ${vc.mapSize}², ${vc.box.z / 1000 | 0} km a side: ${whole.toFixed(2)} ms whole, ${band.toFixed(2)} ms a band (one band a frame, ${vc.bands} bands)`);
  // the frame with and without the map's shadows, opening pose
  rig.snap(POSES[0][1]); vc.shadows = false; vc.update(t); const off = timed(() => frame(t), 30); vc.shadows = true; vc.update(t, true);
  const on = timed(() => { vc.update((t += 1 / 60)); frame(t); }, 30, () => { mapWait(vc)(); wait(); });
  lines.push(`frame at the opening: ${off.toFixed(2)} ms flat, ${on.toFixed(2)} ms with the deck's shadows (map band included)`, '');
  // thinning against cover: the share of the map under cloud for each observed cover
  lines.push('cover → share of the map under cloud, mean sunlight through (thinning table: ' + THIN_TABLE.map(([c, b]) => `${c}:${b}`).join(' ') + ')');
  for (const c of [0, 0.05, 0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9, 1]) { vc.cover = c; vc.update(t, true); const m = readMap(vc); lines.push(`  ${c.toFixed(2)} → ${(m.under * 100).toFixed(0)}% under cloud, ${(m.sun * 100).toFixed(0)}% sunlight`); }
  vc.cover = COVER; vc.update(t, true); readMap(vc, true); lines.push('');
  say(lines.join('\n'));
  // stills: every pixel, jittered samples
  for (const [n, qual] of [[8, 1], [8, 2]] as const) {
    rig.snap(POSES[1][1]); vc.stillQuality = qual; const s = timed(() => { vc.still = n; frame(t); }, 3);
    lines.push(`still, ${n} samples at quality ${qual}: ${s.toFixed(0)} ms a frame at ${W}×${H}`); say(lines.join('\n'));
  }
  lines.push('', 'done'); say(lines.join('\n'));
  const show = (pose: number, mode: 'flat' | 'shadows' | 'still', samples = 8) => { rig.snap(POSES[pose][1]); vc.shadows = mode !== 'flat'; vc.update(t, true); if (mode === 'still') vc.still = samples; frame(t); };
  show(1, 'still');
  (window as any).bench = { gpu, vc, post, rig, frame, POSES, show, readMap, U, THIN_TABLE, timed, gl };
}
run().catch((e) => { say('Failed: ' + (e?.stack ?? e)); console.error(e); });
