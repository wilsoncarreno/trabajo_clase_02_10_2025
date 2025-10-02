"""
Interfaces abstractas para el sistema de taller mecánico.
Estas interfaces permiten la inyección de dependencias y facilitan el testing.
"""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from datetime import datetime

class TimeProvider(ABC):
    """Interfaz para proveedor de tiempo - permite controlar el tiempo en tests"""

    @abstractmethod
    def now(self) -> datetime:
        """Retorna la fecha y hora actual"""
        pass

    @abstractmethod
    def today(self) -> datetime.date:
        """Retorna la fecha actual"""
        pass

class EmailService(ABC):
    """Interfaz para servicio de email - permite mockear envío de emails"""

    @abstractmethod
    def send_email(self, to: str, subject: str, body: str) -> bool:
        """Envía un email y retorna True si fue exitoso"""
        pass

    @abstractmethod
    def send_appointment_confirmation(self, to: str, appointment_details: Dict[str, Any]) -> bool:
        """Envía confirmación de cita con formato específico"""
        pass

class AppointmentRepository(ABC):
    """Interfaz para repositorio de citas - abstrae el acceso a BD"""

    @abstractmethod
    def create(self, appointment_data: Dict[str, Any]) -> int:
        """Crea una nueva cita y retorna su ID"""
        pass

    @abstractmethod
    def get_by_id(self, appointment_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene una cita por ID"""
        pass

    @abstractmethod
    def get_by_date(self, date: str) -> List[Dict[str, Any]]:
        """Obtiene todas las citas para una fecha específica"""
        pass

    @abstractmethod
    def get_by_client_id(self, client_id: int) -> List[Dict[str, Any]]:
        """Obtiene todas las citas de un cliente"""
        pass

    @abstractmethod
    def update_status(self, appointment_id: int, status: str) -> bool:
        """Actualiza el estado de una cita"""
        pass

class ClientRepository(ABC):
    """Interfaz para repositorio de clientes"""

    @abstractmethod
    def create(self, client_data: Dict[str, Any]) -> int:
        """Crea un nuevo cliente y retorna su ID"""
        pass

    @abstractmethod
    def get_by_id(self, client_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene un cliente por ID"""
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Obtiene un cliente por email"""
        pass

    @abstractmethod
    def update(self, client_id: int, client_data: Dict[str, Any]) -> bool:
        """Actualiza datos de un cliente"""
        pass

class InvoiceRepository(ABC):
    """Interfaz para repositorio de facturas"""

    @abstractmethod
    def create(self, invoice_data: Dict[str, Any]) -> int:
        """Crea una nueva factura y retorna su ID"""
        pass

    @abstractmethod
    def get_by_id(self, invoice_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene una factura por ID"""
        pass

    @abstractmethod
    def get_by_appointment_id(self, appointment_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene una factura por ID de cita"""
        pass

    @abstractmethod
    def update_status(self, invoice_id: int, status: str) -> bool:
        """Actualiza el estado de una factura"""
        pass