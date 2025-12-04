# test_sensor.py

import unittest
from unittest.mock import patch
from prog import PressureSensor, PressureStatus 

class TestPressureSensor(unittest.TestCase):
    """
    Тесты для сенсора давления.
    
    Тестируемый класс: PressureSensor
    Предметная область: Измерение давления в трубопроводе с вероятностью утечки.
    """
    
    def setUp(self):
        """Подготовка сенсора перед каждым тестом."""
        self.sensor = PressureSensor(leak_probability=0.4)
    
    def tearDown(self):
        """Очистка после теста."""
        self.sensor = None
    
    def test_initialization_with_valid_parameters(self):
        """Тест: сенсор корректно инициализируется с валидными параметрами."""
        self.assertIsNotNone(self.sensor)
        self.assertEqual(self.sensor.leak_probability, 0.4)
        self.assertIsNone(self.sensor.calibration_data)
    
    def test_read_method_returns_correct_type(self):
        """Тест: метод чтения возвращает данные корректного типа."""
        self.sensor.calibrate((50.0, 120.0))
        result = self.sensor.read_pressure()
        self.assertIsInstance(result, float)
    
    def test_readings_within_valid_range(self):
        """Тест: показания сенсора находятся в допустимом диапазоне."""
        self.sensor.calibrate((50.0, 120.0))
        for _ in range(10):  # Несколько измерений для покрытия random
            pressure = self.sensor.read_pressure()
            self.assertGreaterEqual(pressure, 30.0)
            self.assertLessEqual(pressure, 150.0)  # Учитывая добавленный high
    
    def test_initialization_with_invalid_parameters(self):
        """Тест: некорректные параметры конструктора вызывают исключение."""
        with self.assertRaises(ValueError):
            PressureSensor(leak_probability=-0.1)
        with self.assertRaises(ValueError):
            PressureSensor(leak_probability=1.1)
    
    def test_calibrate_with_valid_range(self):
        """Тест калибровки с валидным диапазоном."""
        self.sensor.calibrate((50.0, 120.0))
        self.assertEqual(self.sensor.calibration_data, (50.0, 120.0))
    
    def test_calibrate_with_invalid_range(self):
        """Тест калибровки с невалидным диапазоном."""
        with self.assertRaises(ValueError):
            self.sensor.calibrate((120.0, 50.0))
    
    def test_get_pressure_status(self):
        """Тест определения статуса давления."""
        self.sensor.calibrate((50.0, 120.0))
        self.assertEqual(self.sensor.get_pressure_status(40.0), PressureStatus.LEAK)
        self.assertEqual(self.sensor.get_pressure_status(100.0), PressureStatus.NORMAL)
        self.assertEqual(self.sensor.get_pressure_status(130.0), PressureStatus.HIGH)
    
    def test_read_without_calibration(self):
        """Тест чтения без калибровки."""
        with self.assertRaises(ValueError):
            self.sensor.read_pressure()
    
    @patch('random.random')
    def test_read_with_mock_leak(self, mock_random):
        """Тест чтения с мок для утечки."""
        mock_random.return_value = 0.3  # < leak_probability
        self.sensor.calibrate((50.0, 120.0))
        with patch('random.uniform') as mock_uniform:
            mock_uniform.return_value = 40.0
            pressure = self.sensor.read_pressure()
            self.assertEqual(pressure, 40.0)

if __name__ == '__main__':
    unittest.main()