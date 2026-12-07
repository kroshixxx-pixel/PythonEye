# PythonEye

A full-screen animated eye rendered entirely from terminal text and ANSI true-color characters. No images, browser UI, GUI toolkit, or third-party packages are used.

## Run

\`\`\`bash
python main.py
\`\`\`

For the intended effect, run it in a modern terminal with ANSI 24-bit color support and maximize the terminal window. The app switches to the terminal's alternate full-screen buffer and uses the available terminal dimensions.

## Controls

- **Arrow keys / WASD** — move the pupil
- **Space** — pause/resume pupil easing
- **R** — return gaze to the center
- **Q / Esc** — quit and restore the terminal

Python 3.10+ recommended. Standard library only.
