import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk
#Required modules

#Palette and font----------------------
# 1. PEACH COLOR PALETTE AND FONT (change these to make the design your own)
PEACH_BG = "thistle"       # window background
PEACH_PANEL = "antiquewhite"    # toolbar background
PEACH_BUTTON = "#FFBE98"   # button color
PEACH_HOVER = "pink"    # button color while it is pressed
TEXT_COLOR = "#5C3D2E"     # text color
FONT_MAIN = ("Arial", 10, "bold")
FRAME = "purple"
COLORS = ["black", "red", "blue", "green", "yellow", "purple"]

#Main window and canvas-------------------
CANVAS_WIDTH = 900
CANVAS_HEIGHT = 550
UNDO_LIMIT = 40 

root = tk.Tk()
root.title("My Paint Application")
root.geometry("1120x750")
root.configure(bg=PEACH_BG)

# A frame around the canvas works as a peach border.
canvas_frame = tk.Frame(root, bg=FRAME, padx=4, pady=4)
canvas_frame.pack(padx=20, pady=15)

canvas = tk.Canvas(canvas_frame, width=CANVAS_WIDTH, height=CANVAS_HEIGHT,
                   bg="white", cursor="cross", highlightthickness=0)
canvas.pack()

#color_panel = tk.Frame(root, bg=PEACH_PANEL, padx=12, pady=12)
#color_panel.pack(side="left", padx=(15, 0), anchor="n")




#choose color----------------------
def choose_color():
    """Open the color chooser and update the drawing color."""
    global current_color, tool
    selected = colorchooser.askcolor(title="Choose a color")
    if selected[1] is not None:
        current_color = selected[1]
        tool = "brush"
        color_button.config(bg=current_color)

def set_color(color):
    """Set the current drawing color from the palette."""
    global current_color, tool
    current_color = color
    if tool == "eraser":
        tool = "brush"
    color_button.config(bg=current_color)        




#Image to store drawing--------------
# Pillow image stores the drawing so it can be saved.
image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
draw = ImageDraw.Draw(image)
canvas_image = None

#drawing variables-----------
current_color = "black"
brush_size = 5
tool = "brush"
start_x = start_y = None
last_x = last_y = None
preview_shape = None
undo_stack = []
fill_color = tk.BooleanVar(value=False) 


def save_state():
    undo_stack.append(image.copy())
    if len(undo_stack) > UNDO_LIMIT:
        undo_stack.pop(0)   



def save_undo_state():
    """Save the current image state for undo functionality."""
    global undo_stack
    if len(undo_stack) >= UNDO_LIMIT:
        undo_stack.pop(0)  # Remove the oldest state if limit is reached
    undo_stack.append(image.copy())

def get_fill_color():
    """Return the fill color based on the checkbox state."""
    return current_color if fill_color.get() else None

def fix_box(x0, y0, x1, y1):
    """Ensure the coordinates are in the correct order for drawing."""
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

def triangle_points(x0, y0, x1, y1):
    """Calculate the three points of a triangle given two corners."""
    return [((x0 + x1) / 2, y0), (x1, y1), (x0, y1)]

def draw_dot (x, y, color, size):
    """Draw a dot on both the canvas and the Pillow image."""
    canvas.create_oval(x - size / 2, y - size / 2, x + size / 2, y + size / 2,
                       fill=color, outline=color)
    draw.ellipse((x - size / 2, y - size / 2, x + size / 2, y + size / 2),
                 fill=color, outline=color)

    

 

#Brush/ eraser/ size /control---------------------
def set_tool(selected_tool):
    """Change the active drawing tool."""
    global tool
    tool = selected_tool

def change_brush_size(value):
    """Update the brush size using the slider."""
    global brush_size
    brush_size = int(float(value))        



#mouse events-----------------------------------------------
def start_drawing(event):
    """Remember the mouse position when drawing starts."""
    global last_x, last_y, start_x, start_y
    save_state()  # Save the state for undo functionality

    last_x, last_y = event.x, event.y
    start_x, start_y = event.x, event.y
    if tool in ("brush", "eraser"):
        draw_dot(event.x, event.y, "white" if tool == "eraser" else current_color, brush_size)


