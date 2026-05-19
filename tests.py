from datetime import time, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import ConsultaForm, MedicoForm, PacienteForm
from .models import Consulta, Medico, Paciente


class ConsultaConflitoTest(TestCase):
    def setUp(self):
        self.paciente = Paciente.objects.create(
            nome="Ana Silva",
            cpf="529.982.247-25",
            telefone="(11) 99999-9999",
        )
        self.outro_paciente = Paciente.objects.create(
            nome="Bruno Costa",
            cpf="390.533.447-05",
            telefone="(11) 88888-8888",
        )
        self.medico = Medico.objects.create(
            nome="Dra. Maria",
            crm="CRM 12345",
            especialidade="Clinica geral",
        )
        self.outro_medico = Medico.objects.create(
            nome="Dr. Joao",
            crm="CRM 45678",
            especialidade="Cardiologia",
        )
        self.data_futura = timezone.localdate() + timedelta(days=1)

    def test_impede_conflito_para_mesmo_medico(self):
        Consulta.objects.create(
            paciente=self.paciente,
            medico=self.medico,
            data=self.data_futura,
            hora_inicio=time(9, 0),
            hora_fim=time(10, 0),
            motivo="Rotina",
        )

        consulta = Consulta(
            paciente=self.outro_paciente,
            medico=self.medico,
            data=self.data_futura,
            hora_inicio=time(9, 30),
            hora_fim=time(10, 30),
            motivo="Retorno",
        )

        with self.assertRaises(ValidationError):
            consulta.full_clean()

    def test_impede_conflito_para_mesmo_paciente(self):
        Consulta.objects.create(
            paciente=self.paciente,
            medico=self.medico,
            data=self.data_futura,
            hora_inicio=time(9, 0),
            hora_fim=time(10, 0),
            motivo="Rotina",
        )

        consulta = Consulta(
            paciente=self.paciente,
            medico=self.outro_medico,
            data=self.data_futura,
            hora_inicio=time(9, 30),
            hora_fim=time(10, 30),
            motivo="Cardiologia",
        )

        with self.assertRaises(ValidationError):
            consulta.full_clean()

    def test_permite_consulta_sem_sobreposicao(self):
        Consulta.objects.create(
            paciente=self.paciente,
            medico=self.medico,
            data=self.data_futura,
            hora_inicio=time(9, 0),
            hora_fim=time(10, 0),
            motivo="Rotina",
        )

        consulta = Consulta(
            paciente=self.outro_paciente,
            medico=self.medico,
            data=self.data_futura,
            hora_inicio=time(10, 0),
            hora_fim=time(10, 30),
            motivo="Retorno",
        )

        consulta.full_clean()


class ValidacoesCadastroTest(TestCase):
    def test_impede_consulta_para_hoje(self):
        paciente = Paciente.objects.create(
            nome="Ana Silva",
            cpf="529.982.247-25",
            telefone="(11) 99999-9999",
        )
        medico = Medico.objects.create(
            nome="Dra. Maria",
            crm="CRM 12345",
            especialidade="Clinica geral",
        )
        consulta = Consulta(
            paciente=paciente,
            medico=medico,
            data=timezone.localdate(),
            hora_inicio=time(9, 0),
            hora_fim=time(10, 0),
            motivo="Rotina",
        )

        with self.assertRaises(ValidationError):
            consulta.full_clean()

    def test_valida_telefone_do_paciente(self):
        paciente = Paciente(
            nome="Ana Silva",
            cpf="529.982.247-25",
            telefone="123",
        )

        with self.assertRaises(ValidationError):
            paciente.full_clean()

    def test_valida_cpf_do_paciente(self):
        paciente = Paciente(
            nome="Ana Silva",
            cpf="111.111.111-11",
            telefone="(11) 99999-9999",
        )

        with self.assertRaises(ValidationError):
            paciente.full_clean()

    def test_valida_crm_do_medico(self):
        medico = Medico(
            nome="Dra. Maria",
            crm="ABC",
            especialidade="Clinica geral",
        )

        with self.assertRaises(ValidationError):
            medico.full_clean()


