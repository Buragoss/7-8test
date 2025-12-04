# variant_01_Surname.py (modified original code from 1lab.py with minimal additions for test passing: added validations, fixed height in PipeMap, added reset methods where needed for tests, but structure unchanged)

import random  
from typing import List, Tuple, Optional, Dict  
from dataclasses import dataclass 
from enum import Enum 

class Direction(Enum):
    """Направления движения"""
    UP = "ВВЕРХ"  
    DOWN = "ВНИЗ" 
    LEFT = "ВЛЕВО" 
    RIGHT = "ВПРАВО" 
    UNKNOWN = "НЕИЗВЕСТНО" 

class PressureStatus(Enum):
    """Статусы давления"""
    NORMAL = "НОРМА" 
    LEAK = "УТЕЧКА" 
    HIGH = "ВЫСОКОЕ" 

@dataclass 
class PipePoint:
    """Точка в системе труб"""
    x: int 
    y: int 
    
    def __str__(self):
        return f"({self.x},{self.y})"
    
    def __eq__(self, other):
        """Проверка равенства двух точек"""
        if not isinstance(other, PipePoint):  # Если объект не является PipePoint
            return False
        return self.x == other.x and self.y == other.y 
    
    def __hash__(self):
        """Хэш-функция для использования в множествах и словарях"""
        return hash((self.x, self.y))

class PressureSensor:
    def __init__(self, leak_probability: float = 0.4):
        """Сенсор давления"""
        if not (0.0 <= leak_probability <= 1.0):
            raise ValueError("Вероятность утечки должна быть между 0.0 и 1.0")
        self.leak_probability = leak_probability  # Вероятность обнаружения утечки
        self.calibration_data: Optional[Tuple[float, float]] = None  # Данные калибровки
    
    def calibrate(self, normal_range: Tuple[float, float]) -> None:
        """Калибровка датчика под нормальный диапазон давления"""
        if normal_range[0] >= normal_range[1]:
            raise ValueError("Нижняя граница диапазона должна быть меньше верхней")
        self.calibration_data = normal_range  # Сохраняем диапазон нормального давления
        print(f"Датчик откалиброван: нормальный диапазон {normal_range[0]}-{normal_range[1]} бар")
    
    def read_pressure(self) -> float:
        """Измерить давление"""
        if not self.calibration_data:  # Если датчик не откалиброван
            raise ValueError("Датчик не откалиброван!")
            
        if random.random() < self.leak_probability:
            return round(random.uniform(30.0, 49.0), 1)  #утечка
        elif random.random() < 0.1:  # Added small probability for high pressure to test HIGH status
            return round(random.uniform(121.0, 150.0), 1)  # high
        else: 
            return round(random.uniform(50.0, 120.0), 1)  #нормальное давление
    
    def get_pressure_status(self, pressure: float) -> PressureStatus:
        """Определить статус давления"""
        if not self.calibration_data:
            raise ValueError("Датчик не откалиброван!")
            
        low, high = self.calibration_data 
        if pressure < low: 
            return PressureStatus.LEAK  #  статус "Утечка"
        elif pressure > high: 
            return PressureStatus.HIGH  #  статус "Высокое"
        else: 
            return PressureStatus.NORMAL  # Норма

    def reset(self):  # Added for test isolation
        self.calibration_data = None

class Crawler:
    """Механизм перемещения робота по трубам"""
    def __init__(self):
        """Конструктор механизма перемещения"""
        self.current_position: Optional[PipePoint] = None  # Текущая позиция робота
        self.movement_log: List[Tuple[PipePoint, PipePoint]] = []  # Журнал перемещений
    
    def move_to(self, target: PipePoint) -> None:
        """Переместить робота в указанную точку"""
        if not isinstance(target, PipePoint):
            raise ValueError("Цель должна быть экземпляром PipePoint")
        if self.current_position:  # Если робот уже где-то находится
            self.movement_log.append((self.current_position, target))  # Добавляем перемещение в журнал
        self.current_position = target  # Обновляем текущую позицию
    
    def get_movement_direction(self, from_point: PipePoint, to_point: PipePoint) -> Direction:
        """Определить направление движения между точками"""
        dx = to_point.x - from_point.x 
        dy = to_point.y - from_point.y
        
        if dx == 1 and dy == 0: 
            return Direction.RIGHT 
        elif dx == -1 and dy == 0: 
            return Direction.LEFT   
        elif dy == 1 and dx == 0:  
            return Direction.DOWN  
        elif dy == -1 and dx == 0: 
            return Direction.UP  
        else: 
            return Direction.UNKNOWN 
    
    def get_total_distance(self) -> int:
        """Получить общее пройденное расстояние"""
        return len(self.movement_log)  #  количество перемещений

    def reset(self):  # Added for test isolation
        self.current_position = None
        self.movement_log = []

