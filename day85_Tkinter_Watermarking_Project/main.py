import os
from PIL import Image, ImageDraw, ImageFont, ImageTk, ImageOps, UnidentifiedImageError

# HEIC/HEIF (iPhone / iCloud) support: registers a Pillow opener when pillow-heif is installed
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
    HEIF_SUPPORTED = True
except ImportError:
    HEIF_SUPPORTED = False
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox

class SuperWatermarkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Universal Multi-Watermarker (Text & Logo)")
        self.root.geometry("1100x750")
        
        # State variables
        self.original_image = None       # PIL Image
        self.logo_image = None           # PIL Image
        self.watermarked_image = None    # PIL Image 
        self.preview_image = None        # ImageTk.PhotoImage
        
        # Tkinter control variables
        self.watermark_mode = tb.StringVar(value="both") # "text", "logo", "both"
        self.text_content = tb.StringVar(value="© My Studio")
        self.opacity_val = tb.DoubleVar(value=0.5)      # 0.0 to 1.0
        self.logo_path_str = tb.StringVar(value="No logo loaded")
        
        self.create_layout()

    def create_layout(self):
        main_frame = tb.Frame(self.root, padding=15)
        main_frame.pack(fill=BOTH, expand=YES)
        
        # ================= LEFT SIDEBAR CONTROLS =================
        sidebar = tb.LabelFrame(main_frame, text=" Settings ", padding=15, bootstyle=PRIMARY)
        sidebar.pack(side=LEFT, fill=Y, padx=(0, 15))
        
        # 1. Base Photo Picker
        tb.Button(sidebar, text="📁 Step 1: Select Photo", bootstyle=INFO, command=self.load_base_image).pack(fill=X, pady=(0, 15))
        
        # 2. Mode Selector
        tb.Label(sidebar, text="Watermark Mode:", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(0, 5))
        mode_frame = tb.Frame(sidebar)
        mode_frame.pack(fill=X, pady=(0, 15))
        
        tb.Radiobutton(mode_frame, text="Text Only", variable=self.watermark_mode, value="text", command=self.apply_watermark).pack(anchor=W, pady=2)
        tb.Radiobutton(mode_frame, text="Logo Only", variable=self.watermark_mode, value="logo", command=self.apply_watermark).pack(anchor=W, pady=2)
        tb.Radiobutton(mode_frame, text="Both", variable=self.watermark_mode, value="both", command=self.apply_watermark).pack(anchor=W, pady=2)
        
        # 3. Text Controls Group
        text_group = tb.LabelFrame(sidebar, text=" Text Config ", padding=10, bootstyle=SECONDARY)
        text_group.pack(fill=X, pady=(0, 15))
        
        tb.Entry(text_group, textvariable=self.text_content).pack(fill=X, pady=5)
        self.text_content.trace_add("write", lambda *args: self.apply_watermark())
        
        # 4. Logo Controls Group
        logo_group = tb.LabelFrame(sidebar, text=" Logo Image Config ", padding=10, bootstyle=SECONDARY)
        logo_group.pack(fill=X, pady=(0, 15))
        
        tb.Button(logo_group, text="🖼️ Load Logo PNG/JPG", bootstyle=SECONDARY, command=self.load_logo_image).pack(fill=X, pady=5)
        tb.Label(logo_group, textvariable=self.logo_path_str, font=("Helvetica", 8), wraplength=260, bootstyle=LIGHT).pack(anchor=W, pady=2)
        
        # 5. Global Opacity Slider
        tb.Label(sidebar, text="Watermark Opacity:", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        opacity_slider = tb.Scale(sidebar, from_=0.1, to=1.0, variable=self.opacity_val, command=lambda e: self.apply_watermark(), bootstyle=SUCCESS)
        opacity_slider.pack(fill=X, pady=(0, 20))
        
        # 6. Action Execution
        # Disabled until a base photo has been loaded successfully
        self.apply_btn = tb.Button(sidebar, text="✨ Apply Changes", bootstyle=SUCCESS,
                                   command=lambda: self.apply_watermark(notify=True), state=DISABLED)
        self.apply_btn.pack(fill=X, pady=(0, 10))
        self.save_btn = tb.Button(sidebar, text="💾 Save Output Image", bootstyle=PRIMARY,
                                  command=self.save_image, state=DISABLED)
        self.save_btn.pack(fill=X, side=BOTTOM)
        
        # ================= RIGHT LIVE VIEWPORT =================
        preview_panel = tb.LabelFrame(main_frame, text=" Live Preview Viewport ", padding=10, bootstyle=INFO)
        preview_panel.pack(side=RIGHT, fill=BOTH, expand=YES)
        
        self.preview_label = tb.Label(preview_panel, text="Load an image to begin editing", anchor=CENTER)
        self.preview_label.pack(fill=BOTH, expand=YES)

    # ================= UTILITY LOGIC ACTIONS =================
    
    def open_image(self, file_path):
        """Open any supported image (incl. HEIC) as an upright RGBA image.
        Returns None and shows an error dialog if the file can't be used."""
        ext = os.path.splitext(file_path)[1].lower()
        if ext in (".heic", ".heif") and not HEIF_SUPPORTED:
            messagebox.showerror("HEIC Not Supported",
                                 "HEIC support is missing. Install it with:\n\npip install pillow-heif")
            return None
        try:
            with Image.open(file_path) as img:
                img = ImageOps.exif_transpose(img)  # honor phone camera rotation
                return img.convert("RGBA")
        except UnidentifiedImageError:
            messagebox.showerror("Invalid Image",
                                 f"'{os.path.basename(file_path)}' is not a supported image file.\n\n"
                                 "Please choose a JPG, PNG, WEBP, BMP or HEIC image.")
        except Image.DecompressionBombError:
            messagebox.showerror("Image Too Large", "That image is too large to process safely.")
        except (OSError, ValueError) as e:
            messagebox.showerror("Error Opening Image", f"Could not open the file:\n{e}")
        return None

    def load_base_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.webp *.bmp *.heic *.heif *.HEIC *.HEIF")])
        if not file_path:
            return
        img = self.open_image(file_path)
        if img is None:
            return  # keep any previously loaded image untouched
        self.original_image = img
        self.watermarked_image = img.copy()
        self.apply_btn.config(state=NORMAL)
        self.save_btn.config(state=NORMAL)
        self.update_preview(self.watermarked_image)

    def load_logo_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.webp *.heic *.heif"), ("All Files", "*.*")])
        if not file_path:
            return
        img = self.open_image(file_path)
        if img is None:
            return
        self.logo_image = img
        self.logo_path_str.set(os.path.basename(file_path))
        self.apply_watermark()

    def apply_watermark(self, notify=False):
        if not self.original_image:
            # notify=True only when the user clicked Apply; live triggers (typing, radios) stay quiet
            if notify:
                messagebox.showerror("No Image Selected", "Please select a photo before applying changes.")
            return

        # Start fresh with a copy of the base photo
        base_img = self.original_image.copy()
        
        # Create an empty overlay layer matching the dimensions of the original image
        overlay_layer = Image.new("RGBA", base_img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay_layer)
        
        mode = self.watermark_mode.get()
        opacity_alpha = int(self.opacity_val.get() * 255)
        
        # Each watermark targets ~1/3 of the base image width, centered.
        target_w = base_img.width // 3
        gap = int(base_img.height * 0.02)
        items = []  # (kind, payload, width, height)

        # ---- LOGO ----
        if (mode == "logo" or mode == "both") and self.logo_image:
            scale = target_w / self.logo_image.width
            logo_w = target_w
            logo_h = max(1, int(self.logo_image.height * scale))
            # Keep tall logos within 1/3 of the image height
            max_h = base_img.height // 3
            if logo_h > max_h:
                shrink = max_h / logo_h
                logo_w, logo_h = max(1, int(logo_w * shrink)), max_h

            scaled_logo = self.logo_image.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
            # Apply opacity to the alpha channel
            r, g, b, a = scaled_logo.split()
            a = a.point(lambda v: int(v * self.opacity_val.get()))
            scaled_logo = Image.merge("RGBA", (r, g, b, a))
            items.append(("logo", scaled_logo, logo_w, logo_h))

        # ---- TEXT ----
        if (mode == "text" or mode == "both") and self.text_content.get():
            txt = self.text_content.get()
            font = self.fit_font(draw, txt, target_w)
            bbox = draw.textbbox((0, 0), txt, font=font)
            items.append(("text", (txt, font, bbox), bbox[2] - bbox[0], bbox[3] - bbox[1]))

        # ---- CENTER THE GROUP ----
        if items:
            total_h = sum(i[3] for i in items) + gap * (len(items) - 1)
            y = (base_img.height - total_h) // 2
            for kind, payload, w, h in items:
                x = (base_img.width - w) // 2
                if kind == "logo":
                    overlay_layer.paste(payload, (x, y), payload)
                else:
                    txt, font, bbox = payload
                    # Offset by bbox origin so the glyphs sit exactly in the box
                    draw.text((x - bbox[0], y - bbox[1]), txt, font=font,
                              fill=(255, 255, 255, opacity_alpha))
                y += h + gap

        # Merge base image with alpha transparency channel components 
        self.watermarked_image = Image.alpha_composite(base_img, overlay_layer)
        self.update_preview(self.watermarked_image)

    def fit_font(self, draw, txt, target_w):
        """Return a font sized so the text is about target_w pixels wide."""
        candidates = ["arial.ttf", "Arial.ttf", "/System/Library/Fonts/Helvetica.ttc",
                      "/Library/Fonts/Arial.ttf", "DejaVuSans.ttf"]
        probe = 100
        for name in candidates:
            try:
                font = ImageFont.truetype(name, probe)
            except OSError:
                continue
            bbox = draw.textbbox((0, 0), txt, font=font)
            width = max(1, bbox[2] - bbox[0])
            return ImageFont.truetype(name, max(8, int(probe * target_w / width)))
        try:
            return ImageFont.load_default(size=max(8, target_w // max(1, len(txt))))
        except TypeError:
            return ImageFont.load_default()

    def update_preview(self, pil_img):
        """Resizes the large master resolution frame assets onto bounds fitting the Tkinter Canvas view elements."""
        max_w, max_h = 700, 600
        img_w, img_h = pil_img.size
        
        scale = min(max_w / img_w, max_h / img_h)
        new_w = int(img_w * scale)
        new_h = int(img_h * scale)
        
        resized_preview = pil_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        self.preview_image = ImageTk.PhotoImage(resized_preview)
        self.preview_label.config(image=self.preview_image, text="")

    def save_image(self):
        if not self.watermarked_image:
            messagebox.showerror("No Image Selected", "Please select a photo before saving.")
            return
            
        save_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg")]
        )
        if save_path:
            if save_path.lower().endswith(('.jpg', '.jpeg')):
                # Convert back to standard RGB since JPG formats do not support structural alpha rendering bands
                rgb_output = self.watermarked_image.convert("RGB")
                rgb_output.save(save_path, "JPEG", quality=95)
            else:
                self.watermarked_image.save(save_path, "PNG")
            messagebox.showinfo("Success", "Watermarked image exported successfully!")

if __name__ == "__main__":
    root_window = tb.Window(themename="darkly")
    SuperWatermarkApp(root_window)
    root_window.mainloop()