
import pyautogui

from config import CURSOR_SMOOTHING


class MouseController:
    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()

        self.previous_x = None
        self.previous_y = None

        self.left_was_pinched = False
        self.right_was_pinched = False

        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0

    def update(self, x, y, left_pinch, right_pinch):
        # Convert normalized camera coordinates to screen coordinates.
        target_x = int(x * self.screen_width)
        target_y = int(y * self.screen_height)

        target_x = max(0, min(target_x, self.screen_width - 1))
        target_y = max(0, min(target_y, self.screen_height - 1))

        if self.previous_x is None:
            self.previous_x = target_x
            self.previous_y = target_y

        # Smooth cursor movement.
        alpha = CURSOR_SMOOTHING

        smooth_x = int(
            self.previous_x + alpha * (target_x - self.previous_x)
        )
        smooth_y = int(
            self.previous_y + alpha * (target_y - self.previous_y)
        )

        self.previous_x = smooth_x
        self.previous_y = smooth_y

        pyautogui.moveTo(smooth_x, smooth_y, _pause=False)

        # Left pinch: press and hold for dragging.
        if left_pinch and not self.left_was_pinched:
            pyautogui.mouseDown(button="left")

        elif not left_pinch and self.left_was_pinched:
            pyautogui.mouseUp(button="left")

        # Right pinch: one right-click per pinch.
        if right_pinch and not self.right_was_pinched:
            pyautogui.click(button="right")

        self.left_was_pinched = left_pinch
        self.right_was_pinched = right_pinch

    def release(self):
        if self.left_was_pinched:
            pyautogui.mouseUp(button="left")

        self.left_was_pinched = False
        self.right_was_pinched = False

    def reset(self):
        self.release()
        self.previous_x = None
        self.previous_y = None
