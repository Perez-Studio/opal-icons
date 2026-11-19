import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import * as Opal from '../dist/index.js';

test('renders both layers with currentColor', () => {
  const html = renderToStaticMarkup(createElement(Opal.SessionIcon, { size: 20 }));
  assert.match(html, /width="20"/);
  assert.match(html, /fill-opacity="0.12"/);
  assert.match(html, /stroke-width="1.6"/);
  assert.match(html, /aria-hidden="true"/);
});

test('fill can be turned off and a title makes it an image', () => {
  const html = renderToStaticMarkup(createElement(Opal.SessionIcon, { fill: false, title: 'Session' }));
  assert.doesNotMatch(html, /fill-opacity/);
  assert.match(html, /role="img"/);
  assert.match(html, /<title>Session<\/title>/);
});

test('every icon in the metadata has a component', () => {
  for (const [name, m] of Object.entries(Opal.iconMeta)) {
    assert.equal(typeof Opal[m.component], 'object', name);
  }
});
