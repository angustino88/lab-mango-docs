/**
 * Reads sources.json: the only place that knows the git server and the repository names.
 *
 * `key` is the permanent name of a source. Site URLs, links between pages, environment variables and the
 * workflows use the key, so a repository can be renamed or moved to another server without changing them.
 */
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const siteDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const fetchedRoot = path.join(siteDir, '.sources');

/** Where fetch-sources clones a source. */
export const fetchedDir = (source) => path.join(fetchedRoot, source.key);

/** Turns the parsed sources.json into sources with absolute repository URLs and compiled page patterns. */
export function parseConfig(config) {
  const keys = new Set();
  const sources = config.sources.map((source) => {
    if (!/^[a-z][a-z0-9-]*$/.test(source.key)) throw new Error(`sources.json: invalid key "${source.key}"`);
    if (keys.has(source.key)) throw new Error(`sources.json: duplicate key "${source.key}"`);
    keys.add(source.key);
    return {
      ...source,
      // `url` is for a repository that is not under git.baseUrl, for example half-way through a move.
      url: trimSlash(source.url || `${trimSlash(config.git.baseUrl)}/${source.repo}`),
      formerUrls: (source.formerUrls || []).map(trimSlash),
      sections: source.sections || {},
      exampleLinksIn: (source.exampleLinksIn || []).map(patternToRegex),
      pages: source.pages.map((page) => ({ ...page, regex: patternToRegex(page.from) })),
    };
  });
  return {
    baseUrl: trimSlash(config.git.baseUrl),
    links: config.git.links,
    docsRepoUrl: `${trimSlash(config.git.baseUrl)}/${config.docsRepo}`,
    sources,
  };
}

export function loadConfig() {
  return parseConfig(JSON.parse(fs.readFileSync(path.join(siteDir, 'sources.json'), 'utf8')));
}

const trimSlash = (s) => s.replace(/\/+$/, '');

// `*` matches within one folder or file name; `**/` matches any number of folders. Each is a capture: $1, $2, ...
export function patternToRegex(pattern) {
  const body = pattern
    .split(/(\*\*\/|\*)/)
    .map((part) => {
      if (part === '**/') return '((?:.*/)?)';
      if (part === '*') return '([^/]*)';
      return part.replace(/[.+?^${}()|[\]\\]/g, '\\$&');
    })
    .join('');
  return new RegExp(`^${body}$`);
}

const slug = (s) => s.replace(/_/g, '-').toLowerCase();

/**
 * Where a repository file goes inside the source's folder on the site, or null if it is not synced.
 * README.md becomes index.md (the folder's landing page) and names become URL-friendly.
 */
export function destinationOf(source, rel) {
  for (const page of source.pages) {
    const match = rel.match(page.regex);
    if (!match) continue;
    const dest = page.to.replace(/\$(\d)/g, (_, n) => {
      const drop = page.dropFolders || [];
      const parts = (match[Number(n)] || '').split('/');
      return parts.filter((part, i) => i === parts.length - 1 || !drop.includes(part)).join('/');
    });
    return dest
      .replace(/(^|\/)README\.md$/i, '$1index.md')
      .split('/')
      .map(slug)
      .join('/');
  }
  return null;
}

/** Fills one of the git.links templates. */
export function repoLink(links, kind, repoUrl, ref, filePath) {
  const values = { repo: repoUrl, ref, path: filePath };
  return links[kind].replace(/\{(repo|ref|path)\}/g, (_, name) => values[name]);
}

/**
 * The checkout to read a source from. In this order:
 *   1. DOCS_SOURCE_DIR when DOCS_SOURCE is this key (a source repository checking its own pull request);
 *   2. <KEY>_DIR, for example FRONTEND_DIR or TELEMETRY_GATEWAY_DIR;
 *   3. a clone next to this repository, named like the repository;
 *   4. .sources/<key>, made by `npm run fetch`.
 */
export function sourceDir(source) {
  const env = process.env;
  if (env.DOCS_SOURCE === source.key && env.DOCS_SOURCE_DIR) return { dir: path.resolve(env.DOCS_SOURCE_DIR) };
  const named = env[`${source.key.replace(/-/g, '_').toUpperCase()}_DIR`];
  if (named) return { dir: path.resolve(named) };
  const sibling = path.resolve(siteDir, '..', source.repo);
  if (fs.existsSync(path.join(sibling, '.git'))) return { dir: sibling };
  return { dir: fetchedDir(source), fetched: true };
}

function git(dir, ...args) {
  try {
    return execFileSync('git', ['-C', dir, ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
  } catch {
    return '';
  }
}

/** The branch that links point to: `branch` in sources.json, else the repository's default branch. */
export function sourceRef(source, dir) {
  return (
    source.branch || git(dir, 'symbolic-ref', '--short', 'refs/remotes/origin/HEAD').replace(/^origin\//, '') || 'main'
  );
}

/** The commit that a checkout is on, or null if it is not a git checkout. */
export function sourceCommit(dir) {
  const [sha, date] = git(dir, 'log', '-1', '--format=%H %cs').split(' ');
  return sha ? { sha, date } : null;
}
