---
sidebar_position: 1.5
title: System architecture
---

# System architecture

How the parts of Lab Mango fit together at run time. This page covers only what crosses repositories; each part's
internals are documented next to its code and linked below.

## The parts

Requests go through the Router only when there are several workspaces. Agents and gateways sign their requests to
`/agent/...`. External services are [listed below](#external-services).

```mermaid
flowchart TD
  U[Browser] --> FE["Frontend nginx<br/>React app + proxy"]
  A["Lab computer agents,<br/>telemetry gateways"]
  FE -->|several workspaces| RT[Router]
  A -->|several workspaces| RT
  RT --> BE
  FE -->|one workspace| BE
  A -->|one workspace| BE
  subgraph W["Workspace (one per lab backend)"]
    BE["Django<br/>API + WebSockets"] --> DB[("PostgreSQL<br/>Redis")]
    CW["Celery<br/>worker + beat"] --> DB
  end
```

| Part | Does | Read more |
|---|---|---|
| Frontend | React app. Its nginx serves the build and proxies API calls, so the browser uses one origin | [Frontend](./frontend/getting-started.md), [deployment](./frontend/deployment.md) |
| Backend | Django modular monolith: all business rules, the REST API and WebSockets | [Backend architecture](./backend/architecture/index.md) |
| Background jobs (backend code) | Celery worker and beat: booking status, notifications, URS sync, telemetry rollups, schedules | [Environment variables](./backend/architecture/environment-variables.md) |
| Router | Sends each user and agent to their workspace's backend. Not needed for a single workspace | [Router](./router/getting-started.md), [deployment](./router/deployment.md), [routing sync](./backend/agent-platform/routing-sync.md) |
| Agent | Runs on lab computers: activity, connected devices, booking check-in, license checks | [Agent](./agent/getting-started.md), [backend contract](./agent/agent-backend-integration.md), [agent platform](/developer/backend/agent-platform/) |
| Telemetry gateway | Reads sensors and power meters and sends their readings to the backend | [Telemetry gateway](./telemetry-gateway/getting-started.md), [backend protocol](./telemetry-gateway/backend-protocol.md) |
| Booking assistant | Chat assistant for bookings and equipment questions. Calls the backend's API as the signed-in user | [Booking assistant](./booking-assistant/getting-started.md), [architecture](./booking-assistant/architecture.md) |

Each part's repository is listed under [Repositories](./repositories.md).

## Workspaces: one backend or several

A **workspace** is one deployed backend with its own database, configuration and containers. The frontend has two modes,
set by `VITE_API_MODE` at build time:

| Mode | Use when | Requests go to |
|---|---|---|
| `direct` (default) | There is one workspace | `/api/...`, proxied to the backend |
| `router` | There are several workspaces | `/t/<prefix>/api/...`, proxied to the Router and on to the right backend |

The Router learns who belongs where by reading each backend's private `/internal/*` API. It stores
routing data only, not business data.

## Main flows

### Sign-in

```mermaid
sequenceDiagram
  participant U as Browser
  participant E as Microsoft Entra ID
  participant R as Router (router mode only)
  participant B as Backend
  U->>E: Sign in
  E-->>U: ID token
  opt Several workspaces
    U->>R: POST /routing/resolve/user
    R-->>U: Backend and path prefix
  end
  U->>B: Exchange the ID token for a Lab Mango session
  B-->>U: Short-lived access token + refresh cookie
  U->>B: GET /api/users/me
  B-->>U: The person's permissions
```

### Access

1. Company **URS groups** decide who is in the lab. A sync copies memberships into Lab Mango.
2. Each group gives a role, and each role gives **permissions** such as `bench_booking.approve`.
3. The backend checks permissions on every request. The frontend uses the same permissions only to hide what a person
   cannot use.

Code checks permissions, never roles. The full list is the [access matrix](./backend/architecture/access-matrix.md).

### A bench booking

1. A person books a bench in the app. The backend checks for overlaps and downtime, and holds bookings longer
   than 4 hours for approval.
2. At the bench, the person enters the booking code. The agent checks it with the backend and checks them in.
3. The agent can extend or end the booking. After sign-out it reports the session, which feeds analytics and the
   leaderboard.

### Live updates

Pages load data over REST and then listen on WebSockets (`/ws/...`) for notifications, monitoring, telemetry,
requisitions and the progress of long tasks.

## External services

| Service | Used for |
|---|---|
| Microsoft Entra ID | Sign-in |
| URS | Lab membership and roles |
| Power Automate | Posting notifications to Microsoft Teams |
| SMTP server | Email |
| MinIO | File storage (optional; the default is local disk) |
| GlitchTip | Error tracking (optional) |
| Exchange-rate feed | Reference currency rates |

## The contract between frontend and backend

The backend generates an OpenAPI document from its code. The frontend generates its typed API client from a copy of
it, so an API change needs a change in both repositories. The rules are in the
[request standard](./backend/api/request-standard.md) and [response standard](./backend/api/response-standard.md).

## Decisions

Decisions that affect one repository are recorded there, for example the backend's
[ADRs](/developer/backend/architecture/decisions/). These ones shape the whole system:

| Decision | Why | Source |
|---|---|---|
| Browser calls go through the frontend's own origin | No CORS setup | [Frontend deployment](./frontend/deployment.md) |
| The Router gets only an opaque identity key and its routing state | Names, emails and other profile data stay in the workspace | [ADR 004](./backend/architecture/decisions/004-agent-routing-sync.md) |
| Permissions are defined in the backend | A role change reaches the app without a frontend change | [Access matrix](./backend/architecture/access-matrix.md) |
| The API contract is generated and checked in CI | The contract cannot drift from the code unnoticed | [ADR 007](./backend/architecture/decisions/007-api-contract-gate.md) |

## Still changing

- **Agent authentication:** agents sign their requests today. Moving to client certificates (mTLS) is agreed in
  principle but not finished. See the [agent API design](./backend/agent-platform/backend-api.md).
- **Telemetry:** the backend, the app and the gateway support it; the
  [design document](./backend/proposals/environment-telemetry.md) still lists the gateway's collector program as pending.
