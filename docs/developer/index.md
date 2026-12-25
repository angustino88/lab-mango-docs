---
sidebar_position: 1
sidebar_label: Overview
title: Developer handbook
slug: /developer
---

# Developer handbook

One place for Lab Mango's engineering documentation: architecture, design specs, conventions, API standards,
feature specifications, decisions and internal rules, for every part of the system.

Engineering docs **live next to the code** in their own repository and are reviewed with the code. This site copies
them on every build, so it always shows what is on `main`. See [How docs are synced](./docs-workflow.md).

## Start here

| I want to… | Read |
|---|---|
| See how the app, backend, router and agents fit together | [System architecture](./system-architecture.md) |
| Set up the frontend | [Frontend › Getting started](./frontend/getting-started.md) |
| Use the colours and status tones correctly | [Frontend › Design system](./frontend/design-system.md) |
| Set up the backend | [Backend › Getting started](./backend/getting-started.md) |
| Understand the backend architecture | [Backend › Architecture](./backend/architecture/index.md) |
| Build or change a backend feature | [Feature template](./backend/architecture/feature-template.md) |
| Design or consume an API | [Response standard](./backend/api/response-standard.md), [request standard](./backend/api/request-standard.md) |
| Look up a feature's spec | [Backend › Feature specs](./backend/features/) |
| Learn the domain words | [Domain glossary](./backend/ai-team/domain-glossary.md) |
| Follow the non-negotiable engineering rules | [Engineering rules](./backend/engineering-rules/index.md) |
| See why something was decided | [Decisions (ADRs)](./backend/architecture/decisions/) |

## Sections

- **Frontend:** the React/TypeScript app.
- **Backend:** the Django backend: architecture, conventions, API standards, feature specs (one folder per feature),
  engineering rules, the agent platform, proposals and the AI-team process.
- **Router:** sends users and agents to their workspace's backend.
- **Lab computer agent:** the program on each lab computer.
- **Telemetry gateway:** reads sensors and sends their readings to the backend.
- **Booking assistant:** the chat assistant for bookings and equipment questions.

[Repositories](./repositories.md) lists where each part's code is and which commit this site shows.
