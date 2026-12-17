
import ctypes

class SystemController:
    def __init__(self):
        self.volume_interface = None

        try:
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

            speakers = AudioUtilities.GetSpeakers()

            if hasattr(speakers, "EndpointVolume"):
                self.volume_interface = speakers.EndpointVolume
            else:
                self.volume_interface = speakers.Activate(
                    IAudioEndpointVolume._iid_,
                    CLSCTX_ALL,
                    None,
                )

        except Exception as error:
            print("Audio initialization error:", error)

    def set_volume(self, percentage):
        """Set Windows speaker volume from 0 to 100."""
        if self.volume_interface is None:
            return False

        try:
            percentage = max(0, min(100, percentage))

            self.volume_interface.SetMasterVolumeLevelScalar(
                percentage / 100.0,
                None
            )
            return True

        except Exception as error:
            print("Volume error:", error)
            return False

    def get_volume(self):
        if self.volume_interface is None:
            return 0

        try:
            return int(
                self.volume_interface.GetMasterVolumeLevelScalar()
                * 100
            )
        except Exception:
            return 0

    def set_brightness(self, percentage):
        """Set primary display brightness from 0 to 100."""
        try:
            import screen_brightness_control as sbc

            percentage = max(0, min(100, int(percentage)))
            sbc.set_brightness(percentage)
            return True

        except Exception as error:
            print("Brightness error:", error)
            return False

    @staticmethod
    def media_key(vk_code):
        """Send a Windows media key."""
        KEYEVENTF_KEYUP = 0x0002

        try:
            ctypes.windll.user32.keybd_event(
                vk_code, 0, 0, 0
            )
            ctypes.windll.user32.keybd_event(
                vk_code, 0, KEYEVENTF_KEYUP, 0
            )
            return True

        except Exception as error:
            print("Media key error:", error)
            return False

    def play_pause(self):
        return self.media_key(0xB3)

    def next_track(self):
        return self.media_key(0xB0)

    def previous_track(self):
        return self.media_key(0xB1)