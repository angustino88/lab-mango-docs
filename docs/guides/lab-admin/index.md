---
sidebar_position: 1
sidebar_label: Overview
title: Lab admin guide
---

# Lab admin guide

A lab admin has every [coordinator](../lab-coordinator/index.md) right, plus:

- **Who has which role:** see the user groups and their members, and keep role assignments right.
  See [Roles and access](./roles-and-access.md).
- **Service Desk configuration:** categories, priorities, statuses, teams, labels, workflow transitions,
  canned responses and desk settings. See [Service Desk configuration](./support-desk-configuration.md).
- **Service Desk admin:** admins are support admins, not only agents.
- **Requisitions:** approve or reject the ones you are asked to approve, and read all of them.
- **Lab data:** [import and export it with Excel](#import-lab-data-from-excel).

Expenses and the finance report are **not** included. They need the extra role Lab Finance; see
[Extra roles](./roles-and-access.md#extra-roles).

## Import lab data from Excel

One workbook holds reference data, spaces, equipment and licenses. The **Excel import / export** button is on the
Mapping, Rooms, Stations, Benches, equipment and Licenses pages, and opens the same workbook everywhere.

1. To add records, download the **Blank template**. To change records, download the **Current data**.
2. Fill in the workbook (.xlsx, at most 10 MB and 5,000 rows per sheet).
3. Choose **Create new records** or **Update existing records**, then upload the file.
4. Read the check. It lists every problem and saves nothing yet.
5. Import. Lab Mango saves every row, or nothing if any row has an error.

## Lab admin and superuser are different

| | Lab admin (Labs role `admin`) | Superuser (Django) |
|---|---|---|
| Comes from | Membership of a URS group mapped to `admin` | Set on the user account by another superuser |
| Uses | The Lab Mango app | The Lab Mango app and the backend's Django admin site |
| Can change role mappings | No | Yes |

Changing which URS group grants which role is a **superuser** task in Django admin. A lab admin who needs a role
changed asks a superuser. The steps are in [Roles and access](./roles-and-access.md#change-a-role-superusers).
