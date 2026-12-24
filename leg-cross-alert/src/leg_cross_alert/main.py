"""30분마다 다리길이 짝짝이를 알려주는 독립 실행 버전."""
from __future__ import annotations

import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

from PySide6.QtCore import QLockFile, QSettings, QStandardPaths, QTimer, Qt
from PySide6.QtGui import QFont, QFontDatabase, QPixmap
from PySide6.QtWidgets import (QApplication, QCheckBox, QFrame, QLabel, QMenu,
                               QPushButton, QStyle, QSystemTrayIcon, QVBoxLayout,
                               QHBoxLayout, QWidget)

try:
    from .startup import is_enabled, set_enabled
    from .schedule import ScheduleStore
except ImportError:
    # Allow running this module directly during local debugging.
    from startup import is_enabled, set_enabled
    from schedule import ScheduleStore

INTERVAL = timedelta(seconds=float(os.environ.get("LEG_CROSS_INTERVAL_SECONDS", 30 * 60)))
ASSETS = Path(__file__).parent / "assets"


def load_font() -> None:
    QFontDatabase.addApplicationFont(str(ASSETS / "fonts" / "DungGeunMo.ttf"))


class FloatingCharacter(QWidget):
    """알림 프레임과 분리된 투명 캐릭터 창. 모니터 하단을 좌우로 왕복한다."""

    def __init__(self, settings: QSettings):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(300, 300)
        image = QLabel(self)
        cutout = ASSETS / "leg_cross_cutout.png"
        image.setPixmap(QPixmap(str(cutout if cutout.exists() else ASSETS / "leg_cross.png")))
        image.setScaledContents(True)
        image.setGeometry(self.rect())
        self.settings = settings
        screen = self.screen().availableGeometry()
        saved_x = int(settings.value("character_x", screen.left()))
        y = screen.top()
        saved_x = max(screen.left(), min(screen.right() - self.width(), saved_x))
        self.move(saved_x, y)
        self.x = saved_x
        self.direction = 1
        self.left = screen.left()
        self.right = screen.right() - self.width()
        self.x = max(self.left, min(self.right, self.x))
        self.move(self.x, y)
        self.animation = QTimer(self)
        self.animation.timeout.connect(self.move_character)
        self.animation.setInterval(16)

    def start(self):
        self.show()
        self.animation.start()

    def move_character(self):
        self.x += self.direction * 8
        if self.x <= self.left or self.x >= self.right:
            self.direction *= -1
            self.x = max(self.left, min(self.right, self.x))
        self.move(self.x, self.y())

    def stop_and_save(self):
        self.animation.stop()
        self.settings.setValue("character_x", self.x)
        self.close()


