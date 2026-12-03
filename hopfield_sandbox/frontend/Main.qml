import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.12

ApplicationWindow {
    id: window
    objectName: "sandboxWindow"
    visible: true; width: 1360; height: 940; minimumWidth: 1050; minimumHeight: 740
    title: "神经网络沙箱 · Hopfield / TSP / 三神经元 BM"
    color: "#f4f7fb"; font.family: "Microsoft YaHei"; font.pixelSize: 14
    Rectangle { anchors.fill: parent; color: "#f4f7fb"; z: -1 }
    property var d: lab.discrete
    property var t: lab.tsp
    readonly property real sidebarWidth: Math.round(Math.max(330, Math.min(440, width * 0.27)))
    function bounded(value, low, high) { return Math.max(low, Math.min(high, value)) }
    function num(value, digits) { return value===undefined ? "—" : Number(value).toFixed(digits) }
    function stateString(state) { return state ? state.map(function(v){return v>0?"+1":"−1"}).join(" ") : "" }
    function tourString(route) { return route && route.length ? route.map(function(v){return v+1}).concat([route[0]+1]).join(" → ") : "尚无合法路线" }
    header: ToolBar {
        RowLayout {
            anchors.fill: parent; anchors.leftMargin: 18; anchors.rightMargin: 18
            Label { text: "HOPFIELD LAB"; font.bold: true; font.pixelSize: 20; color: "#204b7b" }
            TabBar {
                id: tabs; objectName: "tabs"; Layout.fillWidth: true
                onCurrentIndexChanged: {
                    if (currentIndex===2) Qt.callLater(function(){
                        if (bmLoader.source.toString()==="") bmLoader.source=Qt.resolvedUrl("BMPage.qml")
                    })
                }
                TabButton { text: "① 离散网络 · 吸引子" }
                TabButton { text: "② 连续网络 · TSP" }
                TabButton { text: "③ 三神经元 BM · 热平衡" }
            }
            Button { text: "导出实验结果"; onClicked: tabs.currentIndex===2 ? bmLab.exportResults() : lab.exportResults() }
        }
    }
    footer: Rectangle {
        color: "#e9eff7"; height: Math.max(44,noticeLabel.implicitHeight+18)
        Label { id: noticeLabel; anchors.fill: parent; anchors.margins: 9; text: tabs.currentIndex===2 ? bmLab.notice : lab.notice; wrapMode: Text.Wrap; color: "#274461" }
    }
    StackLayout {
        anchors.fill: parent; anchors.margins: 14; currentIndex: tabs.currentIndex
        RowLayout {
            spacing: 16
            ScrollView {
                id: discreteSettings; objectName: "discreteSettings"
                Layout.preferredWidth: window.sidebarWidth; Layout.minimumWidth: window.sidebarWidth; Layout.maximumWidth: window.sidebarWidth; Layout.fillHeight: true
                contentWidth: availableWidth
                ColumnLayout {
                    width: discreteSettings.availableWidth; spacing: 10
                    Label { text: "离散模型设置"; font.pixelSize: 20; font.bold: true }
                    ComboBox {
                        id: demo; objectName: "discreteDemo"; Layout.fillWidth: true
                        model: ["4节点 · 两组耦合（全部16初态）", "5×5图案 · 记忆 A", "5×5图案 · 记忆 X"]
                        enabled: !lab.enumerating
                        onActivated: lab.loadDemo(currentIndex)
                    }
                    Label { text: "权值矩阵 W（对称、对角线为0）" }
                    ScrollView {
                        Layout.fillWidth: true; Layout.preferredHeight: window.bounded(discreteSettings.availableHeight * 0.19, 145, 205)
                        TextArea { id: weights; selectByMouse: true; font.family: "Consolas"; font.pixelSize: 12; wrapMode: TextArea.NoWrap; enabled: !d.running && !lab.enumerating }
                    }
                    Label { text: "阈值 θ（空白表示全部为0）" }
                    TextField { id: thresholds; Layout.fillWidth: true; enabled: !d.running && !lab.enumerating; selectByMouse: true }
                    Label { text: "初始状态（仅 -1 / +1）" }
                    TextField { id: initial; objectName: "initialState"; Layout.fillWidth: true; enabled: !d.running; selectByMouse: true }
                    GridLayout {
                        columns: 2; Layout.fillWidth: true
                        Label { text: "更新顺序" }
                        ComboBox { id: order; Layout.fillWidth: true; model: ["固定 1→N", "每轮随机排列"] }
                        Label { text: "随机种子" }
                        TextField { id: dseed; text: "42"; Layout.fillWidth: true }
                    }
                    Button {
                        text: "应用设置 / 重置轨迹"; Layout.fillWidth: true; enabled: !lab.enumerating
                        onClicked: lab.applyDiscrete(weights.text,thresholds.text,initial.text,order.currentIndex,dseed.text)
                    }
                    Label { text: "修改参数后点击上面的“应用设置”。"; color: "#66768a"; font.pixelSize: 12 }
                    RowLayout {
                        TextField { id: noise; text: "20"; Layout.preferredWidth: 65 }
                        Label { text: "% 翻转" }
                        Button { text: "加入噪声"; enabled: !d.running && !lab.enumerating; onClicked: lab.addNoise(noise.text,dseed.text) }
                        Button { text: "随机初态"; enabled: !d.running && !lab.enumerating; onClicked: lab.randomState(dseed.text) }
                    }
                    Label { text: "更新间隔（毫秒）：" + Math.round(delay.value) }
                    Slider { id: delay; from: 30; to: 1000; value: 300; Layout.fillWidth: true; onMoved: lab.setDiscreteDelay(Math.round(value)) }
                    RowLayout {
                        Button { text: "单步"; objectName: "discreteStep"; enabled: !d.running && !d.stable; onClicked: lab.stepDiscrete() }
                        Button { text: d.running ? "暂停" : "自动运行"; objectName: "discreteRun"; enabled: !d.stable; onClicked: lab.toggleDiscrete() }
                    }
                    Button { text: lab.enumerating ? "枚举中…" : "枚举全部初态 / 吸引域"; objectName: "enumerateButton"; Layout.fillWidth: true; enabled: !lab.enumerating; onClicked: lab.enumerateBasins() }
                    Label { text: "N≤12才枚举；固定顺序，从节点1开始。\n图案模式可点击右侧格子手动翻转。\n蓝色=+1，白色=−1，橙框=刚更新节点。"; wrapMode: Text.Wrap; Layout.fillWidth: true; color: "#66768a"; font.pixelSize: 12 }
                }
            }
            ScrollView {
                id: discreteRight; Layout.fillWidth: true; Layout.fillHeight: true; contentWidth: availableWidth
            ColumnLayout {
                id: discreteContent; objectName: "discreteContent"
                width: Math.min(discreteRight.availableWidth, 1240); height: implicitHeight; x: Math.max(0,(discreteRight.availableWidth-width)/2); spacing: 10
                Label { text: d.stable ? "已到达吸引子（稳定固定点）" : "异步状态演化：每次只更新一个节点"; Layout.fillWidth: true; wrapMode: Text.Wrap; color: d.stable ? "#19734b" : "#204b7b"; font.pixelSize: 21; font.bold: true }
                Label { text: "能量 E = " + num(d.energy,5) + "    更新 " + d.steps + " 次    完整扫描 " + d.sweeps + " 轮    " + d.match; Layout.fillWidth: true; wrapMode: Text.Wrap }
                RowLayout {
                    Layout.fillWidth: true; Layout.preferredHeight: stateCard.cardSide; spacing: 16
                    Rectangle {
                        id: stateCard; objectName: "stateCard"
                        readonly property real cardSide: window.bounded(discreteContent.width * 0.27,210,290)
                        Layout.preferredWidth: cardSide; Layout.preferredHeight: cardSide
                        Layout.minimumWidth: cardSide; Layout.maximumWidth: cardSide
                        Layout.minimumHeight: cardSide; Layout.maximumHeight: cardSide
                        color: "white"; border.color: "#dce4ee"; radius: 8
                        Grid {
                            anchors.centerIn: parent; columns: d.columns || 2; spacing: 3
                            Repeater {
                                model: d.state || []
                                Rectangle {
                                    objectName: "stateCell" + index
                                    width: Math.floor((stateCard.width-38-3*((d.columns||2)-1))/(d.columns||2)); height: width
                                    color: modelData>0 ? "#2672c9" : "#f4f7fb"
                                    border.width: index===d.last ? 3 : 1; border.color: index===d.last ? "#ef9c35" : "#b9c7d8"
                                    Label { anchors.centerIn: parent; text: d.n<=12 ? (modelData>0?"+1":"−1") : ""; color: modelData>0 ? "white" : "#344054"; font.pixelSize: window.bounded(parent.width * 0.25,18,26) }
                                    MouseArea { anchors.fill: parent; enabled: !d.running; onClicked: lab.flipCell(index) }
                                }
                            }
                        }
                    }
                    ColumnLayout {
                        Layout.fillWidth: true; Layout.fillHeight: true
                        Label { text: "当前状态"; font.bold: true }
                        Label { text: stateString(d.state); Layout.fillWidth: true; wrapMode: Text.Wrap; font.family: "Consolas" }
                        Label { text: d.last>=0 ? "刚更新节点："+(d.last+1)+"；净输入 h="+num(d.field,5) : "等待第一次更新"; wrapMode: Text.Wrap; Layout.fillWidth: true }
                        Label { text: "h>0 → +1；h<0 → −1；h=0 → 保持\n完整一轮无变化后确认稳定。"; color: "#66768a"; wrapMode: Text.Wrap; Layout.fillWidth: true }
                    }
                }
                EnergyPlot {
                    objectName: "discretePlot"; Layout.fillWidth: true
                    readonly property real panelHeight: window.bounded(discreteContent.width / 3,220,360)
                    Layout.preferredHeight: panelHeight; Layout.minimumHeight: panelHeight; Layout.maximumHeight: panelHeight
                    samples: d.history || []; title: "离散能量 E（逐节点记录，允许平台）"
                }
                Label { text: "吸引子与吸引域 · 点击行可查看初态"; font.bold: true }
                ListView {
                    id: basinList; objectName: "basinList"; Layout.fillWidth: true; visible: lab.basins.length>0
                    readonly property real panelHeight: Math.min(192,lab.basins.length*32)
                    Layout.preferredHeight: panelHeight; Layout.minimumHeight: panelHeight; Layout.maximumHeight: panelHeight
                    clip: true; model: lab.basins
                    delegate: Rectangle {
                        width: basinList.width; height: 32; color: index===basinList.currentIndex ? "#dceafa" : index%2 ? "#edf2f8" : "white"
                        Label { anchors.verticalCenter: parent.verticalCenter; anchors.left: parent.left; anchors.leftMargin: 8; text: "[ "+stateString(modelData.state)+" ]   E="+num(modelData.energy,4)+"   吸引域："+modelData.count+" 个初态" }
                        MouseArea { anchors.fill: parent; onClicked: basinList.currentIndex=index }
                    }
                    ScrollBar.vertical: ScrollBar {}
                }
                ScrollView {
                    Layout.fillWidth: true; Layout.preferredHeight: lab.basins.length>0 ? 65 : 48
                    TextArea {
                        readOnly: true; selectByMouse: true; wrapMode: TextArea.Wrap; font.pixelSize: 12
                        text: basinList.currentIndex>=0 && lab.basins.length>basinList.currentIndex ? lab.basins[basinList.currentIndex].initials.slice(0,64).map(function(v){return "["+stateString(v)+"]"}).join("  ") + (lab.basins[basinList.currentIndex].count>64 ? "（仅列出前64个）" : "") : "点击“枚举全部初态”查看结果。随机更新的吸引域不作确定性统计。"
                    }
                }
            }
            }
        }
        RowLayout {
            spacing: 16
            ScrollView {
                id: tspSettings; objectName: "tspSettings"
                Layout.preferredWidth: window.sidebarWidth; Layout.minimumWidth: window.sidebarWidth; Layout.maximumWidth: window.sidebarWidth; Layout.fillHeight: true
                contentWidth: availableWidth
                ColumnLayout {
                    width: tspSettings.availableWidth; spacing: 10
                    Label { text: "Hopfield–Tank 设置"; font.pixelSize: 20; font.bold: true }
                    ComboBox { id: cityDemo; objectName: "cityDemo"; Layout.fillWidth: true; model: ["4城市 · 单位正方形", "8城市 · 固定示例", "10城市 · 随机固定示例"]; currentIndex: 1; onActivated: lab.loadCities(currentIndex) }
                    Label { text: "城市坐标（每行 x,y，3～20城市）" }
                    ScrollView {
                        Layout.fillWidth: true; Layout.preferredHeight: window.bounded(tspSettings.availableHeight * 0.19,145,205)
                        TextArea { id: cities; objectName: "cityData"; selectByMouse: true; font.family: "Consolas"; enabled: !t.running }
                    }
                    GridLayout {
                        columns: 2; Layout.fillWidth: true
                        Label { text: "约束 / 二值化 A" }
                        TextField { id: penalty; text: "2.0"; Layout.fillWidth: true }
                        Label { text: "距离权重 D" }
                        TextField { id: distance; text: "1.0"; Layout.fillWidth: true }
                        Label { text: "温度 T" }
                        TextField { id: temp; text: "0.02"; Layout.fillWidth: true }
                        Label { text: "最大积分步长" }
                        TextField { id: dt; text: "0.1"; Layout.fillWidth: true }
                        Label { text: "每次迭代数" }
                        TextField { id: iterations; text: "800"; Layout.fillWidth: true }
                        Label { text: "随机初始化次数" }
                        TextField { id: restarts; text: "8"; Layout.fillWidth: true }
                        Label { text: "随机种子" }
                        TextField { id: tseed; text: "42"; Layout.fillWidth: true }
                    }
                    Button { text: "应用坐标与参数 / 重置"; objectName: "tspPrepare"; Layout.fillWidth: true; onClicked: lab.prepareTsp(cities.text,penalty.text,distance.text,temp.text,dt.text,iterations.text,restarts.text,tseed.text) }
                    Label { text: "动画速度：每帧 " + Math.round(speed.value) + " 次积分" }
                    Slider { id: speed; from: 1; to: 100; value: 10; stepSize: 1; Layout.fillWidth: true; onMoved: lab.setTspSpeed(Math.round(value)) }
                    RowLayout {
                        Button { text: "单步"; objectName: "tspStep"; enabled: !t.running && !t.finished; onClicked: lab.stepTsp() }
                        Button { text: t.running ? "暂停" : "开始 / 继续"; objectName: "tspRun"; enabled: !t.finished; onClicked: lab.toggleTsp() }
                    }
                    Button { text: "计算精确最优解作对照（≤10城市）"; objectName: "exactButton"; Layout.fillWidth: true; enabled: t.n<=10; onClicked: lab.exactTsp() }
                    Label { text: "连续状态：0≤v≤1，阈值为0.5。\n每行、每列恰好一个1才是合法路线。\n不进行路径修复或2-opt；多次初始化保留最佳合法路线。"; Layout.fillWidth: true; wrapMode: Text.Wrap; color: "#66768a"; font.pixelSize: 12 }
                }
            }
            ScrollView {
                id: tspRight; Layout.fillWidth: true; Layout.fillHeight: true; contentWidth: availableWidth
            ColumnLayout {
                id: tspContent; objectName: "tspContent"
                width: Math.min(tspRight.availableWidth,1240); height: implicitHeight; x: Math.max(0,(tspRight.availableWidth-width)/2); spacing: 10
                Label { text: t.finished ? "本次实验结束" : "连续网络演化 · 路径约束与距离优化"; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 21; font.bold: true; color: "#204b7b" }
                Label { text: "初始化 "+t.restart+" / "+t.restarts+"    当前迭代 "+t.iteration+" / "+t.iterations+"    当前阈值解："+(t.valid?"合法":"不合法")+"（违规行/列 "+t.violations+"）"; wrapMode: Text.Wrap; Layout.fillWidth: true; color: t.valid ? "#19734b" : "#98601b" }
                RowLayout {
                    readonly property real rowHeight: window.bounded(tspContent.width * 0.43,345,480)
                    Layout.fillWidth: true; Layout.preferredHeight: rowHeight
                    Layout.minimumHeight: rowHeight; Layout.maximumHeight: rowHeight; spacing: 14
                    TourMap { objectName: "tourMap"; Layout.fillWidth: true; Layout.fillHeight: true; Layout.minimumWidth: 300; cities: t.cities || []; candidate: t.route || []; best: t.bestRoute || []; valid: t.valid || false }
                    ColumnLayout {
                        id: matrixPanel
                        readonly property real matrixSide: window.bounded(tspContent.width * 0.28,215,300)
                        Layout.preferredWidth: matrixSide
                        Layout.minimumWidth: matrixSide; Layout.maximumWidth: matrixSide; Layout.fillWidth: false
                        Label { text: "神经元状态矩阵"; font.bold: true }
                        Label { text: "行=城市，列=访问位置；深色接近1"; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 11 }
                        Grid {
                            id: heatmap; objectName: "heatmap"; Layout.preferredWidth: matrixPanel.matrixSide; Layout.maximumWidth: matrixPanel.matrixSide; columns: t.n || 1; spacing: 1
                            Repeater {
                                model: t.values || []
                                Rectangle {
                                    objectName: "heatCell" + index
                                    width: Math.floor(matrixPanel.matrixSide/(t.n||1))-1; height: width
                                    color: Qt.rgba(1-0.85*modelData,1-0.55*modelData,1-0.2*modelData,1)
                                    border.color: "#dae1ec"
                                    Label { anchors.centerIn: parent; text: t.n<=10 ? Number(modelData).toFixed(1) : ""; font.pixelSize: 9; color: modelData>0.65 ? "white" : "#345" }
                                    MouseArea { id: hover; anchors.fill: parent; hoverEnabled: true }
                                    ToolTip.visible: hover.containsMouse
                                    ToolTip.text: "城市"+(Math.floor(index/t.n)+1)+" / 位置"+(index%t.n+1)+"："+Number(modelData).toFixed(5)
                                }
                            }
                        }
                        Label { text: "橙色虚线：当前逐列最大值候选\n蓝色实线：迄今最佳合法路线\n虚线可能重复或遗漏城市。"; wrapMode: Text.Wrap; Layout.fillWidth: true; font.pixelSize: 12; color: "#66768a" }
                    }
                }
                Label { text: "最佳合法长度："+(t.bestLength>=0?num(t.bestLength,4):"尚未找到")+"    发现合法解的初始化："+t.validRestarts+" 次"; font.bold: true }
                Label { text: tourString(t.bestRoute); Layout.fillWidth: true; wrapMode: Text.Wrap; color: "#204b7b" }
                Label { text: "精确最优："+(t.exactLength>=0?num(t.exactLength,4):"未计算")+"    最佳路线相对差距："+(t.gap>=-0.000001 && t.exactLength>=0 && t.bestLength>=0 ? num(Math.max(0,t.gap),2)+"%" : "—"); Layout.fillWidth: true; wrapMode: Text.Wrap }
                EnergyPlot {
                    objectName: "tspPlot"; Layout.fillWidth: true
                    readonly property real panelHeight: window.bounded(tspContent.width / 4,200,280)
                    Layout.preferredHeight: panelHeight; Layout.minimumHeight: panelHeight; Layout.maximumHeight: panelHeight
                    samples: t.history || []; title: "当前初始化的总能量（含二值化与熵项；重启后重新绘制）"; xLabel: "本次积分次数"
                }
                Label { text: "E="+num(t.energy,5)+" = 约束 "+num(t.constraint,4)+" + 距离 "+num(t.distance,4)+" + 二值化 "+num(t.binaryPenalty,4)+" + 熵 "+num(t.entropy,4); Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 12; color: "#66768a" }
            }
            }
        }
        Loader {
            id: bmLoader
        }
    }
    Connections {
        target: lab
        function onDiscreteLoaded(w,th,s) { weights.text=w;thresholds.text=th;initial.text=s;order.currentIndex=d.order==="shuffle"?1:0 }
        function onCitiesLoaded(text) { cities.text=text }
    }
    Component.onCompleted: Qt.callLater(function(){lab.emit_d_fields();lab.emit_t_fields()})
}
