pragma ComponentBehavior: Bound
import QtQuick
import org.kde.layershell as Layer
Window {
    id: win
    required property var output
    required property real cx
    required property real cy
    required property real radius
    required property bool airplane
    property bool arrived: !airplane
    property real fraction: 0
    signal done()
    color: "transparent"
    flags: Qt.FramelessWindowHint | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus
    Layer.Window.layer: Layer.Window.LayerOverlay
    Layer.Window.screen: output
    Layer.Window.scope: "application-burst"
    Layer.Window.exclusionZone: -1
    Layer.Window.keyboardInteractivity: Layer.Window.KeyboardInteractivityNone
    Layer.Window.anchors: Layer.Window.AnchorLeft | Layer.Window.AnchorTop | Layer.Window.AnchorRight | Layer.Window.AnchorBottom
    width: screen.width
    height: screen.height
    Flight {
        anchors.fill: parent
        cx: win.cx; cy: win.cy; radius: win.radius
        visible: !win.arrived
        progress: win.fraction
    }
    Timer {
        id: tick
        running: win.visible && win.arrived
        interval: 46
        repeat: true
        onTriggered: {
            if (!win.visible) return
            if (++canvas.frame > 17) { stop(); win.done(); return }
            canvas.requestPaint()
        }
    }
    Canvas {
        id: canvas
        visible: win.arrived
        property int frame: 0
        readonly property int unit: Math.max(3, Math.round(win.radius / 46))
        canvasSize: Qt.size(144,144)
        width: 144; height: width; scale: unit
        x: Math.round(win.cx - width/2); y: Math.round(win.cy - height/2)
        smooth: false
        antialiasing: false
        function disk(ctx, x, y, r, color, cutX, cutY, cutR) {
            ctx.fillStyle = color
            for(let j=-r;j<=r;j++) {
                const span = Math.floor(Math.sqrt(r*r-j*j))
                const gap = cutR*cutR-(j-cutY)*(j-cutY)
                if (gap <= 0) ctx.fillRect(x-span,y+j,2*span+1,1)
                else {
                    const d = Math.floor(Math.sqrt(gap))
                    const l = Math.min(span+1,cutX-d)
                    const h = Math.max(-span-1,cutX+d)
                    if (l > -span) ctx.fillRect(x-span,y+j,l+span,1)
                    if (h < span) ctx.fillRect(x+h+1,y+j,span-h,1)
                }
            }
        }
        onPaint: {
            const c=getContext("2d")
            const f=frame
            c.clearRect(0,0,144,144)
            const colors=["#494950","#66666a","#88888a","#aeaeaf","#cececf","#f0f0ef","#ffffff"]
            for(let i=0;i<38;i++) {
                const a=i*2.39996
                const t=f-(i%6)
                if (t<0 || t>=12) continue
                const d=(1-Math.pow(1-t/12,3))*(16+(37*i)%36)
                const x=Math.round(72+Math.cos(a)*d)
                const y=Math.round(72+Math.sin(a)*d-0.65*t)
                const r=Math.round((8+i%10)*Math.min(1,(t+1)/3)*(1-t/21))
                const cut=Math.max(0,Math.round((t-2)*r/6))
                const shade=i<17 ? Math.min(4,1+Math.floor(t/3)) : Math.max(2,6-Math.floor(t/4))
                disk(c,x,y,r,colors[shade],Math.round(-Math.cos(a)*4),Math.round(-Math.sin(a)*4),cut)
            }
            if(f<7) disk(c,72,72,9+f*4,"#fffef2",0,0,Math.max(0,(f-1)*7))
            for(let i=0;i<52;i++){
                const v=f-i%4
                if(v<0 || v>10) continue
                const a=3.88*i
                const d=(1-Math.pow(1-v/12,3))*(34+i%34)
                const size=1+Math.floor((10-v)/4)
                c.fillStyle=i%4===0 ? "#514944" : v<4 ? "#ffcd67" : "#ffffff"
                c.fillRect(Math.round(72+d*Math.cos(a)),Math.round(72+d*Math.sin(a)+v*v/14),size,size)
            }
        }
    }
}
