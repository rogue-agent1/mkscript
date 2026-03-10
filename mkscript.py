#!/usr/bin/env python3
"""mkscript - Scaffold executable scripts with boilerplate.

One file. Zero deps. New scripts in seconds.

Usage:
  mkscript.py bash myscript.sh           → bash script with header
  mkscript.py python myscript.py         → python script with argparse
  mkscript.py node myscript.js           → node script with args
  mkscript.py makefile Makefile          → Makefile template
  mkscript.py docker Dockerfile          → Dockerfile template
  mkscript.py --list                     → show all templates
"""

import argparse
import os
import stat
import sys

TEMPLATES = {
    "bash": '''#!/usr/bin/env bash
set -euo pipefail

# {name} — TODO: description
# Usage: ./{filename} [options]

die() {{ echo "ERROR: $*" >&2; exit 1; }}
log() {{ echo "[$(date +%H:%M:%S)] $*"; }}

main() {{
    log "Starting {name}..."
    # TODO: implement
    log "Done."
}}

main "$@"
''',
    "python": '''#!/usr/bin/env python3
"""{name} — TODO: description.

Usage:
  {filename} [options]
"""

import argparse
import sys


def main():
    p = argparse.ArgumentParser(description="{name}")
    p.add_argument("input", nargs="?", help="Input file")
    p.add_argument("-o", "--output", help="Output file")
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args()

    # TODO: implement
    print(f"Hello from {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
''',
    "node": '''#!/usr/bin/env node
// {name} — TODO: description

const args = process.argv.slice(2);

function main() {{
    if (args.includes("--help") || args.includes("-h")) {{
        console.log("Usage: {filename} [options]");
        process.exit(0);
    }}

    // TODO: implement
    console.log("Hello from {name}");
}}

main();
''',
    "makefile": '''# {name}
.PHONY: all build test clean help

all: build

build:
\t@echo "Building..."
\t# TODO: build commands

test:
\t@echo "Testing..."
\t# TODO: test commands

clean:
\t@echo "Cleaning..."
\t# TODO: clean commands

help:
\t@echo "Targets: all build test clean help"
''',
    "docker": '''FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8080

CMD ["python", "main.py"]
''',
    "github-action": '''name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install deps
        run: pip install -r requirements.txt
      - name: Test
        run: python -m pytest
''',
    "systemd": '''[Unit]
Description={name}
After=network.target

[Service]
Type=simple
User=nobody
WorkingDirectory=/opt/{name}
ExecStart=/usr/bin/python3 main.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
''',
    "nginx": '''server {{
    listen 80;
    server_name {name}.example.com;

    location / {{
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }}

    location /static/ {{
        alias /var/www/{name}/static/;
        expires 30d;
    }}
}}
''',
}


def cmd_generate(args):
    lang = args.language
    filename = args.filename
    name = os.path.splitext(os.path.basename(filename))[0]

    if lang not in TEMPLATES:
        print(f"Unknown template: {lang}", file=sys.stderr)
        print(f"Available: {', '.join(sorted(TEMPLATES))}", file=sys.stderr)
        return 1

    content = TEMPLATES[lang].format(name=name, filename=os.path.basename(filename))

    if os.path.exists(filename) and not args.force:
        print(f"'{filename}' already exists (use --force to overwrite)")
        return 1

    os.makedirs(os.path.dirname(filename) or ".", exist_ok=True)
    with open(filename, "w") as f:
        f.write(content)

    # Make executable for script types
    if lang in ("bash", "python", "node"):
        st = os.stat(filename)
        os.chmod(filename, st.st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)

    print(f"✅ Created {filename} ({lang})")


def main():
    p = argparse.ArgumentParser(description="Scaffold executable scripts")
    p.add_argument("--list", action="store_true", help="List templates")
    p.add_argument("language", nargs="?", choices=sorted(TEMPLATES))
    p.add_argument("filename", nargs="?")
    p.add_argument("--force", "-f", action="store_true")
    args = p.parse_args()

    if args.list:
        for name in sorted(TEMPLATES):
            print(f"  {name}")
        return 0

    if not args.language or not args.filename:
        p.print_help()
        return 1

    return cmd_generate(args) or 0


if __name__ == "__main__":
    sys.exit(main())
