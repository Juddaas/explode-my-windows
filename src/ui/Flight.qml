pragma ComponentBehavior: Bound
import QtQuick

Item {
    id: flight
    required property real cx
    required property real cy
    required property real radius
    required property real progress
    readonly property real side: cx >= width/2 ? 1 : -1
    readonly property real distance: (side > 0 ? cx : width-cx) + 32
    readonly property real rise: Math.min(290, height*.22) * (cy < height*.31 ? -1 : 1)
    readonly property real pixel: Math.max(3, Math.min(5, Math.round(radius/105)))
    function px(t) { return cx - side * distance * (1-t) }
    function py(t) { return cy - rise * (1-t*t) + 24*Math.sin(t*2*Math.PI) }
    Repeater {
        model: 19
        Rectangle {
            required property int index
            readonly property real age: (index + (flight.progress*70)%1)/19
            readonly property real t: flight.progress - age*.38
            width: Math.round(flight.pixel*(1+age*3))
            height: width
            x: flight.px(t)-flight.side*flight.pixel*51-width/2
            y: flight.py(t)-width/2 + Math.sin(index*17)*age*13
            color: index%3 ? "#ebf5ff" : "#b2c9dc"
            opacity: .8*(1-age)
        }
    }
    Item {
        x: flight.px(flight.progress)
        y: flight.py(flight.progress)
        rotation: flight.side * Math.atan2(2*flight.rise*flight.progress+151*Math.cos(6.283*flight.progress),flight.distance)*180/Math.PI
        transform: Scale { xScale: flight.side*flight.pixel; yScale: flight.pixel }
        Canvas {
            id: sprite
            width: 58; height: 34; x: -57; y: -17
            antialiasing: false; smooth: false
            onPaint: {
                const c=getContext("2d")
                const ink="#23243c", red="#e43838", dark="#9d2541", sun="#ffbf3e"
                function rect(x,y,w,h,color) { c.fillStyle=color; c.fillRect(x,y,w,h) }
                function band(y,x,z,color) { rect(x,y,z-x,1,color) }
                // Swept far wing and tail fin.
                for(let i=0;i<11;i++){
                    const x=17+i, z=24+Math.floor(i*1.55)
                    band(1+i,x,z,ink)
                    if(i)band(1+i,x+1,z-1,i<3?sun:dark)
                }
                for(let i=0;i<12;i++){
                    const x=2+Math.floor(i/4),z=8+i
                    band(4+i,x,z,ink)
                    if(i)band(4+i,x+1,z-1,i<3?sun:red)
                }
                // Canopy.
                for(let i=0;i<7;i++){
                    const x=29-Math.min(i,4),z=37+Math.min(i,5)
                    band(6+i,x,z,ink)
                    if(i)band(6+i,x+1,z-1,i<3?"#c3fbff":"#4eb4df")
                }
                rect(34,7,1,6,ink);rect(29,8,2,1,"#ffffff")
                const left=[21,16,10,5,1,1,4,8,13,17,21,25,30]
                const right=[44,48,50,51,52,53,53,52,51,49,47,44,41]
                for(let i=0;i<left.length;i++){
                    band(11+i,left[i],right[i],ink)
                    if(i>0 && i<12)band(11+i,left[i]+1,right[i]-1,i<3?"#ff7950":i<8?red:dark)
                }
                rect(5,16,43,2,"#fff6d6");rect(46,13,3,7,sun)
                rect(6,9,3,2,"#fff6d6");rect(7,8,1,4,"#fff6d6")
                // Near wing.
                for(let i=0;i<14;i++){
                    const x=28-i,z=40-Math.round(i*1.46)
                    band(18+i,x,z,ink)
                    if(i && i<13)band(18+i,x+1,z-1,i>=10?sun:i===9?"#fff6d6":red)
                }
                rect(51,15,6,5,ink);rect(52,16,5,3,sun)
            }
        }
        Rectangle {
            x:-5; y:-10; width:2; height:20; color:"#273049"
            scale: 0.18 + .82*Math.abs(Math.cos(flight.progress*435))
            Rectangle { width:2; height:3; color:"#ffdc62" }
            Rectangle { y:17; width:2; height:3; color:"#ffdc62" }
        }
    }
}
