import QtQuick 2.12

Rectangle {
    id: root
    color: "white"; border.color: "#dce4ee"; radius: 8
    property var samples: []
    property string title: "能量"
    property string xLabel: "更新次数"
    Canvas {
        id: canvas; anchors.fill: parent; anchors.margins: 8
        onPaint: {
            var c=getContext("2d"), left=64, top=35, pw=width-82, ph=height-75
            c.clearRect(0,0,width,height)
            if (pw<=0 || ph<=0) return
            c.fillStyle="#344054"; c.font="14px sans-serif"; c.fillText(root.title,left,19)
            var lo=0, hi=1, xmax=1
            if (root.samples.length) {
                lo=root.samples[0][1]; hi=lo
                for(var i=0;i<root.samples.length;i++){lo=Math.min(lo,root.samples[i][1]); hi=Math.max(hi,root.samples[i][1])}
                var pad=Math.max(0.15,(hi-lo)*0.12); lo-=pad; hi+=pad
                xmax=Math.max(1,root.samples[root.samples.length-1][0])
            }
            c.strokeStyle="#e6ebf2"; c.lineWidth=1
            for(var j=0;j<=4;j++){
                var y=top+j*ph/4
                c.beginPath();c.moveTo(left,y);c.lineTo(left+pw,y);c.stroke()
                c.fillText((hi-j*(hi-lo)/4).toFixed(2),2,y+4)
            }
            c.fillText("0",left,top+ph+19)
            c.fillText(String(xmax),left+pw-35,top+ph+19)
            c.fillText(root.xLabel,left+pw/2-35,height-1)
            c.strokeStyle="#2672c9"; c.lineWidth=2; c.beginPath()
            for(var k=0;k<root.samples.length;k++){
                var xx=left+pw*root.samples[k][0]/xmax, yy=top+ph*(hi-root.samples[k][1])/(hi-lo)
                if(k===0)c.moveTo(xx,yy);else c.lineTo(xx,yy)
            }
            c.stroke()
        }
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
    }
    onSamplesChanged: canvas.requestPaint()
    onTitleChanged: canvas.requestPaint()
}
