#!/usr/bin/env node
/**
 * Clones the repositories in sources.json into .sources/<key>, for CI and for anyone without all of them
 * checked out. Plain git over HTTPS, so it works with any git server.
 *
 * A source that already has a checkout (see sourceDir in lib/sources.mjs) is left alone.
 * SOURCE_REPOS_READ_TOKEN: only needed for private repositories. It is sent to the server in git.baseUrl only.
 */
import { execFile } from 'node:child_process';
import fs from 'node:fs';
import { promisify } from 'node:util';
import { fetchedDir, loadConfig, sourceCommit, sourceDir } from './lib/sources.mjs';

const run = promisify(execFile);
const { baseUrl, sources } = loadConfig();
const token = process.env.SOURCE_REPOS_READ_TOKEN;

const env = { ...process.env, GIT_TERMINAL_PROMPT: '0' };
if (token) {
  // Passed through the environment: a command line would show the token in the process list.
  const n = Number(env.GIT_CONFIG_COUNT || 0);
  env.GIT_CONFIG_COUNT = String(n + 1);
  env[`GIT_CONFIG_KEY_${n}`] = `http.${new URL(baseUrl).origin}/.extraHeader`;
  env[`GIT_CONFIG_VALUE_${n}`] = `Authorization: Basic ${Buffer.from(`x-access-token:${token}`).toString('base64')}`;
}

async function fetchSource(source) {
  const checkout = sourceDir(source);
  if (!checkout.fetched) {
    console.log(`[fetch-sources] ${source.key}: using the checkout at ${checkout.dir}`);
    // The pull request check also needs the default branch, to tell new broken links from old ones.
    if (source.key !== process.env.DOCS_SOURCE) return;
  }
  const dir = fetchedDir(source);
  const args = ['clone', '--quiet', '--depth', '1', ...(source.branch ? ['--branch', source.branch] : []), source.url, dir];
  for (let attempt = 1; ; attempt += 1) {
    fs.rmSync(dir, { recursive: true, force: true });
    try {
      await run('git', args, { env });
      break;
    } catch (error) {
      if (attempt === 3) throw new Error(`${source.key}: cannot clone ${source.url}\n${error.stderr || error.message}`);
      await new Promise((resolve) => setTimeout(resolve, attempt * 3000));
    }
  }
  const commit = sourceCommit(dir);
  console.log(`[fetch-sources] ${source.key}: ${source.url} at ${commit.sha.slice(0, 12)} (${commit.date})`);
}

const failures = (await Promise.allSettled(sources.map(fetchSource))).filter((r) => r.status === 'rejected');
for (const { reason } of failures) console.error(`[fetch-sources] ${reason.message}`);
if (failures.length) {
  console.error('[fetch-sources] Check the address in sources.json. Private repositories need SOURCE_REPOS_READ_TOKEN.');
  process.exit(1);
}
