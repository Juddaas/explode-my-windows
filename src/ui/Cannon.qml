import QtQuick
import org.kde.layershell as Layer
Window {
    id: win
    required property var output
    required property bool here
    property bool armed: false
    signal shot(int px,int py)
    signal cancelled()
    color: "transparent"
    flags: Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus
    Layer.Window.layer: Layer.Window.LayerOverlay
    Layer.Window.screen: output
    Layer.Window.scope: "burst-cannon"
    Layer.Window.exclusionZone: -1
    Layer.Window.keyboardInteractivity: Layer.Window.KeyboardInteractivityNone
    Layer.Window.anchors: Layer.Window.AnchorLeft | Layer.Window.AnchorTop | Layer.Window.AnchorRight | Layer.Window.AnchorBottom
    onArmedChanged: if (!armed) disappear.start()
    Timer { id: disappear; interval: 245; onTriggered: win.hide() }
    MouseArea {
        id: field
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.BlankCursor
        acceptedButtons: Qt.AllButtons
        onEntered: win.here=true
        onExited: win.here=false
        onClicked: mouse => {
            if (!win.armed) return
            if (mouse.button===Qt.RightButton) win.cancelled()
            if (mouse.button!==Qt.LeftButton || kick.running) return
            kick.start()
            win.shot(Math.floor(mouse.x),Math.floor(mouse.y))
        }
    }
    Item {
        x: win.armed && win.here ? 20 : -195
        y: win.height/2
        Behavior on x { NumberAnimation { duration: win.armed ? 350 : 215; easing.type: win.armed ? Easing.OutBack : Easing.InCubic } }
        Rectangle { x:-38; y:-52; width:74; height:104; radius:18; color:"#222039"; border.width:5; border.color:"#130f24" }
        Item {
            rotation: Math.atan2(field.mouseY-win.height/2,Math.max(3,field.mouseX-20))*180/Math.PI
            Item {
                id: tube
                SequentialAnimation {
                    id:kick
                    NumberAnimation { target:tube; property:"x"; to:-24; duration:55 }
                    NumberAnimation { target:tube; property:"x"; to:0; duration:205; easing.type:Easing.OutBack }
                }
                Rectangle { x:-10;y:-29;width:146;height:58;radius:12;color:"#141329" }
                Rectangle { x:-5;y:-24;width:134;height:48;radius:7
                    gradient: Gradient {
                        GradientStop { position:0; color:"#a8bbfb" }
                        GradientStop { position:0.23; color:"#657bc1" }
                        GradientStop { position:0.25; color:"#48528d" }
                        GradientStop { position:0.73; color:"#343669" }
                        GradientStop { position:0.75; color:"#242347" }
                    }
                }
                Repeater {
                    model:[56,76]
                    Rectangle { required property int modelData; x:modelData;y:-23;width:10;height:46;rotation:15;color:"#ffb940" }
                }
                Rectangle { x:105;y:-35;width:36;height:70;radius:9;color:"#f26940";border.width:5;border.color:"#141329" }
                Rectangle { x:112;y:-27;width:22;height:11;radius:4;color:"#ffcf69" }
                Rectangle { x:133;y:-25;width:14;height:50;radius:6;color:"#171328" }
                Text { x:134; y:-48; text:"✦"; color:"#ffe875"; font.pixelSize:80; opacity:Math.min(1,-tube.x/16) }
            }
        }
        Rectangle { x:-39;y:-39;width:78;height:78;radius:39;color:"#ff9141";border.width:6;border.color:"#15132b"
            Rectangle { anchors.centerIn:parent;width:47;height:47;radius:24;color:"#4b4575";border.width:5;border.color:"#241e42"
                Text { anchors.centerIn:parent;text:"★";color:"#ffe69a";font.pixelSize:29 }
            }
        }
    }
    Item {
        visible: field.containsMouse
        x:field.mouseX; y:field.mouseY
        Rectangle { anchors.centerIn:parent;width:32;height:32;radius:16;color:"transparent";border.width:4;border.color:"#22162c" }
        Rectangle { anchors.centerIn:parent;width:30;height:30;radius:15;color:"transparent";border.width:2;border.color:"#ffae45" }
        Repeater { model:4
            Item { required property int index; rotation:index*90
                Rectangle { x:9;y:-2;width:13;height:5;color:"white";border.color:"#261c38" }
            }
        }
        Rectangle { anchors.centerIn:parent;width:5;height:5;color:"#ff6838";border.color:"#291b36" }
    }
}
