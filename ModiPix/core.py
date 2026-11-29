"""Logique métier de ModiPix : redimensionnement et recadrage (sans interface graphique)."""

import math

from PIL import Image

MAX_WORK_PIXELS = 100_000_000


def compute_cover_size(img_w, img_h, target_w, target_h):
    """Taille de l'image redimensionnée couvrant la cible sans changer les proportions."""
    if img_w <= 0 or img_h <= 0 or target_w <= 0 or target_h <= 0:
        raise ValueError("Toutes les dimensions doivent être strictement positives.")
    scale = max(target_w / img_w, target_h / img_h)
    w, h = math.ceil(img_w * scale), math.ceil(img_h * scale)
    if w * h > MAX_WORK_PIXELS:
        raise ValueError(
            f"Le redimensionnement produirait une image de {w} × {h} px, trop grande."
        )
    return w, h


def clamp_rect(x, y, w, h, img_w, img_h):
    """Ramène le rectangle (x, y, w, h) à l'intérieur de l'image (img_w, img_h)."""
    w = min(w, img_w)
    h = min(h, img_h)
    x = max(0, min(x, img_w - w))
    y = max(0, min(y, img_h - h))
    return x, y, w, h


def initial_rect(img_w, img_h, target_w, target_h):
    """Cadre de recadrage initial : centré, aux dimensions cibles."""
    return clamp_rect(
        (img_w - target_w) // 2,
        (img_h - target_h) // 2,
        target_w,
        target_h,
        img_w,
        img_h,
    )


def prepare_for_save(image, fmt):
    """Convertit l'image dans un mode compatible avec le format de destination."""
    if fmt.upper() in ("JPG", "JPEG") and image.mode != "RGB":
        if "A" in image.mode or image.mode == "P":
            rgba = image.convert("RGBA")
            background = Image.new("RGB", rgba.size, (255, 255, 255))
            background.paste(rgba, mask=rgba.getchannel("A"))
            return background
        return image.convert("RGB")
    return image
