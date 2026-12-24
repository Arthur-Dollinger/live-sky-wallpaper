#!/bin/bash
pkill -x LiveSky
rm -rf "${HOME:?}/Applications/Live Sky.app" "${HOME:?}/Library/Application Support/live-sky"
rm -f "${HOME:?}/Library/LaunchAgents/io.github.arthur-dollinger.LiveSky.plist"
echo "Live Sky removed."
