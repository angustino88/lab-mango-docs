---
sidebar_position: 1.2
title: Features
---

# Features

Everything in the Lab Mango menu, grouped as in the app, with who can use it. You only see the pages that you can open.

**Everyone** means every person with a lab role. **Coordinators** always includes admins. **Lab Finance** and
**Lab Storekeeper** are extra roles; see [What is Lab Mango](./overview.md#who-uses-it).

## Workspace

| Page | What you can do | Who |
|---|---|---|
| **Dashboard** | See every bench live, filter by status, open a bench to see its hardware and book it ([guide](./lab-user/dashboards.md)) | Everyone |
| **3D dashboard** | See the same benches on a 3D floor plan, room by room ([guide](./lab-user/dashboards.md#3d-dashboard)) | Everyone |
| **Leaderboard** | Compare usage by person and by lab, and find quiet hours in the weekly heatmap ([guide](./lab-user/dashboards.md#leaderboard)) | Everyone |

## Reservations

| Page | What you can do | Who |
|---|---|---|
| **Booking calendar** | Book a bench, and see bookings and downtime by day, week or month ([guide](./lab-user/booking-a-bench.md)) | Everyone |
| **My bookings** | Change or cancel bookings, find your booking code, set slot alerts for a busy bench ([guide](./lab-user/my-bookings.md)) | Everyone |
| | Approve or reject bookings longer than 4 hours, and manage anyone's booking ([guide](./lab-coordinator/approving-bookings.md)) | Coordinators |
| **Key management** | Reserve a physical key from a key locker, separately from bench bookings | Coordinators |

## Lab inventory

| Page | What you can do | Who |
|---|---|---|
| **Spaces** | Manage rooms, stations and benches, map equipment to benches, and choose their 3D models ([guide](./lab-coordinator/spaces.md)) | Coordinators |
| **Equipment** | Manage 12 equipment categories: placement, condition, lifecycle, loans and reservations ([guide](./lab-coordinator/equipment.md)) | Coordinators |
| **Licenses** | Track software licenses, assignments and expiry dates ([guide](./lab-coordinator/equipment.md#licenses)) | Coordinators |
| **Inventory audit** | Record audit results for equipment, spaces and licenses | Coordinators |
| **5S audit** | Run 5S audits of rooms, stations and benches, with photos, scores and follow-up fixes | Coordinators |
| | Manage 5S checklists and schedules | Admins |

## Operations

| Page | What you can do | Who |
|---|---|---|
| **Telemetry** | Set up sensors and gateways, and the thresholds that raise alerts | Coordinators |
| | Approve a device profile after its bench test | Admins |
| **Maintenance** | Record calibrations, inspections, maintenance and safety tests, and see what is overdue or due soon | Coordinators |
| **Analytics** | See how benches and equipment are used over time ([guide](./lab-coordinator/insights.md#analytics)) | Coordinators |
| **Monitoring** | See what lab computers report: connected, missing and unknown devices ([guide](./lab-coordinator/insights.md#monitoring)) | Coordinators |

## Procurement and finance

| Page | What you can do | Who |
|---|---|---|
| **Requisition management** | Raise a requisition, share it, and follow it from draft to delivery ([guide](./lab-coordinator/finance.md#requisition-management)) | Coordinators |
| | Approve or reject requisitions when asked, except your own | Admins |
| **Receiving management** | Record deliveries and loan returns for your own and shared requisitions ([guide](./lab-coordinator/finance.md#receiving-management)) | Coordinators |
| | Do the same for every requisition that has been sent | Lab Storekeeper |
| **Expenses** | Record lab costs, including recurring ones ([guide](./lab-coordinator/finance.md#expenses)) | Lab Finance |
| **Finance report** | See cash flow, commitments and spending by period ([guide](./lab-coordinator/finance.md#finance-report)) | Lab Finance |

## Support

| Page | What you can do | Who |
|---|---|---|
| **Get started** | Take short guided tours of the app that match your role | Everyone |
| **Service Desk** | Report a fault or ask for something, and follow your tickets ([guide](./lab-user/support-tickets.md)) | Everyone |
| | Handle all tickets, log support time and see reports ([guide](./lab-coordinator/support-desk.md)) | Coordinators |
| | Configure how tickets work, outside the app ([guide](./lab-admin/support-desk-configuration.md)) | Admins |

## Across the app

- **Import from Excel:** admins can load rooms, stations, benches, equipment and licenses from the lab data
  workbook ([guide](./lab-admin/index.md#import-lab-data-from-excel)).
- **Notifications:** the bell shows reminders and alerts. Your lab chooses whether to send email and Microsoft Teams
  messages too.
- **Search:** press **Ctrl K** (**⌘K** on a Mac) to jump to a page by name.

:::note For maintainers
The menu comes from
[`navigation.ts`](https://github.com/angustino88/beauty/blob/main/src/components/layout/navigation.ts) in the frontend.
Who can do what comes from the [access matrix](../developer/backend/architecture/access-matrix.md). When either changes,
update this page.
:::
