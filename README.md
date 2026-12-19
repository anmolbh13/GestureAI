# GestureAI – Real-Time Hand Gesture Recognition

A Python desktop application that detects and recognizes hand gestures using your webcam in real time.

## Features

- Real-time hand gesture recognition.
- Webcam-based detection.
- 14 supported gestures.
- Interactive desktop interface built with CustomTkinter.
- Live camera preview and detection results.
- Adjustable camera and detection settings.
- No account, database, or backend required.
- All recognition happens locally on your computer.

## Supported Gestures

1. Thumbs Up
2. Thumbs Down
3. OK
4. Peace
5. Open Palm
6. Pointing
7. Fist
8. Rock
9. Pinch
10. Three
11. Four
12. Shaka
13. Finger Heart
14. Crossed Fingers

## Requirements

- Python 3.12 recommended
- A working webcam
- Internet connection for initial installation

## Installation Guide

### Step 1 – Download the Project

Open a terminal and run:

```bash
git clone https://github.com/KrupaMohan/Indian-Sign-Language-ISL--recognition-and-translation.git
```

Enter the project folder:

```bash
cd Indian-Sign-Language-ISL--recognition-and-translation
```

### Step 2 – Create a Virtual Environment

**Windows:**

```bash
py -3.12 -m venv venv
venv\Scripts\activate
```

**Linux:**

```bash
python3.12 -m venv venv
source venv/bin/activate
```

### Step 3 – Install Dependencies

Install all required Python packages with one command:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

This automatically installs the dependencies required by GestureAI.

### Step 4 – Launch the Application

```bash
python ui.py
```

Allow webcam access if your operating system requests permission.
### Step 4 – Launch GestureAI

Run:

```bash
python ui.py
```

The application should open and allow you to start webcam-based gesture recognition.

## Project Structure

```text
GestureAI/
│
├── ui.py
├── gesture_app.py
├── assets/
│   └── gestures/
│       ├── thumbs_up.png
│       ├── thumbs_down.png
│       ├── ok.png
│       ├── peace.png
│       ├── open_palm.png
│       ├── pointing.png
│       ├── fist.png
│       ├── rock.png
│       ├── pinch.png
│       ├── three.png
│       ├── four.png
│       ├── shaka.png
│       ├── finger_heart.png
│       └── crossed_fingers.png
│
└── README.md
```

## Troubleshooting

**1. Webcam not opening**

- Check that your webcam is connected.
- Close other applications using the webcam.
- Check camera permissions.

**2. ModuleNotFoundError**

Make sure your virtual environment is activated and install the dependencies again.

**3. Gestures detected incorrectly**

- Keep your hand visible inside the camera frame.
- Use good lighting.
- Keep your palm facing the camera.
- Avoid placing multiple hands in the frame.

## Privacy

GestureAI processes webcam frames locally. It does not require a backend or database and does not upload webcam footage to a server.

## License

This project is intended for educational and demonstration purposes.