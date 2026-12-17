
import pyautogui

from config import KEYBOARD_ROWS


class KeyboardController:
    def __init__(self):
        self.previous_pinch = False

    def get_key(self, x, y):
        rows = KEYBOARD_ROWS
        row_count = len(rows)

        row_index = min(
            int(y * row_count),
            row_count - 1
        )

        row = rows[row_index]

        column_index = min(
            int(x * len(row)),
            len(row) - 1
        )

        return row[column_index]

    def press(self, key):
        if key == "SPACE":
            pyautogui.press("space")

        elif key == "BACKSPACE":
            pyautogui.press("backspace")

        elif key == "ENTER":
            pyautogui.press("enter")

        else:
            pyautogui.write(key.lower())

    def update(self, x, y, pinch):
        key = self.get_key(x, y)

        # Only press when the pinch changes from released to pressed.
        if pinch and not self.previous_pinch:
            self.press(key)

        self.previous_pinch = pinch

        return key

    def reset(self):
        self.previous_pinch = False
