from django.db import models
from django.conf import settings
from django.utils import timezone

class Tournament(models.Model):
    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('registration_open', 'Registration Open'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    FORMAT_CHOICES = [
        ('group_knockout', 'Group Stage + Knockout'),
        ('single_elimination', 'Single Elimination'),
        ('round_robin', 'Round Robin'),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    venue = models.CharField(max_length=200)
    event_date = models.DateField()
    event_time = models.TimeField(null=True, blank=True)
    registration_deadline = models.DateTimeField()
    max_players = models.PositiveIntegerField(default=16)
    format = models.CharField(max_length=30, choices=FORMAT_CHOICES, default='group_knockout')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    poster = models.ImageField(upload_to='posters/', blank=True, null=True)
    entry_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    prize_info = models.CharField(max_length=300, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_tournaments')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-event_date']

    def __str__(self):
        return self.name

    @property
    def is_registration_open(self):
        return self.status == 'registration_open' and timezone.now() <= self.registration_deadline

    @property
    def registered_count(self):
        return self.registrations.filter(status='confirmed').count()

    @property
    def spots_left(self):
        return self.max_players - self.registered_count


class Registration(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('withdrawn', 'Withdrawn'),
    ]
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name='registrations')
    player = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='registrations')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('tournament', 'player')
        ordering = ['registered_at']

    def __str__(self):
        return f"{self.player} — {self.tournament}"


class Group(models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name='groups')
    name = models.CharField(max_length=50)  # e.g. "Group A"

    def __str__(self):
        return f"{self.tournament.name} — {self.name}"

    class Meta:
        ordering = ['name']


class GroupMembership(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='memberships')
    player = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('group', 'player')

    def __str__(self):
        return f"{self.player} in {self.group}"


class Standing(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='standings')
    player = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    played = models.PositiveIntegerField(default=0)
    won = models.PositiveIntegerField(default=0)
    lost = models.PositiveIntegerField(default=0)
    drawn = models.PositiveIntegerField(default=0)
    points = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-points', '-won']
        unique_together = ('group', 'player')

    def __str__(self):
        return f"{self.player} — {self.group.name} ({self.points} pts)"
