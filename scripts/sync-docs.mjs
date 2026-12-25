#!/usr/bin/env node
/**
 * Sync developer documentation into the docs site.
 *
 * Engineering docs stay next to the code that they describe, in their own repository. This script copies
 * them into docs/developer/<key>/ (gitignored) on every `npm run start` and `npm run build`, so the site
 * always shows what the repositories say. Nobody edits the copies.
 *
 * sources.json lists the repositories and which of their files are pages. lib/sources.mjs finds the checkouts.
 *
 * For every copied page it:
 *   - maps the source path to a readable site path (`pages` in sources.json);
 *   - rewrites links: to another copied page, also of another repository -> the copy; to code or any other
 *     file -> the git server;
 *   - copies referenced images next to the page;
 *   - adds front matter: "Edit this page" points at the source file, and a stable sidebar label.
 *
 * It also writes docs/developer/repositories.md: every repository, its address and the synced commit.
 *
 * No dependencies: plain Node >= 20.
 */
import fs from 'node:fs';
import path from 'node:path';
import {
  destinationOf,
  fetchedDir,
  loadConfig,
  repoLink,
  siteDir,
  sourceCommit,
  sourceDir,
  sourceRef,
} from './lib/sources.mjs';

const outRoot = path.join(siteDir, 'docs', 'developer');

const IMAGE_EXT = new Set(['.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp']);

const { links, sources } = loadConfig();
for (const source of sources) {
  source.root = sourceDir(source).dir;
  source.missing = !fs.existsSync(source.root) || !fs.statSync(source.root).isDirectory();
  source.ref = sourceRef(source, source.root);
  source.map = new Map(); // repo-relative source -> output-relative destination
  if (source.missing) continue;
  for (const rel of walk(source.root)) {
    const dest = destinationOf(source, rel);
    if (dest) source.map.set(rel, dest);
  }
}

// ---------------------------------------------------------------------------------------------------------

function walk(root, dir = '') {
  const out = [];
  for (const entry of fs.readdirSync(path.join(root, dir), { withFileTypes: true })) {
    if (['node_modules', '.git', '.venv', 'build', 'dist'].includes(entry.name)) continue;
    const rel = dir ? `${dir}/${entry.name}` : entry.name;
    if (entry.isDirectory()) out.push(...walk(root, rel));
    else out.push(rel);
  }
  return out;
}

const posix = path.posix;

function serverUrl(source, repoRel, isDir) {
  return repoLink(links, isDir ? 'folder' : 'file', source.url, source.ref, repoRel);
}

/**
 * Splits a full URL to a file or folder in one of the synced repositories, at its current or a former address.
 * Null for issues, pull requests, other branches and every other URL. `rel` is '' for the repository itself.
 */
