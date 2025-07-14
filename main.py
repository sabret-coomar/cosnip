import tkinter as tk
from pynput import keyboard
import threading
import queue
import pyperclip
from snipper import Snipper
from ocr_handler import OCRHandler
from PIL import Image

class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw() # Hide the main window
        
        self.ocr_handler = OCRHandler()
        self.last_image = None
        self.capture_queue = queue.Queue()
        
        self.snipper = Snipper(self.root, self.on_capture_complete)
        
        # Setup hotkey listener
        # We define the hotkey here. Example: Ctrl+Alt+s
        self.hotkey_combination = {
            keyboard.Key.ctrl_l, 
            keyboard.Key.alt_l, 
            keyboard.KeyCode(char='s')
        }
        # Alternative using GlobalHotKeys for simpler string definition
        # But let's stick to a robust listener if we want customizability later
        # For now, let's use the GlobalHotKeys wrapper for simplicity
        
        self.listener = keyboard.GlobalHotKeys({
            '<ctrl>+<alt>+s': self.on_hotkey_press
        })
        self.listener.start()
        
        # Start the queue checker
        self.check_queue()
        
    def on_hotkey_press(self):
        # This runs in a separate thread, so we put a message in the queue
        print("Hotkey pressed! requesting capture...")
        self.capture_queue.put("capture")

    def check_queue(self):
        try:
            msg = self.capture_queue.get_nowait()
            if msg == "capture":
                self.snipper.start_capture()
        except queue.Empty:
            pass
        
        # Check again in 100ms
        self.root.after(100, self.check_queue)

    def on_capture_complete(self, image: Image.Image):
        print("Capture complete. Processing...")
        self.last_image = image # Remember in local memory
        
        # Perform OCR
        text = self.ocr_handler.extract_text(image)
        
        if text and text.strip():
            # Copy to clipboard
            pyperclip.copy(text)
            print("--------------------------------------------------")
            print("Extracted Text copied to clipboard:")
            print(text)
            print("--------------------------------------------------")
        else:
            print("No text detected.")

    def run(self):
        print("App is running. Press <Ctrl>+<Alt>+s to capture a code snippet.")
        self.root.mainloop()

if __name__ == "__main__":
    app = App()
    app.run()
