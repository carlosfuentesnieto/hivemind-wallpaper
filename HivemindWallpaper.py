import customtkinter as ctk
import threading
import random
import json
import time
import ctypes
import os
import math
import shutil
import subprocess
import requests
from pathlib import Path
from tkinter import filedialog

PYTHON     = r"C:\AI\ComfyUI_windows_portable\python_embeded\python.exe"
COMFY_DIR  = r"C:\AI\ComfyUI_windows_portable"
OUTPUT_DIR = r"C:\AI\ComfyUI_windows_portable\ComfyUI\output"
API        = "http://127.0.0.1:8188"

DEFAULT_PROMPT = (
    "Perfectly straight eye-level architectural photography, centered perspective, "
    "level horizon, standing inside a vast dark Byzantine cathedral-library, single apse "
    "at the far end, every wall covered floor-to-ceiling in ancient leather-bound books, "
    "thousands of books in deep shadow, massive straight vertical dark marble columns on "
    "both sides, ancient server racks embedded between bookshelves like black monoliths, "
    "single dramatic god ray from a high oculus into near total darkness, chiaroscuro "
    "lighting, deep shadows, amber candlelight on book spines, Byzantine gold mosaic "
    "ceiling barely visible in darkness, forbidden knowledge and machine intelligence, "
    "oppressive grandeur, no people, straight vertical lines, level camera"
)
DEFAULT_NEGATIVE = (
    "tilted, dutch angle, crooked, diagonal, two domes, bright, people, figures, "
    "daylight, blurry, ugly, watermark"
)

DIMENSIONS = {
    "Búnker  3440 × 1440": (3440, 1440),
    "Full HD  1920 × 1080": (1920, 1080),
    "4K  3840 × 2160": (3840, 2160),
    "Square  1440 × 1440": (1440, 1440),
}

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

