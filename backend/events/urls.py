from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EventViewSet, JoinByInviteView

router = DefaultRouter()
router.register('', EventViewSet, basename='event')

urlpatterns = [
    path('', include(router.urls)),
    path('join/<str:code>/', JoinByInviteView.as_view(), name='join-by-invite'),
]