import QtQuick 2.12

Rectangle {
    id: root
    color: "white"; radius: 8; border.color: "#dce4ee"
    property var states: [0,0,0]
    property var weights: [[0,1,-0.5],[1,0,0.8],[-0.5,0.8,0]]
    property int selected: -1
    Canvas {
        id: drawing; anchors.fill: parent; anchors.margins: 12
        onPaint: {
            var c=getContext("2d");c.clearRect(0,0,width,height)
            var pts=[[width/2,40],[48,height-45],[width-48,height-45]]
            var links=[[0,1],[0,2],[1,2]]
            c.font="12px sans-serif"
            for(var k=0;k<links.length;k++){
                var a=links[k][0],b=links[k][1],w=root.weights[a][b]
                c.strokeStyle=w>=0?"#7f9ec5":"#d59a55";c.lineWidth=2;c.setLineDash(w<0?[4,4]:[1,0])
                c.beginPath();c.moveTo(pts[a][0],pts[a][1]);c.lineTo(pts[b][0],pts[b][1]);c.stroke()
                var xx=(pts[a][0]+pts[b][0])/2, yy=(pts[a][1]+pts[b][1])/2
                c.fillStyle="white";c.fillRect(xx-28,yy-9,56,18)
                c.fillStyle="#526781";c.fillText("w"+(a+1)+(b+1)+"="+Number(w).toFixed(1),xx-27,yy+5)
            }
            c.setLineDash([1,0])
            for(var i=0;i<3;i++){
                c.fillStyle=root.states[i]===1?"#2672c9":"#f3f6fb"
                c.strokeStyle=i===root.selected?"#ef9c35":"#9fb3cd";c.lineWidth=i===root.selected?4:1
                c.beginPath();c.arc(pts[i][0],pts[i][1],26,0,2*Math.PI);c.fill();c.stroke()
                c.fillStyle=root.states[i]===1?"white":"#344054";c.font="20px sans-serif"
                c.fillText(String(root.states[i]),pts[i][0]-6,pts[i][1]+7)
                c.font="12px sans-serif";c.fillStyle="#526781"
                c.fillText("神经元"+(i+1),pts[i][0]-23,pts[i][1]+43)
            }
        }
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
    }
    onStatesChanged: drawing.requestPaint()
    onWeightsChanged: drawing.requestPaint()
    onSelectedChanged: drawing.requestPaint()
}
