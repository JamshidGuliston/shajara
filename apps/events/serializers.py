from rest_framework import serializers
from .models import Event, Invitation


class EventSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.phone', read_only=True)
    event_type_display = serializers.CharField(source='get_event_type_display', read_only=True)
    invitations_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = (
            'id', 'title', 'description', 'event_type', 'event_type_display',
            'date', 'location', 'location_url', 'image',
            'created_by', 'created_by_name', 'related_person',
            'is_public', 'invitations_count', 'created_at',
        )
        read_only_fields = ('id', 'created_by', 'created_at')

    def get_invitations_count(self, obj):
        return obj.invitations.count()


class InvitationSerializer(serializers.ModelSerializer):
    event_title = serializers.CharField(source='event.title', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Invitation
        fields = (
            'id', 'event', 'event_title',
            'invitee_person', 'invitee_user',
            'invited_by', 'status', 'status_display',
            'note', 'sent_at', 'responded_at',
        )
        read_only_fields = ('id', 'invited_by', 'sent_at', 'responded_at')

    def validate(self, attrs):
        if not attrs.get('invitee_person') and not attrs.get('invitee_user'):
            raise serializers.ValidationError(
                'invitee_person yoki invitee_user kiritilishi shart'
            )
        return attrs
