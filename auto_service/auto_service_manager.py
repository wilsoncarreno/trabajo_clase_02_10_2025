"""
AutoServiceManager refactorizado con arquitectura limpia y testeable.
"""
from typing import Dict, Any
from .interfaces import TimeProvider, EmailService, AppointmentRepository, ClientRepository, InvoiceRepository

class AutoServiceManager:
    """Sistema de taller mecánico refactorizado con arquitectura limpia"""

    def __init__(self, time_provider: TimeProvider,
                 email_service: EmailService,
                 appointment_repo: AppointmentRepository,
                 client_repo: ClientRepository = None,
                 invoice_repo: InvoiceRepository = None):
        """Inicializa con dependencias inyectadas"""
        self.time = time_provider
        self.email = email_service
        self.appointment_repo = appointment_repo
        self.client_repo = client_repo
        self.invoice_repo = invoice_repo

    def create_appointment(self, appointment_data: Dict[str, Any]) -> int:
        """
        Crea una nueva cita con arquitectura limpia

        Args:
            appointment_data: Diccionario con datos de la cita

        Returns:
            ID de la cita creada
        """
        # Usar tiempo controlable en lugar de datetime.now()
        current_time = self.time.now()

        # Crear la cita en el repositorio
        appointment_data['appointment_date'] = current_time
        appointment_data['status'] = 'scheduled'

        appointment_id = self.appointment_repo.create(appointment_data)

        # Obtener detalles del cliente para el email
        if self.client_repo:
            client = self.client_repo.get_by_id(appointment_data['client_id'])
            if client:
                # Preparar detalles para el email
                email_details = {
                    'client_name': client['name'],
                    'vehicle_info': appointment_data['vehicle_info'],
                    'service_type': appointment_data['service_type'],
                    'appointment_date': current_time.strftime('%Y-%m-%d %H:%M:%S'),
                    'appointment_id': appointment_id
                }

                # Enviar email usando servicio inyectado
                self.email.send_appointment_confirmation(client['email'], email_details)

        return appointment_id

    def get_appointments_by_date(self, date: str) -> list:
        """Obtiene citas por fecha usando repositorio"""
        return self.appointment_repo.get_by_date(date)

    def create_invoice(self, appointment_id: int, amount: float) -> int:
        """Crea factura para una cita"""
        current_time = self.time.now()

        invoice_data = {
            'appointment_id': appointment_id,
            'amount': amount,
            'created_date': current_time,
            'status': 'pending'
        }

        return self.invoice_repo.create(invoice_data)

    def complete_appointment_service(self, appointment_id: int, amount: float) -> bool:
        """
        Completa el servicio de una cita creando la factura correspondiente

        Args:
            appointment_id: ID de la cita
            amount: Monto a facturar

        Returns:
            True si la operación fue exitosa
        """
        try:
            # Crear factura
            invoice_id = self.create_invoice(appointment_id, amount)

            # Actualizar estado de la cita
            appointment_updated = self.appointment_repo.update_status(appointment_id, 'completed')

            # Actualizar estado de la factura
            invoice_updated = self.invoice_repo.update_status(invoice_id, 'issued')

            return appointment_updated and invoice_updated

        except Exception:
            return False

    def get_appointment_details(self, appointment_id: int) -> Dict[str, Any]:
        """Obtiene detalles completos de una cita"""
        appointment = self.appointment_repo.get_by_id(appointment_id)

        if not appointment:
            return {}

        # Agregar detalles adicionales si están disponibles los repositorios
        if self.invoice_repo:
            invoice = self.invoice_repo.get_by_appointment_id(appointment_id)
            if invoice:
                appointment['invoice'] = invoice

        return appointment