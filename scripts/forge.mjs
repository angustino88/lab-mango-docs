#!/usr/bin/env node
/**
 * The calls to the git server's own API. Everything else here is plain git, so a move to a server without a
 * GitHub-compatible API means replacing this file and the workflow files, nothing more.
 *
 *   node scripts/forge.mjs notify             run by a source repository: ask the docs repository to rebuild
 *   node scripts/forge.mjs report <result>    run by the docs repository after a build of main: open an issue
 *                                             when it fails, close it when it works again
 */
const env = process.env;
const api = env.GITHUB_API_URL || 'https://api.github.com';
const ISSUE_TITLE = 'The docs site is not updating';

async function call(method, path, token, body) {
  const response = await fetch(`${api}${path}`, {
    method,
    headers: {
      Accept: 'application/vnd.github+json',
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
    body: body && JSON.stringify(body),
  });
  if (!response.ok) throw new Error(`${method} ${path}: ${response.status} ${await response.text()}`);
  return response.status === 204 ? null : response.json();
}

async function notify() {
  if (!env.DOCS_DISPATCH_TOKEN) {
    console.log(
      '::warning::DOCS_DISPATCH_TOKEN is not set, so the docs site was not told about this change. ' +
        'It will pick the change up on its nightly build.',
    );
    return;
  }
  await call('POST', `/repos/${env.DOCS_REPO}/dispatches`, env.DOCS_DISPATCH_TOKEN, {
    event_type: 'source-docs-updated',
    client_payload: { source: env.DOCS_SOURCE, sha: env.GITHUB_SHA },
  });
  console.log(`Asked ${env.DOCS_REPO} to rebuild for ${env.DOCS_SOURCE}.`);
}

async function report(result) {
  const issues = `/repos/${env.GITHUB_REPOSITORY}/issues`;
  const runUrl = `${env.GITHUB_SERVER_URL}/${env.GITHUB_REPOSITORY}/actions/runs/${env.GITHUB_RUN_ID}`;
  const token = env.GITHUB_TOKEN;
  // Issues opened by this job have its label, so the lookup does not depend on how many issues are open.
  const open = await call('GET', `${issues}?state=open&labels=docs-build&per_page=100`, token);
  const issue = open.find((i) => i.title === ISSUE_TITLE);

  if (result === 'failure') {
    const text = `The build of the docs site failed: ${runUrl}\n\nThe site still shows the last version that was built.`;
    if (issue) await call('POST', `${issues}/${issue.number}/comments`, token, { body: text });
    else await call('POST', issues, token, { title: ISSUE_TITLE, body: text, labels: ['docs-build'] });
  } else if (issue) {
    await call('POST', `${issues}/${issue.number}/comments`, token, { body: `Fixed by ${runUrl}.` });
    await call('PATCH', `${issues}/${issue.number}`, token, { state: 'closed' });
  }
}

const [command, argument] = process.argv.slice(2);
if (command === 'notify') await notify();
else if (command === 'report' && ['success', 'failure'].includes(argument)) await report(argument);
else {
  console.error('Usage: forge.mjs notify | report success|failure');
  process.exit(2);
}
