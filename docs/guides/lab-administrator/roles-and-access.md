---
sidebar_position: 2
title: Roles and access
---

# Roles and access

This page explains where roles come from and how to change them. For what each role can do, see
[Roles at a glance](../roles.md).

## How a person gets a role

1. People are members of company **URS groups** (User Rights Service). URS is the source of truth.
2. In Lab Mango, each URS group is linked to one role, or to no role:

   | Role | Value in Django admin | Kind |
   |---|---|---|
   | Lab Administrator | `admin` | Main |
   | Lab Coordinator | `coord` | Main |
   | Lab Member | `member` | Main |
   | Lab Storekeeper | `storekeeper` | Extra |
   | Lab Finance | `finance` | Extra |

3. A scheduled sync copies URS membership into Lab Mango. New members get an account automatically. Members who
   are in no group any more are deactivated.
4. A person has the roles of all their groups. Main roles include the lower ones: **Lab Administrator > Lab Coordinator >
   Lab Member**. Superusers can do everything.

Lab Mango denies by default: a person with no mapped group has no role and cannot change anything. Roles are read
on every request, so a change applies on the person's next request, with no new sign-in needed.

## Extra roles

**Lab Storekeeper** and **Lab Finance** each add one duty. No main role includes them, not even Lab Administrator. See
[Extra roles](../extra-roles/index.md) for what they do.

A person gets an extra role in one of two ways:

- **From a URS group** that is linked to the extra role.
- **From a superuser**, for one person: open the person under **Users** in Django admin and add it under
  **Extra Labs roles**. The URS sync never changes roles added this way.

:::warning An extra role needs a main role
It counts only while the person is also a Lab Coordinator or a Lab Administrator. If they lose that role, the extra role
stops working. It has no effect for a Lab Member.
:::

## Give someone access

Ask the person's manager or the URS group owner to add them to the right URS group. After the next sync, the person
has the role. A superuser can run the sync straight away (see below).

## See who has which role

The app has no page for this yet. A superuser can see it in Django admin: the **Users** list shows each person's roles and can
be filtered by **Labs role**. As a Lab Administrator you may read the user groups and their members, but today only through
the [API](/developer/backend/architecture/access-matrix/), so ask a superuser.

## Change a role (superusers)

Role mappings are changed in the backend's **Django admin** site, under **People and access**. Only superusers can
add, change or delete URS groups; other staff can only view them.

1. Open **URS groups**.
2. Add a group (URS id, name, **Labs role**, **active**) or change an existing one.
3. Save. For an active group, Lab Mango creates its Django group if needed and queues a sync of that group right away.
4. To re-sync later, select groups and run the action **Sync selected URS groups**, then refresh the list to see
   the result.

The URS group list shows each group's role, members and the last sync (time, status and message). The **users**
list shows each person's Labs roles, the URS groups that grant them, last sign-in and whether a Microsoft account
is linked. If a person's extra role does not count, their own page says **Not in effect**.

:::info Every change is audited
Changes to URS groups, user privileges and group permissions, and every membership or activity change made by the
sync, are written to an append-only **role audit log** that nobody can edit or delete. Superusers can read it in
Django admin under **Role audit events**.
:::

## Sync results

| Last sync status | Meaning | What to do |
|---|---|---|
| **applied** | Membership was updated from URS | Nothing |
| **failed** | URS could not be reached or answered wrongly. Membership was **not** changed | Check the message, then sync again |
| **blocked** | The optional safety check stopped a large removal. Nothing was changed | Confirm the removal is intended, then a superuser runs **Sync selected URS groups and apply blocked removals** |

## Troubleshooting access

| Symptom | Likely cause |
|---|---|
| Can sign in but cannot book | The person is in no group with a Labs role. Check the user's Labs roles in Django admin |
| A Lab Coordinator sees **Access denied (403)** on Spaces | Their group is mapped to `member`, or the group is inactive |
| A new team member has no account yet | They were added to URS after the last sync. Run a sync for that group |
| A Lab Administrator or Lab Coordinator does not see **Expenses** or **Finance report** | They do not have the extra role Lab Finance. See [Extra roles](#extra-roles) |
| Someone was given Lab Finance or Lab Storekeeper, but nothing changed | They are a Lab Member. They need Lab Coordinator or Lab Administrator first |
| A Lab Storekeeper cannot see a requisition | It is still a draft. Storekeepers see it once it is sent |
| Someone left but still has access | Their URS group still lists them, or the last sync of that group failed |
