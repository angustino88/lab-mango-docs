---
sidebar_position: 1.3
title: Roles at a glance
---

# Roles at a glance

Lab Mango has three **main roles** and two **extra roles**.

- **Main roles build on each other.** A Lab Coordinator can do everything a Lab Member can, and a Lab Administrator
  everything a Lab Coordinator can.
- **Extra roles add one duty each.** They count only for a Lab Coordinator or a Lab Administrator. A Lab Member who is
  given one gets nothing from it.
- **No main role includes an extra role.** A Lab Administrator cannot open Expenses without Lab Finance.

You may see the term **lab operator** in the app, for example when planning downtime. It means a Lab Coordinator or a
Lab Administrator.

## What each main role can do

| | Lab Member | Lab Coordinator | Lab Administrator |
|---|:---:|:---:|:---:|
| **Workspace** | | | |
| See the dashboards and the leaderboard | ✓ | ✓ | ✓ |
| See your own assessment | ✓ | ✓ | ✓ |
| See the assessment of any person or bench | | ✓ | ✓ |
| **Reservations** | | | |
| Book benches, change and cancel your own bookings | ✓ | ✓ | ✓ |
| See, change and cancel everyone's bookings | | ✓ | ✓ |
| Approve or reject bookings, except your own | | ✓ | ✓ |
| Book during downtime that is open to lab operators | | ✓ | ✓ |
| Reserve keys and run the key lockers | | ✓ | ✓ |
| **Lab inventory** | | | |
| Manage rooms, stations, benches, equipment, licenses and downtime | | ✓ | ✓ |
| Run inventory audits | | ✓ | ✓ |
| Run 5S audits of any place | | ✓ | ✓ |
| Manage 5S checklists and schedules, cancel any 5S audit | | | ✓ |
| Import and export lab data with Excel | | | ✓ |
| Add lab projects and the bench, location and license catalogs * | | ✓ | ✓ |
| Add equipment catalogs, such as types and manufacturers * | | | ✓ |
| **Operations** | | | |
| Use telemetry, maintenance, analytics and monitoring | | ✓ | ✓ |
| Approve telemetry device profiles | | | ✓ |
| Enrol, revoke and decommission agents on lab computers | | ✓ | ✓ |
| Choose where and how often license checks run | | ✓ | ✓ |
| Create or delete license checks, change what they run | | | ✓ |
| **Procurement** | | | |
| Raise requisitions, share them, receive your own and those you edit | | ✓ | ✓ |
| Approve or reject requisitions, except those you own or edit | | | ✓ |
| Read every requisition | | | ✓ |
| **Support** | | | |
| Create tickets and follow your own | ✓ | ✓ | ✓ |
| Handle everyone's tickets, see work logs and reports | | ✓ | ✓ |
| Set up the Service Desk | | | ✓ |

\* The app has no page for adding these yet. The lab data workbook, which a Lab Administrator can
[import](./lab-administrator/index.md#import-lab-data-from-excel), adds some of them. For the rest, such as lab projects and
license products, ask a superuser, who can add them in Django admin.

## What the extra roles add

| Extra role | Adds |
|---|---|
| **Lab Storekeeper** | See every requisition once it has been sent. Record its deliveries, delivery documents and loan returns |
| **Lab Finance** | See and record expenses and payments. Read the finance report |

## If you own a place or a task

Two rights come from ownership, not from your role:

- The **owner of a room, station or bench** can run 5S audits of it and read its audits, even as a Lab Member.
- Anyone can be given a **5S fix** to do. See [5S audits and fixes](./lab-member/five-s.md).

## Superusers

A **superuser** is a technical account right, not a lab role. Superusers can do everything, and they decide which role
each user group gives. See [Roles and access](./lab-administrator/roles-and-access.md).

:::note For maintainers
This page restates the generated [access matrix](../developer/backend/architecture/access-matrix.md) in plain words.
When the matrix changes, update this page.
:::
