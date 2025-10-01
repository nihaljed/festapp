from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from .models import Team, Program, ParticipantResult, Category
from .forms import ParticipantResultForm

# --- Public Views ---

def public_page(request):
    """
    Displays the main public page with the scoreboard.
    The try/except block is crucial to prevent the site from crashing
    if the scoreboard teams haven't been created in the admin panel yet.
    """
    try:
        # NOTE: Make sure these names match the teams you created in the admin panel.
        team1 = Team.objects.get(name='Team 1') 
        team2 = Team.objects.get(name='Team 2')
    except Team.DoesNotExist:
        # If the teams don't exist, set them to None so the template can show a message.
        team1, team2 = None, None

    categories = Category.objects.all().order_by('name')
    context = {
        'team1': team1, 
        'team2': team2, 
        'categories': categories
    }
    return render(request, 'fest/public_page.html', context)

def program_results(request):
    program_id = request.GET.get('program')
    if not program_id:
        return render(request, 'fest/results_page.html', {'error': 'No program selected.'})

    program = get_object_or_404(Program, id=program_id)
    
    # Only fetch results if the program is marked as published.
    results = program.results.all().order_by('position') if program.published else None
    
    context = {'program': program, 'results': results}
    return render(request, 'fest/results_page.html', context)

def load_programs_for_category(request):
    """
    Handles the AJAX request to dynamically load programs based on the selected category.
    """
    category_name = request.GET.get('category')
    programs = Program.objects.filter(category__name=category_name).order_by('name')
    return JsonResponse(list(programs.values('id', 'name')), safe=False)


# --- Organizer Panel Views ---

def is_organizer(user):
    """
    A simple check to see if the user is a superuser or belongs to the 'Organizers' group.
    """
    return user.is_superuser or user.groups.filter(name='Organizers').exists()

@login_required
@user_passes_test(is_organizer)
def organizer_dashboard(request):
    """
    Displays the main dashboard for organizers, listing all programs.
    """
    programs = Program.objects.all().order_by('category', 'name')
    return render(request, 'fest/organizer/dashboard.html', {'programs': programs})

@login_required
@user_passes_test(is_organizer)
@transaction.atomic
def manage_program_results(request, program_id):
    """
    Handles the form for adding, updating, and deleting results for a specific program.
    """
    program = get_object_or_404(Program, pk=program_id)
    
    result_pos_1 = ParticipantResult.objects.filter(program=program, position=1).first()
    result_pos_2 = ParticipantResult.objects.filter(program=program, position=2).first()
    result_pos_3 = ParticipantResult.objects.filter(program=program, position=3).first()

    if request.method == 'POST':
        form1 = ParticipantResultForm(request.POST, prefix='pos1', instance=result_pos_1)
        form2 = ParticipantResultForm(request.POST, prefix='pos2', instance=result_pos_2)
        form3 = ParticipantResultForm(request.POST, prefix='pos3', instance=result_pos_3)

        forms_data = [
            {'form': form1, 'position': 1, 'instance': result_pos_1},
            {'form': form2, 'position': 2, 'instance': result_pos_2},
            {'form': form3, 'position': 3, 'instance': result_pos_3},
        ]

        if all(fd['form'].is_valid() for fd in forms_data):
            for fd in forms_data:
                form = fd['form']
                if form.cleaned_data.get('participant_name') and form.cleaned_data.get('team'):
                    result = form.save(commit=False)
                    result.program = program
                    result.position = fd['position']
                    result.save()
                elif fd['instance']:
                    fd['instance'].delete()

            action = request.POST.get('action')
            if action == 'save_and_publish':
                program.published = True
                program.save()

            return redirect('organizer_dashboard')
    else:
        form1 = ParticipantResultForm(prefix='pos1', instance=result_pos_1)
        form2 = ParticipantResultForm(prefix='pos2', instance=result_pos_2)
        form3 = ParticipantResultForm(prefix='pos3', instance=result_pos_3)

    context = {
        'program': program,
        'form1': form1,
        'form2': form2,
        'form3': form3,
    }
    return render(request, 'fest/organizer/manage_results.html', context)

@login_required
@user_passes_test(is_organizer)
def toggle_publish_status(request, program_id):
    """
    Handles the action of publishing or unpublishing results.
    """
    program = get_object_or_404(Program, pk=program_id)
    program.published = not program.published
    program.save()
    return redirect('manage_program_results', program_id=program.id)

