# 📦 Official List of Juka Packages

This repository contains the official list of **Juka Packages** that appear inside the Juka application.  
All packages are defined in **`packages.json`**, which the Juka runtime reads to display and manage available packages.

---

## 🗂 Editing `packages.json`

To add your own package, simply edit **`packages.json`** and append a new entry following the structure below.

Each package entry must include:

- **name** – Display name of the package  
- **author** – Creator or maintainer  
- **description** – Short explanation of what the package does  
- **date** – Release date (`YYYY-MM-DD`)  
- **version** – Package version  
- **dependencies** – Array of required packages (or empty array)  
- **mainfilename** – The `.sh` file that serves as the entry point  
- **download** – URL to the package repository or download location  
- **device** – Supported devices (`"all"` or list of specific devices, e.g. `trimui_smart_pro`, `trimui_smart_pro_s`, `trimui_brick`, `trimui_brick_pro`)

Optional fields:

- **icon** – HTTPS link to a picture shown on the package's card in the Juka store (PNG, JPG, WebP or BMP, **1 MB at most**). Packages without one show a letter tile. Link to the app's own icon in its GitHub repository, pinned to a commit so the link keeps working if files move:
  `https://raw.githubusercontent.com/<owner>/<repo>/<commit-sha>/<path>/icon.png`

  Icons for the games below are copied from each game's own zip and hosted in this repository's [`icons/`](icons) folder, because those games' upstream repos don't ship a matching icon file.

- **category** – The store shelf: `games`, `emulators`, `look`, `network`, `media`, `system` or `other`. Any other name creates a shelf of its own (e.g. `32Blit Games`). Without one the store guesses from the name and description.
- **screenshots** – Up to three HTTPS links to pictures (1 MB at most each) shown on the package's detail screen.
- **homepage** – Link to the project's page, shown on the package's detail screen.
- **featured** – `true` to rotate the package through the store's hero banner. Keep it to a handful.
- **sha256** and **size** – Lowercase SHA-256 and exact byte count of the download. The store checks the file against them before installing. Every download here is pinned to a release tag, so each entry carries them. Only use them for a download pinned to a release tag (`…/releases/download/<tag>/…`); a `releases/latest/download/…` link changes whenever the author publishes, which would make the check fail. Compute them with `sha256sum App.zip` and `stat -c %s App.zip`. `python3 scripts/check_updates.py` lists packages whose upstream has a newer tag than the one pinned.

### 📥 How a package installs

Every `download` must be a **direct link to a `.zip` file** (a GitHub release asset such as `…/releases/download/v1.0/App.zip`, or `…/releases/latest/download/App.zip`). The store downloads that URL as-is and unpacks it into its own `packages/` folder, so a link to a repository or a release *page* installs nothing useful. The zip should contain the app folder (with `config.json` and `launch.sh`) either at its top level or under `Apps/`. A NextUI / NX Redux / MinUI pak is accepted too (`pak.json` and `launch.sh` at the top, or a `<Name>.pak` folder, usually under `Tools/tg5040/`); JukaHub wraps it into a stock app on install, so such a package needs a JukaHub with pak support.

### ➕ Adding a package the easy way

```
python3 scripts/add_package.py https://github.com/<owner>/<repo>/releases/download/<tag>/App.zip \
    --author <owner> --category games --device trimui_brick --icon-url <pinned raw.githubusercontent.com link>
```

It downloads the zip, runs the deep checks, takes the name and description from the app's `config.json` (or a pak's `pak.json`), fills in `sha256`, `size` and `homepage`, and appends the entry in the file's exact layout. Add `--dry-run` to only preview it.

### ✔️ Checking your change

Run `python3 scripts/validate.py` before opening a pull request (add `--deep` to download and inspect every zip: valid archive, safe paths, an app folder with `config.json` and `launch.sh`, aarch64 binaries, and the `sha256`/`size` when listed). The same check runs on every pull request and weekly, so a link that goes dead is flagged.

### ✅ Example Entry

```json
[
  {
    "name": "Example",
    "author": "Juka",
    "description": "An example of a Juka package",
    "date": "2024-07-22",
    "version": "1.0",
    "dependencies": [],
    "mainfilename": "launch.sh",
    "download": "https://github.com/jukaLang/Example",
    "device": ["all"],
    "icon": "https://raw.githubusercontent.com/jukaLang/Example/<commit-sha>/icon.png"
  }
]
```

---

## ❌ Requesting Package Removal

If you would like a package removed from the official list, please **[submit a Pull Request](../../pulls)** that removes the relevant entry from `packages.json`.  
Include a brief reason for the removal in your PR description (e.g. deprecated, broken download link, author request).  
All removal requests will be reviewed by the maintainers before merging.

