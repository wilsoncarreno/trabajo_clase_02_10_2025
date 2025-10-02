"""
Comparación entre código legacy y código refactorizado.
Ejercicio 2: Refactoring para Testeabilidad - Identificar problemas y aplicar mejoras.
"""
import pytest
import sqlite3
from unittest.mock import Mock, patch
from datetime import datetime

# Importar código legacy para comparación
from auto_service_manager import AutoServiceManager as LegacyAutoServiceManager

# Importar código refactorizado
from auto_service.auto_service_manager import AutoServiceManager as RefactoredAutoServiceManager
from auto_service.time_provider import FakeTimeProvider, RealTimeProvider
from auto_service.email_service import FakeEmailService, RealEmailService
from auto_service.repositories import InMemoryAppointmentRepository, SQLiteAppointmentRepository, SQLiteClientRepository
from auto_service.test_doubles import MockEmailService, SpyEmailService

class TestLegacyVsRefactoredComparison:
    """Tests que comparan código legacy vs código refactorizado"""

    def test_legacy_code_problems_identification(self, in_memory_db):
        """Identificar los 5 problemas principales del código legacy"""

        # Problema 1: Fecha hardcodeada - no controlable
        print("❌ Problema 1: Fecha hardcodeada con datetime.now()")
        print("   - No se puede controlar el tiempo en tests")
        print("   - Tests dependen de tiempo real del sistema")
        print("   - Imposible testear lógica temporal")

        # Problema 2: Email directo - no mockeable
        print("\n❌ Problema 2: Email directo con smtplib")
        print("   - Llamadas reales a servidor SMTP en tests")
        print("   - No se puede verificar qué emails se envían")
        print("   - Tests requieren configuración de servidor real")

        # Problema 3: BD directa - acoplamiento fuerte
        print("\n❌ Problema 3: Conexión directa a BD")
        print("   - Código depende de BD específica (SQLite)")
        print("   - No se puede usar BD en memoria fácilmente")
        print("   - Tests requieren setup de BD real")

        # Problema 4: SQL directo sin abstracción
        print("\n❌ Problema 4: SQL embebido en código")
        print("   - Lógica de negocio mezclada con queries")
        print("   - Difícil de testear sin BD real")
        print("   - Cambios en esquema requieren cambios en código")

        # Problema 5: Transacción manual - difícil de testear
        print("\n❌ Problema 5: Manejo manual de transacciones")
        print("   - Programador debe recordar hacer commit/rollback")
        print("   - Fácil introducir bugs en manejo de errores")
        print("   - Tests deben verificar estado de transacciones")

    def test_refactored_code_solutions_demonstration(self, in_memory_db):
        """Demostrar soluciones aplicadas en código refactorizado"""

        print("\n✅ Solución 1: TimeProvider inyectable")
        fake_time = FakeTimeProvider(datetime(2024, 1, 15, 10, 0, 0))
        print(f"   - Tiempo controlable: {fake_time.now()}")
        print("   - Se puede cambiar tiempo durante test")
        print("   - No depende de tiempo del sistema")

        print("\n✅ Solución 2: EmailService mockeable")
        fake_email = FakeEmailService()
        mock_email = MockEmailService()
        spy_email = SpyEmailService()

        print("   - FakeEmailService registra emails enviados")
        print("   - MockEmailService verifica llamadas específicas")
        print("   - SpyEmailService rastrea historial completo")

        print("\n✅ Solución 3: Repositorios abstractos")
        in_memory_repo = InMemoryAppointmentRepository()
        sqlite_repo = SQLiteAppointmentRepository(in_memory_db)

        print("   - InMemoryRepository para tests rápidos")
        print("   - SQLiteRepository para integración real")
        print("   - Fácil cambiar entre implementaciones")

        print("\n✅ Solución 4: Inyección de dependencias")
        service = RefactoredAutoServiceManager(
            time_provider=fake_time,
            email_service=fake_email,
            appointment_repo=in_memory_repo
        )
        print("   - Todas las dependencias se inyectan")
        print("   - Fácil configurar diferentes implementaciones")
        print("   - Código altamente testeable")

        print("\n✅ Solución 5: Transacciones implícitas")
        print("   - Cada operación es atómica")
        print("   - No hay manejo manual de transacciones")
        print("   - Rollback automático en errores")

    def test_cyclomatic_complexity_comparison(self):
        """Comparar complejidad ciclomática antes/después"""

        print("\n📊 Análisis de Complejidad Ciclomática:")

        print("\nCódigo Legacy:")
        print("   - create_appointment(): múltiples caminos")
        print("     * Conexión BD directa")
        print("     * Manejo manual de errores")
        print("     * Transacciones manuales")
        print("     * Llamada directa a email")
        print("   - Complejidad: ALTA (múltiples responsabilidades)")

        print("\nCódigo Refactorizado:")
        print("   - create_appointment(): responsabilidad única")
        print("     * Delega tiempo a TimeProvider")
        print("     * Delega email a EmailService")
        print("     * Delega persistencia a Repository")
        print("   - Complejidad: BAJA (separación de responsabilidades)")

    def test_testability_improvements_demonstration(self):
        """Demostrar mejoras en testeabilidad"""

        print("\n🧪 Mejoras en Testeabilidad:")

        # Test doubles fáciles de crear
        time_provider = FakeTimeProvider(datetime(2024, 1, 15, 10, 0, 0))
        email_service = FakeEmailService()
        appointment_repo = InMemoryAppointmentRepository()

        # Configuración simple del servicio
        service = RefactoredAutoServiceManager(
            time_provider=time_provider,
            email_service=email_service,
            appointment_repo=appointment_repo
        )

        print("✅ Configuración de test: 3 líneas de código")
        print("✅ Tiempo controlado: fecha exacta en test")
        print("✅ Email mockeable: no llamadas reales")
        print("✅ BD en memoria: tests rápidos")
        print("✅ Estado verificable: assertions precisos")

        # Ejecutar operación
        appointment_data = {
            'client_id': 1,
            'vehicle_info': 'Test Vehicle',
            'service_type': 'Test Service'
        }

        appointment_id = service.create_appointment(appointment_data)

        # Verificaciones precisas
        appointment = appointment_repo.get_by_id(appointment_id)
        assert appointment['appointment_date'] == datetime(2024, 1, 15, 10, 0, 0)

        sent_emails = email_service.get_sent_emails()
        assert len(sent_emails) == 1
        assert 'Test Vehicle' in sent_emails[0]['body']

        print("✅ Verificaciones precisas posibles")
        print("✅ Tests determinísticos y repetibles")

    def test_dependency_injection_benefits(self):
        """Demostrar beneficios de inyección de dependencias"""

        print("\n💉 Beneficios de Inyección de Dependencias:")

        # Test con diferentes configuraciones
        configs = [
            {
                'name': 'Test rápido (InMemory + Fake)',
                'time': FakeTimeProvider(),
                'email': FakeEmailService(),
                'repo': InMemoryAppointmentRepository()
            },
            {
                'name': 'Test integración (SQLite + Spy)',
                'time': RealTimeProvider(),
                'email': SpyEmailService(),
                'repo': SQLiteAppointmentRepository(sqlite3.connect(':memory:'))
            }
        ]

        for config in configs:
            print(f"\n🔧 Configuración: {config['name']}")

            service = RefactoredAutoServiceManager(
                time_provider=config['time'],
                email_service=config['email'],
                appointment_repo=config['repo']
            )

            # Mismo código funciona con diferentes implementaciones
            appointment_data = {
                'client_id': 1,
                'vehicle_info': f"Vehicle for {config['name']}",
                'service_type': f"Service for {config['name']}"
            }

            appointment_id = service.create_appointment(appointment_data)
            print(f"   - Cita creada: {appointment_id}")
            print(f"   - Tiempo usado: {service.time.now()}")
            print(f"   - Tipo de email: {type(service.email).__name__}")

    def test_error_handling_improvements(self):
        """Demostrar mejoras en manejo de errores"""

        print("\n🚨 Mejoras en Manejo de Erros:")

        # Código legacy: errores se manejan manualmente
        print("Código Legacy:")
        print("   - try/catch manual en cada método")
        print("   - rollback manual necesario")
        print("   - conexión debe cerrarse manualmente")
        print("   - fácil olvidar manejo de errores")

        # Código refactorizado: errores se manejan en repositorios
        print("\nCódigo Refactorizado:")
        print("   - errores se propagan naturalmente")
        print("   - rollback automático en BD")
        print("   - recursos se manejan automáticamente")
        print("   - separación clara de responsabilidades")

        # Demostrar manejo de errores
        fake_email = FakeEmailService()
        fake_email.set_failure_mode(True)  # Forzar fallo en email

        time_provider = FakeTimeProvider()
        appointment_repo = InMemoryAppointmentRepository()

        service = RefactoredAutoServiceManager(
            time_provider=time_provider,
            email_service=fake_email,
            appointment_repo=appointment_repo
        )

        # Crear cita - debería funcionar aunque email falle
        appointment_data = {
            'client_id': 1,
            'vehicle_info': 'Error Handling Test',
            'service_type': 'Error Handling Service'
        }

        appointment_id = service.create_appointment(appointment_data)

        # La cita se crea correctamente
        assert appointment_id == 1
        appointment = appointment_repo.get_by_id(appointment_id)
        assert appointment is not None

        # Pero el email no se envió
        assert len(fake_email.get_sent_emails()) == 0

        print("✅ Cita creada correctamente aunque email falló")
        print("✅ Sistema resiliente a fallos parciales")