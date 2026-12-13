---
name: px4-modalai-integration
description: PX4 and ModalAI companion integration workflow. Use for VOXL/VOXL2 with PX4, MAVLink routing, offboard control, vision or VIO odometry, timesync, estimator input, camera/perception services, commander modes, and autopilot-companion boundary debugging.
---

# PX4 ModalAI Integration

Use this skill when a problem crosses the PX4 autopilot and ModalAI companion-computer boundary.

## Boundary Map

Start by locating the fault domain:

- PX4 firmware, parameters, commander, estimator, controller, or MAVLink module
- ModalAI service, camera/VIO/perception pipeline, `voxl-mpa`, or MAVLink service
- link layer: UART, USB, network, telemetry, routing, baud rate, or endpoint config
- time and frame semantics: clock sync, timestamp source, frame IDs, coordinate conventions

## Integration Checks

1. Confirm both sides are running expected versions.
2. Verify physical and logical transport.
3. Inspect MAVLink routing and message rates.
4. Check time synchronization before estimator debugging.
5. For vision/VIO, validate frame convention, covariance, rates, dropouts, and delay.
6. For offboard, verify setpoint stream rate, mode transitions, loss behavior, and manual takeover.
7. Review PX4 parameters related to estimator source selection, offboard behavior, failsafes, and companion link.

## Debugging Workflow

1. Prove whether data leaves the companion.
2. Prove whether PX4 receives it.
3. Prove whether PX4 accepts it.
4. Prove whether it affects estimator/controller state.
5. Only then change code.

Use logs from both sides when possible: PX4 `.ulg`, ModalAI service logs, journal logs, and message inspection tools.

## Safety Boundaries

- Treat offboard control, VIO, obstacle avoidance, and companion-loss behavior as flight safety critical.
- Do not bypass arming, health, or failsafe checks to make an integration demo work.
- Preserve manual takeover and rollback plans.
- Validate on bench before flight.

## Output Style

Give a two-column diagnosis when useful: `PX4 side` and `ModalAI side`. List the next checks in dependency order so the user can stop as soon as the broken link is found.
