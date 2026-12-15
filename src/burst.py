import os, signal, sys, re, wave, subprocess
from pathlib import Path
import dbus
from PyQt6.QtCore import Qt, QTimer, QUrl, QBuffer, QIODevice, QElapsedTimer
from PyQt6.QtMultimedia import QAudioSink, QAudioFormat, QtAudio
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtQml import QQmlApplicationEngine

base = Path(__file__).parent
app = QApplication(sys.argv[:1])
app.setQuitOnLastWindowClosed(False)
def sound(name):
    config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home()/".config")
    custom = config/"explode-my-windows"/name
    return custom if custom.is_file() else base/"audio"/name


kwin = dbus.Interface(dbus.SessionBus().get_object('org.kde.KWin', '/KWin'), 'org.kde.KWin')

def inspect(uid):
    if not re.fullmatch(r'\{[a-f0-9-]{36}\}', uid):
        raise ValueError('Invalid window ID.')
    w = kwin.getWindowInfo(uid)
    if not w or w.get('uuid') != uid or not w.get('localhost') or int(w.get('type', -1)) not in (0, 5):
        raise ValueError('This window has closed or is not a regular application window.')
    pid = int(w['pid'])
    proc = Path('/proc') / str(pid)
    if pid <= 1 or proc.stat().st_uid != os.getuid():
        raise ValueError('This process belongs to another user.')
    exe = (proc/'exe').resolve(strict=True)
    if exe.name in ('plasmashell','kwin_wayland','kwin_x11','systemd','Xwayland','ksmserver','kded6','dbus-broker'):
        raise ValueError('The plugin cannot close protected desktop services.')
    return pid, exe, w

def confirm(targets):
    box = QMessageBox()
    box.setWindowTitle('Explode my windows!')
    box.setIcon(QMessageBox.Icon.Warning)
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setText('Force quit this application?')
    names = '\n'.join(f'{exe.name}  ·  PID {pid}' for pid,(exe,fd) in targets.items())
    box.setInformativeText(names+'\n\nAll windows that belong to the listed processes will close. You will lose unsaved changes.')
    yes = box.addButton('Explode', QMessageBox.ButtonRole.DestructiveRole)
    plane = box.addButton('Airplane explosion', QMessageBox.ButtonRole.DestructiveRole)
    cancel = box.addButton('Cancel', QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(cancel)
    box.setEscapeButton(cancel)
    box.exec()
    if box.clickedButton() == plane:
        return 'plane'
    if box.clickedButton() == yes:
        return 'classic'
    return None

def run(ids, preview=False, airplane=False, cannon=False):
    targets, windows = {}, {}
    for uid in ids:
        pid, exe, w = inspect(uid)
        if pid not in targets:
            targets[pid] = (exe, os.pidfd_open(pid))
        windows[uid] = (pid, exe)
    if not preview and not cannon:
        choice = confirm(targets)
        if choice is None:
            return 0
        airplane = choice == 'plane'
    def validate():
        for uid, pair in windows.items():
            if inspect(uid)[:2] != pair:
                raise ValueError('The application has changed. Select the window again.')
    validate()
    infos = [inspect(uid)[2] for uid in windows]
    w = max(infos, key=lambda a: (not a['minimized'], int(a['width'])*int(a['height'])))
    cx, cy = int(w['x'])+int(w['width'])//2, int(w['y'])+int(w['height'])//2
    from PyQt6.QtCore import QPoint
    screen = app.screenAt(QPoint(cx,cy)) or app.primaryScreen()
    g = screen.geometry()
    engine = QQmlApplicationEngine()
    engine.setInitialProperties({'output':screen,'airplane':airplane,'cx':max(0,min(g.width(),cx-g.x())),
        'cy':max(0,min(g.height(),cy-g.y())), 'radius':max(180,min(660,int(w['width'])*0.46,int(w['height'])*0.68))})
    engine.load(QUrl.fromLocalFile(str(base/'ui/Blast.qml')))
    if not engine.rootObjects():
        raise ValueError('Could not load the effect.')
    window = engine.rootObjects()[0]
    def finish():
        if preview:
            return
        try:
            validate()
            for exe, fd in targets.values():
                signal.pidfd_send_signal(fd, signal.SIGKILL)
        except (OSError,ValueError,dbus.DBusException) as e:
            window.hide()
            QMessageBox.warning(None,'Explosion canceled',str(e))
            app.quit()
    window.done.connect(app.quit)
    window.setScreen(screen)
    if not airplane:
        # Keep audio device discovery off the animation and close path.
        try:
            subprocess.Popen(['/usr/bin/pw-play', '--volume=0.7', str(sound('blast.wav'))],
                             stdin=subprocess.DEVNULL, start_new_session=True)
        except OSError:
            pass
        window.show()
        QTimer.singleShot(0, finish)
        QTimer.singleShot(4000, app.quit)
        return app.exec()

    fmt = QAudioFormat()
    fmt.setSampleRate(48000)
    fmt.setChannelConfig(QAudioFormat.ChannelConfig.ChannelConfigStereo)
    fmt.setSampleFormat(QAudioFormat.SampleFormat.Int16)
    audio = QAudioSink(fmt)
    audio.setBufferSize(9600)
    audio.setVolume(0.7)
    buffer = QBuffer()
    try:
        with wave.open(str(sound('flight.wav'))) as track:
            buffer.setData(track.readframes(track.getnframes()))
        buffer.open(QIODevice.OpenModeFlag.ReadOnly)
    except (OSError, wave.Error):
        pass
    clock = QElapsedTimer()
    window.show()
    flight = QTimer()
    flight.setTimerType(Qt.TimerType.PreciseTimer)
    def advance():
        if not clock.isValid():
            if not window.isExposed():
                return
            if buffer.isOpen():
                audio.start(buffer)
            clock.start()
        elapsed = clock.elapsed()
        ms = audio.processedUSecs() / 1000
        # Continue silently if the output device disappears or stalls.
        if audio.state() == QtAudio.State.StoppedState or elapsed-ms > 650:
            audio.stop()
            ms = elapsed
        fraction = min(1.0,ms/7500)
        window.setProperty('fraction',fraction)
        if fraction >= 1:
            flight.stop()
            window.setProperty('arrived',True)
            finish()
    flight.timeout.connect(advance)
    flight.start(12)
    QTimer.singleShot(12000, app.quit)
    return app.exec()

if __name__ == '__main__':
    try:
        args=sys.argv[1:]
        preview=args[:1] in (['--preview'], ['--preview-plane'])
        cannon = len(args)==2 and args[0]=='--cannon'
        sys.exit(run(args[1:] if preview or cannon else args, preview, args[:1]==['--preview-plane'], cannon))
    except (OSError,ValueError,dbus.DBusException) as e:
        QMessageBox.warning(None,'Explosion canceled',str(e))
