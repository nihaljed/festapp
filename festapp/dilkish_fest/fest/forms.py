from django import forms
from .models import ParticipantResult, Team

class ParticipantResultForm(forms.ModelForm):
    # Make the team field a dropdown of existing teams
    team = forms.ModelChoiceField(queryset=Team.objects.all(), required=False)

    class Meta:
        model = ParticipantResult
        fields = ['participant_name', 'participant_class', 'score', 'team']
        # We don't include 'program' or 'position' because the view will handle them.

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make all fields not required by default, so organizers can submit just 1st place, etc.
        for field in self.fields:
            self.fields[field].required = False
