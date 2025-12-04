# test_actuator.py

import unittest
from prog import Crawler, PipePoint, Direction

class TestCrawler(unittest.TestCase):
    """
    Тесты для актуатора перемещения (Crawler).
    
    Тестируемый класс: Crawler
    Предметная область: Перемещение по трубопроводу.
    """
    
    def setUp(self):
        """Подготовка актуатора перед каждым тестом."""
        self.crawler = Crawler()
    
    def tearDown(self):
        """Очистка после теста."""
        self.crawler = None
    
    def test_initialization(self):
        """Тест: актуатор корректно инициализируется."""
        self.assertIsNone(self.crawler.current_position)
        self.assertEqual(self.crawler.movement_log, [])
    
    def test_move_to_valid(self):
        """Тест: перемещение в валидную точку."""
        point1 = PipePoint(0, 0)
        point2 = PipePoint(1, 0)
        self.crawler.move_to(point1)
        self.assertEqual(self.crawler.current_position, point1)
        self.crawler.move_to(point2)
        self.assertEqual(self.crawler.current_position, point2)
        self.assertEqual(len(self.crawler.movement_log), 1)
        self.assertEqual(self.crawler.movement_log[0], (point1, point2))
    
    def test_move_to_invalid(self):
        """Тест: перемещение в невалидную цель."""
        with self.assertRaises(ValueError):
            self.crawler.move_to("invalid")
    
    def test_get_movement_direction(self):
        """Тест: определение направления."""
        from_point = PipePoint(0, 0)
        to_right = PipePoint(1, 0)
        self.assertEqual(self.crawler.get_movement_direction(from_point, to_right), Direction.RIGHT)
        to_left = PipePoint(-1, 0)
        self.assertEqual(self.crawler.get_movement_direction(from_point, to_left), Direction.LEFT)
        to_down = PipePoint(0, 1)
        self.assertEqual(self.crawler.get_movement_direction(from_point, to_down), Direction.DOWN)
        to_up = PipePoint(0, -1)
        self.assertEqual(self.crawler.get_movement_direction(from_point, to_up), Direction.UP)
        to_unknown = PipePoint(2, 2)
        self.assertEqual(self.crawler.get_movement_direction(from_point, to_unknown), Direction.UNKNOWN)
    
    def test_get_total_distance(self):
        """Тест: общее расстояние."""
        self.assertEqual(self.crawler.get_total_distance(), 0)
        self.crawler.move_to(PipePoint(0, 0))
        self.crawler.move_to(PipePoint(1, 0))
        self.assertEqual(self.crawler.get_total_distance(), 1)

if __name__ == '__main__':
    unittest.main()