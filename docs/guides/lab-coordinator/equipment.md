---
sidebar_position: 5
title: Equipment and licenses
---

# Equipment and licenses

The **Equipment** menu has one page per category: Computing, Display, Debugging, Networking, Power, Accessories,
Samples, Furniture, Instruments, Laboratory, Mechanical and Other. **Licenses** is its own entry below it.

![The Instruments page: counts by status, and a table with the status and calibration of each unit](../img/equipment.webp)

## How an equipment status is worked out

Lab Mango keeps four separate facts about each unit and shows one status label computed from them:

| Fact | Question | Values |
|---|---|---|
| Lifecycle | Does the lab still have it? | Planned, In service, Transferred out, Retired, Lost |
| Condition | Does it work? | Operational, In maintenance, Out of service |
| Placement | Where is it? | A bench, a station, a room, a location note, or unknown |
| Loan | Who holds it, until when? | An open loan with a borrower and a due date, or none |

Examples:

| Situation | Status shown |
|---|---|
| In service and mounted on a bench | **In use** |
| In service, in a room or in storage | **Available** |
| On a bench but broken | **Broken** |
| Ordered, not delivered | **On order** |
| Handed to someone until Friday | **Borrowed** |
| Given to a partner lab | **Transferred** |

**In service** means the lab owns the unit and it is part of the active inventory. It does **not** mean "on a bench".

![Equipment details of a borrowed multimeter: borrower, due date, lifecycle, condition, placement and loan](../img/equipment-details.webp)

## Common tasks

- **Place equipment:** use **Change placement** or **Assign to bench**. Removing a unit from a bench makes it
  **Available**, and its location is unknown until you place it again.
- **Report maintenance or a fault:** use **Change status** to set the condition. This opens a downtime window that
  starts now; ending it returns the unit to operational. Planned downtime shows on the booking calendar.
- **Lend equipment:** hand it over to a borrower with a due date. The borrower can be someone without a Lab Mango account.
  Record the return and its condition when it comes back, or extend the loan. Only equipment that is available and not on
  a bench can be lent.
- **Reserve equipment:** keep it for a borrower for a later period, then hand it over from the reservation.
- **Retire, transfer or mark as lost:** change the lifecycle. Only valid lifecycle moves are allowed.

Every change is recorded in the unit's history with who changed what and when.

Lab Members cannot see equipment records. You record placements, loans and returns for them.

## Agents on lab computers

A lab computer reports its devices through the Lab Mango agent. To set one up, open the computer in **Computing** and open its
agent window:

1. Install the agent on the computer.
2. Generate the enroll command and run it on that computer. The command works once and expires.
3. Check that the agent shows as connected.

**Revoke** an agent if the computer or its key may be compromised. **Decommission** it when the computer leaves service.

## Licenses

**Licenses** has three tabs:

- **Inventory:** the software licenses, their assignments to equipment or people, and when they expire.
- **License checks:** checks that the agents run on lab computers to find licenses. You can turn a check on or off, and
  choose the computers it runs on and how often. Creating a check, deleting one, or changing what it runs needs a
  Lab Administrator.
- **Found on lab hardware:** what the checks found, and what needs attention, such as a license that is not in the inventory.

![The Licenses page with its three tabs and the license inventory](../img/licenses.webp)

To load many licenses at once, ask a Lab Administrator to
[import them from Excel](../lab-administrator/index.md#import-lab-data-from-excel).
