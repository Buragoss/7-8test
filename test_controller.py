# test_controller.py — ФИНАЛЬНАЯ РАБОЧАЯ ВЕРСИЯ

import unittest
from unittest.mock import Mock, patch
from prog import InspectionController, PipePoint, PressureStatus, Direction

class TestInspectionController(unittest.TestCase):

    def setUp(self):
        self.sensor = Mock()
        self.crawler = Mock()
        self.pipe_map = Mock()
        self.controller = InspectionController(self.sensor, self.crawler, self.pipe_map)

        # ВАЖНО: мокаем метод направления, чтобы он возвращал строки, а не Mock!
        self.crawler.get_movement_direction.return_value = Direction.RIGHT
        self.crawler.get_movement_direction.side_effect = lambda curr, nxt: Direction.RIGHT

    def test_initialization_with_valid_parameters(self):
        self.assertIsInstance(self.controller.inspected_points, list)
        self.assertEqual(len(self.controller.inspected_points), 0)
        self.assertEqual(len(self.controller.leaks_found), 0)

    def test_find_start_point(self):
        p1 = PipePoint(5, 5)
        p2 = PipePoint(0, 0)
        self.pipe_map.get_all_pipe_points.return_value = [p1, p2]
        self.assertEqual(self.controller.find_start_point(), p2)

    def test_find_start_point_no_points(self):
        self.pipe_map.get_all_pipe_points.return_value = []
        with self.assertRaises(ValueError):
            self.controller.find_start_point()

    def test_inspect_point_normal(self):
        point = PipePoint(1, 1)
        self.sensor.read_pressure.return_value = 100.0
        self.sensor.get_pressure_status.return_value = PressureStatus.NORMAL

        self.controller.inspect_point(point)

        self.crawler.move_to.assert_called_with(point)
        self.assertIn(point, self.controller.inspected_points)
        self.assertEqual(len(self.controller.leaks_found), 0)

    def test_inspect_point_leak(self):
        point = PipePoint(2, 2)
        self.sensor.read_pressure.return_value = 35.0
        self.sensor.get_pressure_status.return_value = PressureStatus.LEAK

        self.controller.inspect_point(point)

        self.assertIn(point, [leak[0] for leak in self.controller.leaks_found])

    def test_choose_next_direction_has_uninspected(self):
        current = PipePoint(3, 3)
        neighbor1 = PipePoint(3, 4)
        neighbor2 = PipePoint(4, 3)

        self.crawler.current_position = current
        self.pipe_map.get_neighbors.return_value = [neighbor1, neighbor2]

        result = self.controller.choose_next_direction()
        self.assertEqual(result, neighbor1)  # должен вернуть первый непроверенный

    def test_choose_next_direction_no_uninspected(self):
        current = PipePoint(1, 1)
        neighbor = PipePoint(1, 2)

        self.crawler.current_position = current
        self.pipe_map.get_neighbors.return_value = [neighbor]
        self.controller.inspected_points = [neighbor]

        result = self.controller.choose_next_direction()
        self.assertIsNone(result)

if __name__ == '__main__':
    unittest.main(verbosity=2)