from django.contrib import admin

from .models import Consulta, Medico, Paciente


@admin.register(Paciente)
class PacienteAdmin(admin.ModelAdmin):
    list_display = ("nome", "cpf", "telefone", "email")
    search_fields = ("nome", "cpf", "telefone", "email")


@admin.register(Medico)
class MedicoAdmin(admin.ModelAdmin):
    list_display = ("nome", "crm", "especialidade", "telefone")
    search_fields = ("nome", "crm", "especialidade")


@admin.register(Consulta)
class ConsultaAdmin(admin.ModelAdmin):
    list_display = ("data", "hora_inicio", "hora_fim", "paciente", "medico", "status")
    list_filter = ("data", "status", "medico")
    search_fields = ("paciente__nome", "medico__nome", "motivo")