def draw_motion(event):
    """Draw while the left mouse button is held."""
    global last_x, last_y
    color = "white" if tool == "eraser" else current_color
    if tool in ("brush", "eraser"):
        # Draw on the visible Tkinter canvas.
        canvas.create_line(last_x, last_y, event.x, event.y,
                           fill=color, width=brush_size,
                           capstyle=tk.ROUND, smooth=True)
        # Draw on the Pillow image for saving.
        draw.line((last_x, last_y, event.x, event.y),
                  fill=color, width=brush_size)

        draw.ellipse((event.x - brush_size / 2, event.y - brush_size / 2,
                      event.x + brush_size / 2, event.y + brush_size / 2),
                     fill=color, outline=color)

        last_x, last_y = event.x, event.y
    else:
        preview_shape_drawing(event)



#shape tool--------------------------------------------------------
def preview_shape_drawing(event):
    """Show a temporary shape while the mouse is dragged."""
    global preview_shape
    if preview_shape is not None:
        canvas.delete(preview_shape)
    fill = get_fill_color()    
    if tool == "line":
        preview_shape = canvas.create_line(
            start_x, start_y, event.x, event.y,
            fill=current_color, width=brush_size)
    elif tool == "rectangle":
        preview_shape = canvas.create_rectangle(
            start_x, start_y, event.x, event.y,
            outline=current_color, fill=fill, width=brush_size)
    elif tool == "oval":
        preview_shape = canvas.create_oval(
            start_x, start_y, event.x, event.y,
            outline=current_color, fill=fill, width=brush_size)
    elif tool == "triangle":
        points = triangle_points(start_x, start_y, event.x, event.y)
        preview_shape = canvas.create_polygon(
            points, outline=current_color, fill=fill, width=brush_size)


    
def finish_drawing(event):
    """Store the selected shape in the Pillow image."""
    global preview_shape
    if start_x is None:
        return  # No drawing was started
    fill = get_fill_color()
    x0, y0, x1, y1 = fix_box(start_x, start_y, event.x, event.y)  

    if tool == "line":
        draw.line((start_x, start_y, event.x, event.y),
                  fill=current_color, width=brush_size)
    elif tool == "rectangle":
        x1, y1, x2, y2 = fix_box(start_x, start_y, event.x, event.y)
        draw.rectangle((x1, y1, x2, y2),
                       outline=current_color, fill=fill, width=brush_size)
    elif tool == "oval":
        x1, y1, x2, y2 = fix_box(start_x, start_y, event.x, event.y)
        draw.ellipse((x1, y1, x2, y2),
                     outline=current_color, fill=fill, width=brush_size)
    elif tool == "triangle":  
        points = [
            ((start_x + event.x) / 2, start_y),
            (start_x, event.y),
            (event.x, event.y)
        ]
        draw.polygon(points, outline=current_color, fill=fill, width=brush_size)

    if tool in ("line", "rectangle", "oval", "triangle"):
        preview_shape = None
        save_undo_state()
        refresh_canvas()        



#refresh and clear canvas ---------------
def refresh_canvas():
    """Display the current Pillow image on the Tkinter canvas."""
    global canvas_image
    canvas.delete("all")
    canvas_image = ImageTk.PhotoImage(image)
    canvas.create_image(0, 0, anchor="nw", image=canvas_image)


def clear_canvas():
    """Ask for confirmation before clearing the canvas."""
    global image, draw, preview_shape

    confirm = messagebox.askyesno(
        "Confirm Clear",
        "Are you sure you want to clear the canvas?"
    )

    if confirm:
        image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
        draw = ImageDraw.Draw(image)
        preview_shape = None
        save_undo_state()
        refresh_canvas()



def undo (event=None):
    """Undo the last drawing action."""
    global image, draw, preview_shape
    if undo_stack:
        image = undo_stack.pop()
        draw = ImageDraw.Draw(image)
        preview_shape = None
        refresh_canvas()
    else:
        messagebox.showinfo("Undo", "No more actions to undo.")



