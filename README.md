<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://cdn.thecarter.xyz/springforge/logo-white.svg">
  <img src="https://cdn.thecarter.xyz/springforge/logo-black.svg" alt="SpringForge logo" width="80" align="right">
</picture>

# SpringForge

**Your iPhone. Your layout. No Mac required.**

A fun little vibecoded project for organizing your iPhone home screen from Linux.

SpringForge uses libimobiledevice to communicate with SpringBoard over USB. Use the desktop editor to rearrange your apps, or connect an AI agent through MCP to plan a new layout.

> [!WARNING]
> SpringForge is experimental. Successfully tested on a physical iPhone running iOS 27.3.1 by the project maintainer. Compatibility with other iOS versions and devices is not yet verified.

## What you can do

| Desktop editor | MCP integration |
| --- | --- |
| Rearrange apps across pages | Inspect the current layout |
| Preview app icons | Propose app groups and folders |
| Create and edit supported folders | Generate cumulative layout previews |
| Undo and redo local edits | Review proposed changes before applying |
| Save and restore local backups | Retrieve installed app icons |

The dock is read-only. Widget rearrangement is limited to compatible existing widgets. Folder creation requires a compatible folder template, and the visual grid is approximate.

## Quick start

Install the dependencies on Fedora:

```sh
sudo dnf install gcc make pkgconf-pkg-config \
  libimobiledevice libimobiledevice-utils \
  libimobiledevice-devel libplist-devel usbmuxd \
  python3 python3-tkinter
```

Clone and build:

```sh
git clone https://github.com/carteraccs/Springforge.git
cd Springforge
make
```

Connect one unlocked iPhone over USB and approve the trust prompt.

```sh
idevicepair pair
python3 layout.py inspect
python3 gui.py
```

Stop if the inspected layout differs from your actual phone.

## Let Codex organize your apps

Set up the optional MCP server:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
codex mcp add springforge -- "$PWD/.venv/bin/python" "$PWD/server.py"
```

Try asking:

> Inspect my iPhone home screen and propose a layout that groups related apps. Don't apply any changes.

MCP tools generate previews, not device writes. Review changes in the desktop editor or explicitly apply a saved preview yourself:

```sh
python3 cli.py apply /absolute/path/to/preview.plist --confirm
```

Restore a compatible local backup:

```sh
python3 cli.py restore /absolute/path/to/backup.plist --confirm
```

## Under the hood

- **C:** native SpringBoard services bridge
- **Python:** layout validation, editing and backup management
- **Tkinter:** desktop editor
- **MCP:** optional agent integration

Backups stay local. Keep them private, and inspect your phone before retrying any failed write.

## Contributing

Bug reports, compatibility testing and pull requests are welcome. Run the offline test suite with:

```sh
python3 -m unittest discover -v
```

Licensed under the [MIT License](LICENSE).

[Report an issue](https://github.com/carteraccs/Springforge/issues) · [Releases](https://github.com/carteraccs/Springforge/releases)
