---
sidebar_position: 7
title: FAQ
---

# Frequently asked questions

## Roles and access

### I can sign in but I see "Access denied (403)".
The page needs a role you do not have. For example, Spaces and Equipment are for Lab Coordinators and Lab Administrators,
and Expenses needs the extra role Lab Finance. [Features](./features.md) shows who can use each page. If you think you
should have access, ask a Lab Administrator to check your group.

### I am a Lab Administrator. Why can I not see Expenses?
Expenses and the finance report need the extra role **Lab Finance**. No main role includes it. A superuser can add it; see
[Extra roles](./lab-administrator/roles-and-access.md#extra-roles).

### I was given Lab Finance or Lab Storekeeper, but nothing changed.
Extra roles count only for Lab Coordinators and Lab Administrators. If you are a Lab Member, you need a higher main role
first.

### I got a role, but Lab Mango still shows the old menu.
Role changes apply on your next request. Reload the page. If the menu is still wrong, sign out and in again.

## Bookings

### Why does my booking say "Pending"?
Bookings longer than **4 hours** need a Lab Coordinator's approval. Bookings of 4 hours or less are approved
straight away. See [Booking a bench](./lab-member/booking-a-bench.md#bookings-longer-than-4-hours).

### I changed the time of my approved booking and it is "Pending" again.
If the booking is longer than 4 hours after a time change, it needs a new decision. If it is 4 hours or less, it keeps
the approval it had.

### Why did my booking expire?
Nobody checked in within 10 minutes of the start, so the bench was released. See
[Check in](./lab-member/booking-a-bench.md#check-in).

### Can I approve my own booking as a Lab Coordinator?
No. Nobody can approve or reject a booking they created or that is for them, Lab Administrators included. Another
Lab Coordinator or Lab Administrator decides.

### The bench I want is not free.
Two active bookings for one bench can never overlap. Pick another time or bench, or set a
[slot alert](./lab-member/my-bookings.md#slot-alerts) to hear when it frees up.

## Help

### Where do I report a broken instrument or bench?
Create a ticket in the [Service Desk](./lab-member/support-tickets.md) and link the resource, so its history shows the incident.
