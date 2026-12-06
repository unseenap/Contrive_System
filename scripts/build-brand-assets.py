"""Trace the supplied original and export icons from the resulting SVG.

Requires Python with numpy, opencv-python, Pillow and playwright, plus Chrome.
Run from any directory: python scripts/build-brand-assets.py
"""
from pathlib import Path
import io
import json
import os

import cv2
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / 'assets/images/brand'
source = np.array(Image.open(BRAND / 'contrive-original.jpeg').convert('RGB'))
height, width = source.shape[:2]
# Trace color boundaries at subpixel resolution. No font substitutions or
# invented geometry: the C, bulb base and both rings come from the original.
large = cv2.resize(source, None, fx=8, fy=8, interpolation=cv2.INTER_CUBIC)
red, green, blue = [large[:, :, i].astype(float) for i in range(3)]
masks = [((red > 180) & (green > 80) & (green < 205) & (blue < 150) & (red-green > 35)),
         ((red + green + blue) / 3 < 115)]

def trace(mask):
    contours, _ = cv2.findContours(mask.astype('uint8'), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    paths = []
    for contour in contours:
        if abs(cv2.contourArea(contour)) < 32:
            continue
        points = cv2.approxPolyDP(contour, 0.85, True)[:, 0, :].astype(float)
        points = (points + 0.5) / 8 - 0.5
        midpoints = (points + np.roll(points, -1, axis=0)) / 2
        def xy(point):
            return f'{point[0]:.3f} {point[1]:.3f}'
        paths.append('M' + xy(midpoints[-1]) + ''.join(
            'Q' + xy(point) + ' ' + xy(midpoints[i])
            for i, point in enumerate(points)) + 'Z')
    return ''.join(paths)

paths = ''.join(f'  <path fill="{color}" fill-rule="evenodd" d="{trace(mask)}"/>\n'
                for color, mask in zip(['#ef9720', '#080909'], masks))
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
       f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">\n'
       '  <title id="title">Contrive System original light bulb logo</title>\n'
       f'  <path fill="#fff" d="M0 0H{width}V{height}H0Z"/>\n' + paths + '</svg>\n')
(BRAND / 'contrive-symbol.svg').write_text(svg, encoding='utf-8')

with sync_playwright() as playwright:
    chrome = Path(os.environ.get('PROGRAMFILES', 'C:/Program Files')) / 'Google/Chrome/Application/chrome.exe'
    browser = playwright.chromium.launch(executable_path=str(chrome), headless=True)
    page = browser.new_page(viewport={'width': 1024, 'height': 1024}, device_scale_factor=1)
    page.set_content('<style>html,body{margin:0;background:white}svg{width:1024px;height:1024px}</style>' + svg)
    master = Image.open(io.BytesIO(page.screenshot())).convert('RGBA')
    for filename, size in [('contrive-symbol.png', 512), ('favicon-16x16.png', 16),
                           ('favicon-32x32.png', 32), ('apple-touch-icon.png', 180),
                           ('android-chrome-192x192.png', 192), ('android-chrome-512x512.png', 512)]:
        master.resize((size, size), Image.Resampling.LANCZOS).save(BRAND / filename)
    master.save(BRAND / 'favicon.ico', format='ICO', sizes=[(16,16), (32,32), (48,48), (64,64)])
    browser.close()

(BRAND / 'site.webmanifest').write_text(json.dumps({
    'name': 'Contrive System', 'short_name': 'Contrive',
    'icons': [{'src': f'android-chrome-{size}x{size}.png', 'sizes': f'{size}x{size}',
               'type': 'image/png', 'purpose': 'any'} for size in [192, 512]],
    'theme_color': '#0a1629', 'background_color': '#ffffff', 'display': 'browser'
}, indent=2) + '\n', encoding='utf-8')
print('Created traced SVG and PNG, ICO, Apple and Android icons.')
