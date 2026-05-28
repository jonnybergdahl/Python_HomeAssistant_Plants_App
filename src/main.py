import tkinter as tk
from gui import PlantApp

def main():
    root = tk.Tk()
    # Set app icon if available, or just title
    root.title("Plant Manager")
    
    # Optional: window centering or fixed size
    window_width = 900
    window_height = 700
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    center_x = int(screen_width/2 - window_width / 2)
    center_y = int(screen_height/2 - window_height / 2)
    root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')
    
    app = PlantApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
