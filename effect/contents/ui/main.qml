import QtQuick
import org.kde.kwin as KWin

KWin.SceneEffect {
    delegate: Item {}
    KWin.DBusCall {
        id: request
        service: "org.local.ExplodeMyWindows.Dialog"
        path: "/Menu"
        dbusInterface: "org.local.ExplodeMyWindows.Dialog"
        method: "Activate"
        onFailed: console.warn("WindowBurst: D-Bus activation failed")
    }
    KWin.ShortcutHandler {
        name: "ExplodeMyWindowsActive"
        text: "Explode my windows! — Active window"
        sequence: "Ctrl+E"
        onActivated: {
            const w = KWin.Workspace.activeWindow
            if (!w || w.minimized || w.specialWindow || w.popupWindow || !(w.normalWindow || w.dialog)) return
            if (["plasmashell","kwin_wayland","kscreenlocker_greet","krunner"].includes(String(w.resourceClass))) return
            request.arguments = [String(w.internalId)]
            request.call()
        }
    }
    KWin.DBusCall {
        id: cannon
        service: "org.local.ExplodeMyWindows.Cannon"
        path: "/Cannon"
        dbusInterface: "org.local.ExplodeMyWindows.Cannon"
        method: "Toggle"
        onFinished: function(result) {
            if (result[0] === "start") nextShot.call()
        }
        onFailed: console.warn("ExplodeCannon: Toggle failed")
    }
    KWin.DBusCall {
        id: target
        service: cannon.service
        path: cannon.path
        dbusInterface: cannon.dbusInterface
        method: "Target"
        onFailed: console.warn("ExplodeCannon: Target failed")
    }
    KWin.DBusCall {
        id: nextShot
        service: cannon.service
        path: cannon.path
        dbusInterface: cannon.dbusInterface
        method: "Next"
        onFailed: console.warn("ExplodeCannon: Next failed")
        function windowUnderPointer(x, y, pid) {
            const ws = KWin.Workspace
            if (typeof ws.windowAt === "function") {
                const windows = ws.windowAt(Qt.point(x, y), 16)
                return windows.find(win => Number(win.pid) !== pid)
            }
            // Older KWin: walk the stack from the top, on this desktop only.
            if (ws.showingDesktop) return null
            const stack = ws.stackingOrder
            for (let i = stack.length - 1; i >= 0; --i) {
                const win = stack[i]
                if (Number(win.pid) === pid || win.minimized || win.hidden || win.deleted) continue
                if (win.desktops.length && !win.desktops.includes(ws.currentDesktop)) continue
                if (win.activities.length && !win.activities.includes(ws.currentActivity)) continue
                const g = win.frameGeometry
                if (x >= g.x && x < g.x + g.width && y >= g.y && y < g.y + g.height)
                    return win
            }
            return null
        }
        onFinished: function(result) {
            const data = result[0]
            if (!data || data === "stop") return
            if (data !== "wait") {
                const [x,y,pid,token] = data.split(",").map(Number)
                let uid = ""
                try {
                    // Skip only our own overlay. Never shoot through panels or menus.
                    const w = windowUnderPointer(x, y, pid)
                    if (w && !w.minimized && !w.specialWindow && !w.popupWindow &&
                            (w.normalWindow || w.dialog))
                        uid = String(w.internalId)
                } catch (e) {
                    console.warn("ExplodeCannon: windowAt failed", e)
                }
                target.arguments = [String(token), uid]
                target.call()
            }
            Qt.callLater(function() { nextShot.call() })
        }
    }
    KWin.ShortcutHandler {
        name: "ExplodeMyWindowsCannon"
        text: "Explode my windows! — Toggle cannon"
        sequence: "Ctrl+R"
        onActivated: {
            const p = KWin.Workspace.cursorPos
            cannon.arguments = [Math.round(p.x),Math.round(p.y)]
            cannon.call()
        }
    }
}