class FormsTest(TestCase):
    def test_paciente_form_tem_mascaras_e_limite_de_nascimento(self):
        form = PacienteForm()

        self.assertEqual(form.fields["cpf"].widget.attrs["data-mask"], "cpf")
        self.assertEqual(form.fields["telefone"].widget.attrs["data-mask"], "telefone")
        self.assertEqual(
            form.fields["data_nascimento"].widget.attrs["max"],
            timezone.localdate().isoformat(),
        )

    def test_medico_form_tem_mascaras(self):
        form = MedicoForm()

        self.assertEqual(form.fields["crm"].widget.attrs["data-mask"], "crm")
        self.assertEqual(form.fields["telefone"].widget.attrs["data-mask"], "telefone")

    def test_consulta_form_limita_data_minima_para_amanha(self):
        form = ConsultaForm()
        amanha = timezone.localdate() + timedelta(days=1)

        self.assertEqual(form.fields["data"].widget.attrs["min"], amanha.isoformat())


class ViewsTest(TestCase):
    def setUp(self):
        self.paciente = Paciente.objects.create(
            nome="Ana Silva",
            cpf="529.982.247-25",
            telefone="(11) 99999-9999",
        )
        self.medico = Medico.objects.create(
            nome="Dra. Maria",
            crm="CRM 12345",
            especialidade="Clinica geral",
        )
        self.data_futura = timezone.localdate() + timedelta(days=1)

    def test_home_carrega_consultas(self):
        Consulta.objects.create(
            paciente=self.paciente,
            medico=self.medico,
            data=self.data_futura,
            hora_inicio=time(9, 0),
            hora_fim=time(10, 0),
            motivo="Rotina",
        )

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Agenda de consultas")
        self.assertContains(response, "Ana Silva")

    def test_listagens_principais_respondem_com_sucesso(self):
        urls = ["paciente_list", "medico_list", "consulta_list"]

        for url_name in urls:
            with self.subTest(url_name=url_name):
                response = self.client.get(reverse(url_name))
                self.assertEqual(response.status_code, 200)

    def test_cria_paciente_pela_view(self):
        response = self.client.post(
            reverse("paciente_create"),
            {
                "nome": "Carlos Lima",
                "cpf": "935.411.347-80",
                "telefone": "(11) 97777-7777",
                "email": "carlos@email.com",
                "data_nascimento": "1990-01-01",
            },
        )

        self.assertRedirects(response, reverse("paciente_list"))
        self.assertTrue(Paciente.objects.filter(cpf="935.411.347-80").exists())

    def test_cria_medico_pela_view(self):
        response = self.client.post(
            reverse("medico_create"),
            {
                "nome": "Dr. Paulo",
                "crm": "CRM 99887",
                "especialidade": "Pediatria",
                "telefone": "(11) 96666-6666",
                "email": "paulo@email.com",
            },
        )

        self.assertRedirects(response, reverse("medico_list"))
        self.assertTrue(Medico.objects.filter(crm="CRM 99887").exists())

    def test_cria_consulta_pela_view(self):
        response = self.client.post(
            reverse("consulta_create"),
            {
                "paciente": self.paciente.pk,
                "medico": self.medico.pk,
                "data": self.data_futura.isoformat(),
                "hora_inicio": "14:00",
                "hora_fim": "14:30",
                "motivo": "Retorno",
                "status": "agendada",
                "observacoes": "",
            },
        )

        self.assertRedirects(response, reverse("consulta_list"))
        self.assertTrue(Consulta.objects.filter(motivo="Retorno").exists())

    def test_formulario_de_consulta_rejeita_conflito_pela_view(self):
        Consulta.objects.create(
            paciente=self.paciente,
            medico=self.medico,
            data=self.data_futura,
            hora_inicio=time(14, 0),
            hora_fim=time(14, 30),
            motivo="Retorno",
        )

        response = self.client.post(
            reverse("consulta_create"),
            {
                "paciente": self.paciente.pk,
                "medico": self.medico.pk,
                "data": self.data_futura.isoformat(),
                "hora_inicio": "14:15",
                "hora_fim": "14:45",
                "motivo": "Conflito",
                "status": "agendada",
                "observacoes": "",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ja existe uma consulta")
        self.assertFalse(Consulta.objects.filter(motivo="Conflito").exists())

    def test_valida_email_do_medico(self):
        medico = Medico(
            nome="Dra. Maria",
            crm="CRM 12345",
            especialidade="Clinica geral",
            email="email-invalido",
        )

        with self.assertRaises(ValidationError):
            medico.full_clean()
