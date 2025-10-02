"""
Implementaciones de repositorios para acceso a base de datos.
"""
import sqlite3
from typing import List, Optional, Dict, Any
from datetime import datetime
from .interfaces import AppointmentRepository, ClientRepository, InvoiceRepository

class SQLiteAppointmentRepository(AppointmentRepository):
    """Repositorio de citas usando SQLite"""

    def __init__(self, connection: sqlite3.Connection):
        self.connection = connection

    def create(self, appointment_data: Dict[str, Any]) -> int:
        """Crea una nueva cita"""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO appointments (client_id, vehicle_info, service_type, appointment_date, status)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            appointment_data['client_id'],
            appointment_data['vehicle_info'],
            appointment_data['service_type'],
            appointment_data['appointment_date'],
            appointment_data.get('status', 'scheduled')
        ))

        self.connection.commit()
        return cursor.lastrowid

    def get_by_id(self, appointment_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene una cita por ID"""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT a.*, c.name as client_name, c.email as client_email
            FROM appointments a
            JOIN clients c ON a.client_id = c.id
            WHERE a.id = ?
        ''', (appointment_id,))

        row = cursor.fetchone()
        if row:
            return dict(row)
        return None

    def get_by_date(self, date: str) -> List[Dict[str, Any]]:
        """Obtiene todas las citas para una fecha específica"""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT a.*, c.name as client_name, c.email as client_email
            FROM appointments a
            JOIN clients c ON a.client_id = c.id
            WHERE DATE(a.appointment_date) = DATE(?)
            ORDER BY a.appointment_date
        ''', (date,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def get_by_client_id(self, client_id: int) -> List[Dict[str, Any]]:
        """Obtiene todas las citas de un cliente"""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT a.*, c.name as client_name, c.email as client_email
            FROM appointments a
            JOIN clients c ON a.client_id = c.id
            WHERE a.client_id = ?
            ORDER BY a.appointment_date DESC
        ''', (client_id,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def update_status(self, appointment_id: int, status: str) -> bool:
        """Actualiza el estado de una cita"""
        cursor = self.connection.cursor()
        cursor.execute('UPDATE appointments SET status = ? WHERE id = ?', (status, appointment_id))

        if cursor.rowcount > 0:
            self.connection.commit()
            return True
        return False

class InMemoryAppointmentRepository(AppointmentRepository):
    """Repositorio de citas en memoria - para testing"""

    def __init__(self):
        self.appointments = {}
        self.next_id = 1

    def create(self, appointment_data: Dict[str, Any]) -> int:
        """Crea una nueva cita en memoria"""
        appointment_id = self.next_id
        appointment = {
            'id': appointment_id,
            'client_id': appointment_data['client_id'],
            'vehicle_info': appointment_data['vehicle_info'],
            'service_type': appointment_data['service_type'],
            'appointment_date': appointment_data['appointment_date'],
            'status': appointment_data.get('status', 'scheduled'),
            'created_at': datetime.now()
        }

        self.appointments[appointment_id] = appointment
        self.next_id += 1
        return appointment_id

    def get_by_id(self, appointment_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene una cita por ID"""
        return self.appointments.get(appointment_id)

    def get_by_date(self, date: str) -> List[Dict[str, Any]]:
        """Obtiene todas las citas para una fecha específica"""
        return [
            apt for apt in self.appointments.values()
            if apt['appointment_date'].startswith(date)
        ]

    def get_by_client_id(self, client_id: int) -> List[Dict[str, Any]]:
        """Obtiene todas las citas de un cliente"""
        return [
            apt for apt in self.appointments.values()
            if apt['client_id'] == client_id
        ]

    def update_status(self, appointment_id: int, status: str) -> bool:
        """Actualiza el estado de una cita"""
        if appointment_id in self.appointments:
            self.appointments[appointment_id]['status'] = status
            return True
        return False

class SQLiteClientRepository(ClientRepository):
    """Repositorio de clientes usando SQLite"""

    def __init__(self, connection: sqlite3.Connection):
        self.connection = connection

    def create(self, client_data: Dict[str, Any]) -> int:
        """Crea un nuevo cliente"""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO clients (name, email, phone)
            VALUES (?, ?, ?)
        ''', (
            client_data['name'],
            client_data['email'],
            client_data.get('phone')
        ))

        self.connection.commit()
        return cursor.lastrowid

    def get_by_id(self, client_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene un cliente por ID"""
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM clients WHERE id = ?', (client_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Obtiene un cliente por email"""
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM clients WHERE email = ?', (email,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update(self, client_id: int, client_data: Dict[str, Any]) -> bool:
        """Actualiza datos de un cliente"""
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE clients SET name = ?, email = ?, phone = ?
            WHERE id = ?
        ''', (
            client_data['name'],
            client_data['email'],
            client_data.get('phone'),
            client_id
        ))

        if cursor.rowcount > 0:
            self.connection.commit()
            return True
        return False

class SQLiteInvoiceRepository(InvoiceRepository):
    """Repositorio de facturas usando SQLite"""

    def __init__(self, connection: sqlite3.Connection):
        self.connection = connection

    def create(self, invoice_data: Dict[str, Any]) -> int:
        """Crea una nueva factura"""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO invoices (appointment_id, amount, created_date, status)
            VALUES (?, ?, ?, ?)
        ''', (
            invoice_data['appointment_id'],
            invoice_data['amount'],
            invoice_data['created_date'],
            invoice_data.get('status', 'pending')
        ))

        self.connection.commit()
        return cursor.lastrowid

    def get_by_id(self, invoice_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene una factura por ID"""
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM invoices WHERE id = ?', (invoice_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_by_appointment_id(self, appointment_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene una factura por ID de cita"""
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM invoices WHERE appointment_id = ?', (appointment_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update_status(self, invoice_id: int, status: str) -> bool:
        """Actualiza el estado de una factura"""
        cursor = self.connection.cursor()
        cursor.execute('UPDATE invoices SET status = ? WHERE id = ?', (status, invoice_id))

        if cursor.rowcount > 0:
            self.connection.commit()
            return True
        return False