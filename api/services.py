# pylint: disable=W0718
"""
This module handles core services related to reservation creation, pricing calculations,
and location-based adjustments. It includes error handling, validation, and logging to
ensure proper functionality of the reservation system.
"""
import logging
from datetime import datetime, date, time, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
from zoneinfo import ZoneInfo

from django.db import transaction
from django.conf import settings

from rest_framework.exceptions import ValidationError, NotFound
from core.decorators import handle_database_error

from core.models import (
    Reservations, Seasons, SeasonalPricings, Durations,
    Customers, ReservationServices, LocationPercentage, Cars
)
from core.tasks.tasks import send_reservation_email


logger = logging.getLogger('django')


@handle_database_error
def get_duration(rental_days: int) -> Durations:
    duration = Durations.objects.filter(
        min_days__lte=rental_days,
        max_days__gte=rental_days,
    ).first()

    if not duration:
        logger.error('No suitable duration found for %d days.', rental_days)
        raise NotFound(f'No suitable duration found for {rental_days} days.')

    return duration


def calculate_rental_days(start_date: datetime, end_date: datetime) -> int:
    """
    Calculate the total number of rental days based on start and end datetime objects.
    Args:
        start_date (datetime.datetime): The rental start datetime.
        end_date (datetime.datetime): The rental end datetime.
    Returns:
        int: The total number of days for pricing.
    """
    delta = end_date - start_date
    rental_days = delta.days
    remaining_seconds = timedelta(seconds=delta.seconds)

    if remaining_seconds > timedelta(hours=3):
        rental_days += 1

    return max(rental_days, 1)


@handle_database_error
def get_seasons() -> List[Seasons]:
    seasons = Seasons.objects.all()
    if not seasons.exists():
        logger.error('No seasons defined in the system.')
        raise NotFound('No seasons defined in the system.')

    return seasons


def get_season_for_date(check_date: datetime) -> Seasons:
    """
    Determines the season for a given date.
    Args:
        date_obj: A datetime.datetime or datetime.date object representing the date to check.
    Returns:
        The season object that the date falls into.
    Raises:
        ValidationError if no season is found for the date.
    """
    month, day = check_date.month, check_date.day
    seasons = list(get_seasons())

    for season in seasons:
        start = (season.start_month, season.start_day)
        end = (season.end_month, season.end_day)
        current = (month, day)

        if start <= end:
            if start <= current <= end:
                return season
        else:  # season spanning year-end
            if current >= start or current <= end:
                return season

    raise ValidationError(f"No matching season found for date {check_date.date()}")


@handle_database_error
def get_pricing_dict(car_id: int, duration_id: int) -> Dict[int, Decimal]:
    pricing_qs = SeasonalPricings.objects.filter(
        car_id=car_id, duration_id=duration_id
    )

    return {pricing.season.id: pricing.price for pricing in pricing_qs}


def calculate_price_for_dates(car: 'Cars', start_date: datetime, end_date: datetime) -> Decimal:
    """
    Calculate the total rental price for a car over a specified date range,
    assigning whole days to seasons without overcharging.
    Args:
        car (Car): The car object for which the price is being calculated.
        start_date (datetime.datetime): The rental start datetime.
        end_date (datetime.datetime): The rental end datetime.
    Returns:
        Decimal: The total price for the rental period.
    Raises:
        ValidationError: If rental dates are invalid.
        NotFound: If necessary data is missing.
    """
    total_rental_days = calculate_rental_days(start_date, end_date)
    duration = get_duration(total_rental_days)
    pricing_dict = get_pricing_dict(car.id, duration.id)

    total_price = Decimal('0.00')
    current_day = start_date

    for _ in range(total_rental_days):
        season = get_season_for_date(current_day)
        price_per_day = pricing_dict.get(season.id)
        if price_per_day is None:
            raise NotFound(f'No pricing for car {car.id}, season {season.id}, duration {duration.id}')
        total_price += price_per_day
        current_day += timedelta(days=1)

    return total_price.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def apply_location_percentage(price: Decimal, location: str) -> Decimal:
    """
    Fetches the location percentage and applies it to the price.
    """
    try:
        location_percentage = LocationPercentage.objects.get(location_name__iexact=location)
    except LocationPercentage.DoesNotExist:
        logger.error('Location not found: %s', location)
        raise NotFound(f'Location not found: {location}')

    return price * (1 + (location_percentage.percentage / Decimal('100.00')))


def get_price_for_car(car: Cars, validated_data: dict) -> Decimal:
    """
    Retrieve the rental price for a car based on the date range, including location.
    Args:
        car: The car object for which the price is being retrieved.
        validated_data: validated_data query parameters.
    Returns:
        Decimal: The calculated price adjusted for the location.
    """
    location = validated_data.get('location', 'kutaisi')
    start_date = validated_data.get(
        'start_date',
        datetime.combine(date.today(), time.min, tzinfo=ZoneInfo('Asia/Tbilisi'))
    )
    end_date = validated_data.get(
        'end_date',
        datetime.combine(date.today(), time.max, tzinfo=ZoneInfo('Asia/Tbilisi'))
    )
    price = calculate_price_for_dates(car, start_date, end_date)

    final_price = apply_location_percentage(price, location)
    return final_price.quantize(Decimal('0.01'))


