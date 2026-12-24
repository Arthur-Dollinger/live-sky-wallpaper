# Live Sky

An animated wallpaper that shows the real sky over your location, day and night, for Ubuntu (GNOME) and Windows 11.

![Night sky](images/night.jpg)

**[Try it in your browser](https://arthur-dollinger.github.io/live-sky-wallpaper/?name=Oslo&lat=59.91&lon=10.75)**. Change the place in the address.

## What it shows

- About 5,000 stars, the constellations, the Milky Way, the Moon with its phase, and the planets
- The ISS, Tiangong, Hubble and about 150 bright satellites, moving in real time
- Spacecraft such as Voyager 1 and 2, James Webb and Juno
- Asteroids passing close to Earth this week
- Which spacecraft NASA's Deep Space Network is talking to right now
- What you could see at this moment, and the smallest equipment you would need: eye, 30 mm, 50 mm or 70 mm
- Cloud cover now, and the clearest dark hour in the next 24 hours, for planning astrophotography

The circle is the sky above you, with north at the top and east on the left, as if you were lying on your back. Outside the circle is the sky below your horizon, as if the Earth were glass. In daytime the Sun is dimmed so the stars stay visible.

![Daytime sky](images/day.jpg)

## Windows 11

Uses [Lively Wallpaper](https://github.com/rocksdanister/lively), which is free and open source.

1. Install Lively Wallpaper from the Microsoft Store or its GitHub page.
2. Download `live-sky-windows.zip` from [Releases](https://github.com/Arthur-Dollinger/live-sky-wallpaper/releases/latest).
3. Drag the zip into the Lively window. Don't unzip it.
4. If Windows asks about location access, allow it. Otherwise, right-click the wallpaper in Lively, choose **Customise**, and enter your place, latitude and longitude.

The page has been tested in Chromium, but not yet inside Lively on a Windows 11 PC. Please open an issue if something is off.

## Ubuntu

Tested on Ubuntu 26.04 with GNOME 50 on Wayland.

```bash
git clone https://github.com/Arthur-Dollinger/live-sky-wallpaper.git
cd live-sky-wallpaper
./install.sh
```

The installer asks whether to use your computer's location or one you type.

Log out and back in to start it. **Super+F11** hides or shows the desktop icons. Run `./install.sh` again to change your location, or `./uninstall.sh` to remove it.

A small GNOME extension is included because GNOME has no built-in support for live wallpapers. It keeps the sky behind your desktop icons. The Activities overview and lock screen still show your normal wallpaper.

## Good to know

- **Never point binoculars or a telescope at the Sun** without a proper solar filter on the front. In daytime, nothing within 15° of the Sun is suggested.
- The equipment suggestions are estimates for a clear sky, and they ignore moonlight. When it is overcast, the list says so and the labels turn grey.

## Your location

- If you allow it, the wallpaper asks your device for its location **once, when it starts**. It doesn't track you, and it doesn't ask again until the next start.
- You can type a location instead and never share your device's location.
- Your position in the sky is calculated on your computer. Nothing about your location goes to NASA, CelesTrak or this project.
- For cloud cover, the location is rounded to about 10 km and sent to [Open-Meteo](https://open-meteo.com/) every half hour. Turn this off under **Customise** in Lively, or by adding `weather: false` to `~/.local/share/live-sky/config.js` on Ubuntu.

## Updates

- The Windows version and the demo download sky data that this repository refreshes every six hours. The Ubuntu version downloads it from the sources below.

## Data and credits

- Positions and close approaches: [NASA/JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) and [CNEOS](https://cneos.jpl.nasa.gov/)
- Antenna activity: [NASA Deep Space Network Now](https://eyes.nasa.gov/apps/dsn-now/)
- Satellite orbits: [CelesTrak](https://celestrak.org/)
- Cloud cover: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0, free for non-commercial use)
- Star, constellation and Milky Way data: [d3-celestial](https://github.com/ofrohn/d3-celestial) by Olaf Frohn (BSD 3-Clause)
- Satellite calculations: [satellite.js](https://github.com/shashwatak/satellite-js) (MIT)

This project is not affiliated with or endorsed by NASA. Licensed under [MIT](LICENSE).

## How it was made

Designed and directed by Arthur Dollinger, with the code written by Claude Opus 5.6 at medium effort in Claude Code.
