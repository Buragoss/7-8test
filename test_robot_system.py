# test_robot_system.py

import unittest
from prog import PressureSensor, Crawler, PipeMap, InspectionController, PipePoint

class TestRobotSystemIntegration(unittest.TestCase):

    def setUp(self):
        map_data = [
            ['X', 'X'],
            ['X', 'X']
        ]
        self.pipe_map = PipeMap(map_data)
        self.sensor = PressureSensor(leak_probability=0.0)  # Без случайности
        self.sensor.calibrate((50.0, 120.0))
        self.crawler = Crawler()
        self.controller = InspectionController(self.sensor, self.crawler, self.pipe_map)

    def test_simple_inspection_one_point(self):
        """Тест: инспекция одной точки"""
        point = PipePoint(0, 0)
        self.controller.inspect_point(point)
        self.assertIn(point, self.controller.inspected_points)

    def test_report_generation_no_leaks(self):
        """Тест: генерация отчета без утечек"""
        self.controller.inspect_point(PipePoint(0, 0))
        try:
            self.controller.generate_report()
        except Exception as e:
            self.fail(f"generate_report() вызвал исключение: {e}")

    def test_find_start_point_real_map(self):
        """Тест: поиск стартовой точки на реальной карте"""
        start = self.controller.find_start_point()
        self.assertEqual(start, PipePoint(0, 0))

    def test_inspect_multiple_points(self):
        """Тест: инспекция нескольких точек"""
        self.controller.inspect_point(PipePoint(0, 0))
        self.controller.inspect_point(PipePoint(1, 0))
        self.assertEqual(len(self.controller.inspected_points), 2)

    def test_crawler_records_movement(self):
        """Тест: crawler записывает перемещения"""
        self.controller.inspect_point(PipePoint(0, 0))
        self.controller.inspect_point(PipePoint(1, 0))
        self.assertEqual(self.crawler.get_total_distance(), 1)

if __name__ == '__main__':
    unittest.main(verbosity=2)