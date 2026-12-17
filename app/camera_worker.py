
import cv2
import time
import math

from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage

from core.hand_tracking import HandTracker

from controllers.mouse_controller import MouseController
from controllers.keyboard_controller import KeyboardController
from controllers.system_controller import SystemController

from config import (
    CAMERA_INDEX,
    CAMERA_WIDTH,
    CAMERA_HEIGHT,
    MAX_HANDS,
    DETECTION_CONFIDENCE,
    TRACKING_CONFIDENCE,
    LEFT_PINCH_THRESHOLD,
    RIGHT_PINCH_THRESHOLD,
    VOLUME_MIN_DISTANCE,
    VOLUME_MAX_DISTANCE,
    SYSTEM_CONTROL_COOLDOWN,
    SWIPE_THRESHOLD
)

def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)

class CameraWorker(QThread):
    frame_ready = Signal(QImage)
    stats_ready = Signal(int, int, str)
    error_occurred = Signal(str)

    keyboard_hover = Signal(str)
    key_pressed = Signal(str)

    system_value = Signal(str, int)
    system_message = Signal(str)

    def __init__(self):
        super().__init__()

        self.camera = None
        self.tracker = None

        self.mouse = MouseController()
        self.keyboard = KeyboardController()
        self.system = None

        self.mouse_enabled = False
        self.keyboard_enabled = False
        self.system_enabled = False

        self.system_mode = "Volume"

        self.previous_keyboard_pinch = False
        self.previous_media_pinch = False

        self.last_media_action = 0
        self.previous_swipe_x = None
        self.last_brightness_update = 0
        self.last_brightness_value = -1

    def set_mouse_enabled(self, enabled):
        self.mouse_enabled = enabled

        if not enabled:
            self.mouse.reset()

    def set_keyboard_enabled(self, enabled):
        self.keyboard_enabled = enabled
        self.keyboard.reset()

    def set_system_enabled(self, enabled):
        self.system_enabled = enabled
        self.previous_media_pinch = False
        self.previous_swipe_x = None

    def set_system_mode(self, mode):
        self.system_mode = mode
        self.previous_media_pinch = False
        self.previous_swipe_x = None

    def handle_system_control(self, landmarks):
        thumb = landmarks[4]
        index = landmarks[8]
        middle = landmarks[12]
        ring = landmarks[16]
        pinky = landmarks[20]

        pinch_distance = distance(thumb, index)
        now = time.monotonic()

        if self.system_mode == "Volume":
            span = VOLUME_MAX_DISTANCE - VOLUME_MIN_DISTANCE

            normalized = (
                pinch_distance - VOLUME_MIN_DISTANCE
            ) / span

            volume = int(
                max(0, min(1, normalized)) * 100
            )

            self.system.set_volume(volume)
            self.system_value.emit("Volume", volume)

        elif self.system_mode == "Brightness":
            brightness = int((1.0 - index.y) * 100)
            brightness = max(0, min(100, brightness))

            now = time.monotonic()
            if (
                now - self.last_brightness_update > 0.5
                and abs(brightness - self.last_brightness_value) >= 3
            ):
                success = self.system.set_brightness(brightness)
                if success:
                    self.last_brightness_update = now
                    self.last_brightness_value = brightness
                    self.system_value.emit("Brightness", brightness)

        elif self.system_mode == "Media":
            pinch = (
                pinch_distance < LEFT_PINCH_THRESHOLD
            )

            # Pinch once to play/pause.
            if (
                pinch
                and not self.previous_media_pinch
                and now - self.last_media_action
                > SYSTEM_CONTROL_COOLDOWN
            ):
                self.system.play_pause()
                self.system_message.emit("Play / Pause")
                self.last_media_action = now

            self.previous_media_pinch = pinch

            # Swipe left/right using the index fingertip.
            if self.previous_swipe_x is not None:
                movement = index.x - self.previous_swipe_x

                if (
                    abs(movement) > SWIPE_THRESHOLD
                    and now - self.last_media_action
                    > SYSTEM_CONTROL_COOLDOWN
                ):
                    if movement > 0:
                        self.system.next_track()
                        self.system_message.emit("Next Track")
                    else:
                        self.system.previous_track()
                        self.system_message.emit("Previous Track")

                    self.last_media_action = now

            self.previous_swipe_x = index.x

    def run(self):
        try:
            import comtypes

            comtypes.CoInitialize()
            self.system = SystemController()

            self.camera = cv2.VideoCapture(
                CAMERA_INDEX,
                cv2.CAP_DSHOW
            )

            if not self.camera.isOpened():
                self.error_occurred.emit(
                    "Unable to open webcam."
                )
                return

            self.camera.set(
                cv2.CAP_PROP_FRAME_WIDTH,
                CAMERA_WIDTH
            )
            self.camera.set(
                cv2.CAP_PROP_FRAME_HEIGHT,
                CAMERA_HEIGHT
            )

            self.tracker = HandTracker(
                max_hands=MAX_HANDS,
                detection_confidence=DETECTION_CONFIDENCE,
                tracking_confidence=TRACKING_CONFIDENCE
            )

            previous_time = time.perf_counter()

            while not self.isInterruptionRequested():
                success, frame = self.camera.read()

                if not success:
                    self.error_occurred.emit(
                        "Unable to capture camera frame."
                    )
                    break

                frame = cv2.flip(frame, 1)
                frame, detected = self.tracker.process(frame)

                right_hand_found = False
                left_hand_found = False
                detected_labels = []

                for hand in detected:
                    label = hand["label"]
                    points = hand["landmarks"].landmark

                    detected_labels.append(label)

                    index = points[8]
                    thumb = points[4]
                    middle = points[12]

                    thumb_index = distance(thumb, index)
                    thumb_middle = distance(thumb, middle)

                    if label == "Right":
                        right_hand_found = True

                        if self.mouse_enabled:
                            self.mouse.update(
                                index.x,
                                index.y,
                                thumb_index < LEFT_PINCH_THRESHOLD,
                                thumb_middle < RIGHT_PINCH_THRESHOLD
                            )

                    elif label == "Left":
                        left_hand_found = True

                        if self.keyboard_enabled:
                            pinch = (
                                thumb_index < LEFT_PINCH_THRESHOLD
                            )

                            key = self.keyboard.update(
                                index.x, index.y, pinch
                            )

                            self.keyboard_hover.emit(key)

                            if (
                                pinch
                                and not self.previous_keyboard_pinch
                            ):
                                self.key_pressed.emit(key)

                            self.previous_keyboard_pinch = pinch

                        elif self.system_enabled:
                            self.handle_system_control(points)

                        else:
                            self.keyboard.reset()
                            self.previous_keyboard_pinch = False
                            self.previous_media_pinch = False

                if not right_hand_found:
                    self.mouse.reset()

                if not left_hand_found:
                    self.keyboard.reset()
                    self.previous_keyboard_pinch = False
                    self.previous_media_pinch = False
                    self.previous_swipe_x = None
                    self.keyboard_hover.emit("")

                hand_status = (
                    " + ".join(detected_labels)
                    if detected_labels else "No hands detected"
                )

                now = time.perf_counter()
                elapsed = now - previous_time
                fps = int(1 / elapsed) if elapsed > 0 else 0
                previous_time = now

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                height, width, channels = rgb.shape

                image = QImage(
                    rgb.data,
                    width,
                    height,
                    channels * width,
                    QImage.Format.Format_RGB888
                ).copy()

                self.frame_ready.emit(image)
                self.stats_ready.emit(
                    fps, len(detected), hand_status
                )

        except Exception as error:
            self.error_occurred.emit(str(error))

        finally:
            self.mouse.release()

            if self.tracker:
                self.tracker.close()

            if self.camera:
                self.camera.release()

            if self.system is not None:
                try:
                    import comtypes

                    comtypes.CoUninitialize()
                except Exception:
                    pass

    def stop(self):
        self.set_mouse_enabled(False)
        self.requestInterruption()
        self.wait()