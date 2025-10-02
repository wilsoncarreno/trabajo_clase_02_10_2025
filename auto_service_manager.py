import sqlite3
import smtplib
from datetime import datetime
from email.mime.text import MIMEText

class AutoServiceManager:
    """Código legacy problemático - imposible de testear"""

    def create_appointment(self, data):
        """Crea una cita con múltiples problemas de testeabilidad"""
        # ❌ Problema 1: Fecha hardcodeada - no controlable en tests
        now = datetime.now()

        # ❌ Problema 2: Email directo - no mockeable
        self.send_email(data['email'], data['appointment_details'])

        # ❌ Problema 3: BD directa - acoplamiento fuerte
        conn = sqlite3.connect('auto.db')

        try:
            cursor = conn.cursor()

            # ❌ Problema 4: SQL directo sin abstracción
            cursor.execute('''
                INSERT INTO appointments (client_id, vehicle_info, service_type, appointment_date, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                data['client_id'],
                data['vehicle_info'],
                data['service_type'],
                now,
                'scheduled'
            ))

            appointment_id = cursor.lastrowid

            # ❌ Problema 5: Transacción manual - difícil de testear
            conn.commit()

            return appointment_id

        except sqlite3.Error as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def send_email(self, to_email, details):
        """Envía email directamente - no testeable"""
        msg = MIMEText(f"Su cita ha sido agendada: {details}")
        msg['Subject'] = "Cita de Taller Automotriz"
        msg['From'] = "noreply@taller.com"
        msg['To'] = to_email

        # ❌ Conexión directa SMTP - no mockeable
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login('user@gmail.com', 'password')
        server.sendmail('noreply@taller.com', to_email, msg.as_string())
        server.quit()

    def get_appointments_by_date(self, date):
        """Obtiene citas por fecha - más código no testeable"""
        conn = sqlite3.connect('auto.db')
        try:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM appointments WHERE DATE(appointment_date) = DATE(?)', (date,))
            return cursor.fetchall()
        finally:
            conn.close()

    def create_invoice(self, appointment_id, amount):
        """Crea factura - más problemas de testeabilidad"""
        now = datetime.now()  # ❌ Fecha hardcodeada

        conn = sqlite3.connect('auto.db')
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO invoices (appointment_id, amount, created_date, status)
                VALUES (?, ?, ?, ?)
            ''', (appointment_id, amount, now, 'pending'))

            invoice_id = cursor.lastrowid
            conn.commit()
            return invoice_id
        finally:
            conn.close()