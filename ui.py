
import cv2
import mediapipe as mp
import customtkinter as ctk
import threading
import queue
import math

from pathlib import Path
from PIL import Image


# =====================================================
# APPEARANCE
# =====================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
ctk.set_widget_scaling(1.0)
ctk.set_window_scaling(1.0)

BG = "#080F1E"
SIDEBAR = "#0D1A2D"
PANEL = "#14223A"
CARD = "#1B2B46"
BORDER = "#2B4267"
CYAN = "#22D3EE"
BLUE = "#087CF0"
GREEN = "#22C55E"
RED = "#DC2626"


# =====================================================
# GESTURES
# =====================================================

GESTURES = [
    ("👍", "THUMBS UP"),
    ("👎", "THUMBS DOWN"),
    ("👌", "OK"),
    ("✌️", "PEACE"),
    ("✋", "OPEN PALM"),
    ("☝️", "POINTING"),
    ("✊", "FIST"),
    ("🤘", "ROCK"),
    ("🤏", "PINCH"),
    ("3️⃣", "THREE"),
    ("4️⃣", "FOUR"),
    ("🤟", "SHAKA"),
    ("🫰", "FINGER HEART"),
    ("🤞", "CROSSED FINGERS"),
]

ICON_FILES = {
    "THUMBS UP": "thumbs_up.png",
    "THUMBS DOWN": "thumbs_down.png",
    "OK": "ok.png",
    "PEACE": "peace.png",
    "OPEN PALM": "open_palm.png",
    "POINTING": "pointing.png",
    "FIST": "fist.png",
    "ROCK": "rock.png",
    "PINCH": "pinch.png",
    "THREE": "three.png",
    "FOUR": "four.png",
    "SHAKA": "shaka.png",
    "FINGER HEART": "finger_heart.png",
    "CROSSED FINGERS": "crossed_fingers.png",
}

DESCRIPTIONS = {
    "THUMBS UP": "Thumb raised upwards.",
    "THUMBS DOWN": "Thumb pointing downwards.",
    "OK": "Thumb and index finger form a circle.",
    "PEACE": "Index and middle fingers raised.",
    "OPEN PALM": "All fingers extended.",
    "POINTING": "Index finger extended.",
    "FIST": "All fingers closed.",
    "ROCK": "Index and little finger extended.",
    "PINCH": "Thumb and index finger brought together.",
    "THREE": "Three fingers extended.",
    "FOUR": "Four fingers extended.",
    "SHAKA": "Thumb and little finger extended.",
    "FINGER HEART": "Finger-heart hand pose.",
    "CROSSED FINGERS": "Visual reference; not yet recognized.",
}


# =====================================================
# RECOGNITION
# =====================================================

def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)






def recognize_gesture(hand):

    lm = hand.landmark

    def dist(a, b):
        return math.hypot(
            lm[a].x - lm[b].x,
            lm[a].y - lm[b].y
        )

    palm = dist(0, 9)

    if palm < 0.001:
        return "UNKNOWN"

    # Finger extension
    index = dist(8, 0) > dist(6, 0) * 1.12
    middle = dist(12, 0) > dist(10, 0) * 1.12
    ring = dist(16, 0) > dist(14, 0) * 1.10
    pinky = dist(20, 0) > dist(18, 0) * 1.08

    fingers = [index, middle, ring, pinky]

    # Thumb direction
    ax = lm[5].x - lm[17].x
    ay = lm[5].y - lm[17].y
    axis_length = math.hypot(ax, ay)

    thumb_extended = False

    if axis_length > 0:
        ux = ax / axis_length
        uy = ay / axis_length

        thumb_extension = (
            (lm[4].x - lm[3].x) * ux +
            (lm[4].y - lm[3].y) * uy
        )

        thumb_extended = thumb_extension > palm * 0.12

    # Thumb/index proximity
    thumb_index_touch = dist(4, 8) < palm * 0.40

    # Crossed fingers
    mcp_difference = lm[5].x - lm[9].x
    tip_difference = lm[8].x - lm[12].x

    crossed = (
        index and middle
        and mcp_difference * tip_difference < 0
        and abs(tip_difference) < palm * 0.65
    )

    # Crossed fingers
    if crossed and not ring and not pinky:
        return "CROSSED FINGERS"

    # OK
    if thumb_index_touch and middle and ring and pinky:
        return "OK"

    # Shaka
    if thumb_extended and pinky and not index and not middle and not ring:
        return "SHAKA"

    # Rock
    if index and pinky and not middle and not ring:
        return "ROCK"

    # Thumbs up/down
    if thumb_extended and not any(fingers):
        if lm[4].y < lm[3].y:
            return "THUMBS UP"
        return "THUMBS DOWN"

    # Fist: all four fingers folded.
    # Thumb position alone should not turn it into Finger Heart.
    if not any(fingers):
        return "FIST"

    # Finger Heart: require index finger to be folded
    # and thumb/index tips close, with remaining fingers folded.
    if (
        not index
        and not middle
        and not ring
        and not pinky
        and thumb_index_touch
    ):
        return "FINGER HEART"

    # Four
    if all(fingers) and not thumb_extended:
        return "FOUR"

    # Open palm
    if all(fingers) and thumb_extended:
        return "OPEN PALM"

    # Pointing
    if index and not middle and not ring and not pinky:
        return "POINTING"

    # Peace
    if index and middle and not ring and not pinky:
        return "PEACE"

    # Three
    if index and middle and ring and not pinky:
        return "THREE"

    return "UNKNOWN"




