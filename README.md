# Explode my windows!

A KWin effect for **KDE Plasma 6 on Wayland**. Close an app with a pixel explosion centered on its window. Choose from three effects using two global shortcuts.

> [!WARNING]
> The effect sends `SIGKILL` to the app’s process. **All windows sharing that process will close, and you’ll lose any unsaved changes.** Cannon mode captures clicks across all monitors and fires without confirmation. Try it first with a separate app that has no important documents open.

## Controls

| Effect | How to use it | What happens |
| --- | --- | --- |
| 💥 Explosion | Press **Ctrl+E** and choose **Explode**. | The active app closes immediately with a pixel explosion and sound. |
| ✈️ Airplane | Press **Ctrl+E** and choose **Airplane explosion**. | A plane flies toward the window for 7.5 seconds. The app closes on impact. |
| 🕹️ Cannon | Press **Ctrl+R**, then **left-click** a window. | A cannon slides in from the edge of the screen. Each shot closes the selected app. Press **Ctrl+R** again or **right-click** to put the cannon away. |

## Install on Arch Linux

If you already cloned the repository into `~/explode-my-windows`, skip to [Update](#update).

Open Konsole and run the commands below. The first command updates your system and installs dependencies. Git then clones the [GitHub repository](https://github.com/Juddaas/explode-my-windows) into `~/explode-my-windows`. Only the package manager needs `sudo`.

```bash
sudo pacman -Syu --needed git python python-dbus python-pyqt6 qt6-declarative qt6-multimedia qt6-tools kconfig layer-shell-qt pipewire-audio &&
git clone https://github.com/Juddaas/explode-my-windows.git "$HOME/explode-my-windows" &&
cd "$HOME/explode-my-windows" &&
/usr/bin/python -I install.py install
```

If you previously used the `windowbursthotkey` or `burstcannon` effects, disable them in KDE System Settings to free up their shortcuts.

Save your work, log out of KDE, and log back in. Look for **Explode my windows!** under **Desktop Effects**.

To test the shortcuts without closing an app, press **Ctrl+E** in a regular window and choose **Cancel**. Then press **Ctrl+R** twice without clicking. The cannon should appear and disappear.

## Shortcuts and troubleshooting

**Ctrl+R** and **Ctrl+E** apply across your desktop. They may override shortcuts such as Reload or Search. To change them, open **System Settings → Keyboard → Shortcuts**, find **Explode my windows!** under **KWin**, and assign unused key combinations.

### Check whether KWin loaded the effect

```bash
qdbus6 org.kde.KWin /Effects isEffectLoaded explodemywindows
```

The expected result is `true`. If you see `false`, check that you’re running a Wayland session, enable the effect in KDE System Settings, and log out and back in.

The effect skips panels, the desktop, some system services, and windows whose processes it cannot verify. Some sandboxed apps may also be unavailable for selection.

### The cannon fires but the window stays open

[Update the plugin](#update), log out and back in, then try again on an empty test window. Run these commands to see your KWin version and window selection messages from the last five minutes.

```bash
kwin_wayland --version
journalctl --user -b --since "5 minutes ago" -o cat | grep -F ExplodeCannon
```

## Custom sounds

During installation, `src/sounds.py` generates stereo engine and explosion sounds. To use your own recordings, create the directory below and add **48 kHz, 16-bit stereo PCM WAV** files.

```bash
mkdir -p "${XDG_CONFIG_HOME:-$HOME/.config}/explode-my-windows"
```

- `blast.wav` plays for the standard explosion and the cannon.
- `flight.wav` covers the entire flight. **Include the explosion at 7.5 seconds** in the same track. The recommended total length is 8.27 seconds.

Changes take effect the next time an animation starts. Rename your custom files to restore the built-in sounds. Only publish recordings you have permission to distribute.

## Update

```bash
cd "$HOME/explode-my-windows" &&
git pull --ff-only &&
/usr/bin/python -I install.py install
```

Log out of KDE and log back in after updating.

If you cloned the project before the history rewrite and Git cannot fast-forward, keep your old folder as a backup. Rename it to an unused name and follow the [installation steps](#install-on-arch-linux) to get a fresh copy.

## Uninstall

Turn off cannon mode, run the commands below, then log out of KDE and log back in.

```bash
cd "$HOME/explode-my-windows" &&
/usr/bin/python -I install.py uninstall
```

The installer respects XDG directory settings. By default, it installs the effect in `~/.local/share/kwin/effects/explodemywindows`, adds two `org.local.ExplodeMyWindows.*.service` files in `~/.local/share/dbus-1/services`, and sets `explodemywindowsEnabled` in `kwinrc`.

Uninstalling disables the effect and removes its files and D-Bus service definitions. Your custom sounds and shortcut settings stay in place.

## License

[MIT](LICENSE). The repository includes the source code, QML graphics, and sound generator.
