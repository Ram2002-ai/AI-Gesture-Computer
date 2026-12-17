

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame, QGridLayout
)

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from PySide6.QtWidgets import QComboBox, QProgressBar

from app.camera_worker import CameraWorker
from app.voice_worker import VoiceWorker
from controllers.voice_controller import VoiceController
from config import (
    APP_NAME,
    APP_VERSION,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    KEYBOARD_ROWS
)


class Dashboard(QMainWindow):
    def __init__(self):
        super().__init__()

        self.worker = None
        self.camera_worker = None
        self.voice_worker = None
        self.voice_controller = VoiceController()
        self.key_labels = {}

        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #0B1120;
            }
            QWidget {
                color: #E2E8F0;
                font-family: Segoe UI;
                font-size: 13px;
            }
            QFrame#Panel {
                background-color: #151F32;
                border: 1px solid #26364F;
                border-radius: 14px;
            }
            QLabel#Heading {
                font-size: 23px;
                font-weight: bold;
                color: #F8FAFC;
            }
            QLabel#Subheading {
                color: #94A3B8;
            }
            QLabel#Metric {
                font-size: 22px;
                font-weight: bold;
                color: #38BDF8;
            }
            QLabel#Video {
                background-color: #020617;
                border-radius: 10px;
                color: #64748B;
            }
            QLabel#Key {
                background-color: #1E293B;
                border: 1px solid #334155;
                border-radius: 5px;
                padding: 9px;
                font-weight: bold;
                min-width: 22px;
            }
            QLabel#SelectedKey {
                background-color: #0284C7;
                border: 1px solid #7DD3FC;
                border-radius: 5px;
                padding: 9px;
                font-weight: bold;
                min-width: 22px;
            }
            QPushButton {
                background-color: #1E293B;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 11px 15px;
                font-weight: bold;
            }
            QPushButton:checked {
                background-color: #047857;
                border: 1px solid #34D399;
            }
            QPushButton#Emergency {
                background-color: #B91C1C;
                border: none;
            }
        """)

        self.build_ui()

    def make_panel(self):
        panel = QFrame()
        panel.setObjectName("Panel")
        return panel

    def create_metric(self, layout, heading, value):
        box = self.make_panel()
        box_layout = QVBoxLayout(box)

        label = QLabel(heading)
        label.setObjectName("Subheading")

        value_label = QLabel(value)
        value_label.setObjectName("Metric")

        box_layout.addWidget(label)
        box_layout.addWidget(value_label)
        layout.addWidget(box)

        return value_label

    def build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main = QVBoxLayout(central)
        main.setContentsMargins(22, 18, 22, 18)
        main.setSpacing(14)

        # Header
        header = QHBoxLayout()

        title_box = QVBoxLayout()

        title = QLabel("AI GESTURE COMPUTER")
        title.setObjectName("Heading")

        subtitle = QLabel(
            "Two-hand gesture control for Windows"
        )
        subtitle.setObjectName("Subheading")

        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        self.status = QLabel("● SYSTEM OFFLINE")
        self.status.setStyleSheet("color: #F87171;")

        header.addLayout(title_box)
        header.addStretch()
        header.addWidget(self.status)

        main.addLayout(header)

        # Camera and metrics
        content = QHBoxLayout()
        content.setSpacing(14)

        camera_panel = self.make_panel()
        camera_layout = QVBoxLayout(camera_panel)

        camera_title = QLabel("LIVE CAMERA")
        camera_title.setObjectName("Subheading")

        self.video = QLabel("Camera stopped")
        self.video.setObjectName("Video")
        self.video.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video.setMinimumSize(600, 390)

        camera_layout.addWidget(camera_title)
        camera_layout.addWidget(self.video, 1)

        metrics = QVBoxLayout()

        self.fps = self.create_metric(metrics, "FPS", "0")
        self.hands = self.create_metric(metrics, "HANDS", "0")
        self.hand_status = self.create_metric(
            metrics, "DETECTED HANDS", "Waiting"
        )
        self.selected_key = self.create_metric(
            metrics, "SELECTED KEY", "-"
        )

        metrics.addStretch()

        content.addWidget(camera_panel, 3)
        content.addLayout(metrics, 1)

        main.addLayout(content, 1)

        # Virtual keyboard
        keyboard_panel = self.make_panel()
        keyboard_layout = QVBoxLayout(keyboard_panel)

        keyboard_title = QLabel(
            "VIRTUAL KEYBOARD — USE LEFT HAND"
        )
        keyboard_title.setObjectName("Subheading")

        keyboard_layout.addWidget(keyboard_title)

        grid = QGridLayout()
        grid.setSpacing(5)

        for row_index, row in enumerate(KEYBOARD_ROWS):
            for column_index, key in enumerate(row):
                label = QLabel(key)
                label.setObjectName("Key")
                label.setAlignment(Qt.AlignmentFlag.AlignCenter)

                grid.addWidget(
                    label,
                    row_index,
                    column_index
                )

                self.key_labels[key] = label

        keyboard_layout.addLayout(grid)
        main.addWidget(keyboard_panel)


        
        # System control panel
        system_panel = self.make_panel()
        system_layout = QVBoxLayout(system_panel)

        system_title = QLabel("SYSTEM CONTROLS")
        system_title.setObjectName("Subheading")

        self.system_mode_combo = QComboBox()
        self.system_mode_combo.addItems([
            "Volume",
            "Brightness",
            "Media"
        ])

        self.system_mode_combo.setStyleSheet("""
            QComboBox {
                background-color: #1E293B;
                padding: 8px;
                border-radius: 6px;
            }
        """)
        self.system_mode_combo.currentTextChanged.connect(
            self.update_system_mode
        )

        self.system_progress = QProgressBar()
        self.system_progress.setRange(0, 100)
        self.system_progress.setValue(0)

        self.system_status_label = QLabel(
            "System controls disabled"
        )

        system_layout.addWidget(system_title)
        system_layout.addWidget(self.system_mode_combo)
        system_layout.addWidget(self.system_progress)
        system_layout.addWidget(self.system_status_label)

        main.addWidget(system_panel)

        # Offline voice assistant panel
        voice_panel = self.make_panel()
        voice_layout = QVBoxLayout(voice_panel)

        voice_title = QLabel("OFFLINE VOICE ASSISTANT")
        voice_title.setObjectName("Subheading")
        self.voice_status = QLabel("Voice assistant stopped")
        self.voice_transcript = QLabel("Say a command...")
        self.voice_result = QLabel("Waiting for voice input")
        self.voice_transcript.setWordWrap(True)
        self.voice_result.setWordWrap(True)

        self.voice_start_button = QPushButton("START VOICE")
        self.voice_stop_button = QPushButton("STOP VOICE")
        self.voice_stop_button.setEnabled(False)
        self.voice_start_button.clicked.connect(self.start_voice)
        self.voice_stop_button.clicked.connect(self.stop_voice)

        voice_buttons = QHBoxLayout()
        voice_buttons.addWidget(self.voice_start_button)
        voice_buttons.addWidget(self.voice_stop_button)

        voice_layout.addWidget(voice_title)
        voice_layout.addWidget(self.voice_status)
        voice_layout.addWidget(self.voice_transcript)
        voice_layout.addWidget(self.voice_result)
        voice_layout.addLayout(voice_buttons)

        main.addWidget(voice_panel)

        #SHORTCUTS

        shortcut_panel = self.make_panel()
        shortcut_layout = QHBoxLayout(shortcut_panel)

        switch_button = QPushButton("SWITCH APP")
        desktop_button = QPushButton("SHOW DESKTOP")
        browser_button = QPushButton("BROWSER ADDRESS BAR")

        switch_button.clicked.connect(self.switch_application)
        desktop_button.clicked.connect(self.show_desktop)
        browser_button.clicked.connect(self.browser_focus)

        shortcut_layout.addWidget(switch_button)
        shortcut_layout.addWidget(desktop_button)
        shortcut_layout.addWidget(browser_button)

        main.addWidget(shortcut_panel)

        # Controls
        controls = QHBoxLayout()

        self.start_button = QPushButton("START CAMERA")
        self.start_button.clicked.connect(self.start_camera)

        self.stop_button = QPushButton("STOP CAMERA")
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self.stop_camera)

        self.mouse_button = QPushButton("MOUSE CONTROL")
        self.mouse_button.setCheckable(True)
        self.mouse_button.setEnabled(False)
        self.mouse_button.toggled.connect(self.toggle_mouse)

        self.keyboard_button = QPushButton("KEYBOARD CONTROL")
        self.keyboard_button.setCheckable(True)
        self.keyboard_button.setEnabled(False)
        self.keyboard_button.toggled.connect(self.toggle_keyboard)

        self.emergency_button = QPushButton("EMERGENCY STOP")
        self.emergency_button.setObjectName("Emergency")
        self.emergency_button.clicked.connect(self.emergency_stop)

        self.system_button = QPushButton("SYSTEM CONTROL")
        self.system_button.setCheckable(True)
        self.system_button.setEnabled(False)
        self.system_button.toggled.connect(
            self.toggle_system
        )

        controls.addWidget(self.system_button)
        for button in (
            self.start_button,
            self.stop_button,
            self.mouse_button,
            self.keyboard_button,
            self.emergency_button
        ):
            controls.addWidget(button)

        main.addLayout(controls)

        footer = QLabel(
            "PHASE 4 | RIGHT HAND: MOUSE | LEFT HAND: KEYBOARD OR SYSTEM"
        )
        footer.setStyleSheet("color: #64748B;")
        main.addWidget(footer)

    def start_camera(self):
        if self.worker and self.worker.isRunning():
            return

        self.worker = CameraWorker()
        self.camera_worker = self.worker

        self.worker.frame_ready.connect(self.update_frame)
        self.worker.stats_ready.connect(self.update_stats)
        self.worker.error_occurred.connect(self.show_error)
        self.worker.keyboard_hover.connect(self.highlight_key)
        self.worker.key_pressed.connect(self.show_pressed_key)

        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.mouse_button.setEnabled(True)
        self.keyboard_button.setEnabled(True)


        self.worker.system_value.connect(
            self.update_system_value
        )

        self.worker.system_message.connect(
            self.update_system_message
        )

        self.system_button.setEnabled(True)

        self.status.setText("● CAMERA STARTING")
        self.status.setStyleSheet("color: #FBBF24;")

        self.worker.start()

    def toggle_mouse(self, enabled):
        if self.worker:
            self.worker.set_mouse_enabled(enabled)

    
    def toggle_keyboard(self, enabled):
        if not self.worker:
            return

        if enabled:
            self.system_button.setChecked(False)
            self.worker.set_system_enabled(False)

        self.worker.set_keyboard_enabled(enabled)

    def emergency_stop(self):
        if self.mouse_button.isChecked():
            self.mouse_button.setChecked(False)

        if self.keyboard_button.isChecked():
            self.keyboard_button.setChecked(False)

        if self.worker:
            self.worker.set_mouse_enabled(False)
            self.worker.set_keyboard_enabled(False)
            self.worker.set_system_enabled(False)
            self.system_status_label.setText("System controls disabled")
            self.system_progress.setValue(0)

        self.status.setText("● CONTROLS DISABLED")
        self.status.setStyleSheet("color: #FBBF24;")


        self.system_button.setChecked(False)

        if self.worker:
            self.worker.set_system_enabled(False)

    def highlight_key(self, key):
        for key_name, label in self.key_labels.items():
            label.setObjectName(
                "SelectedKey" if key_name == key else "Key"
            )

            label.style().unpolish(label)
            label.style().polish(label)

        self.selected_key.setText(key if key else "-")

    def show_pressed_key(self, key):
        self.selected_key.setText(f"{key} PRESSED")

    def update_frame(self, image):
        pixmap = QPixmap.fromImage(image)

        self.video.setPixmap(
            pixmap.scaled(
                self.video.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

        self.status.setText("● CAMERA ONLINE")
        self.status.setStyleSheet("color: #22C55E;")

    def update_stats(self, fps, count, status):
        self.fps.setText(str(fps))
        self.hands.setText(str(count))
        self.hand_status.setText(status)

    def show_error(self, message):
        self.status.setText("● CAMERA ERROR")
        self.status.setStyleSheet("color: #F87171;")
        self.video.setText(message)

        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.mouse_button.setEnabled(False)
        self.keyboard_button.setEnabled(False)
        self.system_button.setEnabled(False)
        self.mouse_button.setChecked(False)
        self.keyboard_button.setChecked(False)
        self.system_button.setChecked(False)

    def stop_camera(self):
        self.emergency_stop()

        if self.worker and self.worker.isRunning():
            self.worker.stop()

        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.mouse_button.setEnabled(False)
        self.keyboard_button.setEnabled(False)

        self.mouse_button.setChecked(False)
        self.keyboard_button.setChecked(False)

        self.status.setText("● SYSTEM OFFLINE")
        self.status.setStyleSheet("color: #F87171;")

        self.video.clear()
        self.video.setText("Camera stopped")

        self.fps.setText("0")
        self.hands.setText("0")
        self.hand_status.setText("Waiting")
        self.selected_key.setText("-")

        self.highlight_key("")

        self.system_button.setEnabled(False)
        self.system_button.setChecked(False)

    def closeEvent(self, event):
        if self.voice_worker and self.voice_worker.isRunning():
            self.voice_worker.stop()
        if self.camera_worker and self.camera_worker.isRunning():
            self.camera_worker.stop()
        elif self.worker and self.worker.isRunning():
            self.worker.stop()

        event.accept()

    def start_voice(self):
        if self.voice_worker and self.voice_worker.isRunning():
            return

        self.voice_worker = VoiceWorker()
        self.voice_worker.transcript_ready.connect(
            self.handle_voice_command
        )
        self.voice_worker.error_occurred.connect(
            self.voice_error
        )
        self.voice_worker.listening_changed.connect(
            self.update_voice_status
        )

        self.voice_start_button.setEnabled(False)
        self.voice_stop_button.setEnabled(True)
        self.voice_status.setText(
            "Loading offline speech model..."
        )
        self.voice_worker.start()

    def stop_voice(self):
        if self.voice_worker and self.voice_worker.isRunning():
            self.voice_worker.stop()

        self.voice_start_button.setEnabled(True)
        self.voice_stop_button.setEnabled(False)
        self.voice_status.setText("Voice assistant stopped")

    def update_voice_status(self, listening):
        if listening:
            self.voice_status.setText("Listening for voice commands")
            self.voice_status.setStyleSheet("color: #22C55E;")
        else:
            self.voice_status.setText("Voice assistant stopped")
            self.voice_status.setStyleSheet("color: #94A3B8")

    def voice_error(self, message):
        self.voice_status.setText("Voice assistant error")
        self.voice_status.setStyleSheet("color: #F87171;")
        self.voice_result.setText(message)
        self.voice_start_button.setEnabled(True)
        self.voice_stop_button.setEnabled(False)

    def handle_voice_command(self, text):
        self.voice_transcript.setText(
            f"Recognized: {text}"
        )

        normalized = " ".join(text.lower().split())
        if normalized in (
            "emergency stop",
            "stop gesture control",
        ):
            self.emergency_stop()
            self.voice_result.setText(
                "Gesture controls disabled"
            )
            self.voice_result.setStyleSheet("color: #22C55E;")
            return

        success, message = self.voice_controller.execute(text)
        self.voice_result.setText(message)
        if success:
            self.voice_result.setStyleSheet("color: #22C55E;")
        else:
            self.voice_result.setStyleSheet("color: #FBBF24;")

    
    def toggle_system(self, enabled):
        if not self.worker:
            return

        # System and keyboard control are mutually exclusive.
        if enabled:
            self.keyboard_button.setChecked(False)
            self.worker.set_keyboard_enabled(False)

        self.worker.set_system_enabled(enabled)

        if enabled:
            mode = self.system_mode_combo.currentText()
            self.worker.set_system_mode(mode)
            self.system_status_label.setText(
                f"{mode} control active"
            )
        else:
            self.system_status_label.setText(
                "System controls disabled"
            )

    def update_system_mode(self, mode):
        if self.worker:
            self.worker.set_system_mode(mode)

    def update_system_value(self, mode, value):
        self.system_status_label.setText(
            f"{mode}: {value}%"
        )
        self.system_progress.setValue(value)

    def update_system_message(self, message):
        self.system_status_label.setText(message)

    
    def switch_application(self):
        VoiceController.send_shortcut(0x12, 0x09)

    def show_desktop(self):
        VoiceController.send_shortcut(0x5B, 0x44)

    def browser_focus(self):
        VoiceController.send_shortcut(0x11, 0x4C)