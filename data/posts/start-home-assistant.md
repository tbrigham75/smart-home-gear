---
title: The Home Assistant Starter Kit I Recommend
description: Three pieces of hardware to start Home Assistant — the Green hub and the radios that make your devices talk. Tested picks with Amazon USA links.
date: 2026-12-17
hero_hue: 245
---

Home Assistant is software, but a working smart home needs hardware to sense and switch. This is the smallest kit that gets you there: one hub, one radio to start, and the pieces I keep on hand for what comes after.

## The hub: Home Assistant Green

The Green runs Home Assistant OS out of the box. Plug it in, connect it to the network, and the setup wizard does the rest — no server to buy, no Docker to configure, no command line. For a first home automation box, that is the whole pitch.

{{product:ha-green}}

## The radio: why you need one at all

Zigbee devices — motion sensors, door contacts, the switches that replace your wall dumbness — do not talk to the hub over WiFi. They need a Zigbee radio in a USB port. The Green has no built-in Zigbee, so a radio is not optional; it is the thing that makes half your gear exist.

Two radios do the same job, and I keep both because a dead radio means dead sensors:

{{product:ha-connect-zbt-1}}

{{product:sonoff-zbdongle-e}}

The ZBT-1 is the official Home Assistant radio. The ZBDongle-E is the third-party option that does the same job and often costs less. Either one pairs your Zigbee devices into Home Assistant through ZHA or Zigbee2MQTT.

## The Thread question: SONOFF Dongle-LMG21

If you are heading toward Matter devices, the Dongle-LMG21 adds Zigbee 3.0 and Thread in one stick. Thread is the network Matter devices ride on, and a Thread radio turns your Home Assistant box into a border router for them. Buy it when Matter enters the house, not before.

{{product:sonoff-dongle-lmg21}}

## The network piece: BrosTrend AXE3000

If you run Home Assistant in a virtual machine or a Docker host on Linux, the host needs a WiFi adapter the kernel actually supports. The BrosTrend AXE3000 is a WiFi 6E tri-band USB adapter that works on Linux kernel 5.18 and newer. It is the piece people forget until the VM has no network.

{{product:brostrend-axe3000}}

That is the kit: hub, radio, and the two pieces you add when the house grows. Everything else — sensors, plugs, lights — hangs off this foundation, and the foundation is the part worth buying once and correctly.