#!/usr/bin/python -I
"""Per-user KWin effect installer for Arch Linux."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get("XDG_DATA_HOME") or Path.home()/".local/share")
ID = "explodemywindows"
EFFECT = DATA/"kwin/effects"/ID
SERVICE = DATA/"dbus-1/services"
MARK = ".explode-my-windows"
NAMES = {"Dialog": "dialog.py", "Cannon": "cannon.py"}


def service(kind):
    return SERVICE/f"org.local.ExplodeMyWindows.{kind}.service"


def check_paths():
    if not DATA.is_absolute() or any(c in str(DATA) for c in '"\\\n\r$' + chr(96)):
        sys.exit("Set XDG_DATA_HOME to an absolute path without special characters.")
    if EFFECT.is_symlink() or (EFFECT.exists() and not (EFFECT/MARK).is_file()):
        sys.exit(f"Path already in use: {EFFECT}")
    for kind in NAMES:
        path = service(kind)
        if path.is_symlink() or (path.exists() and not path.read_text().startswith("# "+ID+"\n")):
            sys.exit(f"Path already in use: {path}")


def configure(enabled):
    subprocess.run(["kwriteconfig6", "--file", "kwinrc", "--group", "Plugins",
                    "--key", ID+"Enabled", str(enabled).lower()], check=True)


def check():
    import dbus.mainloop.pyqt6
    from PyQt6 import QtWidgets, QtQuick, QtMultimedia, QtQml
    for cmd in ("pw-play", "kwriteconfig6", "qdbus6"):
        if not shutil.which(cmd):
            sys.exit(f"Could not find {cmd}. Check the dependencies in the README.")
    if not Path("/usr/lib/qt6/qml/org/kde/layershell/qmldir").exists():
        sys.exit("Install layer-shell-qt.")
    print("Python, Qt, and audio dependencies are available.")


def install():
    check()
    EFFECT.parent.mkdir(parents=True, exist_ok=True)
    SERVICE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=EFFECT.parent) as tmp:
        staged = Path(tmp)/ID
        shutil.copytree(ROOT/"effect", staged)
        lib = staged/"contents/lib"
        shutil.copytree(ROOT/"src", lib, ignore=shutil.ignore_patterns(
            "__pycache__", "*.pyc", "audio", "*.wav", "*.mp3"))
        (staged/MARK).write_text(ID)
        subprocess.run(["/usr/bin/python", "-I", lib/"sounds.py"], check=True)
        if EFFECT.exists():
            EFFECT.rename(Path(tmp)/"previous")
        try:
            staged.rename(EFFECT)
        except OSError:
            if (Path(tmp)/"previous").exists():
                (Path(tmp)/"previous").rename(EFFECT)
            raise
    for kind, script in NAMES.items():
        target = EFFECT/"contents/lib"/script
        service(kind).write_text(f'# {ID}\n[D-BUS Service]\nName=org.local.ExplodeMyWindows.{kind}\n'
                                 f'Exec=/usr/bin/python -I "{target}"\n')
    configure(True)
    print("Explode my windows! is installed. Log out of KDE and log back in.")


def uninstall():
    configure(False)
    if os.environ.get("DBUS_SESSION_BUS_ADDRESS") and shutil.which("qdbus6"):
        subprocess.run(["qdbus6", "org.kde.KWin", "/Effects", "unloadEffect", ID], check=False)
    for kind in NAMES:
        service(kind).unlink(missing_ok=True)
    if EFFECT.exists():
        shutil.rmtree(EFFECT)
    print("Plugin uninstalled. Log out of KDE and log back in.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["check", "install", "uninstall"])
    args = parser.parse_args()
    if os.geteuid() == 0:
        sys.exit("Run the installer as a regular user without sudo.")
    check_paths()
    {"install": install, "check": check, "uninstall": uninstall}[args.action]()