---

## 📋 Current Packages

> Every download is a direct `.zip` link. Most apps target the TrimUI **stock OS**; the `device` field lists the hardware each one supports.

### djware

| Name | Description |
|------|-------------|
| **Random Game** | Picks a random emulator and a matching ROM from your SDCARD and launches it. Configurable base directories for Roms and Emus via script edit. |
| **Max CPU** | Forces the device into Performance CPU governor mode and keeps it there even after resets or FN button presses. LEDs turn green on success. |
| **Reboot** | A simple app to restart the TrimUI Smart Pro quickly and cleanly from within the menu. |
| **Bootlogo Updater** | Replaces the startup boot image with a custom BMP file. Place a logo.bmp (max 1280x720, under 6 MB) on the root of SDCARD or UDISK and run this app to apply it. |

---

### SneakyTwitch

| Name | Description |
|------|-------------|
| **Config Backup & BGM Tools** | Four small apps in one download: Backup Config Files and Restore Config Files (PPSSPP, DraStic and RetroArch settings), BGM Start/Stop (toggle the active theme's background music) and BGM Swap (replace it with your own bgm.mp3 from the SD card root). Installing adds all four to Apps. |

---

### ahmadteeb

| Name | Description |
|------|-------------|
| **EmuDrop** | Feature-rich ROM downloader with built-in screen scraper for TrimUI Smart Pro and TrimUI Brick. Provides a sleek SDL2 controller-friendly interface to browse platforms and game libraries, search, download ROMs, and pull cover art from multiple sources. The release zip is the CrossMix-OS build; its launcher calls CrossMix's infoscreen helper for status messages, which are skipped where that helper is missing. |
| **DNS Changer** | Changes the DNS server settings on the TrimUI Smart Pro and TrimUI Brick. Useful for improving connectivity, bypassing region restrictions, or using custom DNS resolvers. Built with Python and SDL2 for a controller-friendly on-device UI. Its launcher calls CrossMix's infoscreen helper for status messages; they are skipped where that helper is missing. |

---

### hugorosario

| Name | Description |
|------|-------------|
| **BrickTools** | Collection of tools and system apps for the TrimUI Brick, built to match the stock theme's assets and fonts. Menus for utilities, network, user interface, LED control and system settings, and you can add your own entries in menu.json. Works with stock firmware and StockMix/CrossMix. Extract the release zip to the root of the SD card. |

---

### rommapp

| Name | Description |
|------|-------------|
| **Grout** | RomM client for retro handhelds. Connects to your RomM server over Wi-Fi so you can browse your library and download games straight to the device. Install on TrimUI stock OS by copying the Grout folder from the Grout-Trimui release zip into Apps. Tested on the TrimUI Brick and Smart Pro. |

---

### nlkcodenew

| Name | Description |
|------|-------------|
| **Trimui Terminal** | SDL2 terminal (a fork of SimpleTerminal) for the TrimUI Brick Pro and Smart Pro S, with a built-in bt-survey tool that checks whether the device could act as a Bluetooth gamepad for iPad, iPhone or Android. Brick Pro on stock OS is the primary target; the Smart Pro S uses the same binary but is not fully tested. Checks for updates on launch. |
| **Music Player** | Self-contained music player for the TrimUI Brick Pro on stock OS. Scans the SD card for WAV, MP3, OGG, FLAC and OPUS, and can browse and save tracks from shared Google Drive folders. Custom playlists, synced LRC lyrics, sleep timer, three-band equalizer, USB DAC and Bluetooth support. Bundles its own runtime and updates itself over verified TLS. |
| **Trimui Remote** | SSH access (dropbear) for the TrimUI Brick Pro and Smart Pro S on stock OS, for debugging and file transfer from a PC over Wi-Fi. |
| **Trimui GameSync** | Game-library manager for the TrimUI Brick Pro and Smart Pro S on stock OS. Browse the games on your card by system, add Google Drive folder links (a Drive API key is enough for link-shared folders), compare and sync them. Checks for updates on launch. |

---

### ro8inmorgan

| Name | Description |
|------|-------------|
| **LED Control** | Controls the LEDs on the TrimUI Brick: L and R switch between lights, D-pad up/down picks a setting, left/right changes its value. Quit with B rather than the power button so the background LED process stops cleanly. Works on stock OS, StockMix/CrossMix and MinUI; includes LCRemove.pak to uninstall. |

---

### josegonzalez

NextUI / MinUI paks. JukaHub turns a pak into a stock-OS app when it installs it (JukaHub's NextUI pak support), so these need a JukaHub that has it. They run with NextUI's launcher variables set and use the programs the pak ships; MIT licensed.

| Name | Description |
|------|-------------|
| **Syncthing (NextUI pak)** | Syncthing file sync: start and stop the service and pair devices to keep saves and ROMs in step. Needs Wi-Fi. |
| **HTTP Filebrowser (NextUI pak)** | Browse and manage the SD card from any browser on your network. Needs Wi-Fi. |
| **Terminal (NextUI pak)** | A terminal on the handheld, driven by the pad or a USB keyboard. |

---

### matweew

| Name | Description |
|------|-------------|
| **WPE Browser** | Full web browser (WPE WebKit) with GPU rendering, gamepad pointer, on-screen keyboard, USB keyboard/mouse, ad blocking, YouTube via hardware-decoded mpv and WebGL. About 147 MB; needs Wi-Fi. MIT licensed. |

---

### saivishnu2299

| Name | Description |
|------|-------------|
| **PocketLAB** | Offline space shooter (Starfall), an ESP32 USB board detector and a library for custom mini apps. Built for the Brick Pro on stock firmware (author tested on 1.1.1). MIT licensed. |

---

### joyrider3774

| Name | Description |
|------|-------------|
| **Blips (Smart Pro)** | Blips Playdate |
| **Blockdude (Smart Pro)** | Blockdude Playdate |
| **cglpSDL2 (Smart Pro)** | Crisp Games Library Portable |
| **Checkers (Smart Pro)** | Checkers Playdate |
| **Dynamate (Smart Pro)** | Dynamate Playdate |
| **Formula 1 G&W (Smart Pro)** | Formula 1 Game & Watch Playdate |
| **Mazethingie (Smart Pro)** | Mazethingie Playdate |
| **Playdoban (Smart Pro)** | Playdoban Playdate |
| **Puztrix (Smart Pro)** | Puztrix Playdate |
| **Puzzle Land (Smart Pro)** | Puzzle Land Playdate |
| **Retrotime (Smart Pro)** | Retrotime |
| **Rubido (Smart Pro)** | Rubido Playdate |
| **Waternet (Smart Pro)** | Waternet Playdate |
| **Worm (Smart Pro)** | Worm Playdate |
| **Znax (Smart Pro)** | Znax |
| **Blips (Brick)** | Blips Playdate |
| **Blockdude (Brick)** | Blockdude Playdate |
| **cglpSDL2 (Brick)** | Crisp Games Library Portable |
| **Checkers (Brick)** | Checkers Playdate |
| **Dynamate (Brick)** | Dynamate Playdate |
| **Formula 1 G&W (Brick)** | Formula 1 Game & Watch Playdate |
| **Mazethingie (Brick)** | Mazethingie Playdate |
| **Playdoban (Brick)** | Playdoban Playdate |
| **Puztrix (Brick)** | Puztrix Playdate |
| **Puzzle Land (Brick)** | Puzzle Land Playdate |
| **Retrotime (Brick)** | Retrotime |
| **Rubido (Brick)** | Rubido Playdate |
| **Waternet (Brick)** | Waternet Playdate |
| **Worm (Brick)** | Worm Playdate |
| **Znax (Brick)** | Znax |

---

### 32Blit games (ported by joyrider3774)

| Name | Description |
|------|-------------|
| **2048 (32Blit)** | 2048, a 32Blit SDK game by ArtemHarkusha (ArtemHarkusha/2048), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **32Blox (32Blit)** | 32Blox, a 32Blit SDK game by ahnlak-blit32 (ahnlak-blit32/32blox), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **4 in a Row (32Blit)** | 4 in a Row, a 32Blit SDK game by lummi01 (lummi01/32Blit-4_in_a_row), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Jumpy Squirrel (32Blit)** | Jumpy Squirrel, a 32Blit SDK game by ThePythonator (ThePythonator/Jumpy-Squirrel), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Ping (32Blit)** | Ping, a 32Blit SDK game by ThePythonator (ThePythonator/Ping), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Snake (32Blit)** | Snake, a 32Blit SDK game by lummi01 (lummi01/32Blit-Snake), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Solitaire (32Blit)** | Solitaire, a 32Blit SDK game by ThatOtherOtherBob (ThatOtherOtherBob/Solitaire), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Super Square Bros (32Blit)** | Super Square Bros, a 32Blit SDK game by ThePythonator (ThePythonator/Super-Square-Bros), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Tower Defense (32Blit)** | Tower Defense, a 32Blit SDK game by Blackhawk-TA (Blackhawk-TA/TowerDefense), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Alien Attack (32Blit)** | Alien Attack, a 32Blit SDK game by lummi01 (lummi01/32Blit-AlienAttack), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **A-Maze (32Blit)** | A-Maze, a 32Blit SDK game by andreban (andreban/32blit-a-maze), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Asteroids (32Blit)** | Asteroids, a 32Blit SDK game by lummi01 (lummi01/32Blit-Asteroids), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Super Blit Kart (32Blit)** | Super Blit Kart, a 32Blit SDK game by Daft-Freak (Daft-Freak/super-blit-kart), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Blit Racers (32Blit)** | Blit Racers, a 32Blit SDK game by shane-powell (shane-powell/blit-racers), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Bounce (32Blit)** | Bounce, a 32Blit SDK game by lummi01 (lummi01/32Blit-Bounce), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Cannonhead (32Blit)** | Cannonhead, a 32Blit SDK game by lummi01 (lummi01/32Blit-Cannonhead), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Save the Castle (32Blit)** | Save the Castle, a 32Blit SDK game by lummi01 (lummi01/32Blit-Save-the-Castle), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Dino (32Blit)** | Dino, a 32Blit SDK game by lummi01 (lummi01/32Blit-Dino), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Dodgeem (32Blit)** | Dodgeem, a 32Blit SDK game by lummi01 (lummi01/32Blit-Dodgeem), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Dots (32Blit)** | Dots, a 32Blit SDK game by Gadgetoid (Gadgetoid/32blit-dots), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Fourblock Descent (32Blit)** | Fourblock Descent, a 32Blit SDK game by Daft-Freak (Daft-Freak/fourblock-descent), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Game of Life (32Blit)** | Game of Life, a 32Blit SDK game by lummi01 (lummi01/32Blit-game-of-life), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Pitfall Harry (32Blit)** | Pitfall Harry, a 32Blit SDK game by lummi01 (lummi01/32Blit-Pitfall-Harry), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Indy 500 (32Blit)** | Indy 500, a 32Blit SDK game by lummi01 (lummi01/32Blit-Indy500), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Invader (32Blit)** | Invader, a 32Blit SDK game by lummi01 (lummi01/32Blit-Invader), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Jetpac (32Blit)** | Jetpac, a 32Blit SDK game by mikerr (mikerr/32blit-games), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Match 3 (32Blit)** | Match 3, a 32Blit SDK game by deckerego (deckerego/picosystem-demo), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Minesweeper (32Blit)** | Minesweeper, a 32Blit SDK game by ArtemHarkusha (ArtemHarkusha/minesweeper), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Missile Command (32Blit)** | Missile Command, a 32Blit SDK game by lummi01 (lummi01/32Blit-MissileCommand), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Rocks and Diamonds (32Blit)** | Rocks and Diamonds, a 32Blit SDK game by 32blit (32blit/rocks-and-diamonds), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Simon Says (32Blit)** | Simon Says, a 32Blit SDK game by lummi01 (lummi01/32Blit-SimonSays), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Snake Race (32Blit)** | Snake Race, a 32Blit SDK game by lummi01 (lummi01/32Blit-SnakeRace), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Sokoblit (32Blit)** | Sokoblit, a 32Blit SDK game by ahnlak-blit32 (ahnlak-blit32/sokoblit), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |
| **Tower (32Blit)** | Tower, a 32Blit SDK game by lummi01 (lummi01/32Blit-Tower), ported to the TrimUI by joyrider3774. Extract the zip into Apps. |

---

### AleWiccan

| Name | Description |
|------|-------------|
| **Calculator** | A simple on-screen calculator for the TrimUI Smart Pro, driven from the D-pad. Docs are in Spanish. |
| **FTP GUI** | Shows the device's IP and starts or stops its FTP server from an on-screen menu, with a screen for setting the root password. The server keeps running after you leave the app. Docs are in Spanish. |
| **Trimui Music** | Native music player for the TrimUI Smart Pro: MP3, FLAC, WAV, AAC/M4A, OGG/Opus and more, file browser, lyrics and a spectrum visualizer. Decoders are built in, so nothing else needs installing. Docs are in Spanish. |
| **Xbox Pad BT** | Turns the TrimUI Smart Pro into a Bluetooth HID gamepad that pairs with a PC, Mac, Android or Linux device, with no Wi-Fi or PC software. It is a generic HID pad, not an XInput Xbox controller. Docs are in Spanish. |

---

## 🙏 Credits

Thanks to everyone who builds and maintains these tools, including **djware**, **SneakyTwitch**, **ahmadteeb**, **hugorosario**, **rommapp**, **nlkcodenew**, **ro8inmorgan**, **saivishnu2299**, **matweew**, **josegonzalez**, **joyrider3774**, **AleWiccan**, and the 32Blit game authors credited in each game's source repository ([32blit_trimui](https://github.com/joyrider3774/32blit_trimui)).
