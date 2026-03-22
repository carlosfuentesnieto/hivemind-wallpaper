# ◈ HIVEMIND — Wallpaper Generator

GUI para generar fondos de escritorio con IA local usando **FLUX schnell FP8** a través de ComfyUI.
Sin censura, sin APIs externas, sin coste por imagen. Todo corre en tu GPU.

![Python](https://img.shields.io/badge/Python-3.10%2B-gold?style=flat-square&logo=python&logoColor=gold&labelColor=0d0d0b&color=6a5a2a)
![ComfyUI](https://img.shields.io/badge/ComfyUI-required-gold?style=flat-square&labelColor=0d0d0b&color=6a5a2a)
![FLUX](https://img.shields.io/badge/FLUX-schnell%20FP8-gold?style=flat-square&labelColor=0d0d0b&color=6a5a2a)
![License](https://img.shields.io/badge/license-MIT-gold?style=flat-square&labelColor=0d0d0b&color=6a5a2a)

---

## Características

- **Generación local** — FLUX schnell FP8 en tu GPU, sin conexión a servicios externos
- **Upscaling 4× UltraSharp** — de ~1 megapíxel a resolución nativa de pantalla con detalle real
- **Aspect ratio inteligente** — calcula automáticamente las dimensiones de generación según el preset elegido
- **Presets de resolución** — Búnker 3440×1440, Full HD, 4K, Square
- **Aplica el fondo automáticamente** al terminar de generar
- **Directorio de salida configurable** — guarda una copia donde quieras
- **Control de seed** — reproduce resultados exactos o genera variaciones aleatorias
- **Arranca ComfyUI** desde la propia app si no está corriendo

---

## Requisitos

### Hardware
- GPU NVIDIA con al menos 12 GB VRAM (probado en RTX 5080 16 GB)
- ~25 GB de espacio en disco

### Software
- Windows 10/11
- Python 3.10+ con `customtkinter` y `requests`
- [ComfyUI Windows Portable](https://github.com/comfyanonymous/ComfyUI/releases)

### Modelos necesarios en ComfyUI

| Archivo | Destino | Descarga |
|---|---|---|
| `flux1-schnell-fp8.safetensors` | `models/checkpoints/` | [Comfy-Org HuggingFace](https://huggingface.co/Comfy-Org/flux1-schnell) |
| `4x-UltraSharp.pth` | `models/upscale_models/` | [OpenModelDB](https://openmodeldb.info/models/4x-UltraSharp) |

---

## Instalación

```bash
# 1. Clona el repositorio
git clone https://github.com/carlosfuentesnieto/hivemind-wallpaper.git
cd hivemind-wallpaper

# 2. Instala dependencias
pip install -r requirements.txt

# 3. Ajusta las rutas en HivemindWallpaper.py si tu ComfyUI está en otro directorio
#    PYTHON    = r"C:\AI\ComfyUI_windows_portable\python_embeded\python.exe"
#    COMFY_DIR = r"C:\AI\ComfyUI_windows_portable"

# 4. Lanza
python HivemindWallpaper.py
# o doble clic en launch.bat
```

---

## Uso

1. Asegúrate de que **ComfyUI está corriendo** en `http://127.0.0.1:8188`
   (o usa el botón **ARRANCAR** de la app)
2. Escribe tu prompt en inglés con el máximo detalle posible
3. Elige resolución, pasos y seed
4. Activa **Upscale 4× UltraSharp** para máxima calidad (recomendado para ultrawide)
5. Pulsa **◈ GENERAR**

### Tips de prompt

FLUX entiende instrucciones muy detalladas. Cuanto más específico, mejor:

```
Eye-level view inside a vast Byzantine library-cathedral, single dome
visible in the background, walls lined floor to ceiling with ancient
leather-bound books and glowing server racks, marble columns, god rays
from a high oculus, no people, cinematic, photorealistic, 8K
```

### Pasos recomendados

| Pasos | Velocidad | Calidad |
|---|---|---|
| 4 | ~45s | Excelente |
| 6 | ~65s | Muy alta |
| 8 | ~85s | Marginal mejora |

FLUX schnell está optimizado para 4 pasos. Más de 6 tiene rendimiento decreciente.

---

## Estructura del proyecto

```
hivemind-wallpaper/
├── HivemindWallpaper.py   # App principal
├── launch.bat             # Lanzador rápido
├── requirements.txt       # Dependencias Python
└── README.md
```

---

## Licencia

MIT — úsalo, modifícalo, compártelo.
