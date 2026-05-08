from django import forms
from .models import Match
from tournaments.models import Group, Tournament
from accounts.models import Player

class MatchForm(forms.ModelForm):
    class Meta:
        model = Match
        fields = ['player1', 'player2', 'stage', 'group', 'round_number',
                  'scheduled_time', 'table_number']
        widgets = {
            'scheduled_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, tournament, *args, **kwargs):
        super().__init__(*args, **kwargs)
        confirmed_players = Player.objects.filter(
            registrations__tournament=tournament,
            registrations__status='confirmed'
        )
        self.fields['player1'].queryset = confirmed_players
        self.fields['player2'].queryset = confirmed_players
        self.fields['group'].queryset = tournament.groups.all()
        self.fields['group'].required = False

class ResultForm(forms.ModelForm):
    class Meta:
        model = Match
        fields = ['score_player1', 'score_player2', 'winner', 'played_at', 'notes']
        widgets = {
            'played_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, match, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['winner'].queryset = Player.objects.filter(
            pk__in=[match.player1_id, match.player2_id]
        )
        self.fields['winner'].required = True
        self.fields['played_at'].required = False