#open existing image----------------------
def open_image():
    """Open an image and display it on the canvas."""
    global image, draw
    file_path = filedialog.askopenfilename(
        filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
    if file_path:
        try:
            opened_image = Image.open(file_path).convert("RGB")
            opened_image = opened_image.resize((CANVAS_WIDTH, CANVAS_HEIGHT))
            save_state()  # Save the current state for undoS
            image = opened_image
            draw = ImageDraw.Draw(image)
            refresh_canvas()
        except Exception as error:
            messagebox.showerror("Error", f"Could not open image:\n{error}")



#save drawing----------------------
def save_image():
    """Save the current drawing as an image file."""
    file_path = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG Image", "*.png"),
                   ("JPEG Image", "*.jpg"),
                   ("Bitmap Image", "*.bmp")])
    if file_path:
        try:
            image.save(file_path)
            messagebox.showinfo("Saved", "Your drawing has been saved!")
        except Exception as error:
            messagebox.showerror("Error", f"Could not save image:\n{error}")


 
     




#tool bar----------------------------
def make_button(parent, text, command):
    """Create one peach button so we do not repeat the styling."""
    return tk.Button(parent, text=text, command=command,
                     bg="snow", fg=TEXT_COLOR,
                     activebackground="orchid", activeforeground=TEXT_COLOR,
                     font=FONT_MAIN, relief="flat", padx=10, pady=4,
                     cursor="hand2")




toolbar = tk.Frame(root, bg="plum", padx=10, pady=8)
toolbar.pack(pady=5)

color_button = make_button(toolbar, "Choose Color", choose_color)
color_button.pack(side="left", padx=4)



make_button(toolbar, "Brush",
            lambda: set_tool("brush")).pack(side="left", padx=4)
make_button(toolbar, "Eraser",
            lambda: set_tool("eraser")).pack(side="left", padx=4)
make_button(toolbar, "Line",
            lambda: set_tool("line")).pack(side="left", padx=4)
make_button(toolbar, "Rectangle",
            lambda: set_tool("rectangle")).pack(side="left", padx=4)
make_button(toolbar, "Oval",
            lambda: set_tool("oval")).pack(side="left", padx=4)
make_button(toolbar, "Triangle",
            lambda: set_tool("triangle")).pack(side="left", padx=4)


tk.Label(toolbar, text="Brush Size:", bg="plum",
         fg=TEXT_COLOR, font=FONT_MAIN).pack(side="left", padx=(10, 3))

tk.Checkbutton(toolbar, text="Fill Shapes", variable=fill_color,
               bg="snow", fg=TEXT_COLOR, activebackground="orchid", activeforeground=TEXT_COLOR,
               selectcolor="snow", font=FONT_MAIN).pack(side="left", padx=(10, 4))

toolbar2 = tk.Frame(root, bg="plum", padx=10, pady=8)
toolbar2.pack(pady= (0,5))

for color in COLORS:
    tk.Button(toolbar2, bg=color,activebackground=color, width=3, relief="flat", cursor="hand2",
               command=lambda c=color: set_color(c)).pack(side="left", padx=3)


tk.Label(toolbar2, text="Brush Size:", bg="plum",
         fg=TEXT_COLOR, font=FONT_MAIN).pack(side="left", padx=(15, 3))    


size_slider = tk.Scale(toolbar2, from_=1, to=100, orient="horizontal",
                       command=change_brush_size, length=100,
                       bg="plum", fg=TEXT_COLOR,
                       troughcolor="snow", highlightthickness=0)
size_slider.set(5)
size_slider.pack(side="left", padx=3)

make_button(toolbar, "Clear", clear_canvas).pack(side="left", padx=4)
make_button(toolbar, "Open", open_image).pack(side="left", padx=4)
make_button(toolbar, "Save", save_image).pack(side="left", padx=4)
make_button(toolbar, "Undo", undo).pack(side="left", padx=4)



#connect mouse events and run------------------
canvas.bind("<Button-1>", start_drawing)
canvas.bind("<B1-Motion>", draw_motion)
canvas.bind("<ButtonRelease-1>", finish_drawing)
root.bind("<Control-z>", undo) 

# 11. RUN THE APPLICATION----------
root.mainloop()
print("test")