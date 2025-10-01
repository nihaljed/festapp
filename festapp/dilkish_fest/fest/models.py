from django.db import models
from django.db.models import Sum

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    class Meta:
        verbose_name_plural = "Categories"
    def __str__(self):
        return self.name

class Team(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self):
        return self.name

    def get_total_score(self):
        # This logic is now critical and remains the same.
        # It only calculates scores from programs that are marked as published.
        total = ParticipantResult.objects.filter(
            team=self, 
            program__published=True
        ).aggregate(total_score=Sum('score'))['total_score']
        return total or 0

class Program(models.Model):
    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='programs')
    published = models.BooleanField(default=False, help_text="Check this to publish results.")

    def __str__(self):
        return f"{self.name} ({self.category.name})"

class ParticipantResult(models.Model):
    POSITION_CHOICES = [
        (1, '1st Place'),
        (2, '2nd Place'),
        (3, '3rd Place'),
    ]
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='results')
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='results')
    participant_name = models.CharField(max_length=150)
    participant_class = models.CharField(max_length=50, blank=True, null=True, help_text="e.g., Grade 10B")
    position = models.PositiveIntegerField(choices=POSITION_CHOICES)
    score = models.DecimalField(max_digits=5, decimal_places=2)

    class Meta:
        ordering = ['position']
        # This is crucial: ensures you can't have two '1st Place' winners for the same program.
        unique_together = ('program', 'position')

    def __str__(self):
        return f"{self.get_position_display()} in {self.program.name} - {self.participant_name}"
