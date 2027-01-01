#!/usr/bin/env python3
"""Make the mouth clearer and remove remaining jacket lint, then export print files."""
import os
import shutil

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BEFORE = "/workspace/下载照片/红底照片_原比例_嘴巴更清晰_衣服白点已去掉.jpg"
JACKET = "/tmp/photo_edit/comp_x4_final_v7.png"
MASTER = "/tmp/photo_edit/comp_x4_final_v8.png"
QA_DIR = "/tmp/photo_edit/qa_v8_final"
OUT_DIR = "/opt/cursor/artifacts"
DL_DIR = "/workspace/下载照片"
RED = (196, 18, 48)
FONT = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"


def unsharp(im):
    return im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=45, threshold=2))


def lip_feather(shape, center, axes, sigma):
    mask = np.zeros(shape[:2], np.uint8)
    cv2.ellipse(mask, center, axes, -1, 0, 360, 255, -1)
    return cv2.GaussianBlur(mask, (0, 0), sigma).astype(np.float32) / 255.0


def sharpen_mouth(im):
    """Sharpen lip contour and texture, and leave the chin mole unchanged."""
    sharp = np.array(
        Image.fromarray(im).filter(
            ImageFilter.UnsharpMask(radius=1.1, percent=110, threshold=1)
        )
    ).astype(np.float32)
    lip_a = lip_feather(im.shape, (2065, 3728), (500, 128), 11)[:, :, None]
    out = np.clip(
        im.astype(np.float32) * (1.0 - lip_a) + sharp * lip_a, 0, 255
    ).astype(np.uint8)

    mole = np.zeros(im.shape[:2], np.uint8)
    cv2.ellipse(mole, (2078, 3925), (48, 36), 0, 0, 360, 255, -1)
    mole_a = (cv2.GaussianBlur(mole, (0, 0), 7).astype(np.float32) / 255.0)[:, :, None]
    return np.clip(
        out.astype(np.float32) * (1.0 - mole_a) + im.astype(np.float32) * mole_a,
        0,
        255,
    ).astype(np.uint8)


