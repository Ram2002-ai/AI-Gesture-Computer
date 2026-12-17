import ctypes
import os
import shutil
import subprocess
import webbrowser

class VoiceController:
    @staticmethod
    def send_media_key(vk_code):
        key_up = 0x0002
        try:
            ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0)
            ctypes.windll.user32.keybd_event(
                vk_code,
                0,
                key_up,
                0,
            )
            return True
        except Exception:
            return False

    @staticmethod
    def send_shortcut(*vk_codes):
        key_up = 0x0002
        try:
            for vk_code in vk_codes:
                ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0)
            for vk_code in reversed(vk_codes):
                ctypes.windll.user32.keybd_event(
                    vk_code,
                    0,
                    key_up,
                    0,
                )
            return True
        except Exception:
            return False

    @classmethod
    def volume_up(cls):
        return cls.send_media_key(0xAF)

    @classmethod
    def volume_down(cls):
        return cls.send_media_key(0xAE)

    @classmethod
    def volume_mute(cls):
        return cls.send_media_key(0xAD)

    @classmethod
    def play_pause(cls):
        return cls.send_media_key(0xB3)

    @classmethod
    def next_track(cls):
        return cls.send_media_key(0xB0)

    @classmethod
    def previous_track(cls):
        return cls.send_media_key(0xB1)

    @staticmethod
    def brightness_up():
        try:
            import screen_brightness_control as sbc

            current = sbc.get_brightness()[0]
            sbc.set_brightness(min(100, current + 10))
            return True
        except Exception:
            return False

    @staticmethod
    def brightness_down():
        try:
            import screen_brightness_control as sbc

            current = sbc.get_brightness()[0]
            sbc.set_brightness(max(0, current - 10))
            return True
        except Exception:
            return False

    @staticmethod
    def open_application(command):
        try:
            if command == "notepad":
                subprocess.Popen(["notepad.exe"])
            elif command == "calculator":
                subprocess.Popen(["calc.exe"])
            elif command == "explorer":
                subprocess.Popen(["explorer.exe"])
            elif command == "settings":
                subprocess.Popen(["explorer.exe", "ms-settings:"])
            elif command == "chrome":
                chrome = shutil.which("chrome")
                if chrome:
                    subprocess.Popen([chrome])
                else:
                    paths = [
                        os.path.expandvars(
                            r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"
                        ),
                        os.path.expandvars(
                            r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
                        ),
                        os.path.expandvars(
                            r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
                        ),
                    ]
                    existing = next(
                        (path for path in paths if os.path.isfile(path)),
                        None,
                    )
                    if existing:
                        subprocess.Popen([existing])
                    else:
                        return False, "Google Chrome was not found"
            elif command == "browser":
                webbrowser.open("https://www.google.com")
            else:
                return False, "Unknown application command"

            return True, f"{command.title()} opened"
        except Exception as error:
            return False, f"Unable to open {command}: {error}"

    def execute(self, text):
        normalized = " ".join(text.lower().strip().split())

        if normalized in ("open notepad", "open chrome", "open calculator",
                          "open file explorer", "open browser", "open settings"):
            app_name = {
                "open notepad": "notepad",
                "open chrome": "chrome",
                "open calculator": "calculator",
                "open file explorer": "explorer",
                "open browser": "browser",
                "open settings": "settings",
            }[normalized]
            return self.open_application(app_name)

        if normalized == "switch application":
            return (
                (True, "Switched application")
                if self.send_shortcut(0x12, 0x09)
                else (False, "Unable to switch application")
            )

        if normalized == "show desktop":
            return (
                (True, "Desktop shown")
                if self.send_shortcut(0x5B, 0x44)
                else (False, "Unable to show desktop")
            )

        if normalized == "increase volume":
            return (
                (True, "Volume increased")
                if self.volume_up()
                else (False, "Unable to increase volume")
            )

        if normalized == "decrease volume":
            return (
                (True, "Volume decreased")
                if self.volume_down()
                else (False, "Unable to decrease volume")
            )

        if normalized == "mute volume":
            return (
                (True, "Volume muted")
                if self.volume_mute()
                else (False, "Unable to mute volume")
            )

        if normalized in ("play music", "play pause", "play/pause",
                          "pause play", "pause playback"):
            return (
                (True, "Play / pause toggled")
                if self.play_pause()
                else (False, "Unable to toggle playback")
            )

        if normalized == "next track":
            return (
                (True, "Next track")
                if self.next_track()
                else (False, "Unable to change track")
            )

        if normalized == "previous track":
            return (
                (True, "Previous track")
                if self.previous_track()
                else (False, "Unable to change track")
            )

        if normalized == "increase brightness":
            return (
                (True, "Brightness increased")
                if self.brightness_up()
                else (False, "Brightness control is unavailable")
            )

        if normalized == "decrease brightness":
            return (
                (True, "Brightness decreased")
                if self.brightness_down()
                else (False, "Brightness control is unavailable")
            )

        return False, "Command not recognized"