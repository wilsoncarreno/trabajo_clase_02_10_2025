"""
Implementaciones del servicio de email.
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any
from .interfaces import EmailService

class RealEmailService(EmailService):
    """Servicio de email real - implementación concreta"""

    def __init__(self, smtp_server: str = 'smtp.gmail.com', smtp_port: int = 587,
                 username: str = None, password: str = None):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password

    def send_email(self, to: str, subject: str, body: str) -> bool:
        """Envía un email básico"""
        try:
            msg = MIMEText(body)
            msg['Subject'] = subject
            msg['From'] = self.username or 'noreply@taller.com'
            msg['To'] = to

            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            if self.username and self.password:
                server.login(self.username, self.password)
            server.sendmail(msg['From'], to, msg.as_string())
            server.quit()

            return True
        except Exception:
            return False

    def send_appointment_confirmation(self, to: str, appointment_details: Dict[str, Any]) -> bool:
        """Envía confirmación de cita con formato específico"""
        subject = "Confirmación de Cita - Taller Automotriz"

        body = f"""
        ¡Su cita ha sido agendada exitosamente!

        Detalles de la cita:
        - Cliente: {appointment_details.get('client_name', 'N/A')}
        - Vehículo: {appointment_details.get('vehicle_info', 'N/A')}
        - Servicio: {appointment_details.get('service_type', 'N/A')}
        - Fecha y hora: {appointment_details.get('appointment_date', 'N/A')}
        - ID de cita: {appointment_details.get('appointment_id', 'N/A')}

        Gracias por elegir nuestro taller.
        """

        return self.send_email(to, subject, body)

class FakeEmailService(EmailService):
    """Servicio de email falso - para testing"""

    def __init__(self):
        self.sent_emails = []
        self.should_fail = False

    def send_email(self, to: str, subject: str, body: str) -> bool:
        """Simula envío de email registrando los detalles"""
        if self.should_fail:
            return False

        email_data = {
            'to': to,
            'subject': subject,
            'body': body,
            'timestamp': None  # Será establecido por el test si es necesario
        }

        self.sent_emails.append(email_data)
        return True

    def send_appointment_confirmation(self, to: str, appointment_details: Dict[str, Any]) -> bool:
        """Simula envío de confirmación registrando detalles específicos"""
        subject = "Confirmación de Cita - Taller Automotriz"

        body = f"""
        ¡Su cita ha sido agendada exitosamente!

        Detalles de la cita:
        - Cliente: {appointment_details.get('client_name', 'N/A')}
        - Vehículo: {appointment_details.get('vehicle_info', 'N/A')}
        - Servicio: {appointment_details.get('service_type', 'N/A')}
        - Fecha y hora: {appointment_details.get('appointment_date', 'N/A')}
        - ID de cita: {appointment_details.get('appointment_id', 'N/A')}

        Gracias por elegir nuestro taller.
        """

        return self.send_email(to, subject, body)

    def get_sent_emails(self):
        """Retorna todos los emails enviados para verificación en tests"""
        return self.sent_emails.copy()

    def clear_sent_emails(self):
        """Limpia el historial de emails enviados"""
        self.sent_emails.clear()

    def set_failure_mode(self, should_fail: bool):
        """Configura si el servicio debe fallar en próximos envíos"""
        self.should_fail = should_fail