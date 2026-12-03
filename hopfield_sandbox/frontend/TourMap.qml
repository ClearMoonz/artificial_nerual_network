import QtQuick 2.12

Rectangle {
    id: root
    color: "white"; border.color: "#dce4ee"; radius: 8
    property var cities: []
    property var candidate: []
    property var best: []
    property bool valid: false
    Canvas {
        id: map; anchors.fill: parent; anchors.margins: 8
        onPaint: {
            var c=getContext("2d");c.clearRect(0,0,width,height)
            if(!root.cities.length)return
            var xmin=root.cities[0][0],xmax=xmin,ymin=root.cities[0][1],ymax=ymin
            for(var i=0;i<root.cities.length;i++){
                xmin=Math.min(xmin,root.cities[i][0]);xmax=Math.max(xmax,root.cities[i][0])
                ymin=Math.min(ymin,root.cities[i][1]);ymax=Math.max(ymax,root.cities[i][1])
            }
            var scale=Math.min((width-84)/Math.max(1,xmax-xmin),(height-84)/Math.max(1,ymax-ymin))
            var ox=(width-(xmax-xmin)*scale)/2,oy=(height-(ymax-ymin)*scale)/2
            var pts=[]
            for(var j=0;j<root.cities.length;j++) pts.push([ox+(root.cities[j][0]-xmin)*scale,height-oy-(root.cities[j][1]-ymin)*scale])
            function drawRoute(route,color,lineWidth,dashed){
                if(!route.length)return
                c.strokeStyle=color;c.lineWidth=lineWidth;c.setLineDash(dashed?[5,5]:[1,0]);c.beginPath()
                for(var k=0;k<=route.length;k++){
                    var p=pts[route[k%route.length]]
                    if(k===0)c.moveTo(p[0],p[1]);else c.lineTo(p[0],p[1])
                }
                c.stroke();c.setLineDash([])
            }
            drawRoute(root.candidate,"#e59636",1.5,true)
            drawRoute(root.best,"#2672c9",3,false)
            c.font="15px sans-serif"
            for(var a=0;a<pts.length;a++){
                c.fillStyle="#163c66";c.beginPath();c.arc(pts[a][0],pts[a][1],5,0,Math.PI*2);c.fill()
                c.fillText(String(a+1),pts[a][0]+9,pts[a][1]-9)
            }
        }
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
    }
    onCitiesChanged: map.requestPaint()
    onCandidateChanged: map.requestPaint()
    onBestChanged: map.requestPaint()
}
