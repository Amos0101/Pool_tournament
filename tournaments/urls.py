from django.urls import path
from . import views

urlpatterns = [
    path('', views.tournament_list, name='tournament_list'),
    path('tournament/<int:pk>/', views.tournament_detail, name='tournament_detail'),
    path('tournament/create/', views.create_tournament, name='create_tournament'),
    path('tournament/<int:pk>/edit/', views.edit_tournament, name='edit_tournament'),
    path('tournament/<int:pk>/register/', views.register_for_tournament, name='register_for_tournament'),
    path('tournament/<int:pk>/withdraw/', views.withdraw_from_tournament, name='withdraw_from_tournament'),
    path('tournament/<int:pk>/registrations/', views.manage_registrations, name='manage_registrations'),
    path('tournament/<int:pk>/generate-groups/', views.generate_groups, name='generate_groups'),
]
