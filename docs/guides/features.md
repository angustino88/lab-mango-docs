---
sidebar_position: 1.2
title: Features
---

# Features

Everything in the Lab Mango menu, grouped as in the app, with who can use it. You only see the pages that you can open.

**Everyone** means every person with a lab role. **Lab Coordinator** always includes Lab Administrators. **Lab Storekeeper**
and **Lab Finance** are extra roles. See [Roles at a glance](./roles.md).

## Workspace

| Page | What you can do | Who |
|---|---|---|
| **Dashboard** | See every bench live, filter by status, open a bench to see its hardware and book it ([guide](./lab-member/dashboards.md)) | Everyone |
| **3D dashboard** | See the same benches on a 3D floor plan, room by room ([guide](./lab-member/dashboards.md#3d-dashboard)) | Everyone |
| **Leaderboard** | Compare usage by person and by bench, and see your own assessment ([guide](./lab-member/dashboards.md#leaderboard)) | Everyone |
| | See the assessment of any person or bench | Lab Coordinator |

## Reservations

| Page | What you can do | Who |
|---|---|---|
| **Booking calendar** | Book a bench once or every week, and see bookings and downtime ([guide](./lab-member/booking-a-bench.md)) | Everyone |
| **My bookings** | Change or cancel bookings, find your booking code, set slot alerts, add your bookings to Outlook ([guide](./lab-member/my-bookings.md)) | Everyone |
| | Approve or reject bookings longer than 4 hours, and manage anyone's booking ([guide](./lab-coordinator/approving-bookings.md)) | Lab Coordinator |
| **Key management** | Reserve physical keys, record who collects and returns them ([guide](./lab-coordinator/keys.md)) | Lab Coordinator |

## Lab inventory

| Page | What you can do | Who |
|---|---|---|
| **Spaces** | Manage rooms, stations and benches, map equipment to benches, plan downtime, choose 3D models ([guide](./lab-coordinator/spaces.md)) | Lab Coordinator |
| **Equipment** | Manage 12 equipment categories: placement, condition, lifecycle, loans and reservations ([guide](./lab-coordinator/equipment.md)) | Lab Coordinator |
| **Licenses** | Track software licenses, assignments and expiry dates, and what lab computers report ([guide](./lab-coordinator/equipment.md#licenses)) | Lab Coordinator |
| | Create license checks and change what they run | Lab Administrator |
| **Inventory audit** | Scan what is on site and check it against the records ([guide](./lab-coordinator/inventory-audit.md)) | Lab Coordinator |
| **5S audit** | Audit rooms, stations and benches, with photos, scores and follow-up fixes ([guide](./lab-coordinator/five-s-audits.md)) | Lab Coordinator |
| | Audit a place you own, or do a fix that is yours ([guide](./lab-member/five-s.md)) | Everyone |
| | Manage 5S checklists and schedules ([guide](./lab-administrator/five-s-setup.md)) | Lab Administrator |

## Operations

| Page | What you can do | Who |
|---|---|---|
| **Telemetry** | Set up sensors and gateways, and the thresholds that raise alerts ([guide](./lab-coordinator/telemetry.md)) | Lab Coordinator |
| | Approve a device profile after its bench test ([guide](./lab-administrator/index.md#approve-telemetry-device-profiles)) | Lab Administrator |
| **Maintenance** | Record calibrations, inspections, maintenance and safety tests, and see what is overdue or due soon ([guide](./lab-coordinator/maintenance.md)) | Lab Coordinator |
| **Analytics** | See how benches and equipment are used over time ([guide](./lab-coordinator/insights.md#analytics)) | Lab Coordinator |
| **Monitoring** | See what lab computers report: connected, missing and unknown devices ([guide](./lab-coordinator/insights.md#monitoring)) | Lab Coordinator |

## Procurement and finance

| Page | What you can do | Who |
|---|---|---|
| **Requisition management** | Raise a requisition, share it, and follow it from draft to delivery ([guide](./lab-coordinator/procurement.md)) | Lab Coordinator |
| | Approve or reject requisitions when asked, and read all of them ([guide](./lab-administrator/index.md#approve-requisitions)) | Lab Administrator |
| **Receiving management** | Record deliveries and loan returns for your own requisitions and those you edit ([guide](./lab-coordinator/procurement.md#receive-goods)) | Lab Coordinator |
| | Do the same for every requisition that has been sent ([guide](./extra-roles/lab-storekeeper.md)) | Lab Storekeeper |
| **Expenses** | Record lab costs and their payments, including recurring ones ([guide](./extra-roles/lab-finance.md#expenses)) | Lab Finance |
| **Finance report** | See cash flow, commitments and spending by period ([guide](./extra-roles/lab-finance.md#finance-report)) | Lab Finance |

## Support

| Page | What you can do | Who |
|---|---|---|
| **Get started** | Take short guided tours of the app that match your role | Everyone |
| **Service Desk** | Report a fault or ask for something, and follow your tickets ([guide](./lab-member/support-tickets.md)) | Everyone |
| | Handle all tickets, see work logs and reports ([guide](./lab-coordinator/support-desk.md)) | Lab Coordinator |
| | Set up how tickets work, outside the app ([guide](./lab-administrator/support-desk-configuration.md)) | Lab Administrator |

## Across the app

- **Import from Excel:** Lab Administrators can load rooms, stations, benches, equipment and licenses from the lab data
  workbook ([guide](./lab-administrator/index.md#import-lab-data-from-excel)).
- **Notifications:** the bell shows reminders and alerts. Your lab chooses whether to send email and Microsoft Teams
  messages too.
- **Search:** press **Ctrl K** (**⌘K** on a Mac) to jump to a page by name.

:::note For maintainers
The menu comes from
[`navigation.ts`](https://github.com/angustino88/beauty/blob/main/src/components/layout/navigation.ts) in the frontend.
Who can do what comes from the [access matrix](../developer/backend/architecture/access-matrix.md). When either changes,
update this page and [Roles at a glance](./roles.md).
:::
