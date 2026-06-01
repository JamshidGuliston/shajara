from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PersonViewSet, MarriageViewSet

router = DefaultRouter()
router.register('persons', PersonViewSet, basename='person')
router.register('marriages', MarriageViewSet, basename='marriage')

urlpatterns = [
    path('', include(router.urls)),
]
