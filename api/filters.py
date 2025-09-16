"""
This module provides filters for the `Cars` model,
allowing filtering based on price, body type, and other attributes.
It includes validation and error handling for price calculations and date formats.
"""
import logging
from decimal import Decimal
from typing import Any, List, Optional, Tuple
from zoneinfo import ZoneInfo
from datetime import datetime, date, time

from django_filters import rest_framework as filters
from django_filters import BaseInFilter
from django.db.models import QuerySet
from django.views import View
from django.http import HttpRequest
from django.db.models.functions import Lower

from rest_framework.filters import OrderingFilter

from core.models import Cars
from .services import calculate_price_for_dates, get_price_for_car

logger = logging.getLogger('django')


class CaseInsensitiveBaseInFilter(BaseInFilter):
    def filter(self, qs, value):
        if not value:
            return qs
        # Convert all incoming filter values to lowercase.
        value = [v.lower() for v in value]
        # Annotate the queryset with a lowercase version of the body_type field.
        qs = qs.annotate(lower_body_type=Lower(self.field_name))
        return qs.filter(lower_body_type__in=value)


class CarFilter(filters.FilterSet):
    """
    CarFilter class for filtering cars based on various attributes.
    Filters:
    - min_price: Filters cars with a price greater than or equal to the minimum.
    - max_price: Filters cars with a price less than or equal to the maximum.
    Additional filters:
    - body_type: Filters cars by exact body type.
    - seats: Filters cars by exact seat count.
    Includes error handling for invalid prices and date formats.
    """
    min_price = filters.NumberFilter(
        field_name='price', method='filter_min_price', label='Minimum Price'
    )
    max_price = filters.NumberFilter(
        field_name='price', method='filter_max_price', label='Maximum Price'
    )

    body_type = CaseInsensitiveBaseInFilter(field_name='body_type', lookup_expr='in')

    class Meta:
        model = Cars
        fields = {
            'seats': ['exact'],
        }

    def _get_date_range(self) -> Tuple[Optional[str], Optional[str]]:
        """
        Retrieves and validates the start and end dates from the filter data.
        Returns the parsed start_date and end_date if valid.
        """
        validated_data = getattr(self.request, "validated_query_params", None)
        start_date = validated_data.get(
            'start_date',
            datetime.combine(date.today(), time.min, tzinfo=ZoneInfo('Asia/Tbilisi'))
        )
        end_date = validated_data.get(
            'end_date',
            datetime.combine(date.today(), time.max, tzinfo=ZoneInfo('Asia/Tbilisi'))
        )
        return start_date, end_date

    def filter_min_price(
        self,
        queryset: QuerySet,
        name: str,
        value: Any
    ) -> QuerySet:
        """
        Filters cars with a total price less than or equal to the specified max price.
        """
        start_date, end_date = self._get_date_range()

        min_price = Decimal(value)
        filtered_car_ids = []
        for car in queryset:
            total_price = calculate_price_for_dates(car, start_date, end_date)
            if total_price >= min_price:
                filtered_car_ids.append(car.id)

        return queryset.filter(id__in=filtered_car_ids)

    def filter_max_price(
        self,
        queryset: QuerySet,
        name: str,
        value: Any
    ) -> QuerySet:
        """
        Filters cars with a total price greater than or equal to the specified min price.
        """
        start_date, end_date = self._get_date_range()

        max_price = Decimal(value)
        filtered_car_ids = []
        for car in queryset:
            total_price = calculate_price_for_dates(car, start_date, end_date)
            if total_price <= max_price:
                filtered_car_ids.append(car.id)
        return queryset.filter(id__in=filtered_car_ids)


class PriceOrderingFilter(OrderingFilter):
    """
    Custom OrderingFilter that sorts queryset by dynamically calculated price.
    """
    PRICE_FIELD = 'price'

    def get_valid_fields(
        self,
        queryset: QuerySet,
        view: View,
        context: Optional[dict] = None
    ) -> List[Tuple[str, str]]:
        """
        Include 'price' in the list of valid ordering fields.
        """
        valid_fields = super().get_valid_fields(queryset, view, context)
        valid_fields.append((self.PRICE_FIELD, self.PRICE_FIELD))
        return valid_fields

    def filter_queryset(
        self,
        request: HttpRequest,
        queryset: QuerySet,
        view: View
    ) -> QuerySet:
        """
        Overrides the default filter_queryset to allow ordering by dynamically
        calculated price.
        """
        ordering = self.get_ordering(request, queryset, view)
        if not ordering:
            return queryset

        price_ordering = self._extract_price_ordering(ordering)
        if price_ordering:
            validated_data = getattr(view, "validated_query_params", {})
            queryset = self._apply_price_ordering(queryset, price_ordering, validated_data)
            ordering = self._remove_price_from_ordering(ordering)

        if ordering:
            queryset = super().filter_queryset(request, queryset, view)

        return queryset

    def _extract_price_ordering(self, ordering: List[str]) -> Optional[str]:
        """
        Extracts 'price' ordering from the ordering list.
        Returns the ordering direction if 'price' is present, else None.
        """
        for field in ordering:
            if field.lstrip('-') == self.PRICE_FIELD:
                return field
        return None

    def _apply_price_ordering(
        self,
        queryset: QuerySet,
        price_ordering: str,
        validated_data: dict
    ) -> QuerySet:
        """
        Applies ordering based on the dynamically calculated price.
        """
        reverse = price_ordering.startswith('-')
        queryset = list(queryset)  # Convert to list for in-memory sorting
        queryset.sort(key=lambda car: get_price_for_car(car, validated_data), reverse=reverse)
        return queryset

    def _remove_price_from_ordering(self, ordering: List[str]) -> List[str]:
        """
        Removes 'price' from the ordering list.
        """
        return [field for field in ordering if field.lstrip('-') != self.PRICE_FIELD]
