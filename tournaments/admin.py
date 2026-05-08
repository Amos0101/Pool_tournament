from django.contrib import admin
from .models import Tournament, Registration, Group, GroupMembership, Standing

@admin.register(Tournament)
class TournamentAdmin(admin.ModelAdmin):
    list_display = ['name', 'event_date', 'venue', 'status', 'registered_count', 'max_players']
    list_filter = ['status', 'format']
    search_fields = ['name', 'venue']

@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ['player', 'tournament', 'status', 'registered_at']
    list_filter = ['status', 'tournament']

admin.site.register(Group)
admin.site.register(GroupMembership)
admin.site.register(Standing)
