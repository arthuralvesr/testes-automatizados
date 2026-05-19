from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import Consulta, Medico, Paciente


class PacienteForm(forms.ModelForm):
    class Meta:
        model = Paciente
        fields = ["nome", "cpf", "telefone", "email", "data_nascimento"]
        widgets = {
            "data_nascimento": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["cpf"].widget.attrs.update({"data-mask": "cpf", "placeholder": "529.982.247-25"})
        self.fields["telefone"].widget.attrs.update(
            {"data-mask": "telefone", "placeholder": "(11) 99999-9999"}
        )
        self.fields["email"].widget.attrs.update({"placeholder": "nome@email.com"})
        self.fields["data_nascimento"].widget.attrs.update({"max": timezone.localdate().isoformat()})


class MedicoForm(forms.ModelForm):
    class Meta:
        model = Medico
        fields = ["nome", "crm", "especialidade", "telefone", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["crm"].widget.attrs.update({"data-mask": "crm", "placeholder": "CRM 12345"})
        self.fields["telefone"].widget.attrs.update(
            {"data-mask": "telefone", "placeholder": "(11) 99999-9999"}
        )
        self.fields["email"].widget.attrs.update({"placeholder": "nome@email.com"})


class ConsultaForm(forms.ModelForm):
    class Meta:
        model = Consulta
        fields = [
            "paciente",
            "medico",
            "data",
            "hora_inicio",
            "hora_fim",
            "motivo",
            "status",
            "observacoes",
        ]
        widgets = {
            "data": forms.DateInput(attrs={"type": "date"}),
            "hora_inicio": forms.TimeInput(attrs={"type": "time"}),
            "hora_fim": forms.TimeInput(attrs={"type": "time"}),
            "observacoes": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        amanha = timezone.localdate() + timedelta(days=1)
        self.fields["data"].widget.attrs.update({"min": amanha.isoformat()})
