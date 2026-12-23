---
sidebar_position: 1
sidebar_label: Overview
title: Lab Administrator guide
---

# Lab Administrator guide

A Lab Administrator owns the lab system. You can do everything in the
[Lab Coordinator guide](../lab-coordinator/index.md), plus:

| Area | Where | Guide |
|---|---|---|
| Approve or reject requisitions, and read all of them | Requisition management | [Approve requisitions](#approve-requisitions) |
| Import and export lab data | Spaces, Equipment and Licenses pages | [Import from Excel](#import-lab-data-from-excel) |
| Approve telemetry device profiles | Telemetry → Device profiles | [Approve profiles](#approve-telemetry-device-profiles) |
| Create license checks and change what they run | Licenses → License checks | [License checks](#license-checks) |
| Manage 5S checklists and schedules, cancel any 5S audit | 5S audit | [5S checklists and schedules](./five-s-setup.md) |
| Set up the Service Desk | Django admin | [Service Desk setup](./support-desk-configuration.md) |
| Understand who has which role | | [Roles and access](./roles-and-access.md) |

**Not included:** Expenses and the finance report need [Lab Finance](../extra-roles/lab-finance.md). Receiving deliveries for
every requisition needs [Lab Storekeeper](../extra-roles/lab-storekeeper.md).

## Approve requisitions

You are notified when someone asks you to approve a requisition. Open it, check it, then approve it or reject it with a
reason. You can only decide when:

- you are one of the approvers that the person chose;
- you neither own nor edit the requisition.

You can read every requisition, drafts included, but not change one unless it is shared with you. If the owner of a
requisition has left, you can hand it over to someone else.

![A requisition that awaits approval, with the Approve and Reject buttons](../img/approve-requisition.webp)

## Import lab data from Excel

One workbook holds reference data, spaces, equipment and licenses. The **Excel import / export** button is on the
Mapping, Rooms, Stations, Benches, equipment and Licenses pages, and opens the same workbook everywhere.

1. To add records, download the **Blank template**. To change records, download the **Current data**.
2. Fill in the workbook (.xlsx, at most 10 MB and 5,000 rows per sheet).
3. Choose **Create new records** or **Update existing records**, then upload the file.
4. Read the check. It lists every problem and saves nothing yet.
5. Import. Lab Mango saves every row, or nothing if any row has an error.

![The Excel import and export window: blank template, current data, create or update, and the upload area](../img/excel-import.webp)

## Approve telemetry device profiles

A device profile says how to read a sensor model. Sensors cannot use it until you approve it.

1. Open **Telemetry → Device profiles** and open the draft.
2. Read the **bench test notes**. They must show that every register and scale was compared with a real reading.
3. Select **Approve**.

![A draft device profile with its bench test notes, register map and the Approve button](../img/device-profile.webp)

A wrong profile gives wrong readings, so do not approve one without a bench test. To change an approved profile, someone
saves a new version, which needs approval again.

## License checks

Agents on lab computers run license checks to find software licenses. Lab Coordinators choose where and how often a check
runs. Only you can create or delete a check, or change what it runs on the computers. Start from a **preset** where there
is one.

## Lab Administrator and superuser are different

| | Lab Administrator | Superuser |
|---|---|---|
| Is | A lab role | A technical right on the account |
| Comes from | A URS group mapped to `admin` | Set on the account by another superuser |
| Uses | The Lab Mango app | The app and all of the backend's Django admin site |
| Expenses, finance report | Only with Lab Finance | Yes |
| Can change who gets which role | No | Yes |

To open the Django admin site at all, an account also needs **Staff** turned on. A superuser does that. You need it to
set up the Service Desk.
