// The bake's Python readers have their own unit tests (tools/bake/tests): run them with the rest. The bake's own Python (.geo/venv,
// made by tools/bake.sh) runs them all, in about 25 s; without it the machine's does, and those that need shapely and the like skip.
import { describe, expect, it } from 'vitest';
import { spawnSync } from 'node:child_process';

const python = ['.geo/venv/bin/python', 'python3', 'python'].find((p) => spawnSync(p, ['--version']).status === 0);

describe('bake readers (Python)', () => {
  it.skipIf(!python)('pass their unit tests', () => {
    const r = spawnSync(python!, ['-m', 'unittest', 'discover', '-s', 'tools/bake/tests', '-p', 'test_*.py'], { encoding: 'utf8', maxBuffer: 64 << 20 });
    expect(r.status, r.stderr + r.stdout).toBe(0);
  }, 180_000);
});
