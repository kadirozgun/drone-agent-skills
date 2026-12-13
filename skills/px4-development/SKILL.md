---
name: "px4-development"
description: "Use when the task is about PX4 Autopilot code, parameters or tools. Topics are modules, controllers, uORB, SITL, SIH, HITL, Pixhawk 6X firmware, ROS 2, uXRCE-DDS, MAVSDK, MAVLink, Simulink and ULog."
---

# PX4 Development

## Purpose

A controller that operates correctly in simulation can be dangerous in flight.

- Identify the PX4 version before you write code.
- Move each change up the test ladder one step at a time.
- Each report that a change operates correctly must have a log or a test output from that step.

## Default configuration

Use the configuration in the repository's `AGENTS.md` file if it has one. If the user and `AGENTS.md` do not give a configuration, ask for these items before you write code or commands:

- Flight controller and board target, for example Pixhawk 6X (`px4_fmu-v6x_default`).
- Simulator, for example Gazebo Harmonic SITL or SIH.
- Development computers and their operating systems.
- Middleware, for example ROS 2 over uXRCE-DDS, MAVSDK or MAVLink.
- Companion computer and the link to the flight controller, for example ETH0 or TELEM2. Ask which link before you write a connection string.
- Controller code source, for example hand-written C++ or MATLAB/Simulink with Embedded Coder.

For ModalAI VOXL 2 or Starling, also use the `modalai-voxl-development` skill. If the two skills are different, obey the VOXL skill.

## 1. Identify the PX4 version before you write code

1. Run `git -C {PX4-Autopilot} describe --tags`, or run `ver all` in the PX4 shell.
2. Use the API for that version only. The API changes between versions.

| Item | v1.17 (stable, May 2026) | v1.18.0-rc1 and main |
|---|---|---|
| Module base class | CRTP template `ModuleBase` (a template on the module class) | `ModuleBase` + `static Descriptor desc`, `ModuleBase::main(desc, argc, argv)` |
| macOS development | Rosetta, Gazebo Classic | Apple Silicon: `./Tools/setup/macos.sh --sim-tools` |
| SIH on the desktop (SITL) | `make px4_sitl sihsim_quadx` | `make px4_sitl_sih sihsim_quadx` |
| `px4_msgs` branch | `release/1.17` | `release/1.18` or `main` |

This table shows the status in October 2026. The main branch will become v2.0. If a newer version is available, read https://github.com/PX4/PX4-Autopilot/releases.

There are two routes for a Simulink controller. If the user does not tell you the route, ask.

- Route A, support package:
  - The "UAV Toolbox Support Package for PX4 Autopilots" builds the model into its own PX4 tree.
  - Each MATLAB release uses one PX4 version.
  - Work in that tree only. Do not mix it with a different checkout.
- Route B, manual integration:
  - Generate Embedded Coder C/C++ code with a fixed step, single precision and no dynamic memory.
  - Call `{model}_step()` one time for each callback in your work-item module.
  - Examine `dt` before each call.

## 2. Test ladder

Use the same scenario and the same metrics on each step. For example, use 20° roll steps, a disturbance and a mission. Measure RMSE, overshoot and settling time. Compare each result with the default PX4 controller in the same run.

| Step | Procedure | Evidence before the next step |
|---|---|---|
| 0 Math | MATLAB/Simulink model. `make tests TESTFILTER={name}` | Unit test result, and a stability or step check |
| 1 SITL | `make px4_sitl gz_x500`. Options: `HEADLESS=1`, `PX4_GZ_WORLD=windy` | ULog, and a plot of the changed signal against the baseline |
| 2 On the flight controller | SIH: `SYS_HITL=2`, airframe 1100. The `default` target does not contain `simulator_sih`. Use `px4_fmu-v6x_multicopter` when you configure, build and upload the firmware. HITL: `SYS_HITL=1`. HITL has community support only. It uses Gazebo Classic and operates only with `pwm_out_sim`. | ULog with real timing. The increase in CPU load against the default firmware is in the agreed limit. |
| 3 Bench | Remove the propellers. Use `actuator_test` or the QGC motor test. | Output order, direction and saturation are correct. |
| 4 Tether or low hover | Use a test card with abort criteria. | The log is stable. The failsafes operate correctly. |
| 5 Flight test | Use a test card. | ULog with the paper metrics |

