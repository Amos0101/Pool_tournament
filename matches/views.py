from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.utils import timezone
from .models import Match
from .forms import MatchForm, ResultForm
from tournaments.models import Tournament, Standing

@staff_member_required
def create_match(request, tournament_pk):
    tournament = get_object_or_404(Tournament, pk=tournament_pk)
    if request.method == 'POST':
        form = MatchForm(tournament, request.POST)
        if form.is_valid():
            match = form.save(commit=False)
            match.tournament = tournament
            match.save()
            messages.success(request, 'Match scheduled.')
            return redirect('tournament_detail', pk=tournament_pk)
    else:
        form = MatchForm(tournament)
    return render(request, 'matches/form.html', {
        'form': form, 'tournament': tournament, 'title': 'Schedule Match'
    })

@staff_member_required
def enter_result(request, match_pk):
    match = get_object_or_404(Match, pk=match_pk)
    if request.method == 'POST':
        form = ResultForm(match, request.POST, instance=match)
        if form.is_valid():
            result = form.save(commit=False)
            if not result.played_at:
                result.played_at = timezone.now()
            result.save()
            # Update standings if group stage
            if match.stage == 'group' and match.group:
                _update_standings(match)
            messages.success(request, 'Result recorded.')
            return redirect('tournament_detail', pk=match.tournament_id)
    else:
        form = ResultForm(match, instance=match)
    return render(request, 'matches/result_form.html', {
        'form': form, 'match': match
    })

def _update_standings(match):
    """Recalculate standings for both players in a group match."""
    group = match.group
    for player in [match.player1, match.player2]:
        standing, _ = Standing.objects.get_or_create(group=group, player=player)
        played_matches = Match.objects.filter(
            group=group,
            winner__isnull=False
        ).filter(
            player1=player
        ) | Match.objects.filter(
            group=group,
            winner__isnull=False
        ).filter(player2=player)

        played = played_matches.count()
        won = played_matches.filter(winner=player).count()
        lost = played - won
        standing.played = played
        standing.won = won
        standing.lost = lost
        standing.drawn = 0
        standing.points = won * 3
        standing.save()

def match_list(request, tournament_pk):
    tournament = get_object_or_404(Tournament, pk=tournament_pk)
    matches = tournament.matches.select_related('player1', 'player2', 'winner', 'group')
    group_matches = matches.filter(stage='group')
    knockout_matches = matches.exclude(stage='group')
    return render(request, 'matches/list.html', {
        'tournament': tournament,
        'group_matches': group_matches,
        'knockout_matches': knockout_matches,
    })

@staff_member_required
def delete_match(request, match_pk):
    match = get_object_or_404(Match, pk=match_pk)
    tournament_pk = match.tournament_id
    match.delete()
    messages.success(request, 'Match deleted.')
    return redirect('tournament_detail', pk=tournament_pk)
