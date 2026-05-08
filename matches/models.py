from django.db import models
from django.conf import settings
from tournaments.models import Tournament, Group

class Match(models.Model):
    STAGE_CHOICES = [
        ('group', 'Group Stage'),
        ('round_of_16', 'Round of 16'),
        ('quarter_final', 'Quarter Final'),
        ('semi_final', 'Semi Final'),
        ('third_place', 'Third Place Play-off'),
        ('final', 'Final'),
    ]

    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name='matches')
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='group')
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True, related_name='matches')
    round_number = models.PositiveIntegerField(default=1)

    player1 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='matches_as_p1')
    player2 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='matches_as_p2')
    score_player1 = models.PositiveIntegerField(null=True, blank=True)
    score_player2 = models.PositiveIntegerField(null=True, blank=True)
    winner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='matches_won')

    scheduled_time = models.DateTimeField(null=True, blank=True)
    played_at = models.DateTimeField(null=True, blank=True)
    table_number = models.PositiveIntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['stage', 'round_number', 'scheduled_time']

    def __str__(self):
        return f"{self.player1} vs {self.player2} ({self.get_stage_display()})"

    @property
    def is_played(self):
        return self.winner is not None

    @property
    def score_display(self):
        if self.score_player1 is not None and self.score_player2 is not None:
            return f"{self.score_player1} — {self.score_player2}"
        return "Not played"
