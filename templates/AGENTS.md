# AGENTS.md for a drone software repository

<!-- Copy this file to the root of your repository and fill in the items in braces.
     Codex reads AGENTS.md directly. For Claude Code, add a CLAUDE.md file that contains the line @AGENTS.md. -->

## Project

- Purpose: {one sentence about what this repository does}
- Vehicle: {multicopter / fixed wing / VTOL / rover}
- Flight controller and board target: {for example Pixhawk 6X, px4_fmu-v6x_default}
- Autopilot version: {for example PX4 v1.17}. Do not use APIs from other versions.
- Companion computer: {for example ModalAI VOXL 2, Jetson Orin NX, none}
- Link between companion and flight controller: {for example TELEM2 at 921600 baud, ETH0}
- Middleware: {for example ROS 2 Jazzy over uXRCE-DDS, MAVSDK-Python 3.x}
- Simulator: {for example Gazebo Harmonic SITL, SIH}

## Build and test

- Build: `{command}`
- Unit tests: `{command}`
- SITL run: `{command}`
- Log analysis: `{command or tool}`

Report each result with the command that you ran and its output or log.

## Skills

Use these skills when they apply: `px4-development`, `modalai-voxl-development`, `px4-modalai-integration`, `flight-test-readiness` and `embedded-debugging`.

## Safety rules

Propellers that turn can cause serious injury. Incorrect firmware or parameters can damage the vehicle.

Ask the user before you do these tasks, one time for each test step, with the exact commands and values:

- Upload firmware to a real vehicle.
- Write parameters to a real vehicle.
- Arm the vehicle, do a motor test or fly.
- Disable checks or change failsafe actions.
- Install an SDK, factory-reset or recover a companion computer.

Desktop simulation needs no approval.

Software checks alone never give a flight go decision. Give a go, conditional or blocked summary with the evidence for each item.

## Conventions

- Coordinate frames: PX4 uses NED/FRD. ROS uses ENU/FLU. Write the frame of each vector.
- Units: SI units. Write the unit of each parameter and each logged value.
- {Add your code style, branch and commit rules here.}

## Do not

- Do not commit keys, passwords, customer data or flight logs that contain locations.
- {Add project-specific limits here.}
