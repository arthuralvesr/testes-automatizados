from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils import timezone


def validar_cpf(value):
    cpf = "".join(char for char in value if char.isdigit())

    if len(cpf) != 11 or cpf == cpf[0] * 11:
        raise ValidationError("Informe um CPF valido. Exemplo: 529.982.247-25.")

    soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
    primeiro_digito = (soma * 10) % 11
    if primeiro_digito == 10:
        primeiro_digito = 0

    soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
    segundo_digito = (soma * 10) % 11
    if segundo_digito == 10:
        segundo_digito = 0

    if cpf[-2:] != f"{primeiro_digito}{segundo_digito}":
        raise ValidationError("Informe um CPF valido. Exemplo: 529.982.247-25.")


telefone_validator = RegexValidator(
    regex=r"^\(?\d{2}\)?\s?\d{4,5}-?\d{4}$",
    message="Informe um telefone valido com DDD. Exemplo: (11) 99999-9999.",
)

crm_validator = RegexValidator(
    regex=r"^(CRM\s?)?[A-Z]{0,2}\s?\d{4,6}$",
    message="Informe um CRM valido. Exemplo: CRM 12345 ou SP 123456.",
)


class Paciente(models.Model):
    nome = models.CharField(max_length=120)
    cpf = models.CharField(max_length=14, unique=True, validators=[validar_cpf])
    telefone = models.CharField(max_length=20, validators=[telefone_validator])
    email = models.EmailField(blank=True)
    data_nascimento = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "paciente"
        verbose_name_plural = "pacientes"

    def __str__(self):
        return self.nome

    def clean(self):
        super().clean()
        if self.data_nascimento and self.data_nascimento > timezone.localdate():
            raise ValidationError({"data_nascimento": "A data de nascimento nao pode ser futura."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class Medico(models.Model):
    nome = models.CharField(max_length=120)
    crm = models.CharField(max_length=20, unique=True, validators=[crm_validator])
    especialidade = models.CharField(max_length=100)
    telefone = models.CharField(max_length=20, blank=True, validators=[telefone_validator])
    email = models.EmailField(blank=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "medico"
        verbose_name_plural = "medicos"

    def __str__(self):
        return f"{self.nome} - {self.especialidade}"

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class Consulta(models.Model):
    STATUS_CHOICES = [
        ("agendada", "Agendada"),
        ("realizada", "Realizada"),
        ("cancelada", "Cancelada"),
    ]

    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="consultas")
    medico = models.ForeignKey(Medico, on_delete=models.CASCADE, related_name="consultas")
    data = models.DateField()
    hora_inicio = models.TimeField()
    hora_fim = models.TimeField()
    motivo = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="agendada")
    observacoes = models.TextField(blank=True)

    class Meta:
        ordering = ["data", "hora_inicio"]
        verbose_name = "consulta"
        verbose_name_plural = "consultas"

    def __str__(self):
        return f"{self.data:%d/%m/%Y} {self.hora_inicio:%H:%M} - {self.paciente}"

    def clean(self):
        super().clean()

        if self.data and self.data <= timezone.localdate():
            raise ValidationError({"data": "A consulta deve ser marcada para uma data futura."})

        if self.hora_inicio and self.hora_fim and self.hora_fim <= self.hora_inicio:
            raise ValidationError({"hora_fim": "A hora final deve ser maior que a hora inicial."})

        if not all([self.data, self.hora_inicio, self.hora_fim, self.medico_id, self.paciente_id]):
            return

        consultas_no_periodo = Consulta.objects.filter(
            data=self.data,
            hora_inicio__lt=self.hora_fim,
            hora_fim__gt=self.hora_inicio,
        ).exclude(pk=self.pk)

        if consultas_no_periodo.filter(medico=self.medico).exists():
            raise ValidationError("Ja existe uma consulta para este medico nesse horario.")

        if consultas_no_periodo.filter(paciente=self.paciente).exists():
            raise ValidationError("Ja existe uma consulta para este paciente nesse horario.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
