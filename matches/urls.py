from django.urls import path
from . import views

urlpatterns = [
    path('tournament/<int:tournament_pk>/matches/', views.match_list, name='match_list'),
    path('tournament/<int:tournament_pk>/match/create/', views.create_match, name='create_match'),
    path('match/<int:match_pk>/result/', views.enter_result, name='enter_result'),
    path('match/<int:match_pk>/delete/', views.delete_match, name='delete_match'),
]
