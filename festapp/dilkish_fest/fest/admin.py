from django.contrib import admin
from .models import Team, Program, ParticipantResult, Category # Import Category

@admin.action(description='Publish selected programs')
def make_published(modeladmin, request, queryset):
    queryset.update(published=True)

@admin.action(description='Unpublish selected programs')
def make_unpublished(modeladmin, request, queryset):
    queryset.update(published=False)

class ProgramAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'published')
    list_filter = ('category', 'published') # This will now filter by the Category model
    search_fields = ('name',)
    actions = [make_published, make_unpublished]

class ParticipantResultAdmin(admin.ModelAdmin):
    list_display = ('participant_name', 'program', 'team', 'position', 'score')
    list_filter = ('program__category', 'team') # You can now filter by category directly
    search_fields = ('participant_name', 'program__name', 'team__name')

admin.site.register(Category) # Register the new Category model
admin.site.register(Team)
admin.site.register(Program, ProgramAdmin)
admin.site.register(ParticipantResult, ParticipantResultAdmin)