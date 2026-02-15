import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os
import re

# ---------------- Main Window ----------------
root = tk.Tk()
root.title("AI House Designer")
root.geometry("1000x700")
root.configure(bg="#f0f8ff")

# ---------------- Scrollable Frame ----------------
main_canvas = tk.Canvas(root, width=980, height=680, bg="#f0f8ff")
scrollbar = tk.Scrollbar(root, orient="vertical", command=main_canvas.yview)

scrollable_frame = tk.Frame(main_canvas, bg="#f0f8ff")

scrollable_frame.bind(
    "<Configure>",
    lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
)

main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
main_canvas.configure(yscrollcommand=scrollbar.set)

main_canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# ---------------- Global Variables ----------------
user_data = {
    "area": "",
    "budget": "",
    "style": "",
    "exterior": "",
    "hall": "",
    "bedroom": "",
    "kitchen": "",
}

image_refs = []

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_FOLDER = BASE_DIR

CATEGORIES = ["Exterior", "Hall", "Bedroom", "Kitchen"]

# ---------------- Utility ----------------
def clear_screen():
    for widget in scrollable_frame.winfo_children():
        widget.destroy()
    image_refs.clear()

# ---------------- Sort Images ----------------
def sort_images(files, category):
    category_clean = category.lower().replace(" ", "")

    def extract_number(filename):
        filename_clean = filename.lower().replace(" ", "")
        match = re.search(r"-(\d+)", filename_clean)
        if category_clean in filename_clean and match:
            return int(match.group(1))
        return 0

    return sorted(files, key=extract_number)

# ---------------- Step 1 ----------------
def step1_submit():
    area = area_entry.get()

    if not area:
        messagebox.showerror("Error", "Please enter your area!")
        return

    user_data["area"] = area
    step2_budget()

def step1_reset():
    area_entry.delete(0, tk.END)

# ---------------- Step 2 ----------------
def step2_budget():

    clear_screen()

    tk.Label(scrollable_frame,
             text="Enter your budget (₹):",
             font=("Arial", 16, "bold"),
             bg="#f0f8ff").pack(pady=20)

    global budget_entry

    budget_entry = tk.Entry(scrollable_frame, font=("Arial", 14))
    budget_entry.pack(pady=10)

    tk.Button(scrollable_frame,
              text="Next",
              command=step2_submit,
              bg="#2e8b57",
              fg="white",
              font=("Arial", 14, "bold")).pack(pady=15)

# ---------------- Step 2 Submit ----------------
def step2_submit():

    budget = budget_entry.get()

    if not budget:
        messagebox.showerror("Error", "Please enter your budget!")
        return

    user_data["budget"] = budget

    detect_styles()

# ---------------- Step 3 Detect Styles ----------------
def detect_styles():

    clear_screen()

    tk.Label(scrollable_frame,
             text="Select House Style",
             font=("Arial", 18, "bold"),
             bg="#f0f8ff").pack(pady=20)

    styles_found = set()

    valid_extensions = (".png", ".jpg", ".jpeg")

    for file in os.listdir(IMAGE_FOLDER):

        if file.lower().endswith(valid_extensions):

            if file.lower().startswith("modern"):
                styles_found.add("Modern")

            elif file.lower().startswith("luxury"):
                styles_found.add("Luxury")

            elif file.lower().startswith("traditional"):
                styles_found.add("Traditional")

    if not styles_found:

        tk.Label(scrollable_frame,
                 text="No styles detected!",
                 fg="red",
                 bg="#f0f8ff").pack()

        return

    style_var = tk.StringVar()

    for style in sorted(styles_found):

        tk.Radiobutton(scrollable_frame,
                       text=style,
                       variable=style_var,
                       value=style,
                       font=("Arial", 14),
                       bg="#f0f8ff").pack(anchor="w", padx=50)

    def submit_style():

        if not style_var.get():
            messagebox.showerror("Error", "Select style!")
            return

        user_data["style"] = style_var.get()

        step_images(0)

    tk.Button(scrollable_frame,
              text="Next",
              command=submit_style,
              bg="#2e8b57",
              fg="white",
              font=("Arial", 14, "bold")).pack(pady=20)

# ---------------- Step 4 Image Selection ----------------
def step_images(category_index):

    if category_index >= len(CATEGORIES):
        final_step()
        return

    category = CATEGORIES[category_index]

    clear_screen()

    tk.Label(scrollable_frame,
             text=f"Select {category} ({user_data['style']})",
             font=("Arial", 18, "bold"),
             bg="#f0f8ff").pack(pady=20)

    valid_extensions = (".png", ".jpg", ".jpeg")

    style_prefix = user_data["style"].lower()
    category_clean = category.lower().replace(" ", "")

    files = [
        f for f in os.listdir(IMAGE_FOLDER)
        if f.lower().endswith(valid_extensions)
        and f.lower().startswith(style_prefix)
        and category_clean in f.lower().replace(" ", "")
    ]

    files = sort_images(files, category)

    if not files:

        tk.Label(scrollable_frame,
                 text=f"No {category} images found!",
                 fg="red",
                 bg="#f0f8ff").pack()

        return

    selected_var = tk.StringVar()

    for file in files:

        path = os.path.join(IMAGE_FOLDER, file)

        img = Image.open(path)
        img = img.resize((300, 180))

        photo = ImageTk.PhotoImage(img)

        image_refs.append(photo)

        frame = tk.Frame(scrollable_frame, bg="#f0f8ff")

        tk.Radiobutton(frame,
                       variable=selected_var,
                       value=file,
                       bg="#f0f8ff").pack()

        tk.Label(frame,
                 image=photo,
                 bg="#f0f8ff").pack()

        frame.pack(pady=10)

    def submit():

        if not selected_var.get():

            messagebox.showerror("Error", "Select image!")
            return

        user_data[category.lower()] = selected_var.get()

        step_images(category_index + 1)

    tk.Button(scrollable_frame,
              text="Next",
              command=submit,
              bg="#2e8b57",
              fg="white",
              font=("Arial", 14, "bold")).pack(pady=20)

