# Autoclicker

A small Windows autoclicker. Pick a click rate (1 to 100 per second) and a mouse button, then start clicking from the window or with the F6 key.

## Get the exe

Open the Actions tab on GitHub, pick the latest successful run, and download the `Autoclicker` artifact. Windows SmartScreen may warn about the exe because it is not signed.

## Run from source

```
pip install -r requirements.txt
python autoclicker.py
```

## Build locally

```
pip install -r requirements.txt pyinstaller
pyinstaller --onefile --windowed --name Autoclicker autoclicker.py
```

The exe ends up in `dist/`.

## Usage

Set clicks per second, choose Left or Right, and press Start. Clicking begins 2 seconds later, so you have time to move the mouse where you want it. Press F6 to start or stop from anywhere, even when the window is not focused. Closing the window stops clicking.
