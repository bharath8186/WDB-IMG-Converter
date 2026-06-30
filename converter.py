import os
import threading
from tkinter import *
from tkinter import filedialog, messagebox
from tkinter import ttk

import numpy as np
from PIL import Image
import imagecodecs


class WDPConverter:

    def __init__(self, root):
        self.root = root
        self.root.title("WDP to PNG Converter")
        self.root.geometry("750x550")
        self.root.resizable(False, False)

        self.folder = ""

        title = Label(root, text="WDP to PNG Batch Converter", font=("Arial", 18, "bold"))
        title.pack(pady=10)

        frame = Frame(root)
        frame.pack(pady=10)

        self.path_label = Label(frame, text="No folder selected", width=60, anchor="w")
        self.path_label.grid(row=0, column=0, padx=5)

        browse_btn = Button(frame, text="Browse Folder", command=self.select_folder, width=18)
        browse_btn.grid(row=0, column=1)

        self.progress = ttk.Progressbar(root, orient=HORIZONTAL, length=600, mode="determinate")
        self.progress.pack(pady=20)

        self.status = Label(root, text="Waiting...", font=("Arial", 11))
        self.status.pack()

        convert_btn = Button(
            root, text="Convert All", command=self.start_conversion,
            bg="green", fg="white", font=("Arial", 12, "bold"), width=20
        )
        convert_btn.pack(pady=15)

        self.log = Text(root, width=90, height=15)
        self.log.pack(pady=10)

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder = folder
            self.path_label.config(text=folder)

    def start_conversion(self):
        if self.folder == "":
            messagebox.showerror("Error", "Please select a folder.")
            return

        thread = threading.Thread(target=self.convert_files)
        thread.start()

    def convert_one(self, input_path, output_path):
        try:
            with open(input_path, "rb") as f:
                data = f.read()

            # Decode JPEG XR (.wdp) data into a numpy array
            array = imagecodecs.jpegxr_decode(data)

            image = Image.fromarray(array)

            # Convert to a PNG-friendly mode if needed
            if image.mode not in ("RGB", "RGBA", "L"):
                image = image.convert("RGBA")

            image.save(output_path, "PNG")
            return True, None
        except Exception as e:
            return False, str(e)

    def convert_files(self):
        files = [f for f in os.listdir(self.folder) if f.lower().endswith(".wdp")]

        if len(files) == 0:
            messagebox.showinfo("Information", "No WDP files found.")
            return

        self.progress["maximum"] = len(files)

        success = 0
        failed = 0

        for index, file in enumerate(files, start=1):
            input_path = os.path.join(self.folder, file)
            output_path = os.path.join(self.folder, os.path.splitext(file)[0] + ".png")

            ok, error = self.convert_one(input_path, output_path)

            if ok:
                self.log.insert(END, f"SUCCESS : {file}\n")
                success += 1
            else:
                self.log.insert(END, f"FAILED : {file}\n")
                self.log.insert(END, f"{error}\n\n")
                failed += 1

            self.progress["value"] = index
            self.status.config(text=f"Processing {index}/{len(files)}")
            self.root.update_idletasks()

        self.status.config(text="Completed")

        messagebox.showinfo(
            "Finished",
            f"\nSuccessful : {success}\n\nFailed : {failed}\n"
        )


root = Tk()
app = WDPConverter(root)
root.mainloop()