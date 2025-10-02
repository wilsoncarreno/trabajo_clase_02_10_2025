import sqlite3
import pytest
import os
from typing import Generator

@pytest.fixture(scope="session")
def database_schema():
    """Carga el esquema de la base de datos"""
    schema_path = os.path.join(os.path.dirname(__file__), '..', 'schema.sql')
    with open(schema_path, 'r') as f:
        return f.read()

@pytest.fixture
def in_memory_db(database_schema) -> Generator[sqlite3.Connection, None, None]:
    """Crea una base de datos SQLite en memoria para testing"""
    # Crear conexión en memoria
    conn = sqlite3.connect(':memory:', check_same_thread=False)

    # Ejecutar esquema
    conn.executescript(database_schema)
    conn.commit()

    yield conn

    # Cleanup automático cuando termina el test
    conn.close()

@pytest.fixture
def db_cursor(in_memory_db) -> Generator[sqlite3.Cursor, None, None]:
    """Proporciona un cursor para la base de datos de prueba"""
    cursor = in_memory_db.cursor()
    yield cursor
    # El cursor se cierra automáticamente con la conexión

@pytest.fixture
def sample_client_data():
    """Datos de prueba para clientes"""
    return {
        'name': 'Cliente Test',
        'email': 'test@example.com',
        'phone': '555-TEST'
    }

@pytest.fixture
def sample_appointment_data():
    """Datos de prueba para citas"""
    return {
        'client_id': 1,
        'vehicle_info': 'Toyota Camry 2020',
        'service_type': 'Cambio de aceite',
        'appointment_date': '2024-01-15 10:00:00'
    }

@pytest.fixture(autouse=True)
def setup_and_teardown(in_memory_db):
    """Setup y teardown automático para cada test"""
    # Crear tablas frescas para cada test
    in_memory_db.executescript("""
        DELETE FROM invoices;
        DELETE FROM appointments;
        DELETE FROM clients;

        -- Reset sequences
        DELETE FROM sqlite_sequence WHERE name IN ('clients', 'appointments', 'invoices');
    """)

    # Insertar datos base
    in_memory_db.execute("""
        INSERT INTO clients (name, email, phone) VALUES
        ('Juan Pérez', 'juan.perez@email.com', '555-0001'),
        ('María González', 'maria.gonzalez@email.com', '555-0002')
    """)
    in_memory_db.commit()

    yield

    # Teardown automático - la conexión se cierra en in_memory_db fixture