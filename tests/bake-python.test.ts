// The bake's Python readers have their own unit tests (tools/bake/tests, standard library only): run them with the rest.
import { describe, expect, it } from 'vitest';
import { spawnSync } from 'node:child_process';

const python = ['python3', 'python'].find((p) => spawnSync(p, ['--version']).status === 0);

describe('bake readers (Python)', () => {
  it.skipIf(!python)('pass their unit tests', () => {
    const r = spawnSync(python!, ['-m', 'unittest', 'discover', '-s', 'tools/bake/tests', '-p', 'test_*.py'], { encoding: 'utf8' });
    expect(r.status, r.stderr + r.stdout).toBe(0);
  });
});
