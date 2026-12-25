---
sidebar_position: 2
title: How docs are synced
---

# How docs are synced

## Principles

1. **One source per document.** User guides are written in the docs repository, in `docs/guides/`. Engineering docs
   stay in the repository whose code they describe and are reviewed in the same pull request as the code.
2. **Nobody edits the copies.** Every folder in `docs/developer/` is generated and gitignored. Every synced page has
   an **Edit this page** link and a note that point to its source file.
3. **Every merged change publishes itself.** A docs change in any of the repositories rebuilds the site.
4. **Repository names and the git server are temporary.** Only `sources.json` knows them. Pages, links and workflows
   use a permanent key such as `frontend` or `telemetry-gateway`.

## What is synced

`sources.json` lists each repository and, under `pages`, which of its files become pages. [Repositories](./repositories.md)
shows the current list with the commit that this site was built from.

| Source | Files | Appears under |
|---|---|---|
| Every repository | `README.md` | *Part* › Getting started |
| Every repository | `docs/**/*.md` | *Part* › … |
| Backend | `AGENTS.md`, `.github/instructions/*.instructions.md` | Backend › Engineering rules |
| Backend | `core/**/docs/*.md` (feature docs next to the code) | Backend › Feature specs › *app* › *feature* |
| Backend | `packages/*/README.md` | Backend › Packages |

While copying, `scripts/sync-docs.mjs`:

- rewrites links: a link to another synced page, also in another repository, goes to its copy; a link to code or any
  other file goes to that file on the git server;
- copies images that a page uses;
- removes tool-only front matter (for example Copilot's `applyTo:`);
- names feature pages by file (Specification, Architecture, …) in the sidebar.

## What happens when a repository changes

```mermaid
flowchart LR
  P[pull request changes docs] --> T[site is built with that branch] -->|broken link| X[check fails]
  T -->|fine| M[merge]
  M -- source-docs-updated --> W[docs workflow]
  G[docs repository: change merged] --> W
  S[nightly / manual] --> W
  W --> C[fetch all repositories] --> Y[sync + build, strict links] --> I[publish image] --> D[docs server]
  Y -->|failure| E[issue in the docs repository]
```

- **Source repositories, `.github/workflows/docs-sync.yml`:** a short file that calls the shared action
  `.github/actions/docs-source` of the docs repository. On a pull request that changes a synced file, it builds the
  site with that branch. On the default branch, it asks the docs repository to rebuild. Without
  `DOCS_DISPATCH_TOKEN` it only warns, and the nightly build picks the change up.
- **Docs repository, `.github/workflows/docs.yml`:** builds on every pull request. On `main`, on a request from a
  source repository, nightly and on manual runs, it also publishes the container image. If that fails, it opens the
  issue "The docs site is not updating", and closes it after the next good build.

A pull request is built with the default branch of all other repositories. It fails if it adds a link to a file that does
not exist. Such links that were there before are listed as warnings in every build log and do not block anything.
Templates whose links are only examples are listed under `exampleLinksIn` in `sources.json` and are not checked.

### Access tokens

| Secret | Repository | Needs |
|---|---|---|
| `DOCS_DISPATCH_TOKEN` | every source repository | **Contents: read and write** on the docs repository only |
| `SOURCE_REPOS_READ_TOKEN` | all, only if the repositories are private or internal | **Contents: read** on every source repository, and on the docs repository |

In an organization, prefer a GitHub App or organization-owned tokens stored as organization secrets over personal
tokens.

## Add a repository

1. Add an entry to `sources` in `sources.json`. Choose the `key` for what the part *is*, not for what its repository
   is called today: it is in the page addresses and does not change later.
2. Copy `.github/workflows/docs-sync.yml` from another source repository. Set `source` to the key and `paths` to the
   files under `pages`.
3. Add the secret `DOCS_DISPATCH_TOKEN` to the repository.

## Rename or move the repositories

| Change | Do this |
|---|---|
| A repository gets another name | Change its `repo` in `sources.json` |
| All repositories move to another server or owner | Change `git.baseUrl` |
| They move one at a time | Give each moved one its full address in `url`; when all have moved, change `git.baseUrl` and remove `url` |
| The docs repository gets another name | Change `docsRepo`, and set the variable `DOCS_REPO` (`owner/name`) in every source repository |
| The new server builds file links differently | Change `git.links`. GitHub Enterprise Server uses the same links as github.com |

After a move or rename, also add the old address to the source's `formerUrls`, for example
`"formerUrls": ["https://github.com/owner/old-name"]`. Full links to files at the old address then still work: they are
rewritten to the copied page or the new address. Links to issues and pull requests stay as they are.

### Move to GitHub Enterprise Server

The workflows run there as they are. Before the first run:

1. **`sources.json`:** set `git.baseUrl` to `https://<server>/<organization>` and add the old addresses to
   `formerUrls`.
2. **Runner:** the server has no GitHub-hosted runners. Register a Linux runner with git, Docker and Node 20 or later.
   If its label is not `ubuntu-latest`, set the organization variable `DOCS_RUNNER` to the label.
3. **Secrets:** they do not move with a repository. Create `DOCS_DISPATCH_TOKEN` and `SOURCE_REPOS_READ_TOKEN` as
   organization secrets. The second is required there: a workflow's built-in token cannot read another private or
   internal repository.
4. **Registry:** set the variable `DOCS_REGISTRY` (for the server's own registry, `containers.<server>`) and the secrets
   `REGISTRY_USERNAME` and `REGISTRY_PASSWORD`. The server's own registry must be enabled by its administrator.
5. **Network:** the runner needs the npm registry and Docker Hub, or internal mirrors of them.
6. **Internal certificate authority:** set `NODE_EXTRA_CA_CERTS` on the runner to its certificate file, and make git and
   Docker trust it too.

Then run the `docs` workflow by hand. [Repositories](./repositories.md) on the new site must show the new addresses.

## The docs server

The site runs on its own server, independent of the app, so docs updates never wait for an app release and access
rules can differ from the app's. The image published by CI is a static Nginx server (`Dockerfile`,
`deploy/nginx.conf`) listening on port 8080, with `/healthz` for health checks. Run it behind the company reverse
proxy on its own hostname. The app's header links to it when the frontend is built with `VITE_DOCS_URL`.

Build-time variables: `DOCS_SITE_URL` (public URL), `DOCS_BASE_URL` (default `/`), `DOCS_APP_URL` ("Open Lab Mango"
link, hidden when unset), `<KEY>_DIR` (a checkout to use for one source, for example `FRONTEND_DIR` or
`TELEMETRY_GATEWAY_DIR`).

## Work on the docs locally

```bash
npm ci
npm run fetch      # clone the source repositories that you do not have into .sources/
npm start          # sync + live preview on http://localhost:3001/
npm run build      # sync + production build
```

Changing a synced page? Clone its repository next to this one, edit it there and run `npm start` here to preview it.
The sync runs on every start and prefers that clone to `.sources/`. Run `npm run fetch` again to update `.sources/`.
