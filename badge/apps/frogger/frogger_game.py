"""Frame-rate-independent game rules, independent of the badge renderer."""

WIDTH = 160
HOME_ROW = 0
START_ROW = 10
TIME_LIMIT = 30.0
FROG_HALF = 3
HOME_CENTERS = (16, 48, 80, 112, 144)


class Lane:
    def __init__(self, row, kind, speed, width, positions, color_index=0):
        self.row = row
        self.kind = kind
        self.speed = speed
        self.width = width
        self.positions = list(positions)
        self.color_index = color_index

    def move(self, dt, multiplier):
        distance = self.speed * multiplier * dt
        span = WIDTH + self.width
        for i in range(len(self.positions)):
            self.positions[i] = (self.positions[i] + distance + self.width) % span - self.width

    def overlaps(self, x, left):
        return x + FROG_HALF > left and x - FROG_HALF < left + self.width

    def contains(self, x, left):
        return left <= x < left + self.width


class Game:
    def __init__(self):
        self.status = "intro"
        self.score = 0
        self.lives = 3
        self.level = 1
        self.homes = [False] * len(HOME_CENTERS)
        self.reset_round()

    def reset_round(self):
        self.lanes = [
            Lane(1, "log", 12, 42, (-30, 40, 110)),
            Lane(2, "croc", -11, 38, (-20, 52, 124)),
            Lane(3, "turtle", 10, 34, (-18, 50, 118)),
            Lane(4, "log", -14, 45, (-25, 45, 115)),
            Lane(6, "car", -16, 16, (-12, 38, 88, 138), 0),
            Lane(7, "car", 22, 13, (-6, 48, 102, 156), 1),
            Lane(8, "car", -19, 19, (-16, 42, 100, 158), 2),
            Lane(9, "car", 15, 15, (-8, 44, 96, 148), 3),
        ]
        self.elapsed = 0.0
        self.reset_frog()

    def reset_frog(self):
        self.x = WIDTH / 2
        self.row = START_ROW
        self.best_row = START_ROW
        self.time_left = TIME_LIMIT
        self.bonus_available = True

    def start(self):
        self.score = 0
        self.lives = 3
        self.level = 1
        self.homes = [False] * len(HOME_CENTERS)
        self.reset_round()
        self.status = "playing"

    def lose_life(self):
        self.lives -= 1
        if self.lives <= 0:
            self.status = "game_over"
        else:
            self.reset_frog()

    def move(self, dx, dy):
        if self.status != "playing":
            return
        self.x = max(FROG_HALF, min(WIDTH - FROG_HALF, self.x + dx * 10))
        self.row = max(HOME_ROW, min(START_ROW, self.row + dy))
        if self.row < self.best_row:
            self.score += (self.best_row - self.row) * 10
            self.best_row = self.row
        if self.row == HOME_ROW:
            self.reach_home()
        else:
            self.check_position()

    def reach_home(self):
        for i, center in enumerate(HOME_CENTERS):
            if abs(self.x - center) <= 7:
                if self.homes[i]:
                    self.lose_life()
                    return
                self.homes[i] = True
                self.score += 50 + int(self.time_left) * 10
                if all(self.homes):
                    self.score += 1000
                    self.level += 1
                    self.homes = [False] * len(HOME_CENTERS)
                    self.reset_round()
                else:
                    self.reset_frog()
                return
        self.lose_life()

    def turtles_diving(self):
        return self.elapsed % 7.0 >= 5.5

    def check_position(self):
        if self.status != "playing":
            return
        if self.row == 5 and self.bonus_available and abs(self.x - 26) < 6:
            self.score += 200
            self.bonus_available = False
        for lane in self.lanes:
            if lane.row != self.row:
                continue
            if lane.kind == "car":
                if any(lane.overlaps(self.x, x) for x in lane.positions):
                    self.lose_life()
                return
            if lane.kind == "turtle" and self.turtles_diving():
                self.lose_life()
                return
            for left in lane.positions:
                if lane.contains(self.x, left):
                    if lane.kind == "croc":
                        mouth = left + lane.width - 8 if lane.speed > 0 else left + 8
                        if (lane.speed > 0 and self.x >= mouth) or (
                            lane.speed < 0 and self.x <= mouth
                        ):
                            self.lose_life()
                    return
            self.lose_life()
            return

    def update(self, dt):
        if self.status != "playing" or dt <= 0:
            return
        multiplier = min(1.0 + (self.level - 1) * 0.12, 1.6)
        while dt > 0 and self.status == "playing":
            step = min(dt, 0.05)
            dt -= step
            self.elapsed += step
            self.time_left -= step
            if self.time_left <= 0:
                self.lose_life()
                return
            for lane in self.lanes:
                lane.move(step, multiplier)
                if lane.row == self.row and lane.kind != "car":
                    self.x += lane.speed * multiplier * step
            if self.x < FROG_HALF or self.x > WIDTH - FROG_HALF:
                self.lose_life()
                return
            old_lives = self.lives
            self.check_position()
            if self.lives != old_lives:
                return
