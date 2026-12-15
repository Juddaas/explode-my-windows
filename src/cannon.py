import os,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import dbus.mainloop.pyqt6, dbus.service
dbus.mainloop.pyqt6.DBusQtMainLoop(set_as_default=True)
from burst import app, inspect, base, QQmlApplicationEngine, QTimer, QUrl
from PyQt6.QtCore import QPoint
name='org.local.ExplodeMyWindows.Cannon'
bus=dbus.SessionBus()
class Cannon(dbus.service.Object):
    def __init__(self):
        super().__init__(dbus.service.BusName(name,bus=bus,do_not_queue=True),'/Cannon')
        self.engine=None
        self.active=False
        self.pending=None
        self.serial=0
        self.idle=QTimer()
        self.idle.setSingleShot(True)
        self.idle.timeout.connect(app.quit)
        self.idle.start(30000)
        self.limit=QTimer()
        self.limit.setSingleShot(True)
        self.limit.timeout.connect(self.timeout)
        self.waiter = None
        self.keepalive = QTimer()
        self.keepalive.setSingleShot(True)
        self.keepalive.timeout.connect(lambda: self.reply("wait"))
        app.screenRemoved.connect(lambda *_: self.close())
        bus.add_signal_receiver(self.lock,signal_name='ActiveChanged',dbus_interface='org.freedesktop.ScreenSaver')
    def lock(self,active):
        if active:self.close()
    def reply(self, value):
        if self.waiter:
            cb, self.waiter = self.waiter, None
            self.keepalive.stop()
            cb(value)

    def timeout(self):
        print("ExplodeCannon: no response to window selection", flush=True)
        self.pending = None

    def close(self):
        self.active=False
        self.limit.stop()
        self.pending = None
        self.reply("stop")
        if self.engine:
            for w in self.engine.rootObjects():w.setProperty('armed',False)
        self.idle.start(1200)
    @dbus.service.method(name,in_signature='dd',out_signature='s')
    def Toggle(self,x,y):
        if self.active:
            self.close()
            return "stop"
        self.idle.stop()
        if self.engine:
            for w in self.engine.rootObjects():w.hide()
            self.engine.deleteLater()
        self.engine=QQmlApplicationEngine()
        self.active=True
        screen=app.screenAt(QPoint(int(x),int(y))) or app.primaryScreen()
        for s in app.screens():
            g=s.geometry()
            self.engine.setInitialProperties(dict(output=s,width=g.width(),height=g.height(),here=s==screen))
            count=len(self.engine.rootObjects())
            self.engine.load(QUrl.fromLocalFile(str(base/'ui/Cannon.qml')))
            if len(self.engine.rootObjects())==count:
                self.close()
                return "stop"
            w=self.engine.rootObjects()[-1]
            w.setScreen(s)
            w.shot.connect(lambda a,b,g=g:self.fire(g.x()+a,g.y()+b))
            w.cancelled.connect(self.close)
            w.show()
            w.setProperty('armed',True)
        return "start"

    def fire(self, x, y):
        if not self.active or self.pending:
            return
        self.serial += 1
        self.pending = f"{int(x)},{int(y)},{os.getpid()},{self.serial}"
        self.limit.start(1500)
        self.reply(self.pending)

    # Keep one asynchronous request open while armed. No script loading per click.
    @dbus.service.method(name, in_signature="", out_signature="s",
                         async_callbacks=("ok", "error"), sender_keyword="sender")
    def Next(self, ok, error, sender=None):
        if not self.active or sender != bus.get_name_owner("org.kde.KWin"):
            ok("stop")
            return
        self.reply("stop")
        self.waiter = ok
        if self.pending:
            self.reply(self.pending)
        else:
            self.keepalive.start(10000)

    @dbus.service.method(name, in_signature="ss", out_signature="", sender_keyword="sender")
    def Target(self, token, uid, sender=None):
        if not self.active or not self.pending or token != str(self.serial):
            return
        if sender != bus.get_name_owner("org.kde.KWin"):
            return
        self.limit.stop()
        self.pending = None
        if not uid:
            print("ExplodeCannon: no eligible window at click", flush=True)
            return
        try:
            pid, exe, w = inspect(uid)
            if w["minimized"] or exe.name in ("kscreenlocker_greet", "krunner") or pid == os.getpid():
                return
            subprocess.Popen([sys.executable, "-I", str(base/"burst.py"), "--cannon", str(uid)],
                             start_new_session=True)
        except (OSError, ValueError, dbus.DBusException) as exc:
            print("ExplodeCannon: cannot select window:", exc, flush=True)

if __name__=='__main__':
    cannon=Cannon()
    sys.exit(app.exec())
