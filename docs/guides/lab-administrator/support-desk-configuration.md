---
sidebar_position: 4
title: Service Desk setup
---

# Service Desk setup

Lab Administrators decide how the Service Desk works. Lab Coordinators and Lab Administrators work the tickets. Everyone can
create them.

## Where to change it

There is no setup page in the app. These settings are in the backend's **Django admin** site. Your account needs **Staff**
turned on to open it; ask a superuser.

| What | Purpose |
|---|---|
| **Categories** | What a ticket is about. A category can have a person who gets its tickets by default |
| **Priorities** | Order of urgency, with response and resolution targets (SLA) per priority |
| **Statuses** | The steps of a ticket. A status can pause the SLA clock |
| **Request templates** | Forms with their own questions, a checklist, and approvers if a request needs approval |
| **Settings** | Options for the whole desk: whether requesters can set the priority, whether SLA is on, working hours and holidays, attachment limits, and how long people can rate a ticket |

These can be switched off but not deleted, because old tickets use them.

Teams, labels, canned responses, and the rules for which status can follow which have no screen yet. Developers can change
them through the [API](/developer/backend/).

## Priority when a requester does not choose one

If the requester gives no priority, or is not allowed to, Lab Mango works it out from **impact × urgency**. If that
is not possible it uses the default priority. If no priority can be found, ticket creation is refused, so keep at
least one active default priority.
