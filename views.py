from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import ConsultaForm, MedicoForm, PacienteForm
from .models import Consulta, Medico, Paciente


class HomeView(ListView):
    model = Consulta
    template_name = "agendamentos/home.html"
    context_object_name = "consultas"

    def get_queryset(self):
        return Consulta.objects.select_related("paciente", "medico")[:8]


class PacienteListView(ListView):
    model = Paciente
    template_name = "agendamentos/paciente_list.html"
    context_object_name = "pacientes"


class PacienteCreateView(CreateView):
    model = Paciente
    form_class = PacienteForm
    template_name = "agendamentos/form.html"
    success_url = reverse_lazy("paciente_list")


class PacienteUpdateView(UpdateView):
    model = Paciente
    form_class = PacienteForm
    template_name = "agendamentos/form.html"
    success_url = reverse_lazy("paciente_list")


class PacienteDeleteView(DeleteView):
    model = Paciente
    template_name = "agendamentos/confirm_delete.html"
    success_url = reverse_lazy("paciente_list")


class MedicoListView(ListView):
    model = Medico
    template_name = "agendamentos/medico_list.html"
    context_object_name = "medicos"


class MedicoCreateView(CreateView):
    model = Medico
    form_class = MedicoForm
    template_name = "agendamentos/form.html"
    success_url = reverse_lazy("medico_list")


class MedicoUpdateView(UpdateView):
    model = Medico
    form_class = MedicoForm
    template_name = "agendamentos/form.html"
    success_url = reverse_lazy("medico_list")


class MedicoDeleteView(DeleteView):
    model = Medico
    template_name = "agendamentos/confirm_delete.html"
    success_url = reverse_lazy("medico_list")


class ConsultaListView(ListView):
    model = Consulta
    template_name = "agendamentos/consulta_list.html"
    context_object_name = "consultas"

    def get_queryset(self):
        return Consulta.objects.select_related("paciente", "medico")


class ConsultaCreateView(CreateView):
    model = Consulta
    form_class = ConsultaForm
    template_name = "agendamentos/form.html"
    success_url = reverse_lazy("consulta_list")


class ConsultaUpdateView(UpdateView):
    model = Consulta
    form_class = ConsultaForm
    template_name = "agendamentos/form.html"
    success_url = reverse_lazy("consulta_list")


class ConsultaDeleteView(DeleteView):
    model = Consulta
    template_name = "agendamentos/confirm_delete.html"
    success_url = reverse_lazy("consulta_list")
