---
sidebar_position: 6
title: Inventory audit
---

# Inventory audit

Use **Inventory audit** to scan what is on site and check it against the records. An audit only records what you found. It
never changes a resource's status, place or bookings.

## Run an audit session

1. Select **Start audit session** and choose what to cover: a place (building, room, station or bench), a filtered list, or
   single resources. A session can hold up to 5,000 items.
2. Scan each label with a USB scanner or the camera, or search by SKU, serial number or name. The camera needs a secure
   (https) connection.
3. Record **Pass**, **Fail** or **Missing**, with a remark if needed. **Rapid-Pass** passes exact matches by itself;
   **Inspect** lets you review each one.
4. Follow the checklist: **Pending**, **Done**, **Issues** and **Extra** (found here, but not expected here).
5. Complete the session.

To go on with a session later, choose it under **Resume open**.

![An open audit session: progress at the top, the scanner on the left and the checklist on the right](../img/inventory-audit.webp)

:::caution Completing marks the rest as missing
When you complete a session, every item that is still pending is recorded as **Missing**. Cancel the session instead if you
only want to stop: the scans you made are kept.
:::

To check only what was missing or failed, start a follow-up from the finished session.

## Quick scans and working offline

- You can scan single items without a session.
- To work without a network, download the catalog first. Scans wait in a queue and are sent when you are back online. Send
  them before you complete the session.

The **Audit Log** lists every record. You can search it and export it as CSV.