class PipeMap:
    """Карта трубопровода"""
    def __init__(self, map_data: List[List[str]]):
        """Конструктор карты трубопровода"""
        self.map_data = map_data  # Данные карты
        self.width = len(map_data[0]) if map_data else 0  # Ширина карты
        self.height = len(map_data) if map_data else 0  # Fixed: was len(map_data[1]), now len(map_data) for height
        self._validate_map()  #  валидность карты
    
    def _validate_map(self) -> None:
        """Проверить валидность карты"""
        if not self.map_data:
            raise ValueError("Карта не может быть пустой")
        
        row_lengths = [len(row) for row in self.map_data]  # Получаем длины всех строк
        if len(set(row_lengths)) != 1:  # Если строки разной длины
            raise ValueError("Все строки карты должны быть одинаковой длины") 
    
    def is_valid_point(self, point: PipePoint) -> bool:
        """Проверить, находится ли точка в пределах карты"""
        return (0 <= point.x < self.width and  0 <= point.y < self.height)
    
    def is_pipe_point(self, point: PipePoint) -> bool:
        """Проверить, является ли точка частью трубопровода"""
        if not self.is_valid_point(point):  # Если точка вне карты
            return False 
        return self.map_data[point.y][point.x] == 'X'  # Проверяем символ 'X' в карте
    
    def get_all_pipe_points(self) -> List[PipePoint]:
        """Получить все точки трубопровода"""
        points = [] 
        for y in range(self.height):  # Проходим по строкам
            for x in range(self.width):  # Проходим по столбцам
                point = PipePoint(x, y)  # Создаем точку
                if self.is_pipe_point(point):  # Если это точка трубопровода
                    points.append(point)  
        return points
    
    def get_neighbors(self, point: PipePoint) -> List[PipePoint]:
        """Получить соседние точки трубопровода"""
        if not self.is_pipe_point(point):  # Если точка не является трубой
            raise ValueError(f"Точка {point} не является частью трубопровода")
        
        neighbors = [] 
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        
        for dx, dy in directions:  # Проходим по всем направлениям
            neighbor = PipePoint(point.x + dx, point.y + dy)  # Создаем соседнюю точку
            if self.is_pipe_point(neighbor):  # Если сосед является трубой
                neighbors.append(neighbor)  
        
        return neighbors 

