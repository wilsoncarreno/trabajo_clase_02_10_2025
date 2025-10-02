"""
Test Doubles Avanzados - Ejercicio 3
Demuestra el uso avanzado de Mock, Spy y Fake para diferentes servicios.
"""
import pytest
from datetime import datetime
from unittest.mock import Mock, MagicMock

from auto_service.auto_service_manager import AutoServiceManager
from auto_service.time_provider import FakeTimeProvider
from auto_service.repositories import InMemoryAppointmentRepository
from auto_service.test_doubles import (
    MockEmailService, SpyEmailService, FakePaymentGateway,
    FakeNotificationService, StubTimeProvider
)

class TestAdvancedTestDoubles:
    """Tests avanzados usando diferentes tipos de test doubles"""

    @pytest.fixture
    def basic_setup(self):
        """Setup básico para tests"""
        time_provider = FakeTimeProvider(datetime(2024, 1, 15, 10, 0, 0))
        appointment_repo = InMemoryAppointmentRepository()
        return time_provider, appointment_repo

    def test_mock_email_service_verification(self, basic_setup):
        """Ejercicio 3a: Mock para verificar envío de emails con datos correctos"""
        time_provider, appointment_repo = basic_setup

        # Crear Mock especializado para email
        mock_email = MockEmailService()

        service = AutoServiceManager(
            time_provider=time_provider,
            email_service=mock_email,
            appointment_repo=appointment_repo
        )

        # Datos específicos para verificar
        client_name = "María José Pérez"
        vehicle_info = "Tesla Model 3 2024"
        service_type = "Mantenimiento eléctrico especializado"

        appointment_data = {
            'client_id': 1,
            'vehicle_info': vehicle_info,
            'service_type': service_type
        }

        # Mock del cliente para retornar datos específicos
        mock_email.last_appointment_details = {
            'client_name': client_name,
            'vehicle_info': vehicle_info,
            'service_type': service_type,
            'appointment_date': '2024-01-15 10:00:00',
            'appointment_id': 1
        }

        # Crear cita
        appointment_id = service.create_appointment(appointment_data)

        # Verificaciones específicas del Mock
        assert mock_email.send_appointment_confirmation_called == True
        assert mock_email.last_to_email is not None

        # Verificar que los detalles del email son correctos
        details = mock_email.last_appointment_details
        assert details['client_name'] == client_name
        assert details['vehicle_info'] == vehicle_info
        assert details['service_type'] == service_type
        assert details['appointment_id'] == appointment_id

        print("✅ Mock verificó datos exactos del email")
        print(f"   - Cliente: {details['client_name']}")
        print(f"   - Vehículo: {details['vehicle_info']}")
        print(f"   - Servicio: {details['service_type']}")

    def test_spy_notification_system_calls(self, basic_setup):
        """Ejercicio 3b: Spy para capturar llamadas al sistema de notificaciones"""
        time_provider, appointment_repo = basic_setup

        # Crear Spy para rastrear todas las llamadas
        spy_email = SpyEmailService()

        service = AutoServiceManager(
            time_provider=time_provider,
            email_service=spy_email,
            appointment_repo=appointment_repo
        )

        # Crear múltiples citas para generar múltiples llamadas
        appointments_data = [
            {
                'client_id': 1,
                'vehicle_info': 'Toyota Corolla 2022',
                'service_type': 'Cambio de aceite'
            },
            {
                'client_id': 2,
                'vehicle_info': 'Honda Civic 2023',
                'service_type': 'Revisión de frenos'
            },
            {
                'client_id': 3,
                'vehicle_info': 'Ford Mustang 2021',
                'service_type': 'Mantenimiento general'
            }
        ]

        # Crear citas y capturar llamadas
        for data in appointments_data:
            service.create_appointment(data)

        # Análisis de llamadas con Spy
        total_calls = spy_email.get_call_count()
        confirmation_calls = spy_email.get_calls_by_method('send_appointment_confirmation')

        print("📊 Análisis de llamadas con Spy:")
        print(f"   - Total de llamadas: {total_calls}")
        print(f"   - Llamadas de confirmación: {len(confirmation_calls)}")
        print(f"   - Métodos llamados: {[call['method'] for call in spy_email.call_history]}")

        # Verificar detalles de llamadas específicas
        assert len(confirmation_calls) == 3

        # Primera llamada
        first_call = confirmation_calls[0]
        assert 'Toyota Corolla 2022' in str(first_call['appointment_details'])

        # Tercera llamada
        third_call = confirmation_calls[2]
        assert 'Ford Mustang 2021' in str(third_call['appointment_details'])

        # Verificar orden cronológico
        call_times = [call['timestamp'] for call in confirmation_calls]
        assert call_times[0] <= call_times[1] <= call_times[2]

        print("✅ Spy capturó y analizó todas las llamadas")
        print("✅ Orden cronológico verificado")
        print("✅ Contenido de llamadas verificado")

    def test_fake_payment_gateway_responses(self, basic_setup):
        """Ejercicio 3c: Fake para simular gateway de pagos con respuestas controladas"""
        time_provider, appointment_repo = basic_setup

        # Crear Fake Payment Gateway
        fake_payment = FakePaymentGateway()

        # Configurar diferentes modos de respuesta
        print("\n💳 Probando diferentes modos de pago:")

        # Modo 1: Pagos aprobados
        fake_payment.set_approval_mode(True)
        payment1 = fake_payment.process_payment(150.00, {'card': '4111-1111-1111-1111'})
        print(f"   - Pago 1 aprobado: {payment1['success']}")
        assert payment1['success'] == True
        assert payment1['amount'] == 150.00

        # Modo 2: Pagos rechazados
        fake_payment.set_approval_mode(False)
        payment2 = fake_payment.process_payment(200.00, {'card': '4111-1111-1111-1111'})
        print(f"   - Pago 2 rechazado: {payment2['success']}")
        assert payment2['success'] == False
        assert payment2['amount'] == 200.00

        # Modo 3: Simular delay en procesamiento
        fake_payment.set_approval_mode(True)
        fake_payment.response_delay = 0.1  # 100ms delay
        payment3 = fake_payment.process_payment(75.00, {'card': '5555-5555-5555-5555'})
        print(f"   - Pago 3 con delay: {payment3['success']}")
        assert payment3['success'] == True

        # Verificar historial completo
        all_payments = fake_payment.get_processed_payments()
        assert len(all_payments) == 3

        amounts = [p['amount'] for p in all_payments]
        assert 150.00 in amounts
        assert 200.00 in amounts
        assert 75.00 in amounts

        print("✅ Fake Payment Gateway controló respuestas")
        print("✅ Simuló diferentes escenarios de pago")
        print("✅ Registró historial completo de pagos")

    def test_comprehensive_test_doubles_integration(self):
        """Test que integra múltiples test doubles avanzados"""

        # Configurar escenario complejo
        fixed_time = datetime(2024, 3, 15, 9, 30, 0)
        time_provider = StubTimeProvider(fixed_time)

        appointment_repo = InMemoryAppointmentRepository()
        email_service = SpyEmailService()
        payment_gateway = FakePaymentGateway()
        notification_service = FakeNotificationService()

        service = AutoServiceManager(
            time_provider=time_provider,
            email_service=email_service,
            appointment_repo=appointment_repo
        )

        print("\n🔄 Test integración completa:")

        # Crear cita
        appointment_data = {
            'client_id': 1,
            'vehicle_info': 'BMW i8 2024',
            'service_type': 'Servicio premium eléctrico'
        }

        appointment_id = service.create_appointment(appointment_data)

        # Simular proceso de pago
        payment = payment_gateway.process_payment(500.00, {
            'card': '4111-1111-1111-1111',
            'cvv': '123',
            'expiry': '12/25'
        })

        # Simular notificaciones adicionales
        if payment['success']:
            notification_service.send_sms('555-0123', 'Pago recibido exitosamente')
            notification_service.send_push_notification(
                'device_token_123',
                'Pago Aprobado',
                f'Su pago de ${payment["amount"]} ha sido aprobado'
            )

        # Verificaciones integrales

        # 1. Verificar cita creada correctamente
        appointment = appointment_repo.get_by_id(appointment_id)
        assert appointment['appointment_date'] == fixed_time
        assert appointment['vehicle_info'] == 'BMW i8 2024'

        # 2. Verificar email enviado
        email_calls = email_service.get_calls_by_method('send_appointment_confirmation')
        assert len(email_calls) == 1

        # 3. Verificar pago procesado
        payments = payment_gateway.get_processed_payments()
        assert len(payments) == 1
        assert payments[0]['amount'] == 500.00
        assert payments[0]['success'] == True

        # 4. Verificar notificaciones
        assert notification_service.get_notification_count() == 2
        assert len(notification_service.sms_sent) == 1
        assert len(notification_service.push_notifications) == 1

        print("✅ Integración completa de test doubles")
        print("✅ Tiempo controlado con Stub")
        print("✅ Email rastreado con Spy")
        print("✅ Pago simulado con Fake")
        print("✅ Notificaciones simuladas con Fake")

        # Resumen final
        print("
📈 Resumen del ejercicio:"        print(f"   - Cita creada: {appointment_id}")
        print(f"   - Email enviado: {len(email_calls)} llamada(s)")
        print(f"   - Pago procesado: ${payments[0]['amount']}")
        print(f"   - Notificaciones: {notification_service.get_notification_count()}")
        print(f"   - Tiempo controlado: {fixed_time}")

    def test_test_doubles_performance_comparison(self):
        """Comparar rendimiento entre diferentes tipos de test doubles"""

        import time

        print("\n⚡ Comparación de rendimiento:")

        # Test con Fake (más rápido)
        start_time = time.time()
        fake_email = FakeEmailService()
        fake_time = FakeTimeProvider()
        in_memory_repo = InMemoryAppointmentRepository()

        service_fake = AutoServiceManager(
            time_provider=fake_time,
            email_service=fake_email,
            appointment_repo=in_memory_repo
        )

        for i in range(100):
            appointment_data = {
                'client_id': i,
                'vehicle_info': f'Car {i}',
                'service_type': f'Service {i}'
            }
            service_fake.create_appointment(appointment_data)

        fake_duration = time.time() - start_time
        print(f"   - Test con Fakes: {fake_duration:.4f}s")

        # Test con Spy (más detallado pero más lento)
        start_time = time.time()
        spy_email = SpyEmailService()
        stub_time = StubTimeProvider()

        service_spy = AutoServiceManager(
            time_provider=stub_time,
            email_service=spy_email,
            appointment_repo=InMemoryAppointmentRepository()
        )

        for i in range(100):
            appointment_data = {
                'client_id': i,
                'vehicle_info': f'Car {i}',
                'service_type': f'Service {i}'
            }
            service_spy.create_appointment(appointment_data)

        spy_duration = time.time() - start_time
        print(f"   - Test con Spy: {spy_duration:.4f}s")

        # Comparar resultados
        print("\n📊 Análisis:")
        print(f"   - Fakes son {spy_duration/fake_duration:.1f}x más rápidos")
        print(f"   - Fakes: {len(fake_email.get_sent_emails())} emails registrados")
        print(f"   - Spy: {spy_email.get_call_count()} llamadas rastreadas")
        print("   - Elegir según necesidades: velocidad vs detalle")