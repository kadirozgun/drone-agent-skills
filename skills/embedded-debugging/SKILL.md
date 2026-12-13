---
name: embedded-debugging
description: Embedded software debugging workflow for cross-compiled Linux, RTOS, robotics, and flight systems. Use for serial logs, adb/ssh sessions, systemd failures, boot issues, CMake/Ninja builds, flashing, resource limits, timing bugs, and field failures.
---

# Embedded Debugging

Use this skill when diagnosing embedded software failures where the host machine, build system, target device, and runtime environment can all differ.

## Triage

1. Classify the failure:
   - build or cross-compile
   - flash or deploy
   - boot or startup
   - service/runtime
   - hardware interface
   - timing/resource
   - field-only behavior
2. Record host OS, target hardware, firmware/image version, toolchain, and exact command.
3. Preserve raw logs before changing code.

## Evidence To Gather

- full build error, not just the last line
- target kernel or serial output
- `journalctl` or service logs
- process list and service status
- disk, memory, CPU, thermal, and network state
- connected devices and permissions
- exact binary/package deployed
- config, environment variables, and launch arguments

## Debugging Method

1. Reproduce with the smallest command or service.
2. Prove whether the failure is host-side or target-side.
3. Check version mismatch before rewriting code.
4. Validate file paths, permissions, device nodes, and environment.
5. Add temporary instrumentation that is bounded and easy to remove.
6. Fix the root cause, then remove noisy diagnostics.

## Safety And Reliability

- Do not suggest destructive flashing or factory resets unless the user asks or the evidence points there.
- For flight or robotics targets, avoid changing failsafe, arming, watchdog, or startup behavior casually.
- Keep rollback steps visible.
- Prefer reversible config changes and staged deployment.

## Output Style

Lead with the most likely cause and the next command or file to inspect. Distinguish confirmed facts from hypotheses. When logs are incomplete, ask for the smallest missing artifact.
