from django.contrib import admin
from .models import Event, Invitation


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_type', 'date', 'location', 'created_by', 'is_public')
    list_filter = ('event_type', 'is_public')
    search_fields = ('title', 'location')
    raw_id_fields = ('created_by', 'related_person')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    list_display = ('event', 'invitee_person', 'invitee_user', 'status', 'sent_at')
    list_filter = ('status',)
    raw_id_fields = ('event', 'invitee_person', 'invitee_user', 'invited_by')
