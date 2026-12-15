"""Activate the confirmation dialog for the window selected by KWin."""
import subprocess
import sys
from pathlib import Path

import dbus.mainloop.pyqt6
import dbus.service
from PyQt6.QtCore import QCoreApplication, QTimer

dbus.mainloop.pyqt6.DBusQtMainLoop(set_as_default=True)
app = QCoreApplication(sys.argv[:1])
bus = dbus.SessionBus()
name = "org.local.ExplodeMyWindows.Dialog"


class Dialog(dbus.service.Object):
    child = None

    @dbus.service.method(name, in_signature="s", out_signature="", sender_keyword="sender")
    def Activate(self, uid, sender=None):
        if sender != bus.get_name_owner("org.kde.KWin"):
            return
        if self.child is not None and self.child.poll() is None:
            return
        idle.start(30000)
        script = Path(__file__).with_name("burst.py")
        self.child = subprocess.Popen([sys.executable, "-I", str(script), str(uid)])


idle = QTimer()
idle.timeout.connect(lambda: app.quit() if not dialog.child or dialog.child.poll() is not None else None)
dialog = Dialog(dbus.service.BusName(name, bus=bus), "/Menu")
idle.start(30000)
sys.exit(app.exec())
