# GestureAI – Real-Time Hand Gesture Recognition

GestureAI is a Python-based desktop application that detects and recognizes hand gestures through a webcam in real time.

Built using Python, OpenCV, MediaPipe and CustomTkinter, it provides an interactive interface for recognizing everyday hand gestures.

## Features

- Real-time hand gesture recognition.
- Webcam-based detection.
- 14 supported gestures.
- Interactive desktop interface using CustomTkinter.
- Live camera preview and detection results.
- Adjustable camera and detection confidence settings.
- No account, database or backend required.
- Webcam processing happens locally on your computer.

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

- Python 3.12 (recommended).
- Windows 10/11 or Linux.
- Working webcam.
- Internet connection for initial installation.

## Installation Guide

### Step 1 – Download the Project

Open a terminal or command prompt.

```bash
git clone https://github.com/anmolbh13/GestureAI.git
cd GestureAI
```

### Step 2 – Create a Virtual Environment

**Windows (Command Prompt / PowerShell):**

```powershell
py -3.12 -m venv venv
```

Activate it:

```powershell
venv\Scripts\activate
```

**Linux (Ubuntu and other distributions):**

```bash
python3.12 -m venv venv
source venv/bin/activate
```

### Step 3 – Install Dependencies

First, upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install all project dependencies:

```bash
pip install -r requirements.txt
```

**Linux additional system packages:**

On Ubuntu/Debian, install the following if they are missing:

```bash
sudo apt update
sudo apt install python3-tk libgl1 libglib2.0-0
```

### Step 4 – Launch GestureAI

Run:

```bash
python ui.py
```

The application should open. Start the webcam from the application interface to begin gesture recognition.

## Project Structure

```text
GestureAI/
│
├── ui.py
├── gesture_app.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── assets/
    └── gestures/
        ├── thumbs_up.png
        ├── thumbs_down.png
        ├── ok.png
        ├── peace.png
        ├── open_palm.png
        ├── pointing.png
        ├── fist.png
        ├── rock.png
        ├── pinch.png
        ├── three.png
        ├── four.png
        ├── shaka.png
        ├── finger_heart.png
        └── crossed_fingers.png
```

## Troubleshooting

### 1. Webcam Not Opening

- Check that your webcam is connected.
- Close other applications using the webcam.
- Check camera permissions in your operating system.
- Try another camera index in Settings.

### 2. ModuleNotFoundError

Make sure your virtual environment is activated.

Run:

```bash
pip install -r requirements.txt
```

### 3. Gesture Recognition Is Incorrect

- Keep your hand visible inside the camera frame.
- Use sufficient lighting.
- Keep your palm facing the camera.
- Avoid placing multiple hands in the frame.

### 4. Tkinter Not Found (Linux)

Run:

```bash
sudo apt install python3-tk
```

## Privacy

GestureAI processes webcam frames locally on your computer.

- No user accounts.
- No database.
- No backend server.
- No webcam footage uploaded to a server.

## License

This project is intended for educational and demonstration purposes.