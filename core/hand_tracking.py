
import cv2
import mediapipe as mp


class HandTracker:
    def __init__(
        self,
        max_hands=2,
        detection_confidence=0.7,
        tracking_confidence=0.7
    ):
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )

    def process(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.hands.process(rgb)

        detected = []

        if result.multi_hand_landmarks:
            for i, hand_landmarks in enumerate(
                result.multi_hand_landmarks
            ):
                handedness = "Unknown"

                if result.multi_handedness:
                    handedness = (
                        result.multi_handedness[i]
                        .classification[0].label
                    )

                self.mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )

                detected.append({
                    "label": handedness,
                    "landmarks": hand_landmarks
                })

        return frame, detected

    def close(self):
        self.hands.close()
