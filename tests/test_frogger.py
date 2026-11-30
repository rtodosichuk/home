"""Host-side tests for Frog Crossing's gameplay rules."""

import importlib.util
from pathlib import Path
import unittest


path = Path(__file__).resolve().parents[1] / "badge" / "apps" / "frogger" / "frogger_game.py"
spec = importlib.util.spec_from_file_location("frogger_game", path)
frogger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frogger)


class FroggerTests(unittest.TestCase):
    def setUp(self):
        self.game = frogger.Game()
        self.game.start()

    def lane(self, kind):
        return next(lane for lane in self.game.lanes if lane.kind == kind)

    def test_hops_stay_in_bounds_and_score_only_new_rows(self):
        self.game.x = 3
        self.game.move(-1, 0)
        self.assertEqual(self.game.x, 3)
        self.game.row = 5
        self.game.best_row = 5
        self.lane("car").positions = []
        self.game.move(0, 1)
        self.game.move(0, -1)
        self.assertEqual(self.game.score, 0)
        self.game.x = 10
        lane = self.game.lanes[3]
        lane.positions = [0]
        self.game.move(0, -1)
        self.assertEqual(self.game.score, 10)

    def test_car_collision_costs_life_and_respawns(self):
        lane = self.lane("car")
        lane.positions = [50]
        self.game.row = lane.row
        self.game.x = 55
        self.game.check_position()
        self.assertEqual(self.game.lives, 2)
        self.assertEqual(self.game.row, frogger.START_ROW)

    def test_log_carries_frog_and_water_without_support_kills(self):
        lane = self.lane("log")
        lane.positions = [40]
        self.game.row = lane.row
        self.game.x = 50
        self.game.update(0.5)
        self.assertAlmostEqual(self.game.x, 60)
        self.assertEqual(self.game.lives, 3)
        self.game.x = 0
        self.game.check_position()
        self.assertEqual(self.game.lives, 2)

    def test_diving_turtles_and_crocodile_mouth_are_dangerous(self):
        turtle = self.lane("turtle")
        turtle.positions = [30]
        self.game.row = turtle.row
        self.game.x = 40
        self.game.elapsed = 5.4
        self.game.check_position()
        self.assertEqual(self.game.lives, 3)
        self.game.update(0.11)
        self.assertEqual(self.game.lives, 2)
        croc = self.lane("croc")
        croc.positions = [30]
        self.game.row = croc.row
        self.game.x = 33
        self.game.check_position()
        self.assertEqual(self.game.lives, 1)

    def test_bonus_once_per_crossing(self):
        self.game.row = 5
        self.game.x = 26
        self.game.check_position()
        self.game.check_position()
        self.assertEqual(self.game.score, 200)
        self.assertFalse(self.game.bonus_available)

    def test_home_slots_round_completion_and_occupied_home(self):
        self.game.row = 1
        self.game.x = frogger.HOME_CENTERS[0]
        self.game.move(0, -1)
        self.assertTrue(self.game.homes[0])
        self.assertEqual(self.game.row, frogger.START_ROW)
        self.game.row = 1
        self.game.x = frogger.HOME_CENTERS[0]
        self.game.move(0, -1)
        self.assertEqual(self.game.lives, 2)
        self.game.homes = [True, True, True, True, False]
        self.game.row = 1
        self.game.x = frogger.HOME_CENTERS[-1]
        self.game.move(0, -1)
        self.assertEqual(self.game.level, 2)
        self.assertEqual(self.game.homes, [False] * 5)

    def test_timeout_game_over_and_restart(self):
        self.game.lives = 1
        self.game.time_left = 0.02
        self.game.update(0.05)
        self.assertEqual(self.game.status, "game_over")
        self.game.start()
        self.assertEqual((self.game.status, self.game.lives, self.game.level),
                         ("playing", 3, 1))

    def test_lane_wraps_and_motion_is_independent_of_frame_intervals(self):
        a = frogger.Lane(6, "car", 37, 13, [158])
        b = frogger.Lane(6, "car", 37, 13, [158])
        a.move(1, 1)
        for _ in range(10):
            b.move(0.1, 1)
        self.assertAlmostEqual(a.positions[0], b.positions[0])
        self.assertGreaterEqual(a.positions[0], -a.width)
        self.assertLess(a.positions[0], frogger.WIDTH)


if __name__ == "__main__":
    unittest.main()
