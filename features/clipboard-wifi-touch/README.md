# Clipboard, Wi-Fi, and touch

## In plain terms

The app contains code that can read your clipboard, identify the Wi-Fi
network you are on (including the router's hardware ID), and record
where and when you last touched the screen.

## The code

`ClipboardManager` and related classes; `WifiInfo.getBSSID` /
`getMacAddress` / `getIpAddress` plus reflection strings for network
name and router ID; `last_touch_x/y` and
`timeout_in_seconds_when_no_touch` for touch timing, plus a step
counter.

## What it means for you

Presence of code is not proof of misuse. Clipboard access has
legitimate uses, like pasting a link. Wi-Fi identity can help detect
fraud or approximate location. Touch timing feeds the drowsy and idle
detection. What we could not determine from the shipped app is exactly
when each of these fires, for whom, and where the data goes. Those
triggers are gated and partly server-controlled. Anyone claiming
certainty either way from the app alone is overstating.

## Proof

Identifiers and locations: `snippets/producer-chain.md`,
`reports/telemetry-lane/REPORT-TELEMETRY.md`.
