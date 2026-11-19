import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { compile } from 'svelte/compiler';

test('OpalIcon compiles', () => {
  const src = readFileSync(new URL('../src/OpalIcon.svelte', import.meta.url), 'utf8');
  const out = compile(src, { generate: 'server', filename: 'OpalIcon.svelte' });
  assert.ok(out.js.code.length > 0);
});

test('icon data modules load', async () => {
  const { default: session } = await import('../src/icons/session.js');
  assert.equal(session.name, 'session');
  assert.ok(session.stroke.startsWith('M'));
});

test('index exports every icon module', async () => {
  const index = readFileSync(new URL('../src/index.js', import.meta.url), 'utf8');
  const paths = [...index.matchAll(/from '(\.\/icons\/[^']+)'/g)].map((m) => m[1]);
  assert.ok(paths.length > 800, String(paths.length));
  for (const p of paths.slice(0, 50)) await import(new URL('../src/' + p.slice(2), import.meta.url));
});
