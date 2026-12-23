---
id: 28
title: An order is sometimes ignored
status: resolved
symptom: About one order in fifteen, of any kind, moves nobody although the pointer shows it was given
state_items: S007,S009,S031
tags: input,orders,shuttle
created: 2026-12-23
updated: 2026-12-23
---

## Root cause

A queued guest call was put in wherever the game happened to be. Most of a frame goes to finding paths, so the call often
cut into that, and the interrupted work then wrote over the new order. Every call itself ran and returned.

## Resolution

A queued call waits until the game waits for the screen, between two frames (`EECallShuttle::MayInterrupt`). Films and
loading never wait there, so after three frames it goes anywhere, as before. In M1, 78 orders in a row (Move, W routes,
Shift routes) were followed; before, 2 of 36 were lost.
