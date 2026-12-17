---
title: The Sensors I Actually Run in My House
description: The exact sensors I run in my own home — motion, leak, door, and temperature — all feeding one Home Assistant dashboard. Tested picks, Amazon USA links.
date: 2026-12-17
hero_hue: 190
---

This is the sensor list from my house. Every one of them feeds Home Assistant, and every one of them earned its spot by doing a job. Nothing here is here because it was new or because a vendor sent it over.

## Leak detection: YoLink starter kit

Water belongs where you never want it. The YoLink kit puts a leak sensor under each sink — kitchen, basement, both bathrooms — and the hub reports to Home Assistant over LoRa. LoRa is the reason I picked this brand over WiFi sensors: the signal goes through walls and across the yard, and the sensors run for years on a coin cell instead of weeks on a charge.

{{product:yolink-leak-kit}}

## Motion with a light sensor: SONOFF SenseGuard

The SenseGuard SNZB-03PR2 reports two things: motion and ambient light. That second sensor is what makes the difference. A light level lets Home Assistant decide whether a room needs light at all, so a motion-triggered light only fires when it is actually dark. Battery powered, no wiring, sticks anywhere.

{{product:sonoff-senseguard}}

## Garage door: a tilt sensor, not a contact

Garage door detection gets one rule in this house: a tilt sensor strapped to the opener rail, never a magnetic contact on the door. The THIRDREALITY tilt sensor tells Home Assistant whether the door is open, and it does not care that the door is a big moving slab of metal that a contact sensor hates.

{{product:thirdreality-tilt}}

## Doors and windows: XFox Tuya contacts

The XFox contacts cover the doors and windows that matter — the ones that trigger a notification or a light, not every pane of glass in the house. They are Tuya-compatible, battery powered, and they show up in Home Assistant without drama. Two per pack.

{{product:xfox-door-window}}

## Temperature and humidity: three flavors, each with a job

The GoveeLife H5104s are Bluetooth monitors I use for rooms — greenhouse, living space — where I want a local readout and no cloud dependency. The WiFi Tuya four-pack covers rooms where I want the reading to reach Home Assistant without a bridge. The YoLink freezer kit does the cold end: three probes, one hub, freezers and fridges on a LoRa network that reaches the garage or the outbuilding.

{{product:goveeh5104-2pack}}

{{product:tuya-hygro-4pack}}

{{product:yolink-temp-3pack}}

That is the whole list. Sensors are cheap insurance — the failure mode of a missing one is a flooded basement or a frozen pipe, and the failure mode of a bad one is a dead coin cell you replace once a year.