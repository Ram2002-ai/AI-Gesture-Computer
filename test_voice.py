from core.voice_recognition import VoiceRecognition


def main():
    voice = VoiceRecognition()
    print("Loading offline model...")
    voice.load_model()
    print("Starting microphone...")
    voice.start()
    print("Speak something. Press Ctrl+C to stop.")

    try:
        while True:
            text = voice.get_audio_result()
            if text:
                print("Recognized:", text)
    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        voice.stop()


if __name__ == "__main__":
    main()
