---
sidebar_position: 4
title: Spaces
---

# Spaces: rooms, stations and benches

The lab is modelled in three levels: a **room** contains **stations**, and a station holds **benches**. Equipment
is placed on a bench, at a station, in a room, or at an untracked place described by a note.

| Page | Use it to |
|---|---|
| **Mapping** | See which equipment is on which bench, station and room, as a **Table** or a **Diagram**, and change it |
| **Rooms** | Create and edit rooms: identity, capacity and layout |
| **Stations** | Create and edit stations and the room each belongs to |
| **Benches** | Create and edit benches, their station, configuration and connected equipment |
| **3D models** | Choose the models that the 3D dashboard shows |

![The Mapping page in table view, with the station, room, equipment and licenses of each bench](../img/mapping.webp)

## Plan downtime

Downtime closes a room, station, bench or equipment unit for a time. It passes down: downtime on a room also blocks
bookings on every bench inside it.

![The Bench summary panel with its status and the tabs Overview, Downtime, Service history, 5S, Tickets and Telemetry](../img/bench-summary.webp)

1. Open the room, station or bench, go to **Downtime** and select **Schedule downtime**.
2. Choose the condition: planned maintenance, or out of service because something failed.
3. Choose a reason, a start and an end. Leave the end empty if you do not know it yet; the downtime then lasts until you
   end it.
4. Under **Who can still book?**, decide whether lab operators can keep booking the benches.
5. If bookings overlap, Lab Mango lists them. Select **Cancel bookings & schedule**, or choose another period.

![The Schedule downtime form with condition, reason, who can still book, start and end](../img/downtime.webp)

End the downtime when the work is done. The resource is then operational again.

## Import from Excel

Only **Lab Administrators** can import or export the lab data workbook, and only they see the button. Ask one if you have
many records to add. See [Import lab data from Excel](../lab-administrator/index.md#import-lab-data-from-excel).

## Tips

- Keep names and SKUs consistent; they appear in bookings, dashboards and reports.
- Moving a bench to another station changes where its bookings show on the 3D dashboard.
