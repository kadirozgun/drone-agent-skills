---
name: flight-test-readiness
description: UAV flight-test readiness review for embedded software and autonomy changes. Use before PX4, ModalAI, companion-computer, estimator, controller, MAVLink, offboard, perception, or parameter changes go to bench, tether, hover, or field flight tests.
---

# Flight Test Readiness

Use this skill before moving embedded UAV software from code or bench validation into any physical vehicle test.

## Readiness Review

1. Identify what changed:
   - autopilot firmware
   - companion service
   - perception or VIO
   - MAVLink routing
   - estimator input
   - controller or setpoint path
   - parameters
   - deployment image
2. Define the test envelope and abort criteria.
3. Confirm rollback files, previous firmware/package, and parameter backup are available.

## Preflight Software Checklist

- exact build/package version recorded
- parameters diffed against known-good baseline
- failsafes and geofence behavior reviewed
- arming checks preserved
- RC/manual takeover path verified
- kill switch or emergency stop path verified
- logging enabled and storage available
- time sync and sensor timestamps reasonable
- offboard or companion loss behavior tested
- network, telemetry, and ground-station links checked

## Staged Test Plan

Use the smallest safe progression:

1. static bench test with props removed where relevant
2. sensor and service startup validation
3. actuator or motor checks in a controlled state
4. tether or restrained test when appropriate
5. low-altitude hover or minimal-motion test
6. expand envelope only after log review

## Log Review

After each stage, inspect logs before proceeding:

- estimator health and innovation flags
- mode transitions and failsafe events
- setpoint continuity
- actuator saturation
- companion input timing and dropouts
- CPU load, memory, thermal state
- communication loss or retries

## Output Style

Produce a go/no-go style summary:

- ready
- blocked
- needs bench validation
- needs parameter/log review
- flight-risk notes

Do not normalize uncertainty. If a safety-critical path is unverified, call it blocked or conditional.