@dataclass
class ReservationDTO:
    customer_data: Optional[Dict]
    reservation_services_data: Optional[List[Dict]]
    reservation_data: Optional[Dict]

    def __init__(self, validated_data: Dict):
        validated_data = validated_data.copy()
        self.customer_data = validated_data.pop('customer', None)
        self.reservation_services_data = validated_data.pop('reservationservices_set', None)
        self.reservation_data = validated_data


class ReservationService:
    """
    Reservation class for creating reservation.
    """
    def __init__(self, dto: ReservationDTO) -> None:
        """
        Initializes the Reservation instance with validated data.
        """
        self.dto = dto
        self.customer_data = dto.customer_data
        self.reservation_services_data = dto.reservation_services_data
        self.reservation_data = dto.reservation_data
        self.customer = None

    @transaction.atomic
    def create_reservation(self) -> Reservations:
        """
        Create a new reservation and calculate the price based on rental details.
        Args:
            validated_data: The validated reservation data.
        Returns:
            Reservations: The created reservation object.
        Raises:
            ValidationError: If validation errors occur.
            APIException: If an unexpected error occurs.
        """
        self.customer = self._create_customer()
        calculated_rental_fee = self._calculate_rental_fee()
        calculated_service_fee = self._calculate_service_fee()
        self._validate_rental_fee(calculated_rental_fee)
        self._validate_total_fee(calculated_rental_fee, calculated_service_fee)
        reservation = self._create_reservation()
        self._attach_services(reservation)
        self._send_email(reservation)
        return reservation

    def _get_reservation_datetime_range(self) -> Tuple[datetime, datetime]:
        """
        Combines reservation dates and times into start and end datetime objects.
        """
        start_date = self.reservation_data.get('start_date')
        end_date = self.reservation_data.get('end_date')
        pick_up_time = self.reservation_data.get('pick_up_time')
        drop_off_time = self.reservation_data.get('drop_off_time')

        start_datetime = datetime.combine(start_date, pick_up_time)
        end_datetime = datetime.combine(end_date, drop_off_time)

        return start_datetime, end_datetime

    def _calculate_rental_fee(self) -> Decimal:
        """
        Calculates the rental fee based on car, dates, and location.
        """
        car = self.reservation_data.get('car')
        start_date, end_date = self._get_reservation_datetime_range()
        pick_up_place = self.reservation_data.get('pick_up_place').strip()

        calculated_rental_fee = calculate_price_for_dates(car, start_date, end_date)

        return apply_location_percentage(calculated_rental_fee, pick_up_place)

    def _calculate_service_fee(self) -> Decimal:
        """Calculates the total service fee based on selected services."""
        calculated_service_fee = Decimal('0.0')
        if self.reservation_services_data:
            for service_data in self.reservation_services_data:
                service_instance = service_data['service']
                quantity = service_data['quantity']
                calculated_service_fee += service_instance.price * quantity
        return calculated_service_fee

    def _validate_rental_fee(self, calculated_rental_fee: Decimal) -> None:
        rental_fee = self.reservation_data.get('rental_fee')
        if calculated_rental_fee != rental_fee:
            raise ValidationError({
                'rental_fee': ['The provided rental fee does not match the expected value.']
            })

    def _validate_total_fee(self, calculated_rental_fee: Decimal, calculated_service_fee: Decimal) -> None:
        """
        Validates the rental fee and total service fee against the provided values.
        """
        total_service_fee = self.reservation_data.get('total_service_fee')
        has_services = bool(self.reservation_services_data)

        expected_total_fee = calculated_rental_fee + (calculated_service_fee if has_services else 0)

        if expected_total_fee != total_service_fee:
            raise ValidationError({
                'total_service_fee': [
                    'The provided total service fee does not match the expected value.'
                ]
            })

    def _create_customer(self) -> Customers:
        """
        Creates a Customer instance.
        """
        return Customers.objects.create(**self.customer_data)

    def _create_reservation(self) -> Reservations:
        """
        Creates a Reservation instance.
        """
        return Reservations.objects.create(customer=self.customer, **self.reservation_data)

    def _attach_services(self, reservation: Reservations) -> None:
        """
        Attaches services to the reservation if any.
        """
        if self.reservation_services_data:
            for service_data in self.reservation_services_data:
                ReservationServices.objects.create(
                    reservation=reservation,
                    **service_data
                )

    @staticmethod
    def _send_email(reservation: Reservations) -> None:
        """
        Sends a reservation email if the setting is enabled.
        """
        if settings.SEND_RESERVATION_EMAIL:
            transaction.on_commit(lambda: send_reservation_email(reservation.id))
