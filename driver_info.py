import tkinter as tk
from tkinter import ttk
from datetime import datetime

def show_driver_info(plate, info=None):
    """
    Shows driver info in a styled popup card.
    If info is None → shows placeholder values (Prototype Mode).
    """

    # Use safe defaults
    if not info:
        info = {}

    driver_name = info.get("Name", "Unknown")
    vehicle = info.get("Vehicle", "N/A")
    entry_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    root = tk.Tk()
    root.title("Driver Authorization")
    root.geometry("400x280")
    root.configure(bg="#f4f6f9")

    # ---- Card Frame ----
    card = tk.Frame(root, bg="white", bd=2, relief="groove")
    card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=230)

    # Title
    title = tk.Label(
        card,
        text="✅ AUTHORIZED VEHICLE",
        font=("Arial", 14, "bold"),
        fg="green",
        bg="white"
    )
    title.pack(pady=(10, 5))

    # Separator line
    ttk.Separator(card, orient="horizontal").pack(fill="x", padx=15, pady=5)

    # Info labels
    details = [
        ("📛 Driver", driver_name),
        ("🔢 Plate", plate if plate else "UNKNOWN"),
        ("🚗 Vehicle", vehicle),
        ("⏰ Time", entry_time)
    ]

    for label, value in details:
        frame = tk.Frame(card, bg="white")
        frame.pack(fill="x", padx=20, pady=5)
        tk.Label(frame, text=label + ":", font=("Arial", 11, "bold"), bg="white").pack(side="left")
        tk.Label(frame, text=value, font=("Arial", 11), bg="white", fg="#333").pack(side="left", padx=10)

    # Close button
    close_btn = tk.Button(
        card,
        text="OK",
        font=("Arial", 11, "bold"),
        bg="#4CAF50",
        fg="white",
        activebackground="#45a049",
        relief="flat",
        command=root.destroy
    )
    close_btn.pack(pady=15)

    root.mainloop()