class Alert(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle("다리길이 짝짝이")
        self.setFixedWidth(540)
        self.setStyleSheet("QWidget { background:#c0c0c0; color:#000; } QPushButton { background:#c0c0c0; border:2px solid #fff; border-right-color:#000; border-bottom-color:#000; padding:6px 16px; }")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(3, 3, 3, 3)
        frame = QFrame()
        frame.setStyleSheet("QFrame { border:2px solid #fff; border-right-color:#000; border-bottom-color:#000; }")
        layout = QVBoxLayout(frame)
        title = QHBoxLayout()
        title_bar = QLabel("다리길이 짝짝이")
        title_bar.setStyleSheet("background:#000080; color:#fff; padding:4px; border:0; font-size:14px;")
        title.addWidget(title_bar)
        close = QPushButton("X")
        close.setFixedSize(26, 22)
        close.clicked.connect(self.acknowledge)
        title.addWidget(close)
        layout.addLayout(title)
        self.settings = QSettings("JiwonLee42", "leg-cross-alert")
        self.character = FloatingCharacter(self.settings)
        label = QLabel(
            "당신이 30분 더 다리꼰다면...\n\n"
            "다리 저림과 뻐근함 → 계속 반복될 수 있어요\n"
            "골반·척추 불균형 → 옷이 막 돌아가요. 짝짝이돼요..\n"
            "다리 부음 → 하지정맥류에 걸려요\n\n"
            "지금 다리 풀어!"
        )
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setWordWrap(True)
        label.setStyleSheet("font-size: 15px; line-height: 140%; border:0;")
        layout.addWidget(label)
        note = QLabel("※ 다리 꼬지 말자는 과장 경고 멘트예요.")
        note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        note.setStyleSheet("font-size: 11px;")
        layout.addWidget(note)
        close = QPushButton("알겠어요")
        close.clicked.connect(self.acknowledge)
        layout.addWidget(close)
        outer.addWidget(frame)
        self.character.start()

    def acknowledge(self):
        self.character.stop_and_save()
        self.close()


class FirstRun(QWidget):
    def __init__(self, on_start):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.on_start = on_start
        self.setWindowTitle("다리길이 짝짝이")
        self.setStyleSheet("QWidget { background:#c0c0c0; color:#000; } QPushButton { background:#c0c0c0; border:2px solid #fff; border-right-color:#000; border-bottom-color:#000; padding:6px 16px; }")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(3, 3, 3, 3)
        frame = QFrame()
        frame.setStyleSheet("QFrame { border:2px solid #fff; border-right-color:#000; border-bottom-color:#000; }")
        layout = QVBoxLayout(frame)
        title = QHBoxLayout()
        title_bar = QLabel("다리길이 짝짝이")
        title_bar.setStyleSheet("background:#000080; color:#fff; padding:4px; border:0; font-size:14px;")
        title.addWidget(title_bar)
        close = QPushButton("X")
        close.setFixedSize(26, 22)
        close.clicked.connect(self.close)
        title.addWidget(close)
        layout.addLayout(title)
        image = QLabel()
        image.setPixmap(QPixmap(str(ASSETS / "leg_cross.png")))
        image.setScaledContents(True)
        image.setFixedSize(420, 300)
        layout.addWidget(image)
        title = QLabel("다리꼬지마")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-family: 'DungGeunMo'; font-size: 28px; font-weight: bold;")
        layout.addWidget(title)
        layout.addWidget(QLabel("다리길이 짝짝이를 시작할게요."))
        self.autostart = QCheckBox("컴퓨터를 켤 때 자동으로 시작")
        self.autostart.setChecked(True)
        layout.addWidget(self.autostart)
        button = QPushButton("시작")
        button.clicked.connect(self._start)
        layout.addWidget(button)
        outer.addWidget(frame)

    def _start(self):
        self.on_start(self.autostart.isChecked())
        self.close()


class App:
    def __init__(self, qapp: QApplication):
        self.started_at = datetime.now()
        data_dir = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation))
        data_dir.mkdir(parents=True, exist_ok=True)
        self.schedule = ScheduleStore(data_dir / "schedule.sqlite3")
        self.alert: Alert | None = None
        self.setup = None
        icon = qapp.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxInformation)
        self.tray = QSystemTrayIcon(icon)
        self.tray.setToolTip("다리길이 짝짝이")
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
        self.setup = FirstRun(self.start_after_setup)
        self.setup.adjustSize()
        geo = self.setup.screen().availableGeometry()
        self.setup.move(geo.center().x() - self.setup.width() // 2,
                        geo.center().y() - self.setup.height() // 2)
        self.setup.show()

    def start_after_setup(self, enabled: bool):
        self.set_autostart(enabled)
        QTimer.singleShot(0, self._show_alert)

    def set_autostart(self, enabled: bool):
        if set_enabled(enabled):
            self.startup_action.setChecked(enabled)

    def _tick(self):
        now = datetime.now()
        if now - self.started_at >= INTERVAL and self.schedule.claim_due(now, INTERVAL):
            self.started_at = datetime.now()
            self._show_alert()

    def _show_alert(self, *_):
        if self.alert is not None and self.alert.isVisible():
            return
        if self.alert is not None:
            old = self.alert
            self.alert = None
            old.close()
        self.alert = Alert()
        self.alert.destroyed.connect(lambda: setattr(self, "alert", None))
        self.alert.show()
        geo = self.alert.screen().availableGeometry()
        self.alert.move(geo.center().x() - self.alert.width() // 2,
                        geo.center().y() - self.alert.height() // 2)
        self.alert.raise_()


def main() -> None:
    app = QApplication(sys.argv)
    load_font()
    app.setFont(QFont("DungGeunMo"))
    app.setQuitOnLastWindowClosed(False)
    lock_path = str(Path(QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.TempLocation)) / "leg-cross-alert.lock")
    lock = QLockFile(lock_path)
    lock.setStaleLockTime(0)
    if not lock.tryLock(100):
        return
    App(app)
    code = app.exec()
    lock.unlock()
    sys.exit(code)