## 3. Modules and controllers

- Start from `src/examples/work_item` (work queue) or from `src/templates/template_module`.
- Derive the class from `px4::ScheduledWorkItem(MODULE_NAME, px4::wq_configurations::{queue})`.
- Use `uORB::SubscriptionCallbackWorkItem` to start the work item when new data comes. Do not use polling.
- For uORB, use `uORB::Publication` (a template on the message type) and `uORB::Subscription`.
- For parameter updates, use `uORB::SubscriptionInterval _param_sub{ORB_ID(parameter_update), 1_s}`. Then call `updateParams()`.
- For a new message, put the `.msg` file in `msg/`. For a versioned message, put it in `msg/versioned/` with `MESSAGE_VERSION`.
- Add the new message to `msg/CMakeLists.txt`. Each message must have a `uint64 timestamp` field.
- For parameters, write a `module.yaml` file with unit, minimum, maximum and default values.
- Use `ModuleParams` and `DEFINE_PARAMETERS`. After you add a parameter file, run `make clean`.
- Find each parameter name in `module.yaml`. Do not use a parameter name that you did not find there.
- To register a module, put a `CMakeLists.txt` file with `px4_add_module(...)` and a `Kconfig` file in the module folder.
- To enable the module, run `make {target} boardconfig`. This command sets `CONFIG_MODULES_{NAME}=y` in the `.px4board` file. Then delete `build/{target}`.
- Start the module manually with `{module} start`. You can also start it from ROMFS, for example from `ROMFS/px4fmu_common/init.d/rc.mc_apps`.
- For a module outside the PX4 tree, use `EXTERNAL_MODULES_LOCATION`.
- The 6X and the 6X Pro use the same target, `px4_fmu-v6x_default`.
- Use the same target when you configure, build and upload the firmware: `make {target} upload`.
- Put low-level, high-rate and safety-critical loops in an internal module.
- You can put mission-level functions in a ROS 2 external mode (px4-ros2-interface-lib).

| Loop | Module | Usual inputs → outputs (examine them with `listener` in your version) |
|---|---|---|
| Altitude / position | `mc_pos_control` (`PositionControl`) | `vehicle_local_position`, `trajectory_setpoint` → `vehicle_attitude_setpoint` (thrust) |
| Hover thrust | `mc_hover_thrust_estimator` | → `hover_thrust_estimate` |
| Attitude | `mc_att_control` | `vehicle_attitude`, `vehicle_attitude_setpoint` → `vehicle_rates_setpoint` |
| Rate | `mc_rate_control` (control law in `src/lib/rate_control`) | `vehicle_angular_velocity`, `vehicle_rates_setpoint` → `vehicle_torque_setpoint`, `vehicle_thrust_setpoint` |
| Mixer | `control_allocator` | torque and thrust setpoints → actuator outputs |

Replace only one loop. Keep the default code for the other loops, so that all flight modes continue to operate. Add a parameter that selects the new control law. Then you can go back to the default control law.

Rules for flight code and for Embedded Coder output:

- Do not use heap allocation, exceptions or blocking I/O after initialization.
- Use `float` and the PX4 `matrix::` library.
- Find all `double` and `malloc` items in the generated code.
- Calculate `dt` from timestamps. Keep `dt` in a safe range.
- Do not use input values that are not finite. Use `PX4_ISFINITE` to find them.
- Keep all outputs in their limits.
- Give each integrator and each adaptive law an anti-windup function.
- Reset the integrators and adaptive laws when the vehicle arms and when the flight mode changes.
- Make the model sample time the same as the work-item rate.
- Measure the cost with `perf`, `work_queue status`, `uorb top` and `top`.

## 4. ROS 2, MAVSDK and MAVLink