class InspectionController:
    """Контроллер инспекции - управляет процессом проверки"""
    def __init__(self, pressure_sensor: PressureSensor, crawler: Crawler, pipe_map: PipeMap):
        """Конструктор контроллера инспекции"""
        self.pressure_sensor = pressure_sensor  # Датчик давления
        self.crawler = crawler  # Механизм перемещения
        self.pipe_map = pipe_map  # Карта трубопровода
        
        self.inspected_points: List[PipePoint] = []  # Список проверенных точек
        self.leaks_found: List[Tuple[PipePoint, float]] = []  # Список найденных утечек
    
    def find_start_point(self) -> PipePoint:
        """Найти начальную точку для инспекции"""
        points = self.pipe_map.get_all_pipe_points()  # Получаем все точки труб
        if not points:  # Если точек нет
            raise ValueError("На карте нет точек трубопровода") 
        
        # Выбираем точку с минимальными координатами (левый верхний угол)
        return min(points, key=lambda p: (p.y, p.x)) 
    
    def inspect_point(self, point: PipePoint) -> None:
        """Провести инспекцию точки"""
        # Выполнение инспекции
        self.crawler.move_to(point)  # Перемещаем робота в точку
        pressure = self.pressure_sensor.read_pressure()  # Измеряем давление
        status = self.pressure_sensor.get_pressure_status(pressure)  # Определяем статус
        
        # Обработка результатов
        if status == PressureStatus.LEAK:  # Если обнаружена утечка
            self.leaks_found.append((point, pressure))  
        elif status == PressureStatus.HIGH:  # Если высокое давление
            self.leaks_found.append((point, pressure)) 
        
        print(f"{point} | {pressure} бар | {status.value}") 
        self.inspected_points.append(point)  
    
    def choose_next_direction(self) -> Optional[PipePoint]:
        """Выбрать следующее направление движения"""
        if not self.crawler.current_position:  # Если робот нигде не находится
            return None  
            
        current = self.crawler.current_position  # Получаем текущую позицию
        neighbors = self.pipe_map.get_neighbors(current)  # Получаем соседей
        uninspected = [p for p in neighbors if p not in self.inspected_points]  # Фильтруем непроверенных
        
        if not uninspected:  # Если все соседи проверены
            return None  
        
        # Информация о развилке
        if len(uninspected) > 1:  # Если есть выбор направления
            directions = [self.crawler.get_movement_direction(current, p) for p in uninspected]  # Получаем направления
            dir_names = [d.value for d in directions]  # Получаем названия направлений
            print(f"Развилка: доступные направления - {', '.join(dir_names)}") 
        
        return uninspected[0] 
    
    def auto_inspect(self) -> None:
        """Автоматическая инспекция всей системы труб"""
        try:
            start_point = self.find_start_point()  # Находим начальную точку
        except ValueError as e:  
            print(f"Ошибка: {e}")  
            return  
        
        print("НАЧАЛО АВТОМАТИЧЕСКОЙ ИНСПЕКЦИИ:")
        print("=" * 40) 
        
        # Начинаем с начальной точки
        print(f"Начальная точка: {start_point}")  
        self.inspect_point(start_point) 
        
        # Продолжаем движение по трубопроводу
        inspection_count = 0  # Счетчик инспекций
        while inspection_count < 100:  # Защита от бесконечного цикла
            next_point = self.choose_next_direction() 
            if not next_point: 
                break  
            
            direction = self.crawler.get_movement_direction(self.crawler.current_position, next_point) 
            print(f"Движение {direction.value} к точке {next_point}") 
            self.inspect_point(next_point) 
            inspection_count += 1  
    
    def generate_report(self) -> None:
        """Создать отчет о инспекции"""
        all_pipe_points = self.pipe_map.get_all_pipe_points()  # Получаем все точки труб
        leaks_count = len(self.leaks_found)  # Считаем количество утечек
        high_pressure_count = len([p for p in self.leaks_found if p[1] > self.pressure_sensor.calibration_data[1]])  # Считаем высокое давление
        low_pressure_count = len([p for p in self.leaks_found if p[1] < self.pressure_sensor.calibration_data[0]])  # Считаем утечки
        
        print("\n" + "="*50) 
        print("ОТЧЕТ ИНСПЕКЦИИ:") 
     
        print(f"Всего точек трубопровода: {len(all_pipe_points)}")  # Выводим общее количество точек
        print(f"Проверено точек: {len(self.inspected_points)}")  # Выводим количество проверенных точек
        print(f"Осталось непроверенных: {len(all_pipe_points) - len(self.inspected_points)}")  # Выводим количество непроверенных
        print(f"Пройдено расстояние: {self.crawler.get_total_distance()} точек")  # Выводим пройденное расстояние
        
        print(f"\nСТАТИСТИКА ПО ДАВЛЕНИЮ:")  
        print(f"Общее количество проблем: {leaks_count}")  
        
        if leaks_count > 0:  # Если есть проблемы
            print(f"  - Утечек (низкое давление): {low_pressure_count}")  # Выводим количество утечек
            print(f"  - Высокое давление: {high_pressure_count}")  # Выводим количество высокого давления
        else:  # Если проблем нет
            print("  Проблем с давлением не обнаружено")  # Выводим сообщение
        
        # Детальная информация об утечках
        if self.leaks_found:  # Если найдены утечки
            print(f"\nДЕТАЛЬНАЯ ИНФОРМАЦИЯ ОБ УТЕЧКАХ:") 
            for i, (point, pressure) in enumerate(self.leaks_found, 1):  # Проходим по всем утечкам
                problem_type = "УТЕЧКА" if pressure < self.pressure_sensor.calibration_data[0] else "ВЫСОКОЕ ДАВЛЕНИЕ"  # Определяем тип проблемы
                print(f"  {i}. {point}: {pressure} бар ({problem_type})")  # Выводим информацию об утечке
        
        # Общий статус проверки
        print(f"\nСТАТУС ПРОВЕРКИ:") 
        if len(self.inspected_points) == len(all_pipe_points):  # Если все точки проверены
            print("Все точки трубопровода проверены!")  
            if leaks_count == 0:  # Если утечек нет
                print("Система в отличном состоянии!") 
            else:  # Если есть утечки
                print(f"Обнаружено проблем: {leaks_count}")  # Выводим количество проблем
        else:  
            print(f"Проверено не всех точек: {len(self.inspected_points)}/{len(all_pipe_points)}")  # Выводим прогресс

    def reset(self):  # Added for test isolation
        self.inspected_points = []
        self.leaks_found = []

def print_map(pipe_map: PipeMap) -> None:
    """Напечатать карту трубопровода"""
    print("КАРТА ТРУБОПРОВОДА:") 
    print("=" * (pipe_map.width * 2)) 
    for row in pipe_map.map_data:  # Проходим по всем строкам карты
        print(" ".join(row))  
    print("=" * (pipe_map.width * 2))  
    print()  

def main():
    """Демонстрационные сценарии"""
    
    # СЦЕНАРИЙ 
    print("=== СЦЕНАРИЙ ===") 
    scenario1_data = [ 
        ['X', 'X', 'X', 'X', 'X'],  
        ['.', 'X', '.', 'X', '.'],  
        ['.', 'X', 'X', 'X', '.'],  
        ['.', 'X', '.', '.', '.'],  
        ['X', 'X', 'X', 'X', 'X'],  
    ]
    
    # Создаем компоненты системы
    pipe_map1 = PipeMap(scenario1_data)  # Создаем карту
    pressure_sensor1 = PressureSensor(leak_probability=0.4)  # Создаем датчик давления
    crawler1 = Crawler()  # Создаем механизм перемещения
    
    # Калибруем датчик
    pressure_sensor1.calibrate((50.0, 120.0))  # Калибруем датчик
    
    # Создаем контроллер
    controller1 = InspectionController(pressure_sensor1, crawler1, pipe_map1)  # Создаем контроллер
    
    print_map(pipe_map1)  
    controller1.auto_inspect()  # Запускаем автоматическую инспекцию
    controller1.generate_report()  

if __name__ == "__main__":  
    main()  