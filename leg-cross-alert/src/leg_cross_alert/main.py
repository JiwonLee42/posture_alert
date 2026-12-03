"""30분마다 다리 꼬지 않기를 알려주는 독립 실행 버전."""
from __future__ import annotations

import sys
from datetime import datetime, timedelta

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import (QApplication, QLabel, QPushButton, QStyle,
                               QCheckBox, QMenu, QSystemTrayIcon, QVBoxLayout, QWidget)

from .startup import is_enabled, set_enabled

INTERVAL = timedelta(minutes=30)


class Alert(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setWindowTitle("다리 꼬지마!")
        self.setFixedWidth(320)
        layout = QVBoxLayout(self)
        label = QLabel("다리 꼬지마!\n양발을 바닥에 편하게 내려놓아요.")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setWordWrap(True)
        layout.addWidget(label)
        close = QPushButton("알겠어요")
        close.clicked.connect(self.close)
        layout.addWidget(close)


class FirstRun(QWidget):
    def __init__(self, on_start):
        super().__init__()
        self.on_start = on_start
        self.setWindowTitle("다리 꼬지마! 설정")
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("다리 꼬지마!를 시작할게요."))
        self.autostart = QCheckBox("컴퓨터를 켤 때 자동으로 시작")
        self.autostart.setChecked(True)
        layout.addWidget(self.autostart)
        button = QPushButton("시작")
        button.clicked.connect(self._start)
        layout.addWidget(button)

    def _start(self):
        self.on_start(self.autostart.isChecked())
        self.close()


class App:
    def __init__(self, qapp: QApplication):
        self.started_at = datetime.now()
        self.alert: Alert | None = None
        self.setup = None
        icon = qapp.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxInformation)
        self.tray = QSystemTrayIcon(icon)
        self.tray.setToolTip("다리 꼬지마!")
        self.menu = menu = QMenu()
        self.startup_action = menu.addAction("전원 켤 때 자동 시작")
        self.startup_action.setCheckable(True)
        self.startup_action.setChecked(is_enabled())
        self.startup_action.toggled.connect(self.set_autostart)
        menu.addAction("지금 알림", self._show_alert)
        menu.addAction("종료", qapp.quit)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._show_alert)
        self.tray.show()
        self.timer = QTimer()
        self.timer.timeout.connect(self._tick)
        self.timer.start(10_000)
        self.setup = FirstRun(self.set_autostart)
        self.setup.show()

    def set_autostart(self, enabled: bool):
        if set_enabled(enabled):
            self.startup_action.setChecked(enabled)

    def _tick(self):
        if datetime.now() - self.started_at >= INTERVAL:
            self.started_at = datetime.now()
            self._show_alert()

    def _show_alert(self, *_):
        if self.alert is not None:
            self.alert.close()
        self.alert = Alert()
        self.alert.destroyed.connect(lambda: setattr(self, "alert", None))
        self.alert.show()


def main() -> None:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    App(app)
    sys.exit(app.exec())
