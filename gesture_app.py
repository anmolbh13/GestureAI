
import cv2
import mediapipe as mp
import math

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

# Finger landmark tips and joints
TIPS = [8, 12, 16, 20]
PIPS = [6, 10, 14, 18]


def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def recognize_gesture(hand):
    lm = hand.landmark

    # Determine which fingers are extended
    fingers = [
        lm[TIPS[i]].y < lm[PIPS[i]].y
        for i in range(4)
    ]

    index, middle, ring, pinky = fingers

    # Thumb extension: compare thumb tip with its base
    thumb = distance(lm[4], lm[5]) > distance(lm[3], lm[5])

    # Fist
    if not any(fingers) and not thumb:
        return "FIST"

    # Open palm / Stop
    if all(fingers) and thumb:
        return "STOP / OPEN PALM"

    # Peace sign
    if index and middle and not ring and not pinky:
        return "PEACE"

    # Pointing
    if index and not middle and not ring and not pinky:
        return "POINTING"

    # Thumbs up / down
    if thumb and not any(fingers):
        if lm[4].y < lm[3].y:
            return "THUMBS UP"
        return "THUMBS DOWN"

    # OK sign: thumb and index tips close together
    if distance(lm[4], lm[8]) < 0.06 and middle and ring and pinky:
        return "OK"

    return "UNKNOWN"


camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not available")
    raise SystemExit

print("Gesture Recognition Started")
print("Press Q to quit")

with mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.65,
    min_tracking_confidence=0.65
) as hands:

    while True:
        success, frame = camera.read()

        if not success:
            print("Camera frame unavailable")
            break

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        gesture = "Show your hand"

        if results.multi_hand_landmarks:
            for hand in results.multi_hand_landmarks:
                mp_draw.draw_landmarks(
                    frame,
                    hand,
                    mp_hands.HAND_CONNECTIONS
                )

                gesture = recognize_gesture(hand)

        cv2.rectangle(frame, (0, 0), (640, 75), (25, 25, 25), -1)

        cv2.putText(
            frame,
            "GESTURE: " + gesture,
            (20, 48),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 255, 100),
            2
        )

        cv2.imshow("Hand Gesture Recognition", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

camera.release()
cv2.destroyAllWindows()

