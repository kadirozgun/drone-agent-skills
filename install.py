#!/usr/bin/env python3
"""Install the drone agent skills for Codex and Claude Code.

Examples:
    python3 install.py                      # user scope, both tools
    python3 install.py --tool codex         # Codex only
    python3 install.py --project ~/my-drone # into one repository
    python3 install.py --link               # symlink, so `git pull` updates the skills
    python3 install.py --uninstall
    python3 install.py --dry-run            # show the plan, change nothing
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
SKILLS = REPO / "skills"

# Skill folders for each tool, relative to the home folder or to the project folder.
DESTINATIONS = {
    "codex": Path(".agents") / "skills",
    "claude": Path(".claude") / "skills",
}


def skill_names() -> list[str]:
    return sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())


def same_tree(a: Path, b: Path) -> bool:
    if a.is_symlink() or b.is_symlink():
        return a.resolve() == b.resolve()
    if not b.is_dir():
        return False
    files_a = sorted(p.relative_to(a) for p in a.rglob("*") if p.is_file())
    files_b = sorted(p.relative_to(b) for p in b.rglob("*") if p.is_file())
    return files_a == files_b and all((a / f).read_bytes() == (b / f).read_bytes() for f in files_a)


def remove(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    else:
        shutil.rmtree(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tool", choices=["codex", "claude", "both"], default="both")
    parser.add_argument("--project", type=Path, help="install into this repository instead of the home folder")
    parser.add_argument("--codex-dir", type=Path, help="use this Codex skills folder instead of .agents/skills")
    parser.add_argument("--only", nargs="+", metavar="SKILL", help="install only these skills")
    parser.add_argument("--link", action="store_true", help="symlink the skill folders instead of copying them")
    parser.add_argument("--force", action="store_true", help="replace a different skill folder with the same name")
    parser.add_argument("--uninstall", action="store_true", help="remove the skills that this repository installed")
    parser.add_argument("--dry-run", action="store_true", help="print the plan and change nothing")
    args = parser.parse_args()

    names = skill_names()
    if args.only:
        unknown = sorted(set(args.only) - set(names))
        if unknown:
            print(f"Unknown skills: {', '.join(unknown)}. Available: {', '.join(names)}", file=sys.stderr)
            return 2
        names = [n for n in names if n in args.only]

    base = args.project.expanduser().resolve() if args.project else Path.home()
    tools = ["codex", "claude"] if args.tool == "both" else [args.tool]
    status = 0

    for tool in tools:
        dest_root = base / DESTINATIONS[tool]
        if tool == "codex" and args.codex_dir:
            dest_root = args.codex_dir.expanduser().resolve()
        for name in names:
            src, dest = SKILLS / name, dest_root / name
            if args.uninstall:
                if dest.exists() or dest.is_symlink():
                    if not args.force and not same_tree(src, dest):
                        print(f"skip   {dest} (changed locally; use --force to remove)")
                        continue
                    print(f"remove {dest}")
                    if not args.dry_run:
                        remove(dest)
                continue
            if dest.exists() or dest.is_symlink():
                if same_tree(src, dest):
                    print(f"ok     {dest}")
                    continue
                if not args.force:
                    print(f"skip   {dest} (a different skill with this name exists; use --force)")
                    status = 1
                    continue
                print(f"replace {dest}")
                if not args.dry_run:
                    remove(dest)
            else:
                print(f"{'link' if args.link else 'copy'}   {dest}")
            if args.dry_run:
                continue
            dest_root.mkdir(parents=True, exist_ok=True)
            if args.link:
                dest.symlink_to(src, target_is_directory=True)
            else:
                shutil.copytree(src, dest)

    if not args.uninstall and not args.dry_run:
        print("Done. Restart Codex or Claude Code so they load the skills.")
    return status


if __name__ == "__main__":
    sys.exit(main())
