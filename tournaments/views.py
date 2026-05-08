from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from .models import Tournament, Registration, Group, GroupMembership, Standing
from .forms import TournamentForm
import math

def tournament_list(request):
    upcoming = Tournament.objects.filter(status__in=['upcoming', 'registration_open']).order_by('event_date')
    ongoing = Tournament.objects.filter(status='ongoing').order_by('event_date')
    completed = Tournament.objects.filter(status='completed').order_by('-event_date')[:6]
    return render(request, 'tournaments/list.html', {
        'upcoming': upcoming,
        'ongoing': ongoing,
        'completed': completed,
    })

def tournament_detail(request, pk):
    tournament = get_object_or_404(Tournament, pk=pk)
    registrations = tournament.registrations.filter(status='confirmed').select_related('player')
    groups = tournament.groups.prefetch_related('standings__player', 'memberships__player')
    user_registered = False
    user_registration = None
    if request.user.is_authenticated:
        user_registration = Registration.objects.filter(tournament=tournament, player=request.user).first()
        user_registered = user_registration is not None
    return render(request, 'tournaments/detail.html', {
        'tournament': tournament,
        'registrations': registrations,
        'groups': groups,
        'user_registered': user_registered,
        'user_registration': user_registration,
    })

@login_required
def register_for_tournament(request, pk):
    tournament = get_object_or_404(Tournament, pk=pk)
    if not tournament.is_registration_open:
        messages.error(request, 'Registration is not open for this tournament.')
        return redirect('tournament_detail', pk=pk)
    if tournament.spots_left <= 0:
        messages.error(request, 'This tournament is full.')
        return redirect('tournament_detail', pk=pk)
    reg, created = Registration.objects.get_or_create(
        tournament=tournament, player=request.user,
        defaults={'status': 'pending'}
    )
    if created:
        messages.success(request, 'You have registered! Your spot is pending confirmation.')
    else:
        messages.info(request, 'You are already registered.')
    return redirect('tournament_detail', pk=pk)

@login_required
def withdraw_from_tournament(request, pk):
    tournament = get_object_or_404(Tournament, pk=pk)
    Registration.objects.filter(tournament=tournament, player=request.user).update(status='withdrawn')
    messages.success(request, 'You have withdrawn from the tournament.')
    return redirect('tournament_detail', pk=pk)

@staff_member_required
def create_tournament(request):
    if request.method == 'POST':
        form = TournamentForm(request.POST, request.FILES)
        if form.is_valid():
            t = form.save(commit=False)
            t.created_by = request.user
            t.save()
            messages.success(request, 'Tournament created successfully.')
            return redirect('tournament_detail', pk=t.pk)
    else:
        form = TournamentForm()
    return render(request, 'tournaments/form.html', {'form': form, 'title': 'Create Tournament'})

@staff_member_required
def edit_tournament(request, pk):
    tournament = get_object_or_404(Tournament, pk=pk)
    if request.method == 'POST':
        form = TournamentForm(request.POST, request.FILES, instance=tournament)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tournament updated.')
            return redirect('tournament_detail', pk=pk)
    else:
        form = TournamentForm(instance=tournament)
    return render(request, 'tournaments/form.html', {'form': form, 'title': 'Edit Tournament', 'tournament': tournament})

@staff_member_required
def manage_registrations(request, pk):
    tournament = get_object_or_404(Tournament, pk=pk)
    registrations = tournament.registrations.select_related('player').order_by('status', 'registered_at')
    if request.method == 'POST':
        reg_id = request.POST.get('reg_id')
        action = request.POST.get('action')
        reg = get_object_or_404(Registration, pk=reg_id, tournament=tournament)
        if action == 'confirm':
            reg.status = 'confirmed'
            reg.save()
        elif action == 'withdraw':
            reg.status = 'withdrawn'
            reg.save()
        messages.success(request, 'Registration updated.')
        return redirect('manage_registrations', pk=pk)
    return render(request, 'tournaments/registrations.html', {
        'tournament': tournament,
        'registrations': registrations,
    })

@staff_member_required
def generate_groups(request, pk):
    tournament = get_object_or_404(Tournament, pk=pk)
    confirmed = list(tournament.registrations.filter(status='confirmed').select_related('player'))
    if len(confirmed) < 4:
        messages.error(request, 'Need at least 4 confirmed players to generate groups.')
        return redirect('tournament_detail', pk=pk)

    # Delete existing groups
    tournament.groups.all().delete()

    # Determine number of groups (aim for 4 players per group)
    num_groups = max(2, math.ceil(len(confirmed) / 4))
    group_names = [chr(65 + i) for i in range(num_groups)]  # A, B, C...
    groups = [Group.objects.create(tournament=tournament, name=f'Group {g}') for g in group_names]

    # Distribute players into groups (round robin)
    for i, reg in enumerate(confirmed):
        g = groups[i % num_groups]
        GroupMembership.objects.create(group=g, player=reg.player)
        Standing.objects.create(group=g, player=reg.player)

    messages.success(request, f'{num_groups} groups generated with {len(confirmed)} players.')
    return redirect('tournament_detail', pk=pk)
