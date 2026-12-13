# drone-agent-skills

Agent skills for drone software work with PX4, ModalAI VOXL 2 and companion computers. They work with OpenAI Codex and Claude Code.

General coding agents know PX4 only from memory, and PX4 changes its API between versions. These skills give the agent a safe workflow: identify the version first, move each change up a test ladder, show a log for each result, and ask before anything touches a real vehicle.

## Skills

| Skill | Use it for |
|---|---|
| [`px4-development`](skills/px4-development/SKILL.md) | PX4 modules, controllers, uORB, parameters, SITL/SIH/HITL, ROS 2 over uXRCE-DDS, MAVSDK, ULog evidence, Simulink code in PX4 |
| [`modalai-voxl-development`](skills/modalai-voxl-development/SKILL.md) | VOXL 2 and Starling 2: voxl-px4 on the DSP, MPA services, VIO into PX4, voxl-cross builds, HITL |
| [`px4-modalai-integration`](skills/px4-modalai-integration/SKILL.md) | Faults across the autopilot and companion boundary: MAVLink routing, timesync, VIO odometry, offboard |
| [`flight-test-readiness`](skills/flight-test-readiness/SKILL.md) | Go, conditional or blocked review before bench, tether, hover or field tests |
| [`embedded-debugging`](skills/embedded-debugging/SKILL.md) | Cross-compile, deploy, boot, systemd, serial and timing failures on embedded targets |

[`templates/AGENTS.md`](templates/AGENTS.md) is a starting `AGENTS.md` for a drone repository. It records the vehicle, versions, build commands and the safety rules that the skills use.

## Install

You need Python 3.9 or later.

```bash
git clone https://github.com/kadirozgun/drone-agent-skills.git
cd drone-agent-skills
python3 install.py            # Codex and Claude Code, for your user
```

| Option | Effect |
|---|---|
| `--tool codex` or `--tool claude` | Install for one tool only |
| `--project PATH` | Install into a repository (`.agents/skills` and `.claude/skills`) instead of your home folder |
| `--codex-dir PATH` | Use another Codex skills folder, for example `~/.codex/skills` for older Codex versions |
| `--only px4-development flight-test-readiness` | Install some skills only |
| `--link` | Symlink instead of copy, so `git pull` updates the skills |
| `--dry-run` | Show the plan and change nothing |
| `--uninstall` | Remove the skills that this repository installed |

The installer never replaces a different skill with the same name unless you add `--force`.

Restart Codex or Claude Code after you install. Then ask, for example, "Add a work-queue module that logs the hover thrust estimate. Use the px4-development skill."

## Safety

These skills tell the agent to ask you before it uploads firmware, writes parameters to a real vehicle, arms, runs motors or changes failsafes. They do not make an agent safe by themselves. You are responsible for every command that runs on a vehicle. Follow your local regulations and your organization's test procedures.

## Versions

The version notes in the skills were correct in October 2026 (PX4 v1.17 stable and v1.18 release candidates, VOXL SDK 1.6.4). When a newer release changes something, please open an issue or a pull request.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New skills for ArduPilot, other companion computers and log analysis tools are welcome.

## License

MIT. See [LICENSE](LICENSE).

PX4, ModalAI, VOXL, Pixhawk, Codex and Claude are trademarks of their owners. This project is not affiliated with them.
