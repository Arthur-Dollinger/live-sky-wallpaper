#!/bin/bash
gnome-extensions disable live-sky@local
pkill -f "live-sky/wallpaper.py"
rm -rf "${HOME:?}/.local/share/live-sky" "${HOME:?}/.local/share/gnome-shell/extensions/live-sky@local"
rm -f "${HOME:?}/.config/autostart/live-sky.desktop" "${HOME:?}/.local/share/applications/live-sky.desktop"
echo "Live Sky removed."
