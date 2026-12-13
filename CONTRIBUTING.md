# Contributing

Thank you for helping. Issues and pull requests are welcome.

## Good contributions

- A correction when a PX4, VOXL or ROS 2 release changes a command, a parameter or an API.
- A new item in a "Common problems" table, with the symptom and the cause that you confirmed.
- A new skill for drone software work, for example ArduPilot, another companion computer or a log analysis tool.

## Rules for a skill

- Put each skill in `skills/{name}/SKILL.md`. The folder name and the `name` field must be the same.
- Write a `description` that says when to use the skill. Keep it under 1024 characters.
- Write short, direct steps. Give exact commands.
- Write the version that each version-specific fact applies to.
- Keep the safety rules. Any step that touches a real vehicle must ask the user first.
- Add `agents/openai.yaml` with a display name, a short description and a default prompt for Codex.
- Only contribute text that you wrote or that has a license compatible with MIT. Give the source of copied text.
- Do not include keys, passwords, customer names, private paths or flight logs with locations.

## Before you open a pull request

```bash
python3 -m unittest discover tests
python3 install.py --project /tmp/skills-test --dry-run
```

Describe what you changed, the versions that you checked and how you checked them.
