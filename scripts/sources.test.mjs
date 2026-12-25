import assert from 'node:assert/strict';
import test from 'node:test';
import { destinationOf, loadConfig, parseConfig, repoLink } from './lib/sources.mjs';

const config = {
  git: {
    baseUrl: 'https://git.example/lab/',
    links: { file: '{repo}/-/blob/{ref}/{path}', folder: '{repo}/-/tree/{ref}/{path}', edit: '{repo}/-/edit/{ref}/{path}' },
  },
  docsRepo: 'docs',
  sources: [
    {
      key: 'backend',
      repo: 'renamed-backend',
      pages: [
        { from: 'README.md', to: 'getting-started.md' },
        { from: 'docs/**/*.md', to: '$1$2.md' },
        { from: 'core/**/docs/*.md', to: 'features/$1$2.md', dropFolders: ['features', 'docs'] },
      ],
    },
    { key: 'moved', repo: 'x', url: 'https://old.example/team/x', pages: [] },
  ],
};

test('repository addresses come from the base URL, or from the source during a move', () => {
  const { sources, docsRepoUrl, links } = parseConfig(config);
  assert.equal(sources[0].url, 'https://git.example/lab/renamed-backend');
  assert.equal(sources[1].url, 'https://old.example/team/x');
  assert.equal(docsRepoUrl, 'https://git.example/lab/docs');
  assert.equal(repoLink(links, 'file', sources[0].url, 'main', 'a/b.py'), 'https://git.example/lab/renamed-backend/-/blob/main/a/b.py');
});

test('page patterns map files to site paths', () => {
  const [backend] = parseConfig(config).sources;
  const cases = {
    'README.md': 'getting-started.md',
    'docs/README.md': 'index.md',
    'docs/api/README.md': 'api/index.md',
    'docs/DESIGN_SYSTEM.md': 'design-system.md',
    'core/labs/features/bench_bookings/docs/spec.md': 'features/labs/bench-bookings/spec.md',
    'core/labs/docs/x.md': 'features/labs/x.md',
    'core/labs/x.md': null,
    'docs/image.png': null,
    'other/README.md': null,
  };
  for (const [from, to] of Object.entries(cases)) assert.equal(destinationOf(backend, from), to, from);
});

test('keys are unique and usable in URLs', () => {
  const withKey = (key) => ({ ...config, sources: [config.sources[0], { ...config.sources[1], key }] });
  assert.throws(() => parseConfig(withKey('backend')), /duplicate/);
  assert.throws(() => parseConfig(withKey('Not Valid')), /invalid/);
});

test('sources.json is valid', () => assert.ok(loadConfig().sources.length > 0));
