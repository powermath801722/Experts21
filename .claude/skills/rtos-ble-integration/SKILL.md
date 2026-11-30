---
name: rtos-ble-integration
description: "Design wearable firmware integration: RTOS tasks, AFE FIFO/DMA, event-driven BLE, store-and-forward, technical alarms and signed A/B OTA. Use when architecting or changing firmware structure, radio behaviour or update mechanisms."
metadata:
  id: SK15
  research: "docs 05, 06, 09"
  sources: "S79, S119"
  artefact: "Firmware architecture"
---

# Rtos Ble Integration (SK15)

## Procedure
1. Tasks and priorities: acquisition (DMA from the AFE FIFO, watermark interrupts), DSP, inference, alarm logic, BLE, logging. Run inference at lower priority than acquisition.
2. Memory map. Flash: bootloader (MCUboot ~32–64 kB), **two image slots**, BLE stack, app, models, logs. SRAM: stacks, BLE (~20–50 kB), TF-M if used, ring buffers, arena.
3. Radio: replace raw streaming (250 Hz × 16 bit = 4 kbps, frequent connection events) with **event-driven** messages (alarms, strips, summaries); long connection interval plus peripheral latency; batch and compress strips.
4. Link-loss behaviour: detect → local haptic/audible alert → technical alarm on the dashboard; store-and-forward in flash.
5. OTA: MCUboot signed images (ECDSA-P256/Ed25519), anti-rollback counters, A/B swap with revert on failed self-test.
6. Boot self-test: model hash check plus a golden-input inference.
7. Debug-port lock in production builds.

## Checks
- [ ] Flash/RAM budget closes with margin.
- [ ] Every failure mode (link loss, flash full, low battery, lead-off) has defined behaviour.
- [ ] OTA rejects unsigned or rolled-back images.

## Output
Firmware architecture: task diagram, memory map, BLE protocol, OTA design and technical-alarm table.

## References
`docs/06` §4, §6; `docs/09` §4.
