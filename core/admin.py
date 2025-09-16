"""
Admin configuration for managing models in the Django admin interface.

This module registers models with the Django admin site, allowing 
administrators to view, add, modify, and delete records via the admin interface.
"""
from django.contrib import admin
from .models import (
    MultimediaFeatures, OptionalServices, Cars,
    CarImages, Seasons, Durations, SeasonalPricings,
    Customers, Reservations, ReservationServices
)

admin.site.register(MultimediaFeatures)
admin.site.register(OptionalServices)
admin.site.register(Cars)
admin.site.register(CarImages)
admin.site.register(Seasons)
admin.site.register(Durations)
admin.site.register(SeasonalPricings)
admin.site.register(Customers)
admin.site.register(Reservations)
admin.site.register(ReservationServices)