# ---------------- 3D View ----------------
# ---------------- REAL 3D VIEW FROM SELECTED IMAGE ----------------
def show_3d_view():

    clear_screen()

    tk.Label(scrollable_frame,
             text="🏠 3D House Preview",
             font=("Arial", 20, "bold"),
             bg="#f0f8ff",
             fg="#2e8b57").pack(pady=20)

    # Use selected exterior image for 3D preview
    selected_image = user_data.get("exterior")

    if not selected_image:
        tk.Label(scrollable_frame,
                 text="No exterior image selected!",
                 fg="red",
                 bg="#f0f8ff").pack()
        return

    img_path = os.path.join(IMAGE_FOLDER, selected_image)

    try:

        img = Image.open(img_path)

        # Resize
        img = img.resize((400, 250), Image.LANCZOS)

        # Create perspective 3D effect
        width, height = img.size

        img_3d = img.transform(
            (width, height),
            Image.PERSPECTIVE,
            (1, -0.3, 0,
             0.2, 1, 0,
             0.001, 0.001),
            Image.BICUBIC
        )

        photo = ImageTk.PhotoImage(img_3d)

        image_refs.append(photo)

        frame = tk.Frame(scrollable_frame, bg="#f0f8ff")
        frame.pack(pady=20)

        tk.Label(frame,
                 image=photo,
                 bg="#f0f8ff").pack()

    except Exception as e:

        tk.Label(scrollable_frame,
                 text=f"Error loading image: {e}",
                 fg="red",
                 bg="#f0f8ff").pack()

    tk.Button(scrollable_frame,
              text="View Suggestions",
              command=show_suggestions,
              bg="#2e8b57",
              fg="white",
              font=("Arial", 14, "bold")).pack(pady=20)

# ---------------- Suggestions ----------------
def show_suggestions():

    clear_screen()

    tk.Label(scrollable_frame,
             text="House Improvement Suggestions",
             font=("Arial", 20, "bold"),
             bg="#f0f8ff").pack(pady=20)

    area = float(user_data["area"])
    budget = float(user_data["budget"])
    style = user_data["style"]

    tips = []

    if area < 1000:
        tips.append("Use space saving furniture")
    else:
        tips.append("Add balcony and storage")

    if budget < 2000000:
        tips.append("Use budget friendly materials")
    else:
        tips.append("Add smart home automation")

    if style == "Modern":
        tips.append("Use glass and open design")

    if style == "Luxury":
        tips.append("Add premium interior")

    if style == "Traditional":
        tips.append("Use wood and natural design")

    for tip in tips:

        tk.Label(scrollable_frame,
                 text="• "+tip,
                 font=("Arial",14),
                 bg="#f0f8ff").pack(anchor="w", padx=50)

    tk.Button(scrollable_frame,
              text="Finish",
              command=final_step,
              bg="#2e8b57",
              fg="white",
              font=("Arial",14)).pack(pady=20)

# ---------------- Final Step ----------------
def final_step():

    clear_screen()

    tk.Label(scrollable_frame,
             text="House Summary",
             font=("Arial", 20, "bold"),
             bg="#f0f8ff").pack(pady=20)

    for key,value in user_data.items():

        tk.Label(scrollable_frame,
                 text=f"{key}: {value}",
                 font=("Arial",14),
                 bg="#f0f8ff").pack()

    area = float(user_data["area"])

    factor = {
        "Modern":1200,
        "Traditional":1000,
        "Luxury":2000
    }

    cost = area * factor[user_data["style"]]

    tk.Label(scrollable_frame,
             text=f"Predicted Cost: ₹{cost:,.0f}",
             font=("Arial",16,"bold"),
             fg="red",
             bg="#f0f8ff").pack(pady=20)

    tk.Button(scrollable_frame,
              text="View 3D House",
              command=show_3d_view,
              bg="#4682b4",
              fg="white",
              font=("Arial",14)).pack(pady=10)

# ---------------- Home Screen ----------------
tk.Label(scrollable_frame,
         text="AI House Designer",
         font=("Arial", 26, "bold"),
         fg="#2e8b57",
         bg="#f0f8ff").pack(pady=20)

tk.Label(scrollable_frame,
         text="Enter Area (sq ft)",
         font=("Arial", 16),
         bg="#f0f8ff").pack()

area_entry = tk.Entry(scrollable_frame, font=("Arial",14))
area_entry.pack(pady=10)

frame = tk.Frame(scrollable_frame, bg="#f0f8ff")
frame.pack()

tk.Button(frame,
          text="Enter",
          command=step1_submit,
          bg="#2e8b57",
          fg="white",
          font=("Arial",14)).pack(side="left", padx=10)

tk.Button(frame,
          text="Reset",
          command=step1_reset,
          bg="red",
          fg="white",
          font=("Arial",14)).pack(side="left")

# ---------------- Run ----------------
root.mainloop()
