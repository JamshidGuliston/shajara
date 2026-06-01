from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EventViewSet, InvitationViewSet

router = DefaultRouter()
router.register('events', EventViewSet, basename='event')
router.register('invitations', InvitationViewSet, basename='invitation')

urlpatterns = [
    path('', include(router.urls)),
]
