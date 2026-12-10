# Autoclicker

A small Windows autoclicker. Pick a click rate (1 to 100 per second) and a mouse button, then start clicking from the window or with the F6 key.

## Install

1. Click Code, then Download ZIP, on the [repo page](https://github.com/Thai2229/autoclicker) and unzip it somewhere permanent.
2. Double-click `install.bat`. It needs [Python 3](https://www.python.org/downloads/). It sets up the app, then asks whether to add Autoclicker as a desktop app (Desktop and Start menu shortcuts). Answer Y to get the shortcuts, then use them to launch it any time.

Keep the unzipped folder where it is, because the shortcuts point to it. If Windows SmartScreen warns about `install.bat`, click More info, then Run anyway.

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