function parseRepoUrl(url) {
  const [address, anchor = ''] = url.split(/(?=#)/);
  for (const source of sources) {
    const base = [source.url, ...source.formerUrls].find((u) => address === u || address.startsWith(`${u}/`));
    if (!base) continue;
    const rest = address.slice(base.length).replace(/\/$/, '');
    if (!rest) return { source, rel: '', isDir: true, anchor };
    const file = rest.match(/^\/(?:-\/)?(blob|tree|src\/branch)\/(.+)$/);
    if (!file || !file[2].startsWith(`${source.ref}/`)) return null;
    return { source, rel: decodeURI(file[2].slice(source.ref.length + 1)), isDir: file[1] === 'tree', anchor };
  }
  return null;
}

/** A full URL to a synced repository becomes a link to the copied page, or to the file at the current address. */
function resolveRepoUrl(url, fromDir) {
  const link = parseRepoUrl(url);
  if (!link) return null;
  const { source, rel, isDir, anchor } = link;
  const mapped = source.map.get(rel) || source.map.get(posix.join(rel, 'README.md'));
  if (mapped) return sitePath(source, mapped, fromDir) + anchor;
  return rel ? serverUrl(source, rel, isDir) + anchor : source.url;
}

/**
 * Links in a source's pages to files that do not exist, as "file: target". Docusaurus cannot find these: on the
 * site they are links to the git server. Files in `exampleLinksIn` (templates) are not checked.
 */
function findBrokenLinks(source, root) {
  const broken = new Set();
  const checked = (rel) => destinationOf(source, rel) && !source.exampleLinksIn.some((regex) => regex.test(rel));
  for (const file of walk(root).filter(checked)) {
    rewriteLinks(stripFrontMatter(fs.readFileSync(path.join(root, file), 'utf8')), (target) => {
      let linked = null;
      if (/^https?:/i.test(target)) {
        const link = parseRepoUrl(target);
        if (link && !link.source.missing) linked = path.join(link.source.root, link.rel);
      } else if (!/^([a-z][a-z0-9+.-]*:|#|\/\/)/i.test(target)) {
        const rel = decodeURI(target.split('#')[0]);
        const repoRel = posix.normalize(rel.startsWith('/') ? rel.slice(1) : posix.join(posix.dirname(file), rel));
        if (!repoRel.startsWith('..')) linked = path.join(root, repoRel);
      }
      if (linked && !fs.existsSync(linked)) broken.add(`${file}: ${target}`);
      return null;
    });
  }
  return broken;
}

/** Relative link from a folder under docs/developer/ to a copied page. */
function sitePath(source, dest, fromDir) {
  const relative = posix.relative(fromDir, `${source.key}/${dest}`);
  return relative.startsWith('.') ? relative : `./${relative}`;
}

/** Remove a leading YAML front matter block (e.g. Copilot `applyTo:`), which means nothing on the site. */
function stripFrontMatter(text) {
  return text.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, '');
}

function firstHeading(text) {
  const m = text.match(/^#\s+(.+?)\s*#*\s*$/m);
  return m ? m[1].replace(/`/g, '').trim() : null;
}

function humanise(name) {
  const base = name.replace(/\.md$/, '').replace(/[-_]+/g, ' ').trim();
  return base.charAt(0).toUpperCase() + base.slice(1);
}

/** Short sidebar label: feature specs are all titled "Feature Specification: ...", so name them by file. */
function sidebarLabel(destRel, text) {
  if (destRel === 'getting-started.md') return 'Getting started';
  const file = posix.basename(destRel);
  if (destRel.startsWith('features/')) {
    if (file === 'index.md') return 'Overview';
    if (file === 'spec.md') return 'Specification';
    return humanise(file);
  }
  const heading = firstHeading(text);
  if (heading && heading.length <= 48) return heading;
  return file === 'index.md' ? 'Overview' : humanise(file);
}

const yamlString = (s) => JSON.stringify(s);

/**
 * Rewrite relative link targets outside fenced code blocks. Handles inline links/images `](target)`,
 * `](<target>)`, optional titles, and reference definitions `[id]: target`.
 */
function rewriteLinks(text, resolveTarget) {
  const lines = text.split('\n');
  let fence = null;
  return lines
    .map((line) => {
      const fenceMatch = line.match(/^\s*(```+|~~~+)/);
      if (fenceMatch) {
        if (!fence) fence = fenceMatch[1][0];
        else if (fenceMatch[1][0] === fence) fence = null;
        return line;
      }
      if (fence) return line;
      // Leave inline code spans untouched.
      return line
        .split(/(`[^`]*`)/)
        .map((part, i) => {
          if (i % 2 === 1) return part;
          part = part.replace(/(!?\]\()(<[^>]+>|[^)\s]+)((?:\s+"[^"]*")?\))/g, (all, open, target, close) => {
            const bare = target.startsWith('<') ? target.slice(1, -1) : target;
            const next = resolveTarget(bare, open.startsWith('!'));
            if (next === null) return all;
            return `${open}${/\s/.test(next) ? `<${next}>` : next}${close}`;
          });
          return part.replace(/^(\s*\[[^\]]+\]:\s+)(\S+)/, (all, open, target) => {
            const next = resolveTarget(target, false);
            return next === null ? all : `${open}${next}`;
          });
        })
        .join('');
    })
    .join('\n');
}

function syncSource(source) {
  const outDir = path.join(outRoot, source.key);
  fs.rmSync(outDir, { recursive: true, force: true });
  fs.mkdirSync(outDir, { recursive: true });

  if (source.missing) {
    writePlaceholder(source, outDir);
    console.warn(`[sync-docs] ${source.key}: ${source.root} not found; wrote a placeholder page.`);
    return;
  }

  const { map } = source;
  const destinations = new Set(map.values());
  let externalLinks = 0;

  for (const [rel, destRel] of map) {
    const raw = stripFrontMatter(fs.readFileSync(path.join(source.root, rel), 'utf8'));
    const srcDir = posix.dirname(rel);
    const destDir = posix.dirname(destRel);

    const body = rewriteLinks(raw, (target, isImage) => {
      if (/^https?:/i.test(target)) return isImage ? null : resolveRepoUrl(target, posix.join(source.key, destDir));
      if (/^([a-z][a-z0-9+.-]*:|#|\/\/)/i.test(target)) return null; // mailto:, in-page anchor
      const hashAt = target.indexOf('#');
      const pathPart = decodeURI(hashAt >= 0 ? target.slice(0, hashAt) : target);
      const anchor = hashAt >= 0 ? target.slice(hashAt) : '';
      if (!pathPart) return null;

      const repoRel = pathPart.startsWith('/')
        ? posix.normalize(pathPart.slice(1))
        : posix.normalize(posix.join(srcDir, pathPart));
      if (repoRel.startsWith('..')) return null; // outside the repository: leave as written

      const abs = path.join(source.root, repoRel);
      const exists = fs.existsSync(abs);
      const isDir = exists && fs.statSync(abs).isDirectory();
      const cleanRel = repoRel.replace(/\/$/, '');

      let mapped = map.get(cleanRel);
      if (!mapped && isDir) mapped = map.get(`${cleanRel}/README.md`);
      if (mapped) {
        let relLink = posix.relative(destDir, mapped);
        if (!relLink.startsWith('.')) relLink = `./${relLink}`;
        return relLink + anchor;
      }

      if (isImage && exists && !isDir && IMAGE_EXT.has(path.extname(cleanRel).toLowerCase())) {
        const assetRel = posix.join(destDir, 'assets', posix.basename(cleanRel));
        fs.mkdirSync(path.join(outDir, posix.dirname(assetRel)), { recursive: true });
        fs.copyFileSync(abs, path.join(outDir, assetRel));
        return `./assets/${posix.basename(cleanRel)}`;
      }

      externalLinks += 1;
      return serverUrl(source, cleanRel, isDir) + anchor;
    });

    // Inside a feature folder: the specification first, then the architecture, then the rest by name.
    const featureOrder = { 'index.md': 1, 'spec.md': 2, 'architecture.md': 3 }[posix.basename(destRel)];
    const frontMatter = [
      '---',
      `sidebar_label: ${yamlString(sidebarLabel(destRel, raw))}`,
      ...(destRel.startsWith('features/') && featureOrder ? [`sidebar_position: ${featureOrder}`] : []),
      ...(destRel === 'getting-started.md' ? ['sidebar_position: 0'] : []),
      `custom_edit_url: ${yamlString(repoLink(links, 'edit', source.url, source.ref, rel))}`,
      `description: ${yamlString(`Synced from ${source.repo}/${rel}`)}`,
      ...(firstHeading(raw) ? [] : [`title: ${yamlString(humanise(posix.basename(rel)))}`]),
      '---',
      '',
    ].join('\n');
    const note =
      `:::note[Synced page]\nCopied from [\`${rel}\`](${serverUrl(source, rel, false)}) in \`${source.repo}\`. ` +
      'Edit it there; this site updates after the change is merged.\n:::\n\n';

    // The note goes right after the page's H1 so the H1 stays the page title.
    const h1 = body.match(/^#\s+.+$/m);
    const page = h1
      ? frontMatter +
        body.slice(0, h1.index + h1[0].length) +
        '\n\n' +
        note +
        body.slice(h1.index + h1[0].length).replace(/^\s*\n/, '')
      : frontMatter + note + body;

    const outFile = path.join(outDir, destRel);
    fs.mkdirSync(path.dirname(outFile), { recursive: true });
    fs.writeFileSync(outFile, page);
  }

  writeCategories(source, outDir, destinations);
  console.log(
    `[sync-docs] ${source.key}: ${map.size} pages from ${source.root} (${externalLinks} links point to the git server).`,
  );
}

function writeCategories(source, outDir, destinations) {
  const dirs = new Set(['']);
  for (const dest of destinations) {
    let d = posix.dirname(dest);
    while (d && d !== '.') {
      dirs.add(d);
      d = posix.dirname(d);
    }
  }
  for (const dir of dirs) {
    const section = source.sections[dir] || {};
    const hasIndex = destinations.has(dir ? `${dir}/index.md` : 'index.md');
    const category = {
      label: dir ? section.label || humanise(posix.basename(dir)) : source.label,
      ...(dir ? (section.position ? { position: section.position } : {}) : { position: source.position }),
      collapsed: true,
      link: hasIndex
        ? null
        : {
            type: 'generated-index',
            // Folder URL (e.g. /developer/backend/features/), so pages can link to a folder.
            slug: `/developer/${dir ? `${source.key}/${dir}` : source.key}/`,
            ...(dir ? {} : { title: `${source.label} developer docs`, description: source.description }),
          },
    };
    if (!category.link) delete category.link;
    fs.writeFileSync(path.join(outDir, dir, '_category_.json'), `${JSON.stringify(category, null, 2)}\n`);
  }
}

function writePlaceholder(source, outDir) {
  fs.writeFileSync(
    path.join(outDir, 'index.md'),
    [
      '---',
      `title: ${yamlString(`${source.label} docs not synced`)}`,
      `sidebar_label: ${yamlString(source.label)}`,
      `sidebar_position: ${source.position}`,
      '---',
      '',
      `# ${source.label} docs not synced`,
      '',
      `This build could not find the \`${source.repo}\` checkout at \`${source.root}\`, so its pages are missing.`,
      '',
      `Locally, run \`npm run fetch\`, or clone it next to this repository, then run \`npm run sync\`.`,
      'See [How docs are synced](../docs-workflow.md).',
      '',
    ].join('\n'),
  );
}

/** Which repositories the site is built from, so names and addresses are written nowhere else. */
function writeRepositoriesPage() {
  const rows = sources.map((source) => {
    const commit = source.missing ? null : sourceCommit(source.root);
    const start = source.map.get('README.md');
    return [
      start ? `[${source.label}](${sitePath(source, start, '')})` : source.label,
      `[\`${source.repo}\`](${source.url})`,
      `\`${source.ref}\``,
      commit ? `\`${commit.sha.slice(0, 12)}\` (${commit.date})` : 'Not synced',
      source.description,
    ].join(' | ');
  });
  fs.writeFileSync(
    path.join(outRoot, 'repositories.md'),
    [
      '---',
      'sidebar_position: 1.7',
      'title: Repositories',
      'custom_edit_url: null',
      '---',
      '',
      '# Repositories',
      '',
      'The repositories that this site is built from, and the commit that each part of the site shows. This page is',
      'generated on every build from `sources.json`; see [How docs are synced](./docs-workflow.md).',
      '',
      '| Part | Repository | Branch | Synced commit | What it is |',
      '|---|---|---|---|---|',
      ...rows.map((row) => `| ${row} |`),
      '',
    ].join('\n'),
  );
}

fs.mkdirSync(outRoot, { recursive: true });
sources.forEach(syncSource);
writeRepositoriesPage();

// A broken link fails only the pull request that adds it (DOCS_SOURCE), compared with the default branch that
// fetch-sources cloned. Older ones are warnings, so they stop neither the site nor unrelated pull requests.
let newBrokenLinks = 0;
for (const source of sources.filter((s) => !s.missing)) {
  const checked = source.key === process.env.DOCS_SOURCE;
  const before = checked && fs.existsSync(fetchedDir(source)) ? findBrokenLinks(source, fetchedDir(source)) : new Set();
  for (const link of findBrokenLinks(source, source.root)) {
    const isNew = checked && !before.has(link);
    if (isNew) newBrokenLinks += 1;
    console.warn(`[sync-docs] ${source.key}: ${isNew ? 'NEW broken link' : 'broken link'} in ${link}`);
  }
}
if (newBrokenLinks && process.env.DOCS_REQUIRE_ALL === '1') {
  console.error(`[sync-docs] This branch adds ${newBrokenLinks} broken link(s), marked NEW above.`);
  process.exit(1);
}
if (process.env.DOCS_REQUIRE_ALL === '1' && sources.some((source) => source.missing)) {
  console.error('[sync-docs] DOCS_REQUIRE_ALL=1 and a source repository is missing.');
  process.exit(1);
}
