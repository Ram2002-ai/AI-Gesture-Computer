from unittest.mock import patch

from controllers.voice_controller import VoiceController


@patch.object(VoiceController, "open_application")
def test_allowlisted_application_commands(mock_open):
    mock_open.return_value = (True, "Notepad opened")
    controller = VoiceController()

    success, message = controller.execute("open notepad")

    assert success is True
    assert message == "Notepad opened"
    mock_open.assert_called_once_with("notepad")


def test_unrecognized_voice_command_is_rejected():
    controller = VoiceController()
    success, message = controller.execute("delete everything")

    assert success is False
    assert message == "Command not recognized"


@patch.object(VoiceController, "play_pause", return_value=True)
def test_play_pause_command_alias(mock_play_pause):
    controller = VoiceController()

    success, message = controller.execute("play/pause")

    assert success is True
    assert "toggled" in message
    mock_play_pause.assert_called_once_with()
