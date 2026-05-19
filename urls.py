from django.urls import path

from . import views

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("pacientes/", views.PacienteListView.as_view(), name="paciente_list"),
    path("pacientes/novo/", views.PacienteCreateView.as_view(), name="paciente_create"),
    path("pacientes/<int:pk>/editar/", views.PacienteUpdateView.as_view(), name="paciente_update"),
    path("pacientes/<int:pk>/excluir/", views.PacienteDeleteView.as_view(), name="paciente_delete"),
    path("medicos/", views.MedicoListView.as_view(), name="medico_list"),
    path("medicos/novo/", views.MedicoCreateView.as_view(), name="medico_create"),
    path("medicos/<int:pk>/editar/", views.MedicoUpdateView.as_view(), name="medico_update"),
    path("medicos/<int:pk>/excluir/", views.MedicoDeleteView.as_view(), name="medico_delete"),
    path("consultas/", views.ConsultaListView.as_view(), name="consulta_list"),
    path("consultas/nova/", views.ConsultaCreateView.as_view(), name="consulta_create"),
    path("consultas/<int:pk>/editar/", views.ConsultaUpdateView.as_view(), name="consulta_update"),
    path("consultas/<int:pk>/excluir/", views.ConsultaDeleteView.as_view(), name="consulta_delete"),
]
