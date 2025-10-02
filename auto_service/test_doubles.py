"""
Test doubles especializados para facilitar el testing del sistema de taller mecánico.
Incluye Mock, Spy, Fake y Stub implementations.
"""
from unittest.mock import Mock, MagicMock
from typing import Dict, Any, List, Optional
from datetime import datetime
from .interfaces import TimeProvider, EmailService, AppointmentRepository, ClientRepository, InvoiceRepository

# ===== MOCK DOUBLES =====

class MockEmailService(EmailService):
    """Mock del servicio de email para testing"""

    def __init__(self):
        self.send_email_called = False
        self.send_appointment_confirmation_called = False
        self.last_to_email = None
        self.last_subject = None
        self.last_body = None
        self.last_appointment_details = None
        self.should_fail = False

    def send_email(self, to: str, subject: str, body: str) -> bool:
        """Mock que registra las llamadas"""
        self.send_email_called = True
        self.last_to_email = to
        self.last_subject = subject
        self.last_body = body

        return not self.should_fail

    def send_appointment_confirmation(self, to: str, appointment_details: Dict[str, Any]) -> bool:
        """Mock que registra llamadas específicas de confirmación"""
        self.send_appointment_confirmation_called = True
        self.last_to_email = to
        self.last_appointment_details = appointment_details

        return not self.should_fail

    def reset(self):
        """Resetea el estado del mock"""
        self.send_email_called = False
        self.send_appointment_confirmation_called = False
        self.last_to_email = None
        self.last_subject = None
        self.last_body = None
        self.last_appointment_details = None

class SpyEmailService(EmailService):
    """Spy del servicio de email que registra todas las llamadas"""

    def __init__(self):
        self.call_history = []
        self.sent_emails = []

    def send_email(self, to: str, subject: str, body: str) -> bool:
        """Spy que registra cada llamada"""
        call_info = {
            'method': 'send_email',
            'to': to,
            'subject': subject,
            'body': body,
            'timestamp': datetime.now()
        }

        self.call_history.append(call_info)
        self.sent_emails.append({
            'to': to,
            'subject': subject,
            'body': body
        })

        return True

    def send_appointment_confirmation(self, to: str, appointment_details: Dict[str, Any]) -> bool:
        """Spy que registra llamadas de confirmación"""
        call_info = {
            'method': 'send_appointment_confirmation',
            'to': to,
            'appointment_details': appointment_details,
            'timestamp': datetime.now()
        }

        self.call_history.append(call_info)
        return True

    def get_call_count(self) -> int:
        """Retorna el número total de llamadas"""
        return len(self.call_history)

    def get_calls_by_method(self, method: str) -> List[Dict[str, Any]]:
        """Retorna todas las llamadas a un método específico"""
        return [call for call in self.call_history if call['method'] == method]

    def was_method_called(self, method: str) -> bool:
        """Verifica si un método fue llamado"""
        return any(call['method'] == method for call in self.call_history)

# ===== FAKE DOUBLES =====

class FakePaymentGateway:
    """Fake de gateway de pagos para testing"""

    def __init__(self):
        self.processed_payments = []
        self.should_approve = True
        self.response_delay = 0  # Simular delay en segundos

    def process_payment(self, amount: float, card_details: Dict[str, Any]) -> Dict[str, Any]:
        """Simula procesamiento de pago"""
        import time
        if self.response_delay > 0:
            time.sleep(self.response_delay)

        payment_result = {
            'success': self.should_approve,
            'transaction_id': f'txn_{len(self.processed_payments) + 1}',
            'amount': amount,
            'timestamp': datetime.now()
        }

        self.processed_payments.append(payment_result)
        return payment_result

    def get_processed_payments(self) -> List[Dict[str, Any]]:
        """Retorna historial de pagos procesados"""
        return self.processed_payments.copy()

    def set_approval_mode(self, should_approve: bool):
        """Configura si los pagos deben ser aprobados o rechazados"""
        self.should_approve = should_approve

class FakeNotificationService:
    """Fake de servicio de notificaciones"""

    def __init__(self):
        self.notifications = []
        self.sms_sent = []
        self.push_notifications = []

    def send_sms(self, phone: str, message: str) -> bool:
        """Simula envío de SMS"""
        self.sms_sent.append({
            'phone': phone,
            'message': message,
            'timestamp': datetime.now()
        })
        return True

    def send_push_notification(self, device_token: str, title: str, body: str) -> bool:
        """Simula envío de push notification"""
        self.push_notifications.append({
            'device_token': device_token,
            'title': title,
            'body': body,
            'timestamp': datetime.now()
        })
        return True

    def get_notification_count(self) -> int:
        """Retorna número total de notificaciones"""
        return len(self.sms_sent) + len(self.push_notifications)

# ===== STUB DOUBLES =====

class StubTimeProvider(TimeProvider):
    """Stub de TimeProvider que siempre retorna la misma fecha"""

    def __init__(self, fixed_datetime: datetime = None):
        self._time = fixed_datetime or datetime(2024, 1, 15, 10, 30, 0)

    def now(self) -> datetime:
        return self._time

    def today(self) -> datetime.date:
        return self._time.date()

class StubRepository(AppointmentRepository):
    """Stub de repositorio que retorna datos predefinidos"""

    def __init__(self, appointments: List[Dict[str, Any]] = None):
        self.appointments = appointments or []
        self.create_called = False
        self.last_created_data = None

    def create(self, appointment_data: Dict[str, Any]) -> int:
        self.create_called = True
        self.last_created_data = appointment_data

        # Retornar ID simulado
        return 123

    def get_by_id(self, appointment_id: int) -> Optional[Dict[str, Any]]:
        return next((apt for apt in self.appointments if apt['id'] == appointment_id), None)

    def get_by_date(self, date: str) -> List[Dict[str, Any]]:
        return [apt for apt in self.appointments if apt.get('date', '').startswith(date)]

    def get_by_client_id(self, client_id: int) -> List[Dict[str, Any]]:
        return [apt for apt in self.appointments if apt.get('client_id') == client_id]

    def update_status(self, appointment_id: int, status: str) -> bool:
        for apt in self.appointments:
            if apt['id'] == appointment_id:
                apt['status'] = status
                return True
        return False