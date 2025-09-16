"""
URL routing for the application.
Defines the URL patterns for api app related views, mapping HTTP requests
to the appropriate viewsets and ensuring correct access to task resources.
"""
from django.urls import path
from .views import CarListView, CarDetailView
from .views import (
    ReservationCreateView, ReservationDeleteView,
    LocationsListView, OptionalServicesListView
)

urlpatterns = [
    path('cars/', CarListView.as_view(), name='car-list'),
    path('cars/<int:pk>/', CarDetailView.as_view(), name='car-detail'),
    path('reservations/', ReservationCreateView.as_view(), name='reservation-create'),
    path('reservations/<int:pk>/', ReservationDeleteView.as_view(), name='reservation-delete'),
    path('locations/', LocationsListView.as_view(), name='locations-delete'),
    path('services/', OptionalServicesListView.as_view(), name='optional-services')
]
