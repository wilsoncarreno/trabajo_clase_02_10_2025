"""
Implementaciones concretas de las interfaces para el sistema de taller mecánico.
"""
from datetime import datetime
from .interfaces import TimeProvider

class RealTimeProvider(TimeProvider):
    """Proveedor de tiempo real - implementación concreta"""

    def now(self) -> datetime:
        """Retorna la fecha y hora actual del sistema"""
        return datetime.now()

    def today(self) -> datetime.date:
        """Retorna la fecha actual"""
        return datetime.now().date()

class FakeTimeProvider(TimeProvider):
    """Proveedor de tiempo falso - para testing"""

    def __init__(self, fixed_time: datetime = None):
        """Inicializa con un tiempo fijo o usa uno por defecto"""
        if fixed_time is None:
            fixed_time = datetime(2024, 1, 15, 10, 0, 0)  # Tiempo por defecto para tests
        self._fixed_time = fixed_time

    def now(self) -> datetime:
        """Retorna el tiempo fijo configurado"""
        return self._fixed_time

    def today(self) -> datetime.date:
        """Retorna la fecha del tiempo fijo"""
        return self._fixed_time.date()

    def set_time(self, new_time: datetime):
        """Permite cambiar el tiempo durante el test"""
        self._fixed_time = new_time

    def advance_time(self, hours: int = 0, minutes: int = 0, seconds: int = 0):
        """Avanza el tiempo relativo al tiempo actual"""
        from datetime import timedelta
        self._fixed_time += timedelta(hours=hours, minutes=minutes, seconds=seconds)