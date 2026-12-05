import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: root
    width: 1366
    height: 768
    color: darkMode ? "#06070a" : "#e8ebf2"

    property bool darkMode: config.defaultMode !== "light"
    property color surfaceColor: darkMode ? "#b8101218" : "#d8fafbff"
    property color elevatedColor: darkMode ? "#32ffffff" : "#180e121a"
    property color borderColor: darkMode ? "#40ffffff" : "#ccffffff"
    property color fgPrimary: darkMode ? "#ffffff" : "#0e1015"
    property color fgMuted: darkMode ? "#b6bac6" : "#4d5260"
    property color accentRed: "#d71921"
    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property int userIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
    property string errorText: ""
    property real uiScale: Math.max(0.76, Math.min(1.15, Math.min(root.width / 1366.0, root.height / 768.0)))

    readonly property var ruDays: ["ВОСКРЕСЕНЬЕ", "ПОНЕДЕЛЬНИК", "ВТОРНИК", "СРЕДА", "ЧЕТВЕРГ", "ПЯТНИЦА", "СУББОТА"]
    readonly property var ruMonths: ["ЯНВАРЯ", "ФЕВРАЛЯ", "МАРТА", "АПРЕЛЯ", "МАЯ", "ИЮНЯ", "ИЮЛЯ", "АВГУСТА", "СЕНТЯБРЯ", "ОКТЯБРЯ", "НОЯБРЯ", "ДЕКАБРЯ"]

    ListView {
        id: userDataView
        visible: false
        width: 1
        height: 1
        model: userModel
        currentIndex: root.userIndex
        delegate: Item {
            property string accountName: model.name || ""
            property string displayLabel: model.realName && model.realName.length > 0 ? model.realName : (model.name || "user")
        }
    }

    ListView {
        id: sessionDataView
        visible: false
        width: 1
        height: 1
        model: sessionModel
        currentIndex: root.sessionIndex
        delegate: Item {
            property string sessionName: model.name || "Hyprland"
        }
    }

    FontLoader {
        id: dotoFont
        source: "/usr/share/fonts/TTF/Doto-Variable.ttf"
    }

    Image {
        anchors.fill: parent
        source: root.darkMode
            ? "file:///usr/share/backgrounds/nothingarch/nothing-dark-liquid.png"
            : "file:///usr/share/backgrounds/nothingarch/nothing-light-liquid.png"
        fillMode: Image.PreserveAspectCrop
        smooth: true
    }

    Rectangle {
        anchors.fill: parent
        color: root.darkMode ? "#48000000" : "#24ffffff"
    }

    Timer {
        interval: 1000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: {
            var now = new Date();
            clockLabel.text = Qt.formatTime(now, "HH:mm");
            secLabel.text = (now.getSeconds() % 2 === 0 ? "● " : "○ ") + Qt.formatTime(now, "ss");
            dateLabel.text = root.ruDays[now.getDay()] + ", " + now.getDate() + " " + root.ruMonths[now.getMonth()];
        }
    }

    Row {
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.margins: Math.round(20 * root.uiScale)
        spacing: 10

        Rectangle {
            height: Math.round(34 * root.uiScale)
            width: brandText.implicitWidth + 28
            radius: height / 2
            color: root.surfaceColor
            border.width: 1
            border.color: root.borderColor

            Text {
                id: brandText
                anchors.centerIn: parent
                text: "● NOTHINGARCH 3.5"
                font.family: "Inter"
                font.pixelSize: Math.round(12 * root.uiScale)
                font.bold: true
                color: root.fgPrimary
            }
        }
    }

    Row {
        anchors.top: parent.top
        anchors.right: parent.right
        anchors.margins: Math.round(20 * root.uiScale)
        spacing: 8

        Rectangle {
            height: Math.round(34 * root.uiScale)
            width: modeBtnText.implicitWidth + 24
            radius: height / 2
            color: root.surfaceColor
            border.width: 1
            border.color: modeArea.containsMouse ? root.accentRed : root.borderColor

            Text {
                id: modeBtnText
                anchors.centerIn: parent
                text: root.darkMode ? "ТЁМНАЯ" : "СВЕТЛАЯ"
                font.family: "Inter"
                font.pixelSize: Math.round(12 * root.uiScale)
                font.bold: true
                color: root.fgPrimary
            }

            MouseArea {
                id: modeArea
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: root.darkMode = !root.darkMode
            }
        }

        Rectangle {
            height: Math.round(34 * root.uiScale)
            width: sessText.implicitWidth + 24
            radius: height / 2
            color: root.surfaceColor
            border.width: 1
            border.color: sessArea.containsMouse ? root.accentRed : root.borderColor

            Text {
                id: sessText
                anchors.centerIn: parent
                text: "СЕССИЯ: " + (sessionDataView.currentItem ? sessionDataView.currentItem.sessionName : "Hyprland")
                font.family: "Inter"
                font.pixelSize: Math.round(12 * root.uiScale)
                font.bold: true
                color: root.fgPrimary
            }

            MouseArea {
                id: sessArea
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (sessionModel.rowCount() > 0) {
                        root.sessionIndex = (root.sessionIndex + 1) % sessionModel.rowCount();
                    }
                }
            }
        }
    }

    Column {
        anchors.centerIn: parent
        spacing: Math.round(18 * root.uiScale)
        width: Math.min(root.width - 40, Math.round(400 * root.uiScale))

        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 4

            Row {
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: 10

                Text {
                    id: clockLabel
                    text: "00:00"
                    font.family: "Inter"
                    font.pixelSize: Math.round(82 * root.uiScale)
                    font.weight: Font.ExtraBold
                    font.letterSpacing: -2
                    color: root.fgPrimary
                }

                Text {
                    id: secLabel
                    anchors.baseline: clockLabel.baseline
                    text: "● 00"
                    font.family: "Inter"
                    font.pixelSize: Math.round(18 * root.uiScale)
                    font.bold: true
                    color: root.accentRed
                }
            }

            Text {
                id: dateLabel
                anchors.horizontalCenter: parent.horizontalCenter
                text: "NOTHINGARCH"
                font.family: "Inter"
                font.pixelSize: Math.round(13 * root.uiScale)
                font.bold: true
                font.letterSpacing: 1.5
                color: root.fgMuted
            }
        }

        Rectangle {
            width: parent.width
            height: Math.round(260 * root.uiScale)
            radius: Math.round(26 * root.uiScale)
            color: root.surfaceColor
            border.width: 1
            border.color: root.borderColor

            Column {
                anchors.fill: parent
                anchors.margins: Math.round(22 * root.uiScale)
                spacing: Math.round(14 * root.uiScale)

                Image {
                    anchors.horizontalCenter: parent.horizontalCenter
                    width: Math.round(72 * root.uiScale)
                    height: Math.round(72 * root.uiScale)
                    source: "assets/avatar.png"
                    smooth: true
                }

                Rectangle {
                    anchors.horizontalCenter: parent.horizontalCenter
                    height: Math.round(36 * root.uiScale)
                    width: parent.width
                    radius: height / 2
                    color: root.elevatedColor
                    border.width: 1
                    border.color: userArea.containsMouse ? root.accentRed : root.borderColor

                    Text {
                        anchors.centerIn: parent
                        text: userDataView.currentItem ? userDataView.currentItem.displayLabel : (userModel.lastUser || "user")
                        font.family: "Inter"
                        font.pixelSize: Math.round(13 * root.uiScale)
                        font.bold: true
                        color: root.fgPrimary
                    }

                    MouseArea {
                        id: userArea
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            if (userModel.rowCount() > 1) {
                                root.userIndex = (root.userIndex + 1) % userModel.rowCount();
                            }
                        }
                    }
                }

                Row {
                    width: parent.width
                    spacing: 10

                    Rectangle {
                        width: parent.width - Math.round(54 * root.uiScale)
                        height: Math.round(44 * root.uiScale)
                        radius: height / 2
                        color: root.elevatedColor
                        border.width: 1.5
                        border.color: passwordInput.activeFocus ? root.accentRed : root.borderColor

                        TextInput {
                            id: passwordInput
                            anchors.fill: parent
                            anchors.leftMargin: 16
                            anchors.rightMargin: 16
                            verticalAlignment: TextInput.AlignVCenter
                            echoMode: TextInput.Password
                            passwordCharacter: "●"
                            color: root.fgPrimary
                            font.family: "Inter"
                            font.pixelSize: Math.round(14 * root.uiScale)
                            focus: true
                            Keys.onReturnPressed: root.attemptLogin()
                            Keys.onEnterPressed: root.attemptLogin()

                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                text: "ПАРОЛЬ"
                                font.family: "Inter"
                                font.pixelSize: Math.round(12 * root.uiScale)
                                font.bold: true
                                color: root.fgMuted
                                visible: passwordInput.text.length === 0
                            }
                        }
                    }

                    Rectangle {
                        width: Math.round(44 * root.uiScale)
                        height: Math.round(44 * root.uiScale)
                        radius: height / 2
                        color: submitArea.containsMouse ? "#ef252e" : root.accentRed

                        Text {
                            anchors.centerIn: parent
                            text: "→"
                            font.pixelSize: Math.round(18 * root.uiScale)
                            font.bold: true
                            color: "#ffffff"
                        }

                        MouseArea {
                            id: submitArea
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: root.attemptLogin()
                        }
                    }
                }

                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: root.errorText
                    font.family: "Inter"
                    font.pixelSize: Math.round(12 * root.uiScale)
                    font.bold: true
                    color: root.accentRed
                    visible: root.errorText.length > 0
                }
            }
        }
    }

    Row {
        anchors.bottom: parent.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottomMargin: Math.round(20 * root.uiScale)
        spacing: 10

        Repeater {
            model: [
                { label: "СОН", act: "suspend" },
                { label: "ПЕРЕЗАГРУЗКА", act: "reboot" },
                { label: "ВЫКЛЮЧЕНИЕ", act: "poweroff" }
            ]

            delegate: Rectangle {
                height: Math.round(34 * root.uiScale)
                width: Math.round(122 * root.uiScale)
                radius: height / 2
                color: pwrArea.containsMouse ? root.accentRed : root.surfaceColor
                border.width: 1
                border.color: pwrArea.containsMouse ? root.accentRed : root.borderColor

                Text {
                    anchors.centerIn: parent
                    text: modelData.label
                    font.family: "Inter"
                    font.pixelSize: Math.round(11 * root.uiScale)
                    font.bold: true
                    color: pwrArea.containsMouse ? "#ffffff" : root.fgPrimary
                }

                MouseArea {
                    id: pwrArea
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: {
                        if (modelData.act === "suspend") sddm.suspend();
                        else if (modelData.act === "reboot") sddm.reboot();
                        else if (modelData.act === "poweroff") sddm.powerOff();
                    }
                }
            }
        }
    }

    function attemptLogin() {
        var userName = userDataView.currentItem ? userDataView.currentItem.accountName : userModel.lastUser;
        root.errorText = "";
        sddm.login(userName, passwordInput.text, root.sessionIndex);
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.errorText = "НЕВЕРНЫЙ ПАРОЛЬ — ПОПРОБУЙТЕ СНОВА";
            passwordInput.text = "";
            passwordInput.forceActiveFocus();
        }
    }
}
