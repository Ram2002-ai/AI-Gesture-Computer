from unittest.mock import patch

from controllers.keyboard_controller import KeyboardController


def test_keyboard_layout_mapping():
    controller = KeyboardController()

    assert controller.get_key(0.05, 0.05) == "Q"
    assert controller.get_key(0.95, 0.95) == "ENTER"


@patch("controllers.keyboard_controller.pyautogui")
def test_keyboard_pinch_is_pressed_once(mock_pyautogui):
    controller = KeyboardController()

    key = controller.update(0.05, 0.05, True)
    controller.update(0.05, 0.05, True)

    assert key == "Q"
    mock_pyautogui.write.assert_called_once_with("q")
