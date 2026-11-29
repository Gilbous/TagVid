"""ModiPix — application locale de recadrage d'images à des dimensions cibles."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageOps, ImageTk

from core import clamp_rect, compute_cover_size, initial_rect, prepare_for_save

MAX_CANVAS_W = 960
MAX_CANVAS_H = 640

OPEN_FILETYPES = [
    ("Images PNG / JPEG", "*.png *.jpg *.jpeg"),
    ("Image PNG", "*.png"),
    ("Image JPEG", "*.jpg *.jpeg"),
    ("Tous les fichiers", "*.*"),
]
SAVE_FILETYPES = [
    ("Image PNG", "*.png"),
    ("Image JPEG", "*.jpg *.jpeg"),
]


class ModiPixApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ModiPix")
        self.root.minsize(760, 600)

        self.source_image = None
        self.work_image = None
        self.display_image = None
        self.display_scale = 1.0
        self.rect = None
        self.rect_item = None
        self.drag_offset = None

        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self.root, padding=8)
        top.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(top, text="Largeur (px) :").grid(row=0, column=0, sticky=tk.W)
        self.width_var = tk.StringVar(value="1080")
        width_entry = ttk.Entry(top, textvariable=self.width_var, width=8)
        width_entry.grid(row=0, column=1, padx=(4, 12))

        ttk.Label(top, text="Hauteur (px) :").grid(row=0, column=2, sticky=tk.W)
        self.height_var = tk.StringVar(value="1080")
        height_entry = ttk.Entry(top, textvariable=self.height_var, width=8)
        height_entry.grid(row=0, column=3, padx=(4, 12))

        for entry in (width_entry, height_entry):
            entry.bind("<Return>", lambda _event: self.apply_dimensions())

        self.apply_btn = ttk.Button(
            top, text="Appliquer les dimensions", command=self.apply_dimensions, state=tk.DISABLED
        )
        self.apply_btn.grid(row=0, column=4, padx=(0, 8))

        ttk.Button(top, text="Importer une image…", command=self.import_image).grid(row=0, column=5, padx=(0, 8))
        self.save_btn = ttk.Button(top, text="Enregistrer…", command=self.save_image, state=tk.DISABLED)
        self.save_btn.grid(row=0, column=6)

        self.status_var = tk.StringVar(
            value="Saisissez la largeur et la hauteur cibles, puis importez une image (PNG ou JPEG)."
        )
        ttk.Label(self.root, textvariable=self.status_var, anchor=tk.W, padding=(8, 2)).pack(
            side=tk.BOTTOM, fill=tk.X
        )

        self.canvas = tk.Canvas(
            self.root, bg="#2b2b2b", highlightthickness=0, width=MAX_CANVAS_W, height=MAX_CANVAS_H
        )
        self.canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_motion)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

    def read_target(self):
        try:
            w = int(self.width_var.get().strip())
            h = int(self.height_var.get().strip())
        except ValueError:
            raise ValueError("Saisissez des nombres entiers pour la largeur et la hauteur.")
        if w <= 0 or h <= 0:
            raise ValueError("La largeur et la hauteur doivent être supérieures à 0.")
        return w, h

    def import_image(self):
        path = filedialog.askopenfilename(title="Importer une image", filetypes=OPEN_FILETYPES)
        if not path:
            return
        try:
            image = ImageOps.exif_transpose(Image.open(path))
            image.load()
        except Exception as exc:
            messagebox.showerror("Erreur", f"Impossible de lire l'image :\n{exc}")
            return
        self.source_image = image
        self.apply_dimensions()

    def apply_dimensions(self):
        if self.source_image is None:
            return
        try:
            target_w, target_h = self.read_target()
            w, h = compute_cover_size(
                self.source_image.width, self.source_image.height, target_w, target_h
            )
        except ValueError as exc:
            messagebox.showerror("Dimensions invalides", str(exc))
            return
        self.work_image = self.source_image.resize((w, h), Image.Resampling.LANCZOS)
        self.rect = initial_rect(w, h, target_w, target_h)
        self.display_scale = min(1.0, MAX_CANVAS_W / w, MAX_CANVAS_H / h)
        disp_w = max(1, round(w * self.display_scale))
        disp_h = max(1, round(h * self.display_scale))
        self.display_image = ImageTk.PhotoImage(
            self.work_image.resize((disp_w, disp_h), Image.Resampling.LANCZOS)
        )
        self.canvas.config(width=disp_w, height=disp_h)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.display_image)
        self.rect_item = self.canvas.create_rectangle(
            *self.rect_display_coords(), outline="#ffcc00", width=3, dash=(8, 5)
        )
        self.apply_btn.config(state=tk.NORMAL)
        self.save_btn.config(state=tk.NORMAL)
        self.update_status()

    def rect_display_coords(self):
        s = self.display_scale
        x, y, w, h = self.rect
        return round(x * s), round(y * s), round((x + w) * s), round((y + h) * s)

    def canvas_to_image(self, cx, cy):
        return cx / self.display_scale, cy / self.display_scale

    def on_press(self, event):
        if self.rect is None:
            return
        ix, iy = self.canvas_to_image(event.x, event.y)
        x, y, w, h = self.rect
        if x <= ix <= x + w and y <= iy <= y + h:
            self.drag_offset = (ix - x, iy - y)
            self.canvas.itemconfig(self.rect_item, outline="#00e5ff", dash=())

    def on_motion(self, event):
        if self.drag_offset is None or self.work_image is None:
            return
        ix, iy = self.canvas_to_image(event.x, event.y)
        _, _, w, h = self.rect
        nx, ny, _, _ = clamp_rect(
            ix - self.drag_offset[0],
            iy - self.drag_offset[1],
            w,
            h,
            self.work_image.width,
            self.work_image.height,
        )
        self.rect = (nx, ny, w, h)
        self.canvas.coords(self.rect_item, *self.rect_display_coords())
        self.update_status()

    def on_release(self, event):
        if self.drag_offset is None:
            return
        self.drag_offset = None
        self.canvas.itemconfig(self.rect_item, outline="#ffcc00", dash=(8, 5))
        self.update_status()

    def update_status(self):
        if self.work_image is None or self.rect is None:
            return
        x, y, w, h = self.rect
        self.status_var.set(
            f"Image redimensionnée : {self.work_image.width} × {self.work_image.height} px | "
            f"cadre {w} × {h} px en ({x}, {y}) — glissez le cadre à la souris pour recadrer."
        )

    def save_image(self):
        if self.work_image is None or self.rect is None:
            return
        path = filedialog.asksaveasfilename(
            title="Enregistrer l'image recadrée",
            defaultextension=".png",
            filetypes=SAVE_FILETYPES,
        )
        if not path:
            return
        x, y, w, h = self.rect
        cropped = self.work_image.crop((x, y, x + w, y + h))
        fmt = "JPEG" if path.lower().endswith((".jpg", ".jpeg")) else "PNG"
        try:
            out = prepare_for_save(cropped, fmt)
            if fmt == "JPEG":
                out.save(path, quality=95)
            else:
                out.save(path)
        except Exception as exc:
            messagebox.showerror("Erreur", f"Impossible d'enregistrer l'image :\n{exc}")
            return
        self.status_var.set(f"Image enregistrée : {path}")
        messagebox.showinfo("Enregistrement terminé", f"Image enregistrée :\n{path}")


def main():
    root = tk.Tk()
    ModiPixApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
