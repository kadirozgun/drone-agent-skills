---
name: "modalai-voxl-development"
description: "Use when the task is about ModalAI VOXL 2 or the Starling 2 drone. Topics are voxl-px4, MPA services, voxl-inspect tools, VIO, voxl-vision-hub, voxl-cross, ROS 2 on VOXL, HITL, SIH and SDK installation."
---

# ModalAI VOXL 2 / Starling 2 Development

## Purpose

VOXL 2 is different from a Pixhawk:

- PX4 operates on two processors: a Hexagon DSP and an apps processor with Ubuntu 18.04.
- All services send data through Modal Pipe Architecture (MPA) pipes.
- You install the SDK as one complete package.

Identify the SDK and the SKU first. Then use the services. Do not go around the services.

Example hardware (replace it with the hardware in the repository's `AGENTS.md` file or the hardware that the user gives):

- Drone: Starling 2, SKU family D0014.
- Camera configuration C27: one IMX412 12 MP high-resolution camera, one ToF sensor and three AR0144 tracking cameras. The M0173 front-end connects them.

Use the `px4-development` skill for general PX4 work, for example modules, uORB, logs and the test ladder. If the two skills are different, obey this skill.

## 1. Identify the system before you change it

```bash
voxl-version              # SDK = voxl-suite line; kernel; platform
voxl-inspect-sku          # for example MRB-D0014-4-V1-C27-...
dpkg -l voxl-px4          # version v{upstream PX4}-{rev} = PX4 base of the ModalAI fork
voxl-inspect-services     # services that are enabled and that operate
```

This data was correct in October 2026. Check the ModalAI docs for newer releases:

- The stable SDK is 1.6.4. SDK 1.7.0 is a beta version only. The next supported release is 1.8.
- The ModalAI PX4 fork (github.com/modalai/px4-firmware, branch `voxl-dev`) is older than upstream PX4.
- Use the docs, the parameters and the `px4_msgs` version for the base version of the fork. Do not use upstream main.
- If cameras C26 to C30 are missing after you install an SDK, the kernel option is incorrect. Starling 2 must have "Config 1 (D0014/D0012)".

## 2. Where the software operates

| Part | Processor | Result for you |
|---|---|---|
| Sensor drivers, EKF2, controllers, ESC driver | Sensors DSP (QuRT) | To use a custom PX4 controller, you must build PX4 for the DSP. For this, you must have the Hexagon SDK from Qualcomm and `rb5-flight-px4-build-docker`. `top` does not show the DSP load. Read `cpuload` from the ULog. |
| MAVLink, logger, muorb bridge | Apps processor (Ubuntu 18.04) | The usual Linux tools operate. |
| Cameras, VIO, mapper, vision-hub | MPA services on the apps processor | systemd units and `/etc/modalai/*.conf` files |

VOXL 2 has no native PWM or CAN output.

## 3. Where to put a custom controller

| Controller | Location | How to build and install |
|---|---|---|
| Outer loop (altitude, position, trajectory) | An offboard node on the apps processor, with MAVLink/MAVSDK or with ROS 2 through the microdds agent | Use voxl-cross (section 7). You do not have to build PX4 for the DSP. |
| Inner loop (attitude, rate), or a loop that must have PX4 timing | A custom voxl-px4 on the DSP | Use `rb5-flight-px4-build-docker` and the Hexagon SDK (Qualcomm). Build on an x86_64 Ubuntu computer. There is no data for Apple Silicon. The output is a voxl-px4 `.deb` package. Install it with `adb push`, `dpkg -i` and `systemctl restart voxl-px4`. Make sure that `dpkg -l voxl-px4` shows the new version. Keep the original `.deb` package for rollback. |

The test ladder from `px4-development` on VOXL:

- Step 1: Desktop SITL with the PX4 version of the voxl-px4 base.
- Step 2: SIH on the drone, or HITL (section 8).
- Step 3 and higher: Bench, tether and flight, as in `px4-development`.

## 4. PX4 on VOXL

- The service is `voxl-px4`. The configuration file is `/etc/modalai/voxl-px4.conf`. `voxl-configure-px4` writes this file.
- To read the logs, run `journalctl -b -u voxl-px4`.
- The parameters are in `/data/px4/param/parameters`.
- The `voxl-px4-params` package contains the SKU default parameters. `voxl-configure-mpa` applies them.
- To start the parameter wizard, run `voxl-configure-px4-params -w`.
- The ULog files are in `/data/px4/log/*.ulg`.
- Shell commands have a `px4-` prefix, for example `px4-listener vehicle_local_position`.
- For commands on the DSP, use `px4-qshell {cmd}`.
- The QGC MAVLink console does not operate. QGC over USB-C does not operate.
- Firmware updates are `.deb` packages. You cannot update the firmware through QGC.

To start PX4 manually and debug it, do these steps:

1. Run `systemctl disable voxl-px4`.
2. Reboot the VOXL.
3. Run `MINIMAL_PX4=1 voxl-px4 -d`.
4. Debug PX4.
5. Run `systemctl enable voxl-px4`.

## 5. MPA services

- The pipes are in `/run/mpa/`. To list them, run `voxl-list-pipes`.
- To examine data, use `voxl-inspect-{imu,cam,vins,qvio,pose,baro,gps,battery,cpu,mavlink,extrinsics,tags}`.
- The web interface (voxl-portal) is at `http://{ip}/`. To find the IP address, run `voxl-my-ip`.
- `voxl-configure-mpa` sets the SKU factory configuration again.
- To change the cameras, run `voxl-configure-cameras`. Then turn the power off and on.
- New code on the apps processor must use libmodal_pipe to read and write MPA pipes. It must not open sensors directly.

## 6. VIO into PX4

- Starling 2 uses `voxl-open-vins-server`. Its pipes are `ov` and `ov_extended`.
- The tools for `voxl-open-vins-server` are `voxl-inspect-vins` and `voxl-reset-vins`. The camera selection is in `/etc/modalai/vio_cams.conf`.
- QVIO is the older option with one camera.
- Use only one VIO server at a time. To disable QVIO, run `voxl-configure-qvio disable`.
- `voxl-vision-hub` sends VIO data to PX4 as MAVLink ODOMETRY.
- `voxl-vision-hub` also does obstacle avoidance, the offboard modes `figure_eight` and `trajectory`, and AprilTag relocalization.
- The `voxl-vision-hub` configuration file is `/etc/modalai/voxl-vision-hub.conf`. The configuration tool is `voxl-configure-vision-hub`.
- ModalAI removed the old tool `voxl-configure-vision-px4`.
- EKF2 uses `EKF2_EV_CTRL`. `EKF2_AID_MASK` is not available.
- ModalAI gives these start values for indoor flight without GPS: `EKF2_EV_CTRL 15`, `EKF2_HGT_REF 3` and `EKF2_GPS_CTRL 0`.
- If you do not use the magnetometer, also set `SYS_HAS_MAG 0` and `EKF2_MAG_TYPE 5`.
- Compare these values with the SKU defaults first. Outdoor flight with GPS must have different values.
- To examine the data chain, use `voxl-inspect-vins` (quality), `voxl-inspect-pose`, `px4-listener vehicle_visual_odometry` and `px4-listener vehicle_local_position`.
- If Z changes but X and Y stay at zero, the EKF2 vision settings are incorrect.

## 7. Build and install code for the apps processor

Start from voxl-cross-template:

```bash
voxl-docker -i voxl-cross                  # image from downloads.modalai.com
./install_build_deps.sh qrb5165 sdk-1.6    # use the SDK version of the drone
./build.sh qrb5165
./make_package.sh                          # makes a .deb package
./deploy_to_voxl.sh                        # over adb; or: ./deploy_to_voxl.sh ssh {ip}
```

- To get access, use `adb shell` (the prompt is `voxl2:/$`) or `ssh root@{ip}`.
- The factory SSH password is in the ModalAI docs. Change the password on shared networks.
- The SoftAP IP address is 192.168.8.1.
- For QGC, use UDP port 14550. Set `primary_static_gcs_ip` in `/etc/modalai/voxl-mavlink-server.conf`.
- ModalAI supplies a ROS 2 Foxy package for the drone (`voxl-ros2-foxy`). For newer ROS 2 versions, use Docker.
- The MPA bridge is `voxl-mpa-to-ros2`. To find its topics, run `ros2 topic list`.
- For PX4 topics, use `voxl-microdds-agent` and `voxl-configure-microdds` (UDP port 8888).
- The `px4_msgs` version must agree with the PX4 base of voxl-px4. Do not use the upstream version.

ROS 2 data to a laptop:

- Use the same `ROS_DOMAIN_ID` and the same subnet on the two computers.
- Multicast discovery often does not operate on Wi-Fi. In this condition, use a Fast DDS discovery server or CycloneDDS unicast peers.
- Data between Foxy and Humble or Jazzy does not always transfer correctly.
- Run the bridge on the drone in a Docker container. Use the ROS 2 version of the laptop in the container.
- Do a test early with `ros2 topic echo`.
- PX4 topics use NED/FRD frames. ROS consumers use ENU/FLU frames. Convert the frames in your code.
- To show evidence, run `ros2 topic hz {pose topic}` on the laptop.

## 8. Simulation

- SIH operates fully on the drone. It is the least expensive first step for controller tests.
- There is no data about the docker image on ARM Macs.
- A ModalAI staff member operated HITL on an M1 Mac. The staff member built PX4 SITL natively with Gazebo 11 and `hitl_iris.world`.
- A Wi-Fi or USB-Ethernet bridge is not the documented procedure. If you use one, make sure that it operates before you use it for a test.
- The supported procedure uses an x86 Ubuntu host computer.

To do HITL with the documented procedure, do these steps:

1. On the host computer, run Gazebo Classic in `voxl-gazebo-docker`.
2. Connect an FTDI USB-UART cable to J18. Connect GND, TX and RX only.
3. On the VOXL, disable `voxl-px4` and the VIO service.
4. Run `voxl-px4-hitl`.
5. Examine the status with `px4-qshell dsp_hitl status`.
6. After the simulation, enable `voxl-px4` and the VIO service again.
7. Make sure that `voxl-inspect-services` shows the two services as enabled.

## 9. Safety: ask the user first

WARNING: Ask the user before you arm the drone, fly offboard trajectories or do work with the propellers installed. Propellers that turn can cause serious injury.

CAUTION: Make a backup of `/data/modalai`, `/etc/modalai` and `/data/misc` before you install an SDK. The `install.sh -f` command erases the calibration.

CAUTION: Ask the user before you use QDL to recover the VOXL. QDL erases all data.

Ask the user before you do these tasks:

- Install an SDK (`install.sh`).
- Recover the VOXL with QDL.
- Run `voxl-configure-mpa --factory-reset`.
- Run a `voxl-configure-*` command that changes the configuration.
- Disable services (`voxl-px4`, VIO) for HITL.
- Install a custom voxl-px4 `.deb` package.
- Write parameters.
- Arm the drone.
- Fly offboard trajectories.
- Do work with the propellers installed.

Ask one time for each test step. Give the exact commands.

CAUTION: Use a fan on the bench. High temperature decreases the performance of the VOXL.

## Common problems

| Problem | Possible cause |
|---|---|
| Cameras are missing after you install an SDK | The kernel configuration option is incorrect. |
| `voxl-configure-vision-px4: command not found` | ModalAI changed the name to `voxl-configure-vision-hub`. |
| The pose is not stable and two VIO pipes are active | Two VIO servers are enabled. Disable one VIO server. |
| An upstream PX4 example does not build or operate | The voxl-px4 base is older. Run `dpkg -l voxl-px4`. |
| `top` does not show the high load | The load is on the DSP. Read `cpuload` from the ULog. |
| ROS 2 does not get PX4 data | The microdds agent is not configured, or `px4_msgs` does not agree with the firmware. |
| The drone does not operate after a HITL session | `voxl-px4` and VIO are still disabled. |

## Completion criteria

- A task is complete when output from `voxl-inspect-*`, the journal, a ULog or `ros2 topic hz` on the laptop shows the change.
- Write the SDK version and the voxl-px4 version.
- For a plan, give the exact command for each step and the evidence that each step will produce.
