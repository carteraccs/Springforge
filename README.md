# SpringForge

A fun little vibecoded project for managing your iPhone's home screen on Linux. No Mac required.

Open-source, with optional Codex MCP integration.

**Experimental:** native compilation and physical iOS compatibility have not been verified. Do not apply changes until you have reviewed the layout and backed it up.

## Fedora setup

```sh
sudo dnf install gcc make pkgconf-pkg-config libimobiledevice libimobiledevice-utils libimobiledevice-devel libplist-devel usbmuxd python3 python3-tkinter
make
python3 -m venv .venv
.venv/bin/pip install 'mcp>=1.2,<2'
```

Connect exactly one trusted, unlocked iPhone over USB. Run `idevicepair pair`, then `python3 layout.py inspect`. Launch the editor with `python3 gui.py`.

## Codex

```sh
codex mcp add springforge -- "$PWD/.venv/bin/python" "$PWD/server.py"
```

MCP tools only create previews. Apply manually using `python3 cli.py apply FILE --confirm`; restore with `python3 cli.py restore FILE --confirm`. Backups are local and device-bound.

Folder creation requires an existing compatible folder template. Widgets can only be swapped with matching geometry. No new widgets or exact screen rendering. Native compilation and actual iOS behavior remain untested.
