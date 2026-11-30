"""A simple button-press counter."""

import os
import sys


APP_DIR = "/system/apps/counter"
os.chdir(APP_DIR)
sys.path.insert(0, APP_DIR)

badge.mode(HIRES | VSYNC)
screen.antialias = image.X2

BACKGROUND = color.rgb(13, 17, 23)
PANEL = color.rgb(30, 37, 47)
ACCENT = color.rgb(211, 250, 55)
TEXT = color.rgb(240, 246, 252)
MUTED = color.rgb(160, 174, 192)
NUMBER_FONT = font.load("/system/assets/fonts/DynaPuff-Medium.af")

count = 0

def centred(text, y, size=1):
    width, _ = screen.measure_text(text, font_size=size)
    screen.text(text, (screen.width - width) // 2, y, font_size=size)

def update():
    global count

    if badge.pressed(BUTTON_BACK):
        count = 0
    elif badge.pressed(BUTTON_SELECT):
        count += 1

    screen.pen = BACKGROUND
    screen.clear()

    screen.font = font.sins
    screen.pen = MUTED
    centred("COUNTER", 22, 2)

    screen.pen = PANEL
    screen.shape(shape.rounded_rectangle(20, 52, screen.width - 40, 100, 12))

    # screen.font = NUMBER_FONT
    screen.font = font.sins
    screen.pen = ACCENT
    value = str(count)
    # size = 58
    size = 8
    while size > 1 and screen.measure_text(value, font_size=size)[0] > screen.width - 60:
        size -= 1
    screen.text(value, rect(30, 48, screen.width - 60, 100),
                align=(CENTER, MIDDLE), font_size=size)

    screen.font = font.sins
    screen.pen = TEXT
    centred("SELECT  +1", 172)
    screen.pen = MUTED
    centred("BACK  reset", 196)


run(update)
