"""
Views for the api application.

This module contains views related to client api endpoints in car rental application.
The views are built using Django REST Framework (DRF).
The views are intended to handle HTTP requests and provide appropriate responses.
"""
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, DestroyAPIView
from rest_framework.permissions import IsAuthenticated
from django_filters import rest_framework as filters

from core.models import Cars, Reservations, LocationPercentage, OptionalServices
from core.mixins import QueryParamValidationMixin
from .serializers import (
    CarCardSerializer, CarDetailSerializer, OptionalServicesSerializer,
    LocationsSerializer, ReservationSerializer, CarFilterQuerySerializer, CarQuerySerializer
)
from .filters import CarFilter, PriceOrderingFilter


class CarListView(QueryParamValidationMixin, ListAPIView):
    """
    View for listing all available cars.
    This view allows authenticated users to retrieve a list of cars, filtered
    by various criteria using the CarFilter. The cars
    are sorted by brand in the output.
    Attributes:
        serializer_class (CarCardSerializer): Serializer used to format the car data.
        queryset (QuerySet): QuerySet of all Car objects, ordered by 'brand'.
        permission_classes (list): Only authenticated users can access the view.
        filter_backends (tuple): Specifies the filters applied to the list of cars.
        filterset_class (CarFilter): The custom filter class used to filter car listings.
    """
    serializer_class = CarCardSerializer
    query_serializer_class = CarFilterQuerySerializer
    queryset = Cars.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = (
        filters.DjangoFilterBackend,
        PriceOrderingFilter
    )
    filterset_class = CarFilter
    ordering_fields = ['brand', 'price']
    ordering = ['brand']

    def get_serializer_context(self):
        """
        Adds additional context, such as the request object, to the serializer.
        Returns:
            dict: Updated context with the request object.
        """
        context = super().get_serializer_context()
        context.update(
            {
                "request": self.request,
                "validated_query_params": getattr(self.request, "validated_query_params", {})
            }
        )
        return context


class CarDetailView(QueryParamValidationMixin, RetrieveAPIView):
    """
    View for retrieving detailed information about a specific car.

    This view allows authenticated users to retrieve all details of a car,
    including multimedia features and images. The cars are ordered by brand.

    Attributes:
        serializer_class (CarDetailSerializer): Serializer used to format the car detail data.
        queryset (QuerySet): Car objects with related multimedia features and images preloaded.
        permission_classes (list): Only authenticated users can access the view.
    """
    permission_classes = [IsAuthenticated]
    queryset = Cars.objects.all().select_related(
        'multimedia_features',
        'requirements'
    ).prefetch_related(
        'images'
    ).order_by('brand')
    serializer_class = CarDetailSerializer
    query_serializer_class = CarQuerySerializer

    def get_serializer_context(self):
        """
        Adds additional context, such as the request object, to the serializer.
        """
        context = super().get_serializer_context()
        context.update(
            {
                "request": self.request,
                "validated_query_params": getattr(self.request, "validated_query_params", {})
            }
        )
        return context


class ReservationCreateView(CreateAPIView):
    """
    View for creating a new car reservation.
    This view allows authenticated users to create new car reservations.
    It uses the ReservationSerializer to handle reservation creation.
    Attributes:
        serializer_class (ReservationSerializer): Serializer used to format the reservation data.
        queryset (QuerySet): QuerySet of all Reservation objects.
        permission_classes (list): Only authenticated users can create reservations.
    """
    permission_classes = [IsAuthenticated]
    queryset = Reservations.objects.all()
    serializer_class = ReservationSerializer


class ReservationDeleteView(DestroyAPIView):
    """
    View for deleting an existing car reservation.

    This view allows authenticated users to delete their reservations.
    It uses the ReservationSerializer to handle the deletion process.

    Attributes:
        serializer_class (ReservationSerializer): Serializer used to format the reservation data.
        queryset (QuerySet): QuerySet of all Reservation objects.
        permission_classes (list): Only authenticated users can delete reservations.
    """
    permission_classes = [IsAuthenticated]
    queryset = Reservations.objects.all()
    serializer_class = ReservationSerializer


class LocationsListView(ListAPIView):
    """
    View for listing all locations and their corresponding percentage data.

    This view allows authenticated users to retrieve a list of all locations,
    ordered by their location name.

    Attributes:
        serializer_class (LocationsSerializer): Serializer used to format the location data.
        queryset (QuerySet): QuerySet of all LocationPercentage objects, ordered by 'location_name'.
        permission_classes (list): Only authenticated users can access the view.
    """
    serializer_class = LocationsSerializer
    queryset = LocationPercentage.objects.all().order_by('location_name')
    permission_classes = [IsAuthenticated]


class OptionalServicesListView(ListAPIView):
    """
    View for listing all Optional Services.

    This view allows authenticated users to retrieve a list of optional services. Serices
    are sorted by name.

    Attributes:
        serializer_class (CarCardSerializer): Serializer used to format the car data.
        queryset (QuerySet): QuerySet of all Car objects, ordered by 'brand'.
        permission_classes (list): Only authenticated users can access the view.
        filter_backends (tuple): Specifies the filters applied to the list of cars.
        filterset_class (CarFilter): The custom filter class used to filter car listings.
    """
    serializer_class = OptionalServicesSerializer
    queryset = OptionalServices.objects.all().order_by('service_name')
    permission_classes = [IsAuthenticated]
