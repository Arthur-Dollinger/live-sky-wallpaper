# Live Sky

An animated wallpaper that shows the real sky over your location, day and night, for Ubuntu (GNOME), Windows 11 and macOS.

![The ISS crossing the sky over Paris](images/iss-over-paris.gif)

*The ISS crossing Paris before dawn, sped up about 60 times.*

**[Try it in your browser](https://arthur-dollinger.github.io/live-sky-wallpaper/?name=Oslo&lat=59.91&lon=10.75)**. Change the place in the address, or click any object to open a page about it.

## What it shows

- About 5,000 stars, the constellations, the Milky Way, the Moon with its phase, and the planets
- The ISS, Tiangong, Hubble and about 150 bright satellites, moving in real time
- Spacecraft such as Voyager 1 and 2, James Webb and Juno
- Asteroids passing close to Earth this week
- Which spacecraft NASA's Deep Space Network is talking to right now
- What you could see at this moment, and the smallest equipment you would need: eye, 30 mm, 50 mm or 70 mm
- Cloud cover now, and the clearest dark hour in the next 24 hours, for planning astrophotography

The circle is the sky above you, as if you were lying on your back: north at the top and east on the left or, in the Southern Hemisphere, south at the top and east on the right. Outside the circle is the sky below your horizon, as if the Earth were glass. In daytime the Sun is dimmed so the stars stay visible.

**Sydney, evening:** the ISS, Saturn, Neptune, Uranus and Voyager 2

![The evening sky over Sydney](images/sydney.jpg)

**Marrakesh, daytime:** the dimmed Sun, Venus, the Tiangong space station and the cloud forecast

![The daytime sky over Marrakesh](images/marrakesh.jpg)

**Paris, before dawn:** the ISS, the Moon, Venus, Mars, Jupiter and seven space missions

![The sky over Paris before dawn](images/paris.jpg)

The pictures show the calculated sky for 25 December 2026. The cloud section is hidden in Paris and Sydney.

## Set up on Windows 11

There is no .exe to run. Live Sky is a wallpaper package (a zip) for [Lively Wallpaper](https://github.com/rocksdanister/lively), a free, open-source app that shows web pages as wallpapers.

1. Install **Lively Wallpaper** from the Microsoft Store or from its [GitHub page](https://github.com/rocksdanister/lively/releases/latest), and open it.
2. Download **`live-sky-windows.zip`** from [Releases](https://github.com/Arthur-Dollinger/live-sky-wallpaper/releases/latest). Don't unzip it.
3. Drag the zip into the Lively window, then click **Live Sky** in the library to use it.
4. Set your location, in one of two ways:
   - **Automatic:** a box in the corner of the desktop asks to know your location. Lively forgets the answer at each restart, so first turn on **Disk cache** in Lively's wallpaper settings, and then choose **Allow**.
   - **Typed:** right-click Live Sky in Lively, choose **Customise**, switch off the device location, and type your place, latitude and longitude.
5. To have it every day, turn on starting with Windows in Lively's settings.

**To update:** download the new zip, delete Live Sky from Lively's library, and drag the new zip in.

**To remove:** delete Live Sky from Lively's library.

Tested with Lively 2.2.1 on Windows 11 and Windows Server 2025, using GitHub's test machines. Finding a real location has not been tested yet. Please open an issue if something is off.

## Set up on a Mac

There are two ways. The **Live Sky app** finds your location by itself, covers every screen and starts when you log in, but you install it from the Terminal. **Plash** is an app from the App Store that shows the browser version.

### The Live Sky app

It is built on your Mac by the installer, so there is no app to download. It needs macOS 12 or later.

1. Open **Terminal** and install Apple's free command line tools, if you don't have them:

   ```bash
   xcode-select --install
   ```

2. When that has finished, download and install Live Sky:

   ```bash
   git clone https://github.com/Arthur-Dollinger/live-sky-wallpaper.git
   cd live-sky-wallpaper
   ./mac/install.sh
   ```

3. Answer the questions. You can let it use your Mac's location, and you type a place as a fallback. If macOS asks, allow Live Sky to use your location.

**To update:** run `git pull` and then `./mac/install.sh` in the same folder. macOS may ask for your location again.

**To change your location:** run `./mac/install.sh` again.

**To remove:** run `./mac/uninstall.sh`.

The app has been tested on macOS 15, on Intel and Apple silicon, using GitHub's test machines. Finding a real location has not been tested yet. Please open an issue if something is off.

### With Plash instead

[Plash](https://sindresorhus.com/plash), a free app, shows the browser version as your wallpaper. The current Plash needs macOS 26.4 or later; its page also has older versions for older Macs.

1. Install **Plash** and open it. It appears in the menu bar.
2. Add a website in Plash with this address, changed to your place:

   ```
   https://arthur-dollinger.github.io/live-sky-wallpaper/?name=Oslo&lat=59.91&lon=10.75
   ```

3. If the Dock covers the panels, edit the website in Plash and put this in its **CSS** field. A bigger number moves them higher.

   ```css
   :root { --bottom: 100px !important; }
   ```

To click objects and open their pages, turn on **Browsing Mode** in Plash.

**To remove:** delete the website from Plash.

The page has been tested at MacBook screen sizes, but not yet inside Plash on a Mac. Please open an issue if something is off.

## Set up on Linux

Tested on Ubuntu 26.04 with GNOME 50 on Wayland. Other GNOME versions and desktops are not supported yet.

1. Install what it needs:

   ```bash
   sudo apt install git python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.1
   ```

2. Download and install Live Sky:

   ```bash
   git clone https://github.com/Arthur-Dollinger/live-sky-wallpaper.git
   cd live-sky-wallpaper
   ./install.sh
   ```

3. Answer the questions. You can let it use your computer's location, and you type a place as a fallback.
4. If you chose your computer's location, turn it on under **Settings > Privacy & Security > Location**.
5. Log out and back in. If Ubuntu asks to allow location access for Live Sky wallpaper, choose **Grant Access**.

**Super+F11** hides or shows the desktop icons.

**To update:** run `git pull` and then `./install.sh` in the same folder, and log out and back in.

**To change your location:** run `./install.sh` again, and log out and back in.

**To remove:** run `./uninstall.sh`.

A small GNOME extension is included because GNOME has no built-in support for live wallpapers. It keeps the sky behind your desktop icons. The Activities overview and lock screen still show your normal wallpaper.

### Finding your latitude and longitude

In Google Maps, right-click your place: the first number is the latitude and the second is the longitude.

## Several screens

Drawing the sky is nearly all of the work, about 99% of it in one test. So on Ubuntu and in the Mac app, screens with the same shape (aspect ratio) share one drawing: the largest screen draws the sky, and the others show a copy of its picture, resized if needed. A screen with a different shape needs its own drawing, because the layout and the amount of visible sky change. So does a screen less than 75% as wide as the largest one of its shape, to keep the text readable. On Ubuntu, so does the screen with the dock if the dock is at the bottom and the other screens have none.

What each extra 1920×1080 screen adds:

| | Before | Same shape | Different shape |
|---|---|---|---|
| **Ubuntu**, memory | 105 MB | 5 MB | 35 MB |
| **Ubuntu**, processor (share of one core) | 9% | 1% | 7% |
| **Mac app**, memory | 85 MB | about the same | same as before |
| **Mac app**, processor (share of one core) | 31% | 9 to 20% | same as before |

Projected totals on Ubuntu, where one screen uses about 170 MB and 10% of a core:

| Screens | Before | All the same shape | All different shapes |
|---|---|---|---|
| 2 | 275 MB, 19% | 175 MB, 11% | 205 MB, 17% |
| 3 | 380 MB, 28% | 180 MB, 12% | 240 MB, 24% |
| 4 | 485 MB, 37% | 185 MB, 13% | 275 MB, 31% |

On Ubuntu, up to three screens of the same shape and two of different shapes were measured, on simulated screens; the rest is calculated from those. The Mac was a test machine without a graphics card, so a real Mac should use less processor time. Your numbers will differ.

**On Windows**, Lively starts a separate copy of the wallpaper for every screen, and a wallpaper cannot change that. If you want Live Sky on all of them, choose **Duplicate** in Lively's screen layout. The screens then share one browser, whatever their shapes: in a test on Windows Server, each extra screen added about 110 MB instead of 155 MB. The processor work stays about the same.

## Languages

English, Portuguese, Spanish, French, German and Italian. Live Sky follows your system language. To choose another, use **Customise** in Lively, answer the installer's question on Linux or a Mac, or add `&lang=pt` to the address in your browser or in Plash.

The translations were written by Claude and have not all been checked by native speakers. Corrections are welcome in [lib/languages.js](lib/languages.js).

## Good to know

- **Never point binoculars or a telescope at the Sun** without a proper solar filter on the front. In daytime, nothing within 15° of the Sun is suggested.
- The equipment suggestions are estimates for a clear sky, and they ignore moonlight. When it is overcast, the list says so and the labels turn grey.

## Your location

- If you allow it, the wallpaper asks your device for its location **once, when it starts**. Once it has found you, it doesn't ask again until the next start. If your device can't find a position, the panel says so, and it tries again every couple of minutes.
- You can type a location instead and never share your device's location.
- Your position in the sky is calculated on your computer. Nothing about your location goes to NASA, CelesTrak or this project.
- The city name in the panel is the nearest city in a list that comes with the wallpaper, so it is looked up on your computer. Without GPS or known Wi-Fi networks, your device may only know your position to within 25 km or so, and a neighbouring city can appear. Type your location if that happens.
- For a place you type, the clock shows that city's time. The time zone comes with the cloud data, so with clouds turned off or no internet it shows your computer's time. If Live Sky uses your device's location, it always shows your computer's time.
- For cloud cover, the location is rounded to about 10 km and sent to [Open-Meteo](https://open-meteo.com/) every half hour. Turn this off under **Customise** in Lively, or by adding `weather: false` to `config.js` in `~/.local/share/live-sky/` on Ubuntu or `~/Library/Application Support/live-sky/` on a Mac.

## Updates

- The Windows version, the Mac app and the demo download sky data that this repository refreshes every six hours. The Ubuntu version downloads it from the sources below.

## Data and credits

- Positions and close approaches: [NASA/JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) and [CNEOS](https://cneos.jpl.nasa.gov/)
- Antenna activity: [NASA Deep Space Network Now](https://eyes.nasa.gov/apps/dsn-now/)
- Satellite orbits: [CelesTrak](https://celestrak.org/)
- Cloud cover: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0, free for non-commercial use)
- City names: [GeoNames](https://www.geonames.org/) (CC BY 4.0)
- Links for the stars: [Wikidata](https://www.wikidata.org/) (CC0)
- Star, constellation and Milky Way data: [d3-celestial](https://github.com/ofrohn/d3-celestial) by Olaf Frohn (BSD 3-Clause)
- Satellite calculations: [satellite.js](https://github.com/shashwatak/satellite-js) (MIT)

This project is not affiliated with or endorsed by NASA. Licensed under [MIT](LICENSE).

## How it was made

Designed and directed by Arthur Dollinger, with the code written by Claude Opus 5.6 at medium effort in Claude Code.