GOLD   = "#c8b87a"
GOLD_D = "#6a5a2a"
BG     = "#0d0d0b"
BG2    = "#141410"
BG3    = "#1a1a14"
BORDER = "#2a2820"


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("HIVEMIND — Wallpaper Generator")
        self.geometry("760x780")
        self.resizable(False, False)
        self.configure(fg_color=BG)
        self._build_ui()
        self.after(300, self._check_comfyui)

    # ── UI ──────────────────────────────────────────────────────────────────

    def _build_ui(self):
        pad = {"padx": 28, "pady": 0}

        # Header
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(24, 0))
        ctk.CTkLabel(hdr, text="◈  HIVEMIND", font=("Segoe UI Light", 26),
                     text_color=GOLD).pack(anchor="w")
        ctk.CTkLabel(hdr, text="WALLPAPER  GENERATOR", font=("Segoe UI", 10),
                     text_color=GOLD_D, anchor="w").pack(anchor="w")
        ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(fill="x", padx=28, pady=(10, 16))

        # Status
        status_row = ctk.CTkFrame(self, fg_color="transparent")
        status_row.pack(fill="x", padx=28, pady=(0,12))
        self.dot = ctk.CTkLabel(status_row, text="●", font=("Segoe UI", 14),
                                text_color="#2a2a1a", width=20)
        self.dot.pack(side="left")
        self.status_lbl = ctk.CTkLabel(status_row, text="ComfyUI — comprobando...",
                                       font=("Segoe UI", 11), text_color="#4a4030")
        self.status_lbl.pack(side="left", padx=6)
        self.btn_start = ctk.CTkButton(status_row, text="ARRANCAR", width=90, height=26,
                                       font=("Segoe UI", 10, "bold"),
                                       fg_color=BG3, hover_color=BG2,
                                       border_color=BORDER, border_width=1,
                                       text_color=GOLD_D, command=self._start_comfyui)
        self.btn_start.pack(side="right")
        self.btn_start.pack_forget()

        # Prompt
        ctk.CTkLabel(self, text="PROMPT", font=("Segoe UI", 10, "bold"),
                     text_color=GOLD_D, anchor="w").pack(fill="x", padx=28, pady=(0,4))
        self.txt_prompt = ctk.CTkTextbox(self, height=130, font=("Segoe UI", 12),
                                         fg_color=BG2, border_color=BORDER,
                                         border_width=1, text_color=GOLD,
                                         wrap="word", scrollbar_button_color=BORDER)
        self.txt_prompt.pack(fill="x", padx=28, pady=0)
        self.txt_prompt.insert("0.0", DEFAULT_PROMPT)

        # Negative
        ctk.CTkLabel(self, text="NEGATIVE", font=("Segoe UI", 10, "bold"),
                     text_color=GOLD_D, anchor="w").pack(fill="x", padx=28, pady=(10,4))
        self.txt_neg = ctk.CTkTextbox(self, height=60, font=("Segoe UI", 12),
                                      fg_color=BG2, border_color=BORDER,
                                      border_width=1, text_color="#7a6a4a",
                                      wrap="word", scrollbar_button_color=BORDER)
        self.txt_neg.pack(fill="x", padx=28, pady=0)
        self.txt_neg.insert("0.0", DEFAULT_NEGATIVE)

        # Options row
        opts = ctk.CTkFrame(self, fg_color="transparent")
        opts.pack(fill="x", padx=28, pady=(14,0))

        # Dimensions
        col1 = ctk.CTkFrame(opts, fg_color="transparent")
        col1.pack(side="left", expand=True, fill="x")
        ctk.CTkLabel(col1, text="DIMENSIONES", font=("Segoe UI", 10, "bold"),
                     text_color=GOLD_D).pack(anchor="w")
        self.dim_var = ctk.StringVar(value=list(DIMENSIONS.keys())[0])
        ctk.CTkOptionMenu(col1, variable=self.dim_var, values=list(DIMENSIONS.keys()),
                          width=220, fg_color=BG2, button_color=BG3,
                          button_hover_color=BORDER, dropdown_fg_color=BG2,
                          text_color=GOLD, font=("Segoe UI", 12),
                          command=self._on_dim_change).pack(anchor="w", pady=(4, 0))

        # Steps
        col2 = ctk.CTkFrame(opts, fg_color="transparent")
        col2.pack(side="left", padx=20)
        ctk.CTkLabel(col2, text="PASOS", font=("Segoe UI", 10, "bold"),
                     text_color=GOLD_D).pack(anchor="w")
        self.steps_var = ctk.StringVar(value="4")
        ctk.CTkOptionMenu(col2, variable=self.steps_var,
                          values=["4  rápido", "6  equilibrado", "8  detallado"],
                          width=140, fg_color=BG2, button_color=BG3,
                          button_hover_color=BORDER, dropdown_fg_color=BG2,
                          text_color=GOLD, font=("Segoe UI", 12)).pack(anchor="w", pady=(4, 0))

        # Seed
        col3 = ctk.CTkFrame(opts, fg_color="transparent")
        col3.pack(side="left")
        ctk.CTkLabel(col3, text="SEED", font=("Segoe UI", 10, "bold"),
                     text_color=GOLD_D).pack(anchor="w")
        seed_row = ctk.CTkFrame(col3, fg_color="transparent")
        seed_row.pack(anchor="w", pady=(4, 0))
        self.txt_seed = ctk.CTkEntry(seed_row, width=80, font=("Segoe UI", 12),
                                     fg_color=BG2, border_color=BORDER,
                                     border_width=1, text_color=GOLD)
        self.txt_seed.pack(side="left")
        self.txt_seed.insert(0, "2291")
        ctk.CTkButton(seed_row, text="⚄", width=36, height=32,
                      fg_color=BG3, hover_color=BG2,
                      border_color=BORDER, border_width=1,
                      text_color=GOLD_D, font=("Segoe UI", 18),
                      command=self._random_seed).pack(side="left", padx=(6, 0))

        # Checkboxes
        chk_frame = ctk.CTkFrame(self, fg_color="transparent")
        chk_frame.pack(fill="x", padx=28, pady=(14,0))
        self.chk_upscale = ctk.CTkCheckBox(chk_frame,
                                            text="Upscale 4×  UltraSharp  (recomendado para Búnker)",
                                            font=("Segoe UI", 12), text_color="#8a7a5a",
                                            fg_color=GOLD_D, hover_color=GOLD,
                                            border_color=BORDER, checkmark_color=BG)
        self.chk_upscale.pack(anchor="w")
        self.chk_upscale.select()
        self.chk_wallpaper = ctk.CTkCheckBox(chk_frame,
                                              text="Aplicar como fondo de escritorio al terminar",
                                              font=("Segoe UI", 12), text_color="#8a7a5a",
                                              fg_color=GOLD_D, hover_color=GOLD,
                                              border_color=BORDER, checkmark_color=BG)
        self.chk_wallpaper.pack(anchor="w", pady=(8, 0))
        self.chk_wallpaper.select()

        # Output directory
        ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(fill="x", padx=28, pady=(16, 0))
        out_frame = ctk.CTkFrame(self, fg_color="transparent")
        out_frame.pack(fill="x", padx=28, pady=(10, 0))
        ctk.CTkLabel(out_frame, text="DIRECTORIO DE SALIDA", font=("Segoe UI", 10, "bold"),
                     text_color=GOLD_D).pack(anchor="w")
        out_row = ctk.CTkFrame(out_frame, fg_color="transparent")
        out_row.pack(fill="x", pady=(4, 0))
        self.txt_outdir = ctk.CTkEntry(out_row, font=("Segoe UI", 11),
                                       fg_color=BG2, border_color=BORDER,
                                       border_width=1, text_color="#7a6a4a")
        self.txt_outdir.pack(side="left", fill="x", expand=True)
        self.txt_outdir.insert(0, OUTPUT_DIR)
        ctk.CTkButton(out_row, text="…", width=36, height=32,
                      fg_color=BG3, hover_color=BG2,
                      border_color=BORDER, border_width=1,
                      text_color=GOLD_D, font=("Segoe UI", 14),
                      command=self._browse_outdir).pack(side="left", padx=(6, 0))

        # Progress
        ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(fill="x", padx=28, pady=(20, 0))
        prog_frame = ctk.CTkFrame(self, fg_color="transparent")
        prog_frame.pack(fill="x", padx=28, pady=(14,0))
        self.progress = ctk.CTkProgressBar(prog_frame, height=4,
                                            fg_color=BG2, progress_color=GOLD_D,
                                            border_color=BORDER, border_width=1)
        self.progress.pack(fill="x")
        self.progress.set(0)
        self.lbl_progress = ctk.CTkLabel(prog_frame, text="",
                                          font=("Segoe UI", 10), text_color="#4a4030")
        self.lbl_progress.pack(pady=(4, 0))

        # Generate button
        self.btn_gen = ctk.CTkButton(self, text="◈   GENERAR", height=52,
                                      font=("Segoe UI", 15, "bold"),
                                      fg_color=BG3, hover_color=BG2,
                                      border_color=GOLD_D, border_width=1,
                                      text_color=GOLD, command=self._on_generate)
        self.btn_gen.pack(fill="x", padx=28, pady=(16, 0))

        # Output label
        self.lbl_output = ctk.CTkLabel(self, text="", font=("Segoe UI", 9),
                                        text_color="#3a3020", wraplength=700)
        self.lbl_output.pack(pady=(8, 20))

    # ── Logic ────────────────────────────────────────────────────────────────

    def _set_status(self, text, color, dot_color):
        self.status_lbl.configure(text=text, text_color=color)
        self.dot.configure(text_color=dot_color)

    def _set_progress(self, value, text=""):
        self.progress.set(value / 100)
        self.lbl_progress.configure(text=text)

    def _check_comfyui(self):
        def check():
            try:
                r = requests.get(f"{API}/system_stats", timeout=2)
                if r.status_code == 200:
                    self._set_status("ComfyUI  ●  activo en :8188", "#6a9a5a", "#4a8a3a")
                    return
            except:
                pass
            self._set_status("ComfyUI  ○  no detectado", "#7a4a3a", "#5a2a1a")
            self.btn_start.pack(side="right")
        threading.Thread(target=check, daemon=True).start()

    def _start_comfyui(self):
        self._set_status("Arrancando ComfyUI...", "#8a7a5a", "#5a5030")
        self.btn_start.pack_forget()
        def run():
            subprocess.Popen(
                [PYTHON, "-s", "ComfyUI\\main.py", "--windows-standalone-build", "--lowvram"],
                cwd=COMFY_DIR, creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            for _ in range(30):
                time.sleep(2)
                try:
                    r = requests.get(f"{API}/system_stats", timeout=2)
                    if r.status_code == 200:
                        self._set_status("ComfyUI  ●  activo en :8188", "#6a9a5a", "#4a8a3a")
                        return
                except:
                    pass
            self._set_status("Timeout — ComfyUI no respondió", "#7a4a3a", "#5a2a1a")
            self.btn_start.pack(side="right")
        threading.Thread(target=run, daemon=True).start()

    def _random_seed(self):
        self.txt_seed.delete(0, "end")
        self.txt_seed.insert(0, str(random.randint(1, 99999)))

    def _browse_outdir(self):
        d = filedialog.askdirectory(initialdir=self.txt_outdir.get(), title="Directorio de salida")
        if d:
            self.txt_outdir.delete(0, "end")
            self.txt_outdir.insert(0, d)

    def _on_dim_change(self, val):
        bunker = "Búnker" in val
        if bunker:
            self.chk_upscale.select()
        else:
            self.chk_upscale.deselect()

    def _on_generate(self):
        self.btn_gen.configure(state="disabled")
        self._set_progress(0, "")
        prompt   = self.txt_prompt.get("0.0", "end").strip()
        negative = self.txt_neg.get("0.0", "end").strip()
        seed     = int(self.txt_seed.get().strip())
        steps    = int(self.steps_var.get().split()[0])
        upscale  = self.chk_upscale.get()
        setwp    = self.chk_wallpaper.get()
        outdir   = self.txt_outdir.get().strip()
        w, h     = DIMENSIONS[self.dim_var.get()]
        threading.Thread(
            target=self._generate_worker,
            args=(prompt, negative, seed, steps, upscale, setwp, outdir, w, h),
            daemon=True
        ).start()

    def _generate_worker(self, prompt, negative, seed, steps, upscale, setwp, outdir, w, h):
        try:
            try:
                requests.get(f"{API}/system_stats", timeout=2)
            except:
                self._set_progress(0, "ComfyUI no está corriendo")
                self.btn_gen.configure(state="normal")
                return

            self._set_progress(10, "Enviando prompt a ComfyUI...")
            prompt_id = self._submit(prompt, negative, seed, steps, upscale, w, h)

            dots = 0
            while True:
                time.sleep(3)
                dots = (dots + 1) % 4
                anim = "·" * dots or " "
                if upscale:
                    self._set_progress(40, f"Generando + upscale 4× {anim}")
                else:
                    self._set_progress(40, f"Generando {anim}")
                try:
                    hist = requests.get(f"{API}/history/{prompt_id}", timeout=5).json()
                    if hist:
                        break
                except:
                    pass

            self._set_progress(90, "Guardando imagen...")
            outputs = hist[prompt_id]["outputs"]
            filepath = None
            for node in outputs.values():
                if "images" in node:
                    fname = node["images"][0]["filename"]
                    filepath = os.path.join(OUTPUT_DIR, fname)
                    break

            if not filepath:
                raise Exception("No se encontró el archivo de salida")

            # Copy to output directory if different from ComfyUI default
            dest = filepath
            if outdir and os.path.abspath(outdir) != os.path.abspath(OUTPUT_DIR):
                os.makedirs(outdir, exist_ok=True)
                dest = os.path.join(outdir, os.path.basename(filepath))
                shutil.copy2(filepath, dest)

            if setwp:
                self._set_wallpaper(dest)
                self._set_progress(100, "✓  Fondo aplicado")
            else:
                self._set_progress(100, "✓  Imagen guardada")

            self.lbl_output.configure(text=dest)
        except Exception as e:
            self._set_progress(0, f"Error: {e}")
        finally:
            self.btn_gen.configure(state="normal")

    def _submit(self, prompt, negative, seed, steps, upscale, w, h):
        # Calcular dimensiones de generación ~1MP respetando el aspect ratio
        target_px = 1024 * 1024
        aspect    = w / h
        gen_w     = round(math.sqrt(target_px * aspect) / 64) * 64
        gen_h     = round(math.sqrt(target_px / aspect) / 64) * 64

        wf = {
            "1": {"class_type": "CheckpointLoaderSimple",
                  "inputs": {"ckpt_name": "flux1-schnell-fp8.safetensors"}},
            "2": {"class_type": "CLIPTextEncode",
                  "inputs": {"text": prompt, "clip": ["1", 1]}},
            "3": {"class_type": "CLIPTextEncode",
                  "inputs": {"text": negative, "clip": ["1", 1]}},
            "4": {"class_type": "EmptyLatentImage",
                  "inputs": {"width": gen_w, "height": gen_h, "batch_size": 1}},
            "5": {"class_type": "KSampler",
                  "inputs": {"model": ["1", 0], "positive": ["2", 0],
                             "negative": ["3", 0], "latent_image": ["4", 0],
                             "seed": seed, "steps": steps, "cfg": 1.0,
                             "sampler_name": "euler", "scheduler": "simple",
                             "denoise": 1.0}},
            "6": {"class_type": "VAEDecode",
                  "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        }
        if upscale:
            wf["8"] = {"class_type": "UpscaleModelLoader",
                       "inputs": {"model_name": "4x-UltraSharp.pth"}}
            wf["9"] = {"class_type": "ImageUpscaleWithModel",
                       "inputs": {"upscale_model": ["8", 0], "image": ["6", 0]}}
            wf["10"] = {"class_type": "ImageScale",
                        "inputs": {"image": ["9", 0], "upscale_method": "lanczos",
                                   "width": w, "height": h, "crop": "disabled"}}
            wf["7"] = {"class_type": "SaveImage",
                       "inputs": {"images": ["10", 0], "filename_prefix": "hivemind"}}
        else:
            wf["7"] = {"class_type": "SaveImage",
                       "inputs": {"images": ["6", 0], "filename_prefix": "hivemind"}}

        r = requests.post(f"{API}/prompt", json={"prompt": wf})
        return r.json()["prompt_id"]

    def _set_wallpaper(self, path):
        ctypes.windll.user32.SystemParametersInfoW(20, 0, path, 3)


if __name__ == "__main__":
    app = App()
    app.mainloop()