- Start the agent with `MicroXRCEAgent udp4 -p 8888`. For a serial link, use `MicroXRCEAgent serial --dev {dev} -b {baud}`.
- The bridged topics are in `src/modules/uxrce_dds_client/dds_topics.yaml`.
- Make sure that the `px4_msgs` branch agrees with the firmware version. If they do not agree, the topics show but contain no data.
- For versioned messages, run `ros2 run translation_node translation_node_bin`.
- Subscribe with `rmw_qos_profile_sensor_data`. PX4 publishes with best-effort QoS.
- PX4 uses NED/FRD frames. ROS uses ENU/FLU frames. Convert each vector between the frames in your code. Write the frame of each vector.
- For offboard control, stream `OffboardControlMode` at 2 Hz or more before you change the mode.
- If the stream stops for more than `COM_OF_LOSS_T`, PX4 starts the `COM_OBL_RC_ACT` action.
- Use ROS 2 Jazzy on Ubuntu 24.04 or ROS 2 Humble on Ubuntu 22.04.
- ROS 2 with Gazebo does not operate on macOS. Use Ubuntu for this combination.
- For MAVSDK-Python, run `pip show mavsdk` first. Version 4 and later have a new native API (`add_any_connection`, `first_autopilot`).
- For older asyncio or gRPC code, use `mavsdk` below version 4, or use `mavsdk-grpc`.
- The SITL URL is `udpin://0.0.0.0:14540`.
- To examine the links, use `ros2 topic list` and `ros2 topic hz {topic}`. In the PX4 shell, use `listener {topic}` and `mavlink status`.

## 5. Logs and evidence

- `SDLOG_PROFILE` is a bitmask. The values are: 1 default, +2 estimator replay, +8 system ID, +16 high rate.
- Put extra topics in `etc/logging/logger_topics.txt`.
- Use pyulog (`ulog_info`, `ulog_params`, `ulog2csv`), PlotJuggler or https://logs.px4.io.
- Each result must show the firmware version and commit, the changed parameters, the scenario, the metric and the plot.

## 6. Safety: ask the user first

WARNING: Ask the user before you arm the vehicle, do a motor test or fly. Propellers that turn can cause serious injury.

CAUTION: Ask the user before you upload firmware or write parameters to a real vehicle. Incorrect firmware or parameters can cause damage to the vehicle.

Ask the user before you do these tasks:

- Upload firmware.
- Write parameters to a real vehicle.
- Arm the vehicle.
- Do a motor test.
- Disable checks (`CBRK_*`, `COM_ARM_*`).
- Change failsafe actions (`*_ACT`, `NAV_DLL_ACT`, `COM_RCL_EXCEPT`).

SIH and HITL on the flight controller are hardware tasks. You can do desktop simulation without approval.

Ask one time for each test step. Give the exact commands and parameter values. Give the limits for a satisfactory run, for example RMSE, overshoot and the increase in CPU load.

## Common problems

| Problem | Possible cause |
|---|---|
| ROS 2 shows the topics but no data | The `px4_msgs` version does not agree with the firmware, or the subscriber uses reliable QoS. |
| The module builds but does not start | The module is not in the `.px4board` file, the build folder is old, or rcS does not start the module. |
| SIH does not start on the 6X | The `default` target does not contain SIH. Build `px4_fmu-v6x_multicopter`. |
| The controller is stable in SITL but not stable on hardware | `dt` or the rate is incorrect, the generated code uses `double`, or the CPU load is too high. |
| PX4 rejects the change to offboard mode | The setpoint stream did not start before the mode change. |
| A MAVSDK script gives `AttributeError` | The script uses the old gRPC API with MAVSDK version 4. |
| A parameter has no effect | The name is incorrect, or the parameter operates only after a reboot (`SYS_*`). |
| Code from the docs does not compile | The docs are for a different version. Refer to section 1. |

## Completion criteria

- A task is complete when you have output or ULog evidence from the test step that you report.
- Write the PX4 version.
- Write all assumptions.
- For a plan, give the exact command for each step and the evidence that each step will produce.
