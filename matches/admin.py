from django.contrib import admin
from .models import Match

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'tournament', 'stage', 'score_display', 'winner', 'played_at']
    list_filter = ['tournament', 'stage']
    search_fields = ['player1__username', 'player2__username']
