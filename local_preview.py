"""Serve README.md as GitHub renders it, through Portless."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

EXTENSION = "yusukebe/gh-markdown-preview"


def command():
    return [
        "portless", "run", "--name", "agent-evaluation-framework",
        "sh", "-c",
        'exec gh markdown-preview README.md --port "$PORT" --disable-auto-open',
    ]


def missing(which, extensions):
    for program in ("gh", "portless"):
        if which(program) is None:
            return f"{program} must be installed before starting a preview."
    if "gh markdown-preview" not in extensions:
        return f"Install the preview extension: gh extension install {EXTENSION}"
    return None


if __name__ == "__main__":
    extensions = ""
    if shutil.which("gh"):
        extensions = subprocess.run(
            ["gh", "extension", "list"], capture_output=True, text=True
        ).stdout
    problem = missing(shutil.which, extensions)
    if problem:
        sys.exit(problem)
    os.chdir(Path(__file__).resolve().parent)
    os.execvp("portless", command())
