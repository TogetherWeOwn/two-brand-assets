#!/usr/bin/env bash
# Run from Play/ with the environment described in README.md.
set -euo pipefail
out=${1:?Choose a new directory for the rebuilt previews}
mkdir "$out"
mkdir "$out/frames"
python source/motion.py "$out/vectors" "$out/frames"
for scene in source/scenes/*.blend; do
    case "$(basename "$scene")" in
      A*) frames=$(seq 1 80);;
      B*) frames=$(seq 1 96);;
      D*) frames="1 $(seq 17 69)";;
      E*) frames=$(seq 1 81);;
    esac
    python source/render.py "$scene" "$out/frames" $frames
done
python source/reel.py "$out/frames" "$out/review"
