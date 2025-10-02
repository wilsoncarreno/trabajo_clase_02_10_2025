import sqlite3
import pytest

class TestDatabaseSetup:
    """Tests para validar el setup de la base de datos de prueba"""

    def test_in_memory_db_creation(self, in_memory_db):
        """Test que verifica la creación correcta de la BD en memoria"""
        assert in_memory_db is not None

        # Verificar que las tablas existen
        cursor = in_memory_db.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()

        table_names = [table[0] for table in tables]
        expected_tables = ['clients', 'appointments', 'invoices']

        for table in expected_tables:
            assert table in table_names, f"Tabla {table} no encontrada"

    def test_sample_data_insertion(self, in_memory_db):
        """Test que verifica la inserción de datos de prueba"""
        cursor = in_memory_db.cursor()

        # Verificar clientes insertados
        cursor.execute("SELECT COUNT(*) FROM clients")
        count = cursor.fetchone()[0]
        assert count >= 2, "Deben existir al menos 2 clientes de prueba"

        # Verificar datos específicos
        cursor.execute("SELECT name, email FROM clients WHERE email = ?", ('juan.perez@email.com',))
        client = cursor.fetchone()
        assert client is not None
        assert client[0] == 'Juan Pérez'

    def test_foreign_key_constraints(self, in_memory_db):
        """Test que verifica el funcionamiento de las foreign keys"""
        cursor = in_memory_db.cursor()

        # Intentar insertar cita con cliente inexistente debe fallar
        with pytest.raises(sqlite3.IntegrityError):
            cursor.execute('''
                INSERT INTO appointments (client_id, vehicle_info, service_type, appointment_date, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (999, 'Test Vehicle', 'Test Service', '2024-01-01 10:00:00', 'scheduled'))

    def test_transaction_rollback_on_error(self, in_memory_db):
        """Test que verifica rollback automático en errores"""
        cursor = in_memory_db.cursor()

        # Contar registros iniciales
        cursor.execute("SELECT COUNT(*) FROM clients")
        initial_count = cursor.fetchone()[0]

        try:
            # Iniciar transacción
            cursor.execute("BEGIN")

            # Insertar cliente válido
            cursor.execute("INSERT INTO clients (name, email) VALUES (?, ?)",
                         ('Test Client', 'test@example.com'))

            # Intentar operación que fallará (email duplicado)
            cursor.execute("INSERT INTO clients (name, email) VALUES (?, ?)",
                         ('Test Client 2', 'test@example.com'))  # Email duplicado

            cursor.execute("COMMIT")

        except sqlite3.IntegrityError:
            cursor.execute("ROLLBACK")
            # Verificar que no se insertó nada debido al rollback
            cursor.execute("SELECT COUNT(*) FROM clients")
            final_count = cursor.fetchone()[0]
            assert final_count == initial_count

    def test_complex_transaction_with_multiple_tables(self, in_memory_db):
        """Test de transacción compleja con múltiples tablas"""
        cursor = in_memory_db.cursor()

        try:
            # Iniciar transacción
            cursor.execute("BEGIN")

            # 1. Insertar cliente
            cursor.execute("""
                INSERT INTO clients (name, email, phone)
                VALUES (?, ?, ?)
            """, ('Cliente Transacción', 'transaccion@test.com', '555-9999'))

            client_id = cursor.lastrowid

            # 2. Insertar cita
            cursor.execute("""
                INSERT INTO appointments (client_id, vehicle_info, service_type, appointment_date, status)
                VALUES (?, ?, ?, ?, ?)
            """, (client_id, 'Honda Civic 2021', 'Mantenimiento general',
                  '2024-02-01 14:00:00', 'scheduled'))

            appointment_id = cursor.lastrowid

            # 3. Insertar factura
            cursor.execute("""
                INSERT INTO invoices (appointment_id, amount, created_date, status)
                VALUES (?, ?, ?, ?)
            """, (appointment_id, 150.00, '2024-01-15 10:00:00', 'pending'))

            # Confirmar transacción
            cursor.execute("COMMIT")

            # Verificar que todo se insertó correctamente
            cursor.execute("SELECT COUNT(*) FROM clients WHERE id = ?", (client_id,))
            assert cursor.fetchone()[0] == 1

            cursor.execute("SELECT COUNT(*) FROM appointments WHERE id = ?", (appointment_id,))
            assert cursor.fetchone()[0] == 1

            cursor.execute("SELECT COUNT(*) FROM invoices WHERE appointment_id = ?", (appointment_id,))
            assert cursor.fetchone()[0] == 1

        except Exception as e:
            cursor.execute("ROLLBACK")
            raise e