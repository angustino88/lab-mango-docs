# Lab Mango docs

The Lab Mango documentation site (Docusaurus), served from its own server:

- **User guides** for each lab role (Lab Member, Lab Coordinator, Lab Administrator) and extra role (Lab Storekeeper,
  Lab Finance), written here in `docs/guides/`.
- **Developer handbook** synced on every build from the repositories in `sources.json`: frontend, backend, router,
  lab computer agent, telemetry gateway and booking assistant.

| Path | What | Edited where |
|---|---|---|
| `docs/guides/` | User guides | Here |
| `docs/developer/*.md` | Developer handbook pages that span the repositories | Here (`repositories.md` is generated) |
| `docs/developer/*/` | Each repository's docs (generated, gitignored) | That repository |
| `sources.json` | The git server, the repositories and which of their files are pages | Here |
| `scripts/fetch-sources.mjs`, `scripts/sync-docs.mjs` | Clone the repositories; copy and link-rewrite their docs | Here |
| `.github/actions/docs-source/` | What a source repository runs when its docs change | Here |
| `scripts/screenshots/` | Takes the screenshots of the user guides from a local app with sample data | Here |
| `Dockerfile`, `deploy/nginx.conf` | The docs server | Here |

Repository names and the git server may change: write them only in `sources.json`. To add, rename or move a repository,
see [`docs/developer/docs-workflow.md`](docs/developer/docs-workflow.md).

## Work locally

```bash
npm ci
npm run fetch      # clone the source repositories into .sources/
npm start          # sync + live preview on http://localhost:3001/
npm run build      # sync + production build into build/
npm run serve      # serve build/ on http://localhost:3001/
npm test           # tests of the sync configuration
```

To preview changes to a source repository, clone it next to this one: such a clone is used instead of `.sources/`. For
another location set `<KEY>_DIR`, for example `FRONTEND_DIR`. A missing checkout gives a "not synced" page and link
warnings locally; CI (`DOCS_REQUIRE_ALL=1`) fails instead.

## Deploy

On every push to `main`, every docs change in a source repository, nightly, and on manual runs,
`.github/workflows/docs.yml` builds the site and publishes `ghcr.io/<owner>/lab-mango-docs:latest` (and a
`:<commit>` tag). The image is a static Nginx server on port 8080 with `/healthz`.

```bash
docker run -d --name lab-mango-docs -p 8080:8080 ghcr.io/<owner>/lab-mango-docs:latest
```

Put it behind the company reverse proxy with TLS on its own hostname, for example `docs.labmango.<company>`.
To restrict the developer section to engineers, protect `/developer/` at the proxy (for example with SSO).

### Configuration

| Where | Name | Purpose |
|---|---|---|
| Secret (this repo, source repos) | `SOURCE_REPOS_READ_TOKEN` | Read access to the source repositories and this one. Needed if they are private or internal |
| Variable (this repo) | `DOCS_SITE_URL` | Public URL of the docs, e.g. `https://docs.labmango.example` |
| Variable (this repo) | `DOCS_APP_URL` | URL of the Lab Mango app, for the "Open Lab Mango" link (hidden if unset) |
| Variable (this repo) | `DOCS_REGISTRY` | Container registry, if not `ghcr.io`, with the secrets `REGISTRY_USERNAME` and `REGISTRY_PASSWORD` |
| Variable (this repo, source repos) | `DOCS_RUNNER` | Runner label, if not `ubuntu-latest` |
| Secret (source repos) | `DOCS_DISPATCH_TOKEN` | Lets them ask this repository to rebuild |
| Variable (source repos) | `DOCS_REPO` | Only if this repository is not `<same owner>/lab-mango-docs` |
| Frontend build | `VITE_DOCS_URL` | Shows the docs link in the app header |

Full details: [`docs/developer/docs-workflow.md`](docs/developer/docs-workflow.md).