def clean_lint(im, box, mode):
    x0, y0, x1, y1 = box
    roi = im[y0:y1, x0:x1].copy()
    lum = roi.mean(axis=2).astype(np.float32)
    blur = cv2.GaussianBlur(lum, (0, 0), 6)
    if mode == "pale":
        mask = ((lum - blur) > 7).astype(np.uint8) * 255
    else:
        mask = ((blur - lum) > 8).astype(np.uint8) * 255
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    px = int((mask > 0).sum())
    if px:
        fixed = cv2.inpaint(roi, mask, 9, cv2.INPAINT_TELEA)
        fl = fixed.mean(axis=2).astype(np.float32)
        fb = cv2.GaussianBlur(fl, (0, 0), 6)
        if mode == "pale":
            residual = ((fl - fb) > 5).astype(np.uint8) * 255
        else:
            residual = ((fb - fl) > 6).astype(np.uint8) * 255
        residual = cv2.dilate(residual, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        if int((residual > 0).sum()):
            fixed = cv2.inpaint(fixed, residual, 7, cv2.INPAINT_TELEA)
        im[y0:y1, x0:x1] = fixed
    return px


def label_bar(width, text, font):
    bar = Image.new("RGB", (width, 46), (24, 24, 24))
    draw = ImageDraw.Draw(bar)
    draw.text((16, 8), text, fill=(255, 255, 255), font=font)
    return bar


def stack_compare(before, after, path, font):
    w = before.width
    canvas = Image.new("RGB", (w, before.height + after.height + 92), (24, 24, 24))
    canvas.paste(label_bar(w, "调整前", font), (0, 0))
    canvas.paste(before, (0, 46))
    canvas.paste(label_bar(w, "调整后", font), (0, 46 + before.height))
    canvas.paste(after, (0, 92 + before.height))
    canvas.save(path, quality=92)


def save_jpg(img, path, dpi):
    img.save(path, "JPEG", quality=95, dpi=(dpi, dpi), subsampling=0, optimize=True)


def main():
    os.makedirs(QA_DIR, exist_ok=True)
    os.makedirs(DL_DIR, exist_ok=True)
    before = np.array(Image.open(BEFORE).convert("RGB"))
    jacket = np.array(Image.open(JACKET).convert("RGB"))
    print("loaded", jacket.shape, flush=True)

    im = jacket.copy()
    im = sharpen_mouth(im)
    print("mouth sharpened", flush=True)

    spots = [
        ("lower_white", (2480, 7080, 2640, 7220), "pale"),
        ("right_edge_white", (3960, 7480, 4120, 7620), "pale"),
    ]
    for name, box, mode in spots:
        px = clean_lint(im, box, mode)
        print(name, "mask", px, flush=True)

    Image.fromarray(im).save(MASTER)
    portrait = Image.fromarray(im)

    Image.fromarray(im[3480:4020, 1480:2680]).save(
        os.path.join(QA_DIR, "mouth_native.jpg"), quality=95
    )
    Image.fromarray(im[3200:4300, 1200:3000]).save(
        os.path.join(QA_DIR, "face_mouth.jpg"), quality=93
    )
    Image.fromarray(im[3880:3980, 2020:2140]).resize(
        (360, 300), Image.Resampling.NEAREST
    ).save(os.path.join(QA_DIR, "mole.jpg"), quality=95)
    Image.fromarray(im[5000:5600, 2800:3700]).save(
        os.path.join(QA_DIR, "right_jacket.jpg"), quality=95
    )
    Image.fromarray(im[6100:6340, 2760:3020]).resize(
        (520, 480), Image.Resampling.NEAREST
    ).save(os.path.join(QA_DIR, "lower_fiber.jpg"), quality=95)
    Image.fromarray(im[5540:5740, 2940:3160]).resize(
        (440, 400), Image.Resampling.NEAREST
    ).save(os.path.join(QA_DIR, "mid_spot.jpg"), quality=95)
    Image.fromarray(im[7080:7220, 2480:2640]).resize(
        (420, 420), Image.Resampling.NEAREST
    ).save(os.path.join(QA_DIR, "lower_white.jpg"), quality=95)
    Image.fromarray(im[7480:7620, 3960:4120]).resize(
        (420, 420), Image.Resampling.NEAREST
    ).save(os.path.join(QA_DIR, "right_edge_white.jpg"), quality=95)

    a4_w, a4_h = 4960, 7016
    scale = a4_w / portrait.width
    new_h = int(round(portrait.height * scale))
    filled = portrait.resize((a4_w, new_h), Image.Resampling.LANCZOS)
    crop = unsharp(filled.crop((0, 0, a4_w, a4_h)))

    margin_top, margin_bottom = 180, 140
    avail_h = a4_h - margin_top - margin_bottom
    scale2 = avail_h / portrait.height
    fit_w = int(round(portrait.width * scale2))
    fitted = portrait.resize((fit_w, avail_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (a4_w, a4_h), RED)
    canvas.paste(fitted, ((a4_w - fit_w) // 2, margin_top))
    canvas = unsharp(canvas)
    orig = unsharp(portrait)

    crop300 = crop.resize((2480, 3508), Image.Resampling.LANCZOS)
    canvas300 = canvas.resize((2480, 3508), Image.Resampling.LANCZOS)

    sx = a4_w / before.shape[1]

    def a4_crop(box, name):
        x0, y0, x1, y1 = [int(round(v * sx)) for v in box]
        y1 = min(y1, a4_h)
        crop.crop((x0, y0, x1, y1)).save(os.path.join(QA_DIR, name), quality=93)

    a4_crop((1400, 3400, 2800, 4200), "a4_mouth.jpg")
    a4_crop((900, 2500, 3400, 4300), "a4_face.jpg")
    a4_crop((2700, 4900, 4000, 6400), "a4_right_jacket.jpg")
    crop.resize((620, 877), Image.Resampling.LANCZOS).save(
        os.path.join(QA_DIR, "a4_preview.jpg"), quality=90
    )
    canvas.resize((620, 877), Image.Resampling.LANCZOS).save(
        os.path.join(QA_DIR, "a4_full_preview.jpg"), quality=90
    )

    outputs = {
        "红底照片_A4_冲印_嘴巴已清晰_衣服白点已清除.jpg": (crop, 600),
        "红底照片_A4_完整人像_嘴巴已清晰_衣服白点已清除.jpg": (canvas, 600),
        "红底照片_原比例_嘴巴已清晰_衣服白点已清除.jpg": (orig, 600),
        "红底照片_A4_冲印_嘴巴已清晰_衣服白点已清除_300dpi.jpg": (crop300, 300),
        "红底照片_A4_完整人像_嘴巴已清晰_衣服白点已清除_300dpi.jpg": (canvas300, 300),
    }
    for name, (img, dpi) in outputs.items():
        path = os.path.join(OUT_DIR, name)
        save_jpg(img, path, dpi)
        shutil.copy2(path, os.path.join(DL_DIR, name))
        print(name, img.size, os.path.getsize(path), flush=True)

    previews = {
        "红底照片_A4_冲印_嘴巴已清晰_衣服白点已清除_预览.jpg": crop,
        "红底照片_A4_完整人像_嘴巴已清晰_衣服白点已清除_预览.jpg": canvas,
    }
    for name, img in previews.items():
        path = os.path.join(OUT_DIR, name)
        img.resize((620, 877), Image.Resampling.LANCZOS).save(path, quality=90)
        shutil.copy2(path, os.path.join(DL_DIR, name))

    font = ImageFont.truetype(FONT, 28)
    mouth_box = (1480, 3480, 2680, 4000)
    jacket_box = (2860, 5080, 3680, 6400)
    stack_compare(
        Image.fromarray(before).crop(mouth_box).resize((900, 390), Image.Resampling.LANCZOS),
        portrait.crop(mouth_box).resize((900, 390), Image.Resampling.LANCZOS),
        os.path.join(OUT_DIR, "嘴巴清晰度_修复前后.jpg"),
        font,
    )
    stack_compare(
        Image.fromarray(before).crop(jacket_box).resize((620, 990), Image.Resampling.LANCZOS),
        portrait.crop(jacket_box).resize((620, 990), Image.Resampling.LANCZOS),
        os.path.join(OUT_DIR, "衣服右侧白点_清除前后.jpg"),
        font,
    )
    shutil.copy2(
        os.path.join(OUT_DIR, "嘴巴清晰度_修复前后.jpg"),
        os.path.join(DL_DIR, "嘴巴清晰度_修复前后.jpg"),
    )
    shutil.copy2(
        os.path.join(OUT_DIR, "衣服右侧白点_清除前后.jpg"),
        os.path.join(DL_DIR, "衣服右侧白点_清除前后.jpg"),
    )
    print("done", flush=True)


if __name__ == "__main__":
    main()
