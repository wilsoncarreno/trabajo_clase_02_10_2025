"""
Tests para AutoServiceManager usando test doubles y arquitectura limpia.
"""
import pytest
from datetime import datetime
from auto_service.auto_service_manager import AutoServiceManager
from auto_service.time_provider import FakeTimeProvider
from auto_service.email_service import FakeEmailService
from auto_service.repositories import InMemoryAppointmentRepository
from auto_service.test_doubles import MockEmailService, SpyEmailService, StubTimeProvider

class TestAutoServiceManagerWithTestDoubles:
    """Tests usando diferentes tipos de test doubles"""

    @pytest.fixture
    def fake_time_provider(self):
        """Fixture con FakeTimeProvider"""
        return FakeTimeProvider(datetime(2024, 1, 15, 10, 0, 0))

    @pytest.fixture
    def fake_email_service(self):
        """Fixture con FakeEmailService"""
        return FakeEmailService()

    @pytest.fixture
    def in_memory_appointment_repo(self):
        """Fixture con repositorio en memoria"""
        return InMemoryAppointmentRepository()

    @pytest.fixture
    def service_manager(self, fake_time_provider, fake_email_service, in_memory_appointment_repo):
        """Fixture con AutoServiceManager configurado con test doubles"""
        return AutoServiceManager(
            time_provider=fake_time_provider,
            email_service=fake_email_service,
            appointment_repo=in_memory_appointment_repo
        )

    def test_create_appointment_with_fake_doubles(self, service_manager, fake_time_provider,
                                                 fake_email_service, in_memory_appointment_repo):
        """Test creación de cita usando Fake doubles"""
        # Datos de prueba
        appointment_data = {
            'client_id': 1,
            'vehicle_info': 'Toyota Camry 2020',
            'service_type': 'Cambio de aceite'
        }

        # Ejecutar
        appointment_id = service_manager.create_appointment(appointment_data)

        # Verificar que se creó la cita
        assert appointment_id == 1

        # Verificar que se usó el tiempo controlado
        appointments = in_memory_appointment_repo.get_by_id(appointment_id)
        expected_time = fake_time_provider.now()
        assert appointments['appointment_date'] == expected_time

        # Verificar que se envió email
        sent_emails = fake_email_service.get_sent_emails()
        assert len(sent_emails) == 1
        assert 'Toyota Camry 2020' in sent_emails[0]['body']

    def test_time_control_in_tests(self, fake_email_service, in_memory_appointment_repo):
        """Test que demuestra control preciso del tiempo en tests"""
        # Configurar tiempo específico
        fixed_time = datetime(2024, 6, 15, 14, 30, 0)
        time_provider = FakeTimeProvider(fixed_time)

        service_manager = AutoServiceManager(
            time_provider=time_provider,
            email_service=fake_email_service,
            appointment_repo=in_memory_appointment_repo
        )

        # Crear cita
        appointment_data = {
            'client_id': 1,
            'vehicle_info': 'Honda Civic 2021',
            'service_type': 'Mantenimiento general'
        }

        appointment_id = service_manager.create_appointment(appointment_data)

        # Verificar tiempo exacto
        appointment = in_memory_appointment_repo.get_by_id(appointment_id)
        assert appointment['appointment_date'] == fixed_time

        # Cambiar tiempo y crear otra cita
        new_time = datetime(2024, 6, 16, 9, 0, 0)
        time_provider.set_time(new_time)

        appointment_data2 = {
            'client_id': 2,
            'vehicle_info': 'Ford Focus 2019',
            'service_type': 'Revisión técnica'
        }

        appointment_id2 = service_manager.create_appointment(appointment_data2)

        # Verificar que la segunda cita tiene tiempo diferente
        appointment2 = in_memory_appointment_repo.get_by_id(appointment_id2)
        assert appointment2['appointment_date'] == new_time
        assert appointment['appointment_date'] != appointment2['appointment_date']

    def test_mock_email_service_verification(self, in_memory_appointment_repo):
        """Test usando Mock para verificar llamadas específicas"""
        # Usar Mock en lugar de Fake
        mock_email = MockEmailService()

        time_provider = FakeTimeProvider()
        service_manager = AutoServiceManager(
            time_provider=time_provider,
            email_service=mock_email,
            appointment_repo=in_memory_appointment_repo
        )

        # Crear cita
        appointment_data = {
            'client_id': 1,
            'vehicle_info': 'Mazda 3 2022',
            'service_type': 'Cambio de frenos'
        }

        service_manager.create_appointment(appointment_data)

        # Verificar que se llamó al método correcto
        assert mock_email.send_appointment_confirmation_called == True
        assert mock_email.last_to_email is not None

        # Resetear y verificar que no se llamó antes
        mock_email.reset()
        assert mock_email.send_appointment_confirmation_called == False

    def test_spy_email_service_call_tracking(self, in_memory_appointment_repo):
        """Test usando Spy para rastrear todas las llamadas"""
        spy_email = SpyEmailService()

        time_provider = FakeTimeProvider()
        service_manager = AutoServiceManager(
            time_provider=time_provider,
            email_service=spy_email,
            appointment_repo=in_memory_appointment_repo
        )

        # Crear múltiples citas
        for i in range(3):
            appointment_data = {
                'client_id': i + 1,
                'vehicle_info': f'Car {i + 1}',
                'service_type': f'Service {i + 1}'
            }
            service_manager.create_appointment(appointment_data)

        # Verificar rastreo de llamadas
        assert spy_email.get_call_count() == 3
        assert spy_email.was_method_called('send_appointment_confirmation') == True

        confirmation_calls = spy_email.get_calls_by_method('send_appointment_confirmation')
        assert len(confirmation_calls) == 3

        # Verificar detalles de la primera llamada
        first_call = confirmation_calls[0]
        assert 'Car 1' in str(first_call['appointment_details'])

    def test_stub_time_provider_consistent_behavior(self, fake_email_service, in_memory_appointment_repo):
        """Test usando Stub para comportamiento consistente"""
        # Stub siempre retorna la misma fecha
        stub_time = StubTimeProvider(datetime(2024, 12, 25, 12, 0, 0))

        service_manager = AutoServiceManager(
            time_provider=stub_time,
            email_service=fake_email_service,
            appointment_repo=in_memory_appointment_repo
        )

        # Crear múltiples citas - todas deberían tener la misma fecha
        appointment_data1 = {'client_id': 1, 'vehicle_info': 'Car 1', 'service_type': 'Service 1'}
        appointment_data2 = {'client_id': 2, 'vehicle_info': 'Car 2', 'service_type': 'Service 2'}

        appointment_id1 = service_manager.create_appointment(appointment_data1)
        appointment_id2 = service_manager.create_appointment(appointment_data2)

        # Ambas citas deberían tener exactamente la misma fecha
        apt1 = in_memory_appointment_repo.get_by_id(appointment_id1)
        apt2 = in_memory_appointment_repo.get_by_id(appointment_id2)

        assert apt1['appointment_date'] == apt2['appointment_date']
        assert apt1['appointment_date'] == datetime(2024, 12, 25, 12, 0, 0)

    def test_email_service_failure_handling(self, in_memory_appointment_repo):
        """Test manejo de fallos en servicio de email"""
        fake_email = FakeEmailService()
        fake_email.set_failure_mode(True)  # Configurar para que falle

        time_provider = FakeTimeProvider()
        service_manager = AutoServiceManager(
            time_provider=time_provider,
            email_service=fake_email,
            appointment_repo=in_memory_appointment_repo
        )

        # Crear cita - debería funcionar aunque el email falle
        appointment_data = {
            'client_id': 1,
            'vehicle_info': 'Test Car',
            'service_type': 'Test Service'
        }

        appointment_id = service_manager.create_appointment(appointment_data)

        # La cita debería crearse aunque el email falle
        assert appointment_id == 1
        appointment = in_memory_appointment_repo.get_by_id(appointment_id)
        assert appointment is not None

        # Pero no debería haber emails enviados
        assert len(fake_email.get_sent_emails()) == 0

    def test_appointment_without_email_service(self, in_memory_appointment_repo):
        """Test cita sin servicio de email configurado"""
        time_provider = FakeTimeProvider()

        # Crear servicio sin email service
        service_manager = AutoServiceManager(
            time_provider=time_provider,
            email_service=None,  # Sin servicio de email
            appointment_repo=in_memory_appointment_repo
        )

        appointment_data = {
            'client_id': 1,
            'vehicle_info': 'Test Car',
            'service_type': 'Test Service'
        }

        # Debería funcionar sin problemas
        appointment_id = service_manager.create_appointment(appointment_data)
        assert appointment_id == 1

        # La cita debería existir
        appointment = in_memory_appointment_repo.get_by_id(appointment_id)
        assert appointment is not None