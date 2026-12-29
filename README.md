<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-white.svg">
    <img src="assets/logo-black.svg" alt="SpringForge" width="96">
  </picture>

  <h1>SpringForge</h1>
  <p>Your iPhone. Your layout. No Mac required.</p>
  <p>A fun little vibecoded project.</p>
  <a href="https://github.com/carteraccs/Springforge/issues">Issues</a> ·
  <a href="https://github.com/carteraccs/Springforge/releases">Releases</a> ·
  <a href="LICENSE">License</a>
</div>

## About

SpringForge is an experimental, open-source iPhone home screen manager for Linux. It connects to your iPhone over USB and lets you organize your apps without needing a Mac. It also integrates with Codex through MCP.

## Features

- Visual home screen editor with app icon previews
- App rearrangement, folder editing and batch layout proposals
- Limited widget rearrangement
- Local backups and manual restoration
- MCP tools for AI-assisted layout planning
- Explicit confirmation before applying changes

## Getting started

On Fedora:

```sh
sudo dnf install gcc make pkgconf-pkg-config libimobiledevice libimobiledevice-utils libimobiledevice-devel libplist-devel usbmuxd python3 python3-tkinter
git clone https://github.com/carteraccs/Springforge.git
cd Springforge
make
python3 -m venv .venv
.venv/bin/pip install 'mcp>=1.2,<2'
```

Connect one unlocked iPhone over USB and approve the trust prompt.

```sh
idevicepair pair
python3 layout.py inspect
python3 gui.py
```

Stop if the inspected layout differs from your actual phone.

## AI integration

```sh
codex mcp add springforge -- "$PWD/.venv/bin/python" "$PWD/server.py"
```

Ask Codex to inspect your layout and propose a batch of changes. MCP tools only create previews. Review the preview in the GUI or apply manually:

```sh
python3 cli.py apply /absolute/path/to/preview.plist --confirm
python3 cli.py restore /absolute/path/to/backup.plist --confirm
```

## Development

SpringForge is experimental. Native compilation, live device operation and iOS 27 compatibility remain unverified. Folder creation requires a compatible existing template; widgets can only be swapped with matching geometry. The visual grid is approximate, and the dock is read-only. Keep local backups private. Do not retry a failed write without inspecting your phone.

Run offline tests with `python3 -m unittest discover`.

## Stay updated

Report bugs or suggest features through [GitHub Issues](https://github.com/carteraccs/Springforge/issues).
