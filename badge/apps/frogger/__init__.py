"""A small road-and-river arcade game for the Universe 2026 badge."""

import os
import sys

APP_DIR = "/system/apps/frogger"
os.chdir(APP_DIR)
sys.path.insert(0, APP_DIR)

from badgeware import State
from frogger_game import Game, HOME_CENTERS, TIME_LIMIT, WIDTH

badge.mode(VSYNC)
screen.font = font.nope

BLACK = color.rgb(5, 6, 15)
WHITE = color.rgb(245, 245, 235)
RED = color.rgb(255, 74, 66)
GREEN = color.rgb(78, 223, 76)
DARK_GREEN = color.rgb(20, 95, 57)
WATER = color.rgb(12, 28, 91)
ROAD = color.rgb(14, 14, 22)
BANK = color.rgb(115, 42, 155)
WOOD = color.rgb(176, 100, 69)
WOOD_LIGHT = color.rgb(236, 171, 120)
TURTLE = color.rgb(80, 196, 124)
CROC = color.rgb(115, 164, 87)
YELLOW = color.rgb(255, 224, 52)
CARS = (RED, color.rgb(255, 184, 67), color.rgb(106, 188, 255), color.rgb(240, 108, 210))

game = Game()
saved = {"highscore": 0}
State.load("frogger", saved)


def box(x, y, w, h, pen):
    screen.pen = pen
    screen.rectangle(rect(int(x * screen.width / WIDTH), int(y * screen.height / 120),
                          max(1, int(w * screen.width / WIDTH)),
                          max(1, int(h * screen.height / 120))))


def label(text, x, y, pen=WHITE):
    screen.pen = pen
    screen.text(text, int(x * screen.width / WIDTH), int(y * screen.height / 120))


def centered(text, y, pen=WHITE):
    screen.pen = pen
    width, _ = screen.measure_text(text)
    screen.text(text, (screen.width - width) // 2, int(y * screen.height / 120))


def frog(x, y):
    box(x - 3, y - 3, 6, 6, GREEN)
    box(x - 5, y - 3, 2, 2, GREEN)
    box(x + 3, y - 3, 2, 2, GREEN)
    box(x - 5, y + 2, 2, 2, GREEN)
    box(x + 3, y + 2, 2, 2, GREEN)
    box(x - 2, y - 3, 1, 1, WHITE)
    box(x + 1, y - 3, 1, 1, WHITE)


def draw_lane(lane):
    y = 10 + lane.row * 10
    for x in lane.positions:
        if lane.kind == "car":
            box(x, y + 2, lane.width, 6, CARS[lane.color_index])
            box(x + 3, y + 3, lane.width - 6, 3, WHITE)
            box(x + 2, y + 1, 3, 2, BLACK)
            box(x + lane.width - 5, y + 7, 3, 2, BLACK)
        elif lane.kind == "log":
            box(x, y + 2, lane.width, 6, WOOD)
            box(x + 2, y + 3, lane.width - 4, 1, WOOD_LIGHT)
            box(x + lane.width - 3, y + 3, 1, 4, WOOD_LIGHT)
        elif lane.kind == "turtle":
            if game.turtles_diving():
                box(x, y + 5, lane.width, 1, TURTLE)
            else:
                for offset in (0, 12, 24):
                    box(x + offset, y + 2, 10, 6, TURTLE)
                    box(x + offset + 2, y + 3, 6, 4, DARK_GREEN)
        else:
            box(x, y + 2, lane.width, 6, CROC)
            mouth = x if lane.speed < 0 else x + lane.width - 8
            box(mouth, y + 4, 8, 2, RED)
            box(mouth + 2, y + 3, 2, 1, WHITE)


def draw_playfield():
    box(0, 0, 160, 120, BLACK)
    box(0, 10, 160, 10, DARK_GREEN)
    box(0, 20, 160, 40, WATER)
    box(0, 60, 160, 10, BANK)
    box(0, 70, 160, 40, ROAD)
    box(0, 110, 160, 10, BANK)
    for i, center in enumerate(HOME_CENTERS):
        box(center - 8, 11, 16, 8, WATER)
        if game.homes[i]:
            frog(center, 15)
    for lane in game.lanes:
        draw_lane(lane)
    if game.bonus_available:
        box(23, 62, 6, 6, YELLOW)
        box(25, 63, 2, 4, RED)
    frog(game.x, 15 + game.row * 10)
    label("%05d" % game.score, 2, 1)
    label("HI %05d" % max(saved["highscore"], game.score), 80, 1)
    for i in range(game.lives):
        box(2 + i * 5, 116, 3, 3, GREEN)
    box(95, 117, 60, 2, BLACK)
    box(95, 117, 60 * max(0, game.time_left) / TIME_LIMIT, 2, GREEN)


def update():
    if game.status == "intro":
        draw_playfield()
        box(15, 42, 130, 32, BLACK)
        centered("FROG CROSSING", 45, GREEN)
        centered("ARROWS HOP", 55)
        centered("SELECT TO START", 65, YELLOW)
        if badge.pressed(BUTTON_SELECT):
            game.start()
    elif game.status == "playing":
        if badge.pressed(BUTTON_UP):
            game.move(0, -1)
        elif badge.pressed(BUTTON_DOWN):
            game.move(0, 1)
        elif badge.pressed(BUTTON_LEFT):
            game.move(-1, 0)
        elif badge.pressed(BUTTON_RIGHT):
            game.move(1, 0)
        game.update(badge.ticks_delta / 1000)
        if game.status == "game_over" and game.score > saved["highscore"]:
            saved["highscore"] = game.score
            State.save("frogger", saved)
        draw_playfield()
    else:
        draw_playfield()
        box(19, 42, 122, 32, BLACK)
        centered("GAME OVER", 45, RED)
        centered("SCORE %05d" % game.score, 55)
        centered("SELECT TO RETRY", 65, YELLOW)
        if badge.pressed(BUTTON_SELECT):
            game.start()


run(update)
