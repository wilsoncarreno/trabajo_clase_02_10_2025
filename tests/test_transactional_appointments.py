"""
Tests que demuestran el uso de pruebas transaccionales con rollback automático.
Ejercicio 1: Pruebas de BD Transaccionales
"""
import pytest
import sqlite3
from auto_service.auto_service_manager import AutoServiceManager
from auto_service.time_provider import RealTimeProvider
from auto_service.email_service import FakeEmailService
from auto_service.repositories import SQLiteAppointmentRepository, SQLiteClientRepository, SQLiteInvoiceRepository

class TestTransactionalDatabaseOperations:
    """Tests que demuestran operaciones transaccionales con rollback automático"""

    @pytest.fixture
    def real_time_provider(self):
        """Time provider real para estos tests"""
        return RealTimeProvider()

    @pytest.fixture
    def fake_email_service(self):
        """Email service fake para evitar emails reales"""
        return FakeEmailService()

    @pytest.fixture
    def sqlite_repositories(self, in_memory_db):
        """Repositorios SQLite usando la BD en memoria"""
        return {
            'appointment_repo': SQLiteAppointmentRepository(in_memory_db),
            'client_repo': SQLiteClientRepository(in_memory_db),
            'invoice_repo': SQLiteInvoiceRepository(in_memory_db)
        }

    @pytest.fixture
    def service_with_sqlite(self, real_time_provider, fake_email_service, sqlite_repositories):
        """Service manager configurado con repositorios SQLite"""
        return AutoServiceManager(
            time_provider=real_time_provider,
            email_service=fake_email_service,
            appointment_repo=sqlite_repositories['appointment_repo'],
            client_repo=sqlite_repositories['client_repo'],
            invoice_repo=sqlite_repositories['invoice_repo']
        )

    def test_appointment_creation_with_rollback_on_failure(self, in_memory_db, fake_email_service):
        """Test que verifica rollback automático cuando hay errores"""
        # Crear repositorios
        appointment_repo = SQLiteAppointmentRepository(in_memory_db)
        client_repo = SQLiteClientRepository(in_memory_db)

        time_provider = RealTimeProvider()
        service = AutoServiceManager(
            time_provider=time_provider,
            email_service=fake_email_service,
            appointment_repo=appointment_repo,
            client_repo=client_repo
        )

        # Contar registros iniciales
        cursor = in_memory_db.cursor()
        cursor.execute("SELECT COUNT(*) FROM clients")
        initial_clients = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM appointments")
        initial_appointments = cursor.fetchone()[0]

        try:
            # Intentar crear cita con cliente inexistente (debería fallar por FK)
            appointment_data = {
                'client_id': 99999,  # Cliente inexistente
                'vehicle_info': 'Test Vehicle',
                'service_type': 'Test Service'
            }

            # Esto debería lanzar una excepción por violación de FK
            with pytest.raises(sqlite3.IntegrityError):
                service.create_appointment(appointment_data)

        except sqlite3.IntegrityError:
            pass  # Error esperado

        # Verificar que no se insertó nada debido al rollback automático
        cursor.execute("SELECT COUNT(*) FROM clients")
        final_clients = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM appointments")
        final_appointments = cursor.fetchone()[0]

        assert final_clients == initial_clients
        assert final_appointments == initial_appointments

    def test_complex_transaction_appointment_plus_invoice(self, service_with_sqlite, in_memory_db):
        """Test transacción compleja: cita + factura + email"""
        # Crear cliente primero
        client_repo = SQLiteClientRepository(in_memory_db)
        client_data = {
            'name': 'Cliente Transacción',
            'email': 'transaccion@test.com',
            'phone': '555-9999'
        }
        client_id = client_repo.create(client_data)

        # Datos para cita e invoice
        appointment_data = {
            'client_id': client_id,
            'vehicle_info': 'BMW X3 2023',
            'service_type': 'Mantenimiento completo'
        }

        # Ejecutar operación compleja
        appointment_id = service_with_sqlite.create_appointment(appointment_data)
        invoice_id = service_with_sqlite.create_invoice(appointment_id, 250.00)

        # Verificar que todo se creó correctamente
        cursor = in_memory_db.cursor()

        # Verificar cliente
        cursor.execute("SELECT COUNT(*) FROM clients WHERE id = ?", (client_id,))
        assert cursor.fetchone()[0] == 1

        # Verificar cita
        cursor.execute("SELECT COUNT(*) FROM appointments WHERE id = ?", (appointment_id,))
        assert cursor.fetchone()[0] == 1

        # Verificar factura
        cursor.execute("SELECT COUNT(*) FROM invoices WHERE id = ?", (invoice_id,))
        assert cursor.fetchone()[0] == 1

        # Verificar relación entre tablas
        cursor.execute("""
            SELECT a.id, i.id, i.appointment_id
            FROM appointments a
            JOIN invoices i ON a.id = i.appointment_id
            WHERE a.id = ?
        """, (appointment_id,))

        result = cursor.fetchone()
        assert result is not None
        assert result[2] == appointment_id  # appointment_id en factura

    def test_foreign_key_constraints_validation(self, in_memory_db):
        """Test que valida funcionamiento de constraints FK"""
        cursor = in_memory_db.cursor()

        # Test 1: Intentar crear factura sin cita existente debe fallar
        with pytest.raises(sqlite3.IntegrityError):
            cursor.execute("""
                INSERT INTO invoices (appointment_id, amount, created_date, status)
                VALUES (?, ?, ?, ?)
            """, (99999, 100.00, '2024-01-01 10:00:00', 'pending'))

        # Test 2: Crear cita válida primero
        cursor.execute("""
            INSERT INTO clients (name, email, phone)
            VALUES (?, ?, ?)
        """, ('Cliente FK Test', 'fktest@test.com', '555-FK'))

        client_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO appointments (client_id, vehicle_info, service_type, appointment_date, status)
            VALUES (?, ?, ?, ?, ?)
        """, (client_id, 'Test Vehicle FK', 'Test Service FK', '2024-01-01 10:00:00', 'scheduled'))

        appointment_id = cursor.lastrowid

        # Ahora sí debería permitir crear factura
        cursor.execute("""
            INSERT INTO invoices (appointment_id, amount, created_date, status)
            VALUES (?, ?, ?, ?)
        """, (appointment_id, 150.00, '2024-01-01 10:00:00', 'pending'))

        invoice_id = cursor.lastrowid

        # Verificar que se creó correctamente
        cursor.execute("SELECT COUNT(*) FROM invoices WHERE id = ?", (invoice_id,))
        assert cursor.fetchone()[0] == 1

        # Test 3: Verificar que borrar cita afecta facturas (FK con CASCADE no está configurada)
        cursor.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))

        cursor.execute("SELECT COUNT(*) FROM invoices WHERE appointment_id = ?", (appointment_id,))
        # La factura debería seguir existiendo (sin CASCADE)
        assert cursor.fetchone()[0] == 1

    def test_transaction_isolation_between_tests(self, in_memory_db):
        """Test que verifica aislamiento entre tests"""
        cursor = in_memory_db.cursor()

        # Cada test debería empezar con estado limpio
        cursor.execute("SELECT COUNT(*) FROM clients")
        clients_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM appointments")
        appointments_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM invoices")
        invoices_count = cursor.fetchone()[0]

        # Debería haber datos de prueba del setup
        assert clients_count >= 2  # Datos del setup
        assert appointments_count == 0  # No debería haber citas del setup
        assert invoices_count == 0     # No debería haber facturas del setup

        # Agregar datos en este test
        cursor.execute("""
            INSERT INTO appointments (client_id, vehicle_info, service_type, appointment_date, status)
            VALUES (?, ?, ?, ?, ?)
        """, (1, 'Isolation Test Car', 'Isolation Test Service', '2024-01-01 10:00:00', 'scheduled'))

        # Verificar que se agregó
        cursor.execute("SELECT COUNT(*) FROM appointments")
        assert cursor.fetchone()[0] == 1

        # Los datos deberían limpiarse automáticamente para el siguiente test
        # Esto se verifica implícitamente por el fixture setup_and_teardown

    def test_concurrent_like_operations_simulation(self, in_memory_db, fake_email_service):
        """Test que simula operaciones concurrentes con transacciones"""
        # Crear múltiples servicios para simular concurrencia
        services = []
        for i in range(3):
            appointment_repo = SQLiteAppointmentRepository(in_memory_db)
            client_repo = SQLiteClientRepository(in_memory_db)
            time_provider = RealTimeProvider()

            service = AutoServiceManager(
                time_provider=time_provider,
                email_service=fake_email_service,
                appointment_repo=appointment_repo,
                client_repo=client_repo
            )
            services.append(service)

        # Crear clientes para cada servicio
        clients = []
        for i in range(3):
            client_data = {
                'name': f'Cliente Concurrente {i}',
                'email': f'concurrent{i}@test.com',
                'phone': f'555-00{i}'
            }
            client_id = services[i].client_repo.create(client_data)
            clients.append(client_id)

        # Crear citas concurrentemente
        appointment_ids = []
        for i, service in enumerate(services):
            appointment_data = {
                'client_id': clients[i],
                'vehicle_info': f'Concurrent Car {i}',
                'service_type': f'Concurrent Service {i}'
            }
            appointment_id = service.create_appointment(appointment_data)
            appointment_ids.append(appointment_id)

        # Verificar que todas las citas se crearon correctamente
        cursor = in_memory_db.cursor()
        cursor.execute("SELECT COUNT(*) FROM appointments")
        total_appointments = cursor.fetchone()[0]
        assert total_appointments == 3

        # Verificar que cada cita pertenece al cliente correcto
        for i, appointment_id in enumerate(appointment_ids):
            cursor.execute("""
                SELECT client_id FROM appointments WHERE id = ?
            """, (appointment_id,))
            result = cursor.fetchone()
            assert result[0] == clients[i]

        # Verificar que se enviaron 3 emails
        assert len(fake_email_service.get_sent_emails()) == 3