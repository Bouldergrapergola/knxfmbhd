#!/usr/bin/env bash
# ADVANTAGE production environment (Ubuntu 24.04). Idempotent.
set -e
export DEBIAN_FRONTEND=noninteractive
if ! command -v blender >/dev/null || [ ! -x /usr/lib/jvm/java-21-openjdk-amd64/bin/java ]; then
  apt-get update -q
  apt-get install -y -q blender python3-numpy python3-venv openjdk-21-jre-headless zip
fi
if [ ! -x /tmp/venv/bin/python ]; then
  python3 -m venv /tmp/venv
fi
/tmp/venv/bin/pip install -q numpy pillow scipy trimesh nbtlib
