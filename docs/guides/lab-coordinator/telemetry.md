---
sidebar_position: 8
title: Telemetry
---

# Telemetry

**Telemetry** sets up the sensors that measure power, temperature, humidity and more. The readings appear next to the room,
station, bench or equipment that they describe.

| Page | Use it to |
|---|---|
| **Sensors & gateways** | Register the gateway PCs, and add devices and their sensors |
| **Device profiles** | Describe how to read a sensor model |
| **Thresholds** | Decide when a reading becomes a warning or critical |

![Sensors and gateways: one gateway and its devices, where they are installed and their health](../img/telemetry.webp)

## Add a device

1. Register the gateway PC of the room, if it has none yet.
2. Select **Add device**. Go through its details, its location and network, and its sensors. Devices found on the network but not
   claimed yet show as **Awaiting setup**.
3. Link each measurement to what it describes, for example a bench.

A sensor can only use an **approved** device profile.

## Device profiles

If there is no profile for your sensor model, create one. It is saved as a **draft**. Do a bench test, comparing the readings
with the meter, then ask a Lab Administrator to approve it. To change an approved profile, save a new version.

## Thresholds

A threshold says when a measurement turns to warning or critical. The most specific one wins: the item's own, then its
station's, its room's, and last the default. If you remove the default, that measurement no longer warns anywhere without
its own threshold.

![The Thresholds page with warning and critical limits for humidity, power and temperature](../img/thresholds.webp)
