#!/usr/bin/env python3
"""Generate the Claude Code plugin marketplace for The Agency.

Writes two kinds of file, both derived from divisions.json and the agent
markdown files on disk (nothing is hand-maintained):

  .claude-plugin/marketplace.json        root catalog, one entry per division
  <division>/.claude-plugin/plugin.json  one plugin per division, listing its agents

Users then install with:
  /plugin marketplace add msitarzewski/agency-agents
  /plugin install agency-engineering@agency-agents

Usage:
  python3 scripts/build-claude-marketplace.py                       # write, default repo
  python3 scripts/build-claude-marketplace.py --repo owner/name     # write for a fork
  python3 scripts/build-claude-marketplace.py [--repo owner/name] --check   # exit 1 if stale
"""

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIVISIONS_JSON = ROOT / "divisions.json"

MARKETPLACE_NAME = "agency-agents"
PLUGIN_PREFIX = "agency-"
DEFAULT_REPO = "msitarzewski/agency-agents"
LICENSE = "MIT"


def is_agent_file(path):
    """Same rule as install.sh and convert.sh: an agent file opens with a frontmatter fence."""
    with path.open(encoding="utf-8") as fh:
        return fh.readline().rstrip("\r\n") == "---"


def division_agents(division):
    base = ROOT / division
    return sorted(p for p in base.rglob("*.md") if p.is_file() and is_agent_file(p))


def build(repo):
    """Return {relative_path: object} for every generated JSON file.

    repo is "owner/name" of the GitHub repo that users will add as a marketplace.
    """
    owner_name = repo.split("/", 1)[0]
    repo_url = f"https://github.com/{repo}"
    owner = {"name": owner_name, "url": f"https://github.com/{owner_name}"}

    divisions = json.loads(DIVISIONS_JSON.read_text(encoding="utf-8"))["divisions"]
    outputs = {}
    entries = []

    for division, meta in divisions.items():
        files = division_agents(division)
        if not files:
            raise SystemExit(f"error: division '{division}' has no agent files")

        plugin_name = PLUGIN_PREFIX + division
        label = meta["label"]
        outputs[f"{division}/.claude-plugin/plugin.json"] = {
            "name": plugin_name,
            "description": f"{label} agents from The Agency: {len(files)} specialist subagents.",
            "author": owner,
            "homepage": repo_url,
            "repository": repo_url,
            "license": LICENSE,
            "keywords": ["agents", "subagents", division],
            # Agents sit in the division folder, not the default agents/ directory,
            # so list them explicitly (paths relative to the plugin root).
            "agents": ["./" + f.relative_to(ROOT / division).as_posix() for f in files],
        }

        entries.append({
            "name": plugin_name,
            "source": f"./{division}",
            "description": f"{label}: {len(files)} agents. Install only this team.",
            "category": division,
            "author": owner,
            "homepage": repo_url,
            "keywords": ["agents", "subagents", division],
        })

    outputs[".claude-plugin/marketplace.json"] = {
        "name": MARKETPLACE_NAME,
        "owner": owner,
        "metadata": {
            "description": "The Agency: a roster of specialist AI agents, grouped by division. "
                           "Install a whole division or pick one.",
            "homepage": repo_url,
        },
        "plugins": entries,
    }
    return outputs


def render(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--repo", default=DEFAULT_REPO,
                        help="GitHub owner/name users add as a marketplace (default: %(default)s)")
    parser.add_argument("--check", action="store_true", help="fail if generated files are stale")
    args = parser.parse_args(argv)
    if args.repo.count("/") != 1:
        parser.error("--repo must be owner/name")
    outputs = build(args.repo)

    if args.check:
        stale = []
        for rel, obj in outputs.items():
            target = ROOT / rel
            if not target.exists() or target.read_text(encoding="utf-8") != render(obj):
                stale.append(rel)
        if stale:
            print("stale marketplace files (run scripts/build-claude-marketplace.py):")
            for rel in stale:
                print(f"  {rel}")
            return 1
        print("marketplace files are up to date")
        return 0

    for rel, obj in outputs.items():
        target = ROOT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(obj), encoding="utf-8", newline="\n")
    print(f"wrote {len(outputs)} marketplace files for {args.repo}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
