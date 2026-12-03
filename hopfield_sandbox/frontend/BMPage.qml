import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.12

Item {
    id: page; objectName: "bmPage"
    property var controller: bmLab
    property real sidebarWidth: Math.round(Math.max(330,Math.min(440,width*0.27)))
    property var b: controller.snapshot
    function num(v,n) { return v===null || v===undefined ? "—" : Number(v).toFixed(n) }
    function bits(s) { return s ? s.join("") : "" }
    function bounded(v,lo,hi){return Math.max(lo,Math.min(hi,v))}
    RowLayout {
        anchors.fill: parent; spacing: 16
        ScrollView {
            id: settings; objectName: "bmSettings"
            Layout.preferredWidth: page.sidebarWidth; Layout.minimumWidth: page.sidebarWidth; Layout.maximumWidth: page.sidebarWidth; Layout.fillHeight: true
            contentWidth: availableWidth
            ColumnLayout {
                width: settings.availableWidth; spacing: 9
                Label { text: "三神经元 BM"; font.pixelSize: 20; font.bold: true }
                ComboBox {
                    id: preset; objectName: "bmPreset"; Layout.fillWidth: true; enabled: !b.running
                    currentIndex: b.preset===undefined ? 0 : b.preset
                    displayText: currentIndex>=0 ? currentText : "自定义参数"
                    model: ["混合连接 · T=1", "独立神经元 · 等概率", "低温示例 · T=0.3", "高温示例 · T=3"]
                    onActivated: controller.loadPreset(currentIndex)
                }
                Label { text: "对称权值 W（3×3，对角线为0）" }
                ScrollView {
                    Layout.fillWidth: true; Layout.preferredHeight: 90
                    TextArea { id: weights; objectName: "bmWeights"; selectByMouse: true; font.family: "Consolas"; enabled: !b.running }
                }
                Label { text: "偏置 b（3个数）" }
                TextField { id: biases; Layout.fillWidth: true; enabled: !b.running; selectByMouse: true }
                Label { text: "初始状态（3个0或1）" }
                TextField { id: initial; Layout.fillWidth: true; enabled: !b.running; selectByMouse: true }
                GridLayout {
                    columns: 2; Layout.fillWidth: true; enabled: !b.running
                    Label { text: "固定温度 T" }
                    TextField { id: temperature; Layout.fillWidth: true }
                    Label { text: "总更新次数" }
                    TextField { id: updates; Layout.fillWidth: true }
                    Label { text: "预热次数" }
                    TextField { id: burn; Layout.fillWidth: true }
                    Label { text: "随机种子" }
                    TextField { id: seed; Layout.fillWidth: true }
                }
                Button { text: "应用参数 / 重置"; objectName: "bmPrepare"; Layout.fillWidth: true; enabled: !b.running; onClicked: controller.prepare(weights.text,biases.text,initial.text,temperature.text,updates.text,burn.text,seed.text) }
                Label { text: "动画速度：每帧 " + Math.round(speed.value) + " 次更新" }
                Slider { id: speed; from: 1; to: 200; stepSize: 1; value: b.batch || 50; Layout.fillWidth: true; onMoved: controller.setSpeed(Math.round(value)) }
                RowLayout {
                    Button { text: "随机单步"; objectName: "bmStep"; enabled: !b.running && !b.finished; onClicked: controller.step() }
                    Button { text: b.running ? "暂停" : "开始 / 继续"; objectName: "bmRun"; enabled: !b.finished; onClicked: controller.toggle() }
                }
                ProgressBar { Layout.fillWidth: true; from: 0; to: b.totalSteps || 1; value: b.steps || 0 }
                Label { text: "每帧间隔40毫秒；预热之后才统计频率。\n慢速可观察单个节点，快速可收集样本。"; Layout.fillWidth: true; wrapMode: Text.Wrap; color: "#66768a"; font.pixelSize: 12 }
                Label { text: "能量与更新规则"; font.bold: true }
                Label { text: "E(s)=−½sᵀWs−bᵀs\nP(sᵢ=1)=sigmoid((Σwᵢⱼsⱼ+bᵢ)/T)\n每次等概率选择一个节点更新。"; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 12; color: "#526781" }
            }
        }
        ScrollView {
            id: results; Layout.fillWidth: true; Layout.fillHeight: true; contentWidth: availableWidth
            ColumnLayout {
                id: content; objectName: "bmContent"
                width: Math.min(results.availableWidth,1240); height: implicitHeight; x: Math.max(0,(results.availableWidth-width)/2); spacing: 9
                Label { text: b.finished ? "采样完成 · 热平衡概率与实测频率" : "随机异步更新 · 观察状态与热平衡分布"; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 21; font.bold: true; color: "#204b7b" }
                Label { text: "T="+num(b.temperature,2)+"    更新 "+b.steps+" / "+b.totalSteps+"    有效样本 "+b.samples+"    当前状态 "+bits(b.state)+"    E="+num(b.energy,4); Layout.fillWidth: true; wrapMode: Text.Wrap }
                RowLayout {
                    Layout.fillWidth: true; Layout.preferredHeight: 220; spacing: 14
                    BMNetwork {
                        objectName: "bmNetwork"; Layout.preferredWidth: page.bounded(content.width*0.35,250,340); Layout.minimumWidth: 250
                        Layout.fillHeight: true; states: b.state || [0,0,0]; weights: b.weights || [[0,0,0],[0,0,0],[0,0,0]]; selected: b.lastNode===undefined ? -1 : b.lastNode
                    }
                    ColumnLayout {
                        Layout.fillWidth: true
                        Label { text: "最近一次随机更新"; font.bold: true }
                        Label { text: b.lastNode>=0 ? "节点 "+(b.lastNode+1)+"，净输入 "+num(b.last.field,4) : "点击“随机单步”开始"; Layout.fillWidth: true; wrapMode: Text.Wrap }
                        Label { text: b.lastNode>=0 ? "置1概率 p="+num(b.last.probability,4)+"；随机数 u="+num(b.last.draw,4) : "橙框表示刚更新的神经元。"; Layout.fillWidth: true; wrapMode: Text.Wrap }
                        Label { text: b.lastNode>=0 ? bits(b.last.old)+" → "+bits(b.last.new)+"；u<p时置1，否则置0" : "蓝色节点=1，白色节点=0。"; Layout.fillWidth: true; wrapMode: Text.Wrap }
                        Label { text: "解析最高概率状态："+(b.most_probable_states ? b.most_probable_states.join("、") : "—")+"（"+num(b.max_probability*100,2)+"%）"; font.bold: true; Layout.fillWidth: true; wrapMode: Text.Wrap; color: "#19734b" }
                        Label { text: b.equilibrated ? "理论状态分布已达TV≤0.001：第"+b.equilibrium_step+"步" : "理论状态分布 TV(qₖ,π)="+num(b.law_tv,5); color: b.equilibrated ? "#19734b" : "#98601b"; Layout.fillWidth: true; wrapMode: Text.Wrap }
                    }
                }
                Label { text: "全部8种状态 · 解析热平衡 π(s)=exp(−E(s)/T)/Z"; font.bold: true; Layout.fillWidth: true; wrapMode: Text.Wrap }
                RowLayout {
                    Layout.fillWidth: true; Layout.preferredHeight: 244; spacing: 12
                    ColumnLayout {
                        id: probabilityTable; objectName: "bmProbabilityTable"; Layout.fillWidth: true; Layout.preferredWidth: content.width*0.52; spacing: 0
                        RowLayout {
                            Layout.fillWidth: true; spacing: 0
                            Label { text: "状态"; Layout.preferredWidth: 48; font.pixelSize: 12 }
                            Label { text: "能量"; Layout.fillWidth: true; font.pixelSize: 12 }
                            Label { text: "解析π"; Layout.fillWidth: true; font.pixelSize: 12 }
                            Label { text: "采样频率"; Layout.fillWidth: true; font.pixelSize: 12 }
                            Label { text: "第k步qₖ"; Layout.fillWidth: true; font.pixelSize: 12 }
                        }
                        Repeater {
                            model: b.rows || []
                            Rectangle {
                                Layout.fillWidth: true; Layout.preferredHeight: 26
                                color: modelData.most ? "#e0edfb" : index%2 ? "#edf2f8" : "white"
                                RowLayout {
                                    anchors.fill: parent; anchors.leftMargin: 3; spacing: 0
                                    Label { text: modelData.label; Layout.preferredWidth: 45; font.bold: modelData.most; font.pixelSize: 12 }
                                    Label { text: num(modelData.energy,2); Layout.fillWidth: true; font.pixelSize: 12 }
                                    Label { text: num(modelData.exact*100,2)+"%"; Layout.fillWidth: true; font.pixelSize: 12 }
                                    Label { text: b.samples>0 ? num(modelData.empirical*100,2)+"%" : "—"; Layout.fillWidth: true; font.pixelSize: 12 }
                                    Label { text: num(modelData.law*100,2)+"%"; Layout.fillWidth: true; font.pixelSize: 12 }
                                }
                            }
                        }
                    }
                    BMProbabilities { objectName: "bmProbabilityPlot"; Layout.fillWidth: true; Layout.preferredWidth: content.width*0.48; Layout.fillHeight: true; rows: b.rows || []; samples: b.samples || 0 }
                }
                Label { text: "采样频率与π的TV距离："+num(b.empirical_tv,5)+"    平均能量：解析 "+num(b.mean_energy_exact,4)+" / 采样 "+num(b.mean_energy_empirical,4); Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 12; color: "#526781" }
                TabBar {
                    id: plots; Layout.fillWidth: true
                    TabButton { text: "运行能量（允许上下波动）" }
                    TabButton { text: "理论分布到热平衡的距离" }
                    TabButton { text: "最近12次更新" }
                }
                StackLayout {
                    currentIndex: plots.currentIndex; Layout.fillWidth: true; Layout.preferredHeight: 190; Layout.minimumHeight: 190; Layout.maximumHeight: 190
                    EnergyPlot { objectName: "bmEnergyPlot"; samples: b.energyHistory || []; title: "一次随机运行的能量 E(sₖ)" }
                    EnergyPlot { objectName: "bmDistancePlot"; samples: b.distanceHistory || []; title: "TV(qₖ,π)：8状态转移矩阵的精确分布演化" }
                    ScrollView {
                        TextArea {
                            readOnly: true; selectByMouse: true; font.family: "Consolas"; font.pixelSize: 12
                            text: (b.recent || []).map(function(r){return "第"+r.step+"步  节点"+(r.node+1)+"  p="+Number(r.probability).toFixed(4)+"  u="+Number(r.draw).toFixed(4)+"  "+r.old.join("")+"→"+r.new.join("")+"  E="+Number(r.energy).toFixed(3)}).join("\n")
                        }
                    }
                }
                Label { text: "π是热平衡概率；qₖ是从初态出发的第k步理论分布；采样频率来自预热后的一条随机轨迹。"; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 12; color: "#66768a" }
            }
        }
    }
    Connections {
        target: controller
        function onLoaded(w,bias,state,temp,steps,burnIn,randomSeed) {
            weights.text=w; biases.text=bias; initial.text=state; temperature.text=temp
            updates.text=steps; burn.text=burnIn; seed.text=randomSeed
        }
    }
    Component.onCompleted: controller.fields()
}
