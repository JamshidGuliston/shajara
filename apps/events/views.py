from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Event, Invitation
from .serializers import EventSerializer, InvitationSerializer
from apps.notifications.models import Notification


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        user_events = Event.objects.filter(created_by=self.request.user)
        public_events = Event.objects.filter(is_public=True)
        return (user_events | public_events).distinct()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def invite(self, request, pk=None):
        """Tadbir uchun taklifnoma yuborish"""
        event = self.get_object()
        serializer = InvitationSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        invitation = serializer.save(event=event, invited_by=request.user)

        if invitation.invitee_user:
            Notification.objects.create(
                recipient=invitation.invitee_user,
                notif_type='invitation',
                title=f'Yangi taklifnoma: {event.title}',
                message=(
                    f'Siz {event.get_event_type_display()} - {event.title} tadbiriga '
                    f'taklif qilindingiz. Sana: {event.date.strftime("%d.%m.%Y %H:%M")}'
                ),
                related_event_id=event.id,
            )

        return Response(InvitationSerializer(invitation).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Kelayotgan tadbirlar"""
        events = Event.objects.filter(date__gte=timezone.now()).order_by('date')[:10]
        serializer = EventSerializer(events, many=True, context={'request': request})
        return Response(serializer.data)


class InvitationViewSet(viewsets.ModelViewSet):
    serializer_class = InvitationSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return Invitation.objects.filter(invitee_user=self.request.user)

    @action(detail=True, methods=['post'])
    def respond(self, request, pk=None):
        """Taklifnomaga javob berish"""
        invitation = self.get_object()
        new_status = request.data.get('status')

        if new_status not in ['accepted', 'declined', 'maybe']:
            return Response(
                {'detail': "Noto'g'ri holat"}, status=status.HTTP_400_BAD_REQUEST
            )

        invitation.status = new_status
        invitation.responded_at = timezone.now()
        invitation.save()
        return Response(InvitationSerializer(invitation).data)