# =====================================================
# APPLICATION
# =====================================================

class GestureApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("Gesture AI | Hand Recognition")
        self.geometry("1550x950")
        self.minsize(1150, 750)
        self.configure(fg_color=BG)

        self.running = False
        self.stop_event = threading.Event()

        self.messages = queue.Queue(maxsize=2)

        self.camera_index = 0
        self.detection_confidence = 0.65
        self.camera_thread = None
        self.camera_error = None

        # Image storage
        self.gesture_images = {}
        self.load_gesture_images()

        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()

        self.content = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=BG
        )

        self.content.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self.pages = {}

        self.create_dashboard()
        self.create_library()
        self.create_settings()
        self.create_about()

        self.show_page("Dashboard")

        self.protocol("WM_DELETE_WINDOW", self.close_app)

        self.after(30, self.update_interface)

    # =================================================
    # LOAD PNG ICONS
    # =================================================

    def load_gesture_images(self):

        folder = Path(__file__).parent / "assets" / "gestures"

        for label, filename in ICON_FILES.items():

            path = folder / filename

            if not path.exists():
                print(f"Missing gesture icon: {path}")
                continue

            try:
                image = Image.open(path).convert("RGBA")
                self.gesture_images[label] = image

            except Exception as error:
                print(f"Could not load {filename}: {error}")

    def create_gesture_icon(self, parent, label, size):

        image = self.gesture_images.get(label)

        if image is None:

            return ctk.CTkLabel(
                parent,
                text=label[:2],
                font=("Arial", 18, "bold"),
                width=size[0]
            )

        photo = ctk.CTkImage(
            light_image=image,
            dark_image=image,
            size=size
        )

        icon = ctk.CTkLabel(
            parent,
            text="",
            image=photo,
            width=size[0]
        )

        # Keep image reference alive
        icon.image = photo

        return icon

    # =================================================
    # SIDEBAR
    # =================================================

    def create_sidebar(self):

        sidebar = ctk.CTkFrame(
            self,
            width=235,
            corner_radius=0,
            fg_color=SIDEBAR
        )

        sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="GESTURE AI",
            font=("Arial", 29, "bold"),
            text_color=CYAN
        ).pack(pady=(55, 45))

        self.navigation_buttons = {}

        for name in [
            "Dashboard",
            "Gesture Library",
            "Settings",
            "About"
        ]:

            button = ctk.CTkButton(
                sidebar,
                text=name,
                height=55,
                font=("Arial", 17, "bold"),
                anchor="w",
                fg_color="transparent",
                hover_color="#263B59",
                corner_radius=12,
                command=lambda page=name: self.show_page(page)
            )

            button.pack(
                fill="x",
                padx=15,
                pady=7
            )

            self.navigation_buttons[name] = button

        footer = ctk.CTkFrame(
            sidebar,
            fg_color="transparent"
        )

        footer.pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=25
        )

        ctk.CTkFrame(
            footer,
            height=2,
            fg_color=BORDER
        ).pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            footer,
            text="LOCAL PROCESSING",
            font=("Arial", 15, "bold"),
            text_color="#93C5FD"
        ).pack()

        ctk.CTkLabel(
            footer,
            text="No prediction history stored",
            font=("Arial", 13),
            text_color="#94A3B8"
        ).pack(pady=8)

    # =================================================
    # PAGE MANAGEMENT
    # =================================================

    def create_page(self, name):

        page = ctk.CTkFrame(
            self.content,
            fg_color=BG
        )

        page.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)

        self.pages[name] = page

        return page

    def show_page(self, name):

        for page in self.pages.values():
            page.grid_remove()

        self.pages[name].grid()

        for button_name, button in self.navigation_buttons.items():

            if button_name == name:

                button.configure(
                    fg_color=BLUE,
                    hover_color="#0968C5"
                )

            else:

                button.configure(
                    fg_color="transparent",
                    hover_color="#263B59"
                )

    # =================================================
    # DASHBOARD
    # =================================================

    def create_dashboard(self):

        page = self.create_page("Dashboard")

        ctk.CTkLabel(
            page,
            text="Hand Gesture Recognition",
            font=("Arial", 32, "bold")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=30,
            pady=25
        )

        body = ctk.CTkFrame(
            page,
            fg_color="transparent"
        )

        body.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=15,
            pady=10
        )

        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        # CAMERA PANEL

        camera_panel = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=18
        )

        camera_panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(5, 10)
        )

        camera_panel.grid_columnconfigure(0, weight=1)
        camera_panel.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            camera_panel,
            text="LIVE CAMERA",
            font=("Arial", 21, "bold")
        ).grid(
            row=0,
            column=0,
            pady=18
        )

        self.camera_label = ctk.CTkLabel(
            camera_panel,
            text="Camera stopped",
            font=("Arial", 24),
            fg_color="#060B15",
            corner_radius=12
        )

        self.camera_label.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=15,
            pady=10
        )

        controls = ctk.CTkFrame(
            camera_panel,
            fg_color="transparent"
        )

        controls.grid(
            row=2,
            column=0,
            pady=20
        )

        self.start_button = ctk.CTkButton(
            controls,
            text="START CAMERA",
            width=190,
            height=55,
            font=("Arial", 16, "bold"),
            fg_color=BLUE,
            hover_color="#0968C5",
            command=self.start_camera
        )

        self.start_button.pack(
            side="left",
            padx=7
        )

        self.stop_button = ctk.CTkButton(
            controls,
            text="STOP CAMERA",
            width=190,
            height=55,
            font=("Arial", 16, "bold"),
            fg_color=RED,
            hover_color="#B91C1C",
            command=self.stop_camera,
            state="disabled"
        )

        self.stop_button.pack(
            side="left",
            padx=7
        )

        # RIGHT PANEL

        right = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=18
        )

        right.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(10, 5)
        )

        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(4, weight=1)

        ctk.CTkLabel(
            right,
            text="DETECTION RESULT",
            font=("Arial", 21, "bold")
        ).grid(
            row=0,
            column=0,
            pady=(20, 8)
        )

        self.result_label = ctk.CTkLabel(
            right,
            text="Waiting...",
            font=("Arial", 30, "bold"),
            text_color=CYAN,
            wraplength=350
        )

        self.result_label.grid(
            row=1,
            column=0,
            pady=12
        )

        self.status_label = ctk.CTkLabel(
            right,
            text="● Camera stopped",
            font=("Arial", 15, "bold"),
            text_color="#F87171"
        )

        self.status_label.grid(
            row=2,
            column=0,
            pady=8
        )

        ctk.CTkFrame(
            right,
            height=2,
            fg_color=BORDER
        ).grid(
            row=3,
            column=0,
            sticky="ew",
            padx=15,
            pady=10
        )

        ctk.CTkLabel(
            right,
            text="SUPPORTED GESTURES",
            font=("Arial", 19, "bold")
        ).grid(
            row=4,
            column=0,
            sticky="new",
            pady=(5, 5)
        )

        gesture_scroll = ctk.CTkScrollableFrame(
            right,
            fg_color="transparent"
        )

        gesture_scroll.grid(
            row=4,
            column=0,
            sticky="nsew",
            padx=8,
            pady=(42, 10)
        )

        gesture_scroll.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        for i, (_, label) in enumerate(GESTURES):

            row = ctk.CTkFrame(
                gesture_scroll,
                fg_color=CARD,
                corner_radius=12,
                height=65
            )

            row.grid(
                row=i // 2,
                column=i % 2,
                sticky="ew",
                padx=5,
                pady=5
            )

            row.grid_columnconfigure(1, weight=1)
            row.grid_propagate(False)

            icon = self.create_gesture_icon(
                row,
                label,
                (55, 48)
            )

            icon.grid(
                row=0,
                column=0,
                padx=5,
                pady=5
            )

            ctk.CTkLabel(
                row,
                text=label,
                font=("Arial", 13, "bold"),
                anchor="w"
            ).grid(
                row=0,
                column=1,
                sticky="ew",
                padx=3
            )

    # =================================================
    # GESTURE LIBRARY
    # =================================================

    def create_library(self):

        page = self.create_page("Gesture Library")

        ctk.CTkLabel(
            page,
            text="Gesture Library",
            font=("Arial", 32, "bold")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=30,
            pady=25
        )

        grid = ctk.CTkScrollableFrame(
            page,
            fg_color=PANEL,
            corner_radius=15
        )

        grid.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=30,
            pady=15
        )

        grid.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        for i, (_, label) in enumerate(GESTURES):

            card = ctk.CTkFrame(
                grid,
                fg_color=CARD,
                corner_radius=16
            )

            card.grid(
                row=i // 2,
                column=i % 2,
                padx=12,
                pady=12,
                sticky="nsew"
            )

            icon = self.create_gesture_icon(
                card,
                label,
                (115, 90)
            )

            icon.pack(pady=(18, 5))

            ctk.CTkLabel(
                card,
                text=label,
                font=("Arial", 19, "bold"),
                text_color=CYAN
            ).pack(pady=5)

            ctk.CTkLabel(
                card,
                text=DESCRIPTIONS[label],
                font=("Arial", 14),
                text_color="#CBD5E1",
                wraplength=300,
                justify="center"
            ).pack(
                padx=15,
                pady=(5, 20)
            )

    # =================================================
    # SETTINGS
    # =================================================

    def create_settings(self):

        page = self.create_page("Settings")

        ctk.CTkLabel(
            page,
            text="Settings",
            font=("Arial", 32, "bold")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=30,
            pady=25
        )

        panel = ctk.CTkFrame(
            page,
            fg_color=PANEL,
            corner_radius=18
        )

        panel.grid(
            row=1,
            column=0,
            sticky="new",
            padx=30,
            pady=15
        )

        ctk.CTkLabel(
            panel,
            text="Camera Index",
            font=("Arial", 19, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(25, 8)
        )

        self.camera_option = ctk.CTkOptionMenu(
            panel,
            values=["0", "1", "2"],
            command=self.change_camera
        )

        self.camera_option.set("0")

        self.camera_option.pack(
            anchor="w",
            padx=25,
            pady=8
        )

        ctk.CTkLabel(
            panel,
            text="Hand Detection Confidence",
            font=("Arial", 19, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(25, 8)
        )

        self.confidence_label = ctk.CTkLabel(
            panel,
            text="65%",
            font=("Arial", 16)
        )

        self.confidence_label.pack(
            anchor="w",
            padx=25
        )

        self.confidence_slider = ctk.CTkSlider(
            panel,
            from_=0.4,
            to=0.9,
            number_of_steps=10,
            command=self.change_confidence
        )

        self.confidence_slider.set(0.65)

        self.confidence_slider.pack(
            fill="x",
            padx=25,
            pady=15
        )

        ctk.CTkLabel(
            panel,
            text="Stop the camera before changing settings.",
            font=("Arial", 14),
            text_color="#94A3B8"
        ).pack(
            anchor="w",
            padx=25,
            pady=(5, 25)
        )

    def change_camera(self, value):

        if not self.running:
            self.camera_index = int(value)
        else:
            self.camera_option.set(str(self.camera_index))

    def change_confidence(self, value):

        self.confidence_label.configure(
            text=f"{int(value * 100)}%"
        )

        if not self.running:
            self.detection_confidence = float(value)

    # =================================================
    # ABOUT
    # =================================================

    def create_about(self):

        page = self.create_page("About")

        ctk.CTkLabel(
            page,
            text="About Gesture AI",
            font=("Arial", 32, "bold")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=30,
            pady=25
        )

        card = ctk.CTkFrame(
            page,
            fg_color=PANEL,
            corner_radius=18
        )

        card.grid(
            row=1,
            column=0,
            sticky="new",
            padx=30,
            pady=15
        )

        ctk.CTkLabel(
            card,
            text=(
                "Gesture AI is a webcam-based hand gesture "
                "recognition application.\n\n"

                "TECHNOLOGY\n"
                "• Python\n"
                "• OpenCV\n"
                "• MediaPipe\n"
                "• CustomTkinter\n\n"

                "Camera frames are processed locally.\n"
                "No database or prediction history is stored."
            ),
            font=("Arial", 19),
            justify="left"
        ).pack(
            anchor="w",
            padx=30,
            pady=30
        )

    # =================================================
    # CAMERA
    # =================================================

    def start_camera(self):

        if self.running:
            return

        self.stop_event.clear()
        self.running = True
        self.camera_error = None

        self.start_button.configure(
            state="disabled"
        )

        self.stop_button.configure(
            state="normal"
        )

        self.status_label.configure(
            text="● Starting camera...",
            text_color="#FACC15"
        )

        self.camera_thread = threading.Thread(
            target=self.camera_loop,
            daemon=True
        )

        self.camera_thread.start()

    def camera_loop(self):

        camera = cv2.VideoCapture(self.camera_index)

        if not camera.isOpened():

            camera.release()

            self.send((
                "ERROR",
                "Could not open camera. Check camera index."
            ))

            self.send(("STOPPED",))
            return

        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        mp_hands = mp.solutions.hands
        mp_draw = mp.solutions.drawing_utils

        try:

            with mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=self.detection_confidence,
                min_tracking_confidence=self.detection_confidence
            ) as hands:

                while not self.stop_event.is_set():

                    success, frame = camera.read()

                    if not success:
                        break

                    frame = cv2.flip(frame, 1)

                    rgb = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGR2RGB
                    )

                    results = hands.process(rgb)

                    gesture = "No hand detected"

                    if results.multi_hand_landmarks:

                        for hand in results.multi_hand_landmarks:

                            mp_draw.draw_landmarks(
                                frame,
                                hand,
                                mp_hands.HAND_CONNECTIONS
                            )

                            gesture = recognize_gesture(hand)

                    cv2.putText(
                        frame,
                        gesture,
                        (20, 45),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (56, 189, 248),
                        2
                    )

                    self.send((
                        "FRAME",
                        frame,
                        gesture
                    ))

        except Exception as error:

            self.send((
                "ERROR",
                str(error)
            ))

        finally:

            camera.release()
            self.send(("STOPPED",))

    # =================================================
    # MESSAGE QUEUE
    # =================================================

    def send(self, message):

        try:

            if self.messages.full():
                self.messages.get_nowait()

            self.messages.put_nowait(message)

        except queue.Empty:
            pass

        except queue.Full:
            pass

    # =================================================
    # UI UPDATE
    # =================================================

    def update_interface(self):

        try:

            while True:

                item = self.messages.get_nowait()

                if item[0] == "FRAME":

                    frame = item[1]
                    gesture = item[2]

                    rgb = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGR2RGB
                    )

                    image = Image.fromarray(rgb)

                    width = max(
                        self.camera_label.winfo_width() - 20,
                        400
                    )

                    height = max(
                        self.camera_label.winfo_height() - 20,
                        300
                    )

                    image.thumbnail((width, height))

                    photo = ctk.CTkImage(
                        light_image=image,
                        dark_image=image,
                        size=image.size
                    )

                    self.camera_label.configure(
                        image=photo,
                        text=""
                    )

                    self.camera_label.image = photo

                    self.result_label.configure(
                        text=gesture
                    )

                    self.status_label.configure(
                        text="● Camera running",
                        text_color=GREEN
                    )

                elif item[0] == "ERROR":

                    self.camera_error = item[1]

                    self.status_label.configure(
                        text="● " + item[1],
                        text_color="#F87171"
                    )

                elif item[0] == "STOPPED":

                    self.running = False

                    self.start_button.configure(
                        state="normal"
                    )

                    self.stop_button.configure(
                        state="disabled"
                    )

                    if self.camera_error:

                        self.status_label.configure(
                            text="● Camera error",
                            text_color="#F87171"
                        )

                        self.result_label.configure(
                            text="Camera unavailable"
                        )

                    else:

                        self.status_label.configure(
                            text="● Camera stopped",
                            text_color="#F87171"
                        )

                        self.result_label.configure(
                            text="Waiting..."
                        )

                    self.camera_label.configure(
                        image=None,
                        text="Camera stopped"
                    )

                    self.camera_label.image = None

        except queue.Empty:
            pass

        self.after(
            30,
            self.update_interface
        )

    # =================================================
    # STOP / EXIT
    # =================================================

    def stop_camera(self):

        if self.running:

            self.stop_event.set()

            self.status_label.configure(
                text="● Stopping camera...",
                text_color="#FACC15"
            )

    def close_app(self):

        self.stop_event.set()
        self.destroy()


# =====================================================
# RUN
# =====================================================

if __name__ == "__main__":

    app = GestureApp()
    app.mainloop()
