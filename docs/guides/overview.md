---
sidebar_position: 1.1
title: What is Lab Mango
---

# What is Lab Mango

Lab Mango is a web app for running a shared engineering lab. It keeps one live record of the lab's rooms, stations,
benches and equipment, and connects it to the work around them: booking a bench, lending an instrument, planning a
calibration, buying new parts, reporting a fault.

## What it helps with

| Question | Where Lab Mango answers it |
|---|---|
| Which bench is free, and can I have it tomorrow? | Dashboard, Booking calendar |
| Where is this instrument, does it work, and who has it? | Equipment |
| What is overdue for calibration or inspection? | Maintenance |
| Something is broken. Who is fixing it? | Service Desk |
| What have we ordered, what has arrived, what does it cost? | Requisition management, Receiving management, Finance report |
| Are our benches well used? | Analytics, Leaderboard |

[Features](./features.md) lists everything, with who can use it.

## How the lab is modelled

```mermaid
flowchart TD
  R[Room] --> S[Station] --> B[Bench]
  E[Equipment] -. placed in, at or on .-> R & S & B
  K[Booking] -- reserves --> B
  D[Downtime] -. can close .-> R & S & B
```

- A **room** contains **stations**, and a station holds **benches**. People book benches.
- **Equipment** is placed on a bench, at a station or in a room. It can also be lent to a person.
- **Downtime** passes down: closing a room also blocks bookings on every bench inside it.

## Who uses it

There are three main roles. Each one includes everything the role before it can do.

| Role | Mainly |
|---|---|
| **Lab user** (shown as *Lab Member* in the app) | Books benches, follows the dashboards, asks for help |
| **Lab coordinator** | Runs the lab: approvals, spaces, equipment, maintenance, audits, tickets |
| **Lab admin** | Approves requisitions, imports lab data, configures the Service Desk and 5S audits |

Two extra roles can be added to a coordinator or an admin. Being an admin does **not** include them:

| Extra role | Adds |
|---|---|
| **Lab Finance** | Expenses and the finance report |
| **Lab Storekeeper** | Recording deliveries and loan returns for every requisition that has been sent |

Roles come from your company user groups. See [Roles and access](./lab-admin/roles-and-access.md).

## What it works with

- **Microsoft sign-in:** you use your company account; there is no separate password.
- **Lab computers:** an agent program on a bench computer can check you in with your booking code and report which
  devices are connected.
- **Sensors:** power, temperature and humidity readings appear next to the room, station, bench or equipment that they
  measure.
- **Notifications:** alerts appear under the bell in the app. Your lab can also turn on email and Microsoft Teams.

Lab computers and sensors only report if your lab has set them up.

## Next

- [Getting started](./getting-started.md): sign in and find your way around.
- [Features](./features.md): what the app can do.
- Engineers: [System architecture](../developer/system-architecture.md).
