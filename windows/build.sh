#!/bin/bash
# Builds dist/live-sky-windows.zip, which can be dropped into Lively Wallpaper.
set -e
cd "$(dirname "$0")/.."
mkdir -p dist
rm -f dist/live-sky-windows.zip
zip -qr dist/live-sky-windows.zip sky.html lib LICENSE
zip -qj dist/live-sky-windows.zip windows/*.js windows/*.json windows/*.jpg
unzip -l dist/live-sky-windows.zip
