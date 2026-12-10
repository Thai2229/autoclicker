import threading
import time

STOP_KEY_NAME = "F6"


class Clicker:
    def __init__(self, mouse, button, sleep=time.sleep):
        self._mouse = mouse
        self._button = button
        self._sleep = sleep
        self._stop = threading.Event()
        self._stop.set()
        self._thread = None

    @property
    def running(self):
        return not self._stop.is_set()

    def start(self, cps):
        try:
            cps = float(cps)
        except (TypeError, ValueError):
            raise ValueError("Clicks per second must be a number from 1 to 100")
        if not 1 <= cps <= 100:
            raise ValueError("Clicks per second must be a number from 1 to 100")
        if self.running:
            return
        self._stop = threading.Event()
        self._thread = threading.Thread(
            target=self._loop, args=(self._stop, 1 / cps), daemon=True
        )
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread is not None:
            # Short wait so a lingering thread is not mistaken for a new one; UI must not block.
            self._thread.join(timeout=0.1)

    def toggle(self, cps):
        if self.running:
            self.stop()
        else:
            self.start(cps)

    def _loop(self, stop, delay):
        while not stop.is_set():
            self._mouse.click(self._button)
            self._sleep(delay)


def main():
    import queue
    import tkinter as tk
    from tkinter import messagebox

    from pynput import keyboard, mouse

    root = tk.Tk()
    root.title("Autoclicker")
    root.resizable(False, False)

    cps = tk.StringVar(value="10")
    button = tk.StringVar(value="left")
    status = tk.StringVar(value="Stopped")
    buttons = {"left": mouse.Button.left, "right": mouse.Button.right}
    controller = mouse.Controller()
    # Plain attribute updated on the Tk thread; the click thread must not call Tk.
    selected = {"button": mouse.Button.left}
    hotkey_events = queue.Queue()
    f6_down = {"value": False}

    def choose_button():
        selected["button"] = buttons[button.get()]

    class Proxy:
        def click(self, _):
            controller.click(selected["button"])

    clicker = Clicker(Proxy(), None)

    def refresh():
        if clicker.running:
            status.set("Clicking…")
            toggle_button.config(text="Stop")
        else:
            status.set("Stopped")
            toggle_button.config(text="Start")

    def toggle():
        try:
            clicker.toggle(cps.get())
        except ValueError as error:
            messagebox.showerror("Autoclicker", str(error))
        refresh()

    def on_button():
        # Delay the start so the first left click doesn't land on our own Stop button.
        if clicker.running:
            toggle()
        else:
            status.set("Starting in 2s, move the mouse to the target…")
            root.after(2000, start_if_stopped)

    def start_if_stopped():
        if not clicker.running:
            toggle()

    def poll_hotkey():
        while not hotkey_events.empty():
            hotkey_events.get()
            toggle()
        root.after(50, poll_hotkey)

    def on_close():
        clicker.stop()
        hotkey.stop()
        root.destroy()

    frame = tk.Frame(root, padx=12, pady=12)
    frame.pack()
    tk.Label(frame, text="Clicks per second").grid(row=0, column=0, sticky="w")
    tk.Spinbox(frame, from_=1, to=100, width=6, textvariable=cps).grid(row=0, column=1)
    tk.Radiobutton(frame, text="Left", variable=button, value="left", command=choose_button).grid(row=1, column=0)
    tk.Radiobutton(frame, text="Right", variable=button, value="right", command=choose_button).grid(row=1, column=1)
    toggle_button = tk.Button(frame, text="Start", width=12, command=on_button)
    toggle_button.grid(row=2, column=0, columnspan=2, pady=6)
    tk.Label(frame, textvariable=status).grid(row=3, column=0, columnspan=2)
    tk.Label(frame, text=f"Press {STOP_KEY_NAME} to start/stop").grid(
        row=4, column=0, columnspan=2
    )

    def on_press(key):
        # Ignore key-repeat while F6 is held down.
        if key == keyboard.Key.f6 and not f6_down["value"]:
            f6_down["value"] = True
            hotkey_events.put(True)

    def on_release(key):
        if key == keyboard.Key.f6:
            f6_down["value"] = False

    hotkey = keyboard.Listener(on_press=on_press, on_release=on_release)
    hotkey.start()
    poll_hotkey()
    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
