import QtQuick 2.12

Rectangle {
    id: root
    color: "white"; radius: 8; border.color: "#dce4ee"
    property var rows: []
    property int samples: 0
    Canvas {
        id: bars; anchors.fill: parent; anchors.margins: 8
        onPaint: {
            var c=getContext("2d");c.clearRect(0,0,width,height)
            var left=40,top=45,pw=width-left-10,ph=height-top-33
            if(pw<=0||ph<=0)return
            c.font="12px sans-serif";c.fillStyle="#2672c9";c.fillRect(left,10,10,10);c.fillStyle="#344054";c.fillText("解析概率",left+16,20)
            c.fillStyle="#dc9636";c.fillRect(left+106,10,10,10);c.fillStyle="#344054";c.fillText("采样频率",left+122,20)
            var ymax=0.2
            for(var i=0;i<root.rows.length;i++)ymax=Math.max(ymax,root.rows[i].exact*1.15,root.rows[i].empirical*1.15)
            c.strokeStyle="#e6ebf2";c.lineWidth=1
            for(var j=0;j<=4;j++){
                var y=top+j*ph/4;c.beginPath();c.moveTo(left,y);c.lineTo(left+pw,y);c.stroke()
                c.fillText((100*ymax*(1-j/4)).toFixed(0)+"%",0,y+4)
            }
            var slot=pw/8,bw=slot*0.3
            for(var k=0;k<root.rows.length;k++){
                var x=left+slot*k+slot*0.16
                c.fillStyle="#2672c9";var h=ph*root.rows[k].exact/ymax;c.fillRect(x,top+ph-h,bw,h)
                if(root.samples>0){c.fillStyle="#dc9636";h=ph*root.rows[k].empirical/ymax;c.fillRect(x+bw+2,top+ph-h,bw,h)}
                c.fillStyle="#526781";c.fillText(root.rows[k].label,left+slot*k+slot*0.13,top+ph+20)
            }
        }
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
    }
    onRowsChanged: bars.requestPaint()
    onSamplesChanged: bars.requestPaint()
}
