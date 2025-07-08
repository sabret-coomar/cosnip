import tkinter as tk
from PIL import Image, ImageTk, ImageGrab
import ctypes

class Snipper:
    def __init__(self, root, on_capture_callback):
        self.root = root
        self.on_capture_callback = on_capture_callback
        
        self.start_x = None
        self.start_y = None
        self.current_rect = None
        
        # Overlay window (Toplevel)
        self.snip_window = None
        self.canvas = None
        self.photo = None
        self.original_image = None

    def start_capture(self):
        # Hide root if it's visible (though main will likely keep it hidden)
        self.root.withdraw()
        
        # Capture full screen
        # Handle multiple monitors if possible, but ImageGrab.grab(all_screens=True) works in newer Pillow
        try:
            self.original_image = ImageGrab.grab(all_screens=True)
        except Exception:
            self.original_image = ImageGrab.grab() # Fallback
            
        self.photo = ImageTk.PhotoImage(self.original_image)
        
        # Create fullscreen window
        self.snip_window = tk.Toplevel(self.root)
        self.snip_window.attributes("-fullscreen", True)
        self.snip_window.attributes("-topmost", True)
        # self.snip_window.attributes("-alpha", 0.3) # Removed alpha to freeze screen visually
        
        # On Windows, we might need to handle DPI awareness for correct coordinates
        # But for now, let's stick to basic tkinter
        
        self.canvas = tk.Canvas(self.snip_window, cursor="cross", bg="grey")
        self.canvas.pack(fill="both", expand=True)
        
        # Display the screenshot (optional, or just use transparent window)
        # Displaying the screenshot allows us to "freeze" the screen
        self.canvas.create_image(0, 0, image=self.photo, anchor="nw")
        
        # Bind events
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_move_press)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)
        self.canvas.bind("<Escape>", self.cancel_capture)

    def on_button_press(self, event):
        self.start_x = self.canvas.canvasx(event.x)
        self.start_y = self.canvas.canvasy(event.y)
        
        if self.current_rect:
            self.canvas.delete(self.current_rect)
        
        # Create rectangle
        self.current_rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline='red', width=2
        )

    def on_move_press(self, event):
        cur_x = self.canvas.canvasx(event.x)
        cur_y = self.canvas.canvasy(event.y)
        self.canvas.coords(self.current_rect, self.start_x, self.start_y, cur_x, cur_y)

    def on_button_release(self, event):
        end_x = self.canvas.canvasx(event.x)
        end_y = self.canvas.canvasy(event.y)
        
        # Ensure coordinates are correct (left, upper, right, lower)
        left = int(min(self.start_x, end_x))
        top = int(min(self.start_y, end_y))
        right = int(max(self.start_x, end_x))
        bottom = int(max(self.start_y, end_y))
        
        # Close overlay
        self.snip_window.destroy()
        
        # Crop image
        # We need to account for DPI if the screenshot is larger than screen coordinates
        # For simplicity, we assume 1:1 mapping or rely on OS scaling being handled by ImageGrab
        
        width = right - left
        height = bottom - top
        
        if width > 5 and height > 5: # minimal size
            cropped = self.original_image.crop((left, top, right, bottom))
            self.on_capture_callback(cropped)

    def cancel_capture(self, event=None):
        if self.snip_window:
            self.snip_window.destroy()
