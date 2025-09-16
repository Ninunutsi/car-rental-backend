"""
This module defines the database models for a car rental service.
It includes models for cars, multimedia features, customer reservations,
seasonal pricing, optional services, and various car-related requirements.
"""
from decimal import Decimal

from django.db import models
from django.core.validators import MinValueValidator


class Cars(models.Model):
    """
    Model representing a car available for rental.
    Stores details about the car, including its brand, model, license plate number,
    year of manufacture, engine specifications, fuel consumption, and various features
    such as transmission, safety systems, and multimedia options.
    Methods:
        __str__(): Returns a string representation of the car,
                   including the brand, model, and license plate number.
    """
    brand = models.CharField(max_length=30)
    model = models.CharField(max_length=30)
    license_plate_no = models.CharField(max_length=15, unique=True)
    year = models.PositiveSmallIntegerField()
    body_color = models.CharField(max_length=20)
    body_type = models.CharField(max_length=20)
    engine_capacity = models.DecimalField(
        max_digits=3, decimal_places=1,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    engine_power = models.PositiveSmallIntegerField()
    fuel = models.CharField(max_length=20)
    tank_size = models.PositiveSmallIntegerField()
    fuel_consumption = models.DecimalField(
        max_digits=4, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    transmission = models.CharField(max_length=20)
    drive = models.CharField(max_length=20, null=True, blank=True)
    abs = models.BooleanField(default=False, blank=True)
    ebd = models.BooleanField(default=False, blank=True)
    esp = models.BooleanField(default=False, blank=True)
    driving_license_category = models.CharField(max_length=5)
    seats = models.PositiveSmallIntegerField()
    number_of_doors = models.PositiveSmallIntegerField(null=True, blank=True)
    air_conditioning = models.CharField(max_length=30, null=True, blank=True)
    interior = models.CharField(max_length=20, null=True, blank=True)
    roof = models.CharField(max_length=20, null=True, blank=True)
    powered_windows = models.PositiveSmallIntegerField(null=True, blank=True)
    airbags = models.PositiveSmallIntegerField(null=True, blank=True)
    side_wheel = models.CharField(max_length=10, null=True, blank=True)
    cruise_control = models.BooleanField(default=False, blank=True)
    rear_view_camera = models.BooleanField(default=False, blank=True)
    parking_assist = models.BooleanField(default=False, blank=True)
    thumbnail_url = models.URLField(max_length=500, unique=True)

    def __str__(self):
        # multimedia = ', '.join(str(feature) for feature in self.multimedia_features.all())
        return f"{self.brand} - {self.model} - {self.license_plate_no}"


class MultimediaFeatures(models.Model):
    """
    Model representing the multimedia features available in a car.
    Stores multimedia capabilities like radio, MP3, USB, and Bluetooth,
    and associates these features with a specific car.
    Methods:
        __str__(): Returns a string representation of the multimedia features in the car.
    """
    radio = models.BooleanField(default=False, blank=True)
    audio_cd = models.BooleanField(default=False, blank=True)
    mp3 = models.BooleanField(default=False, blank=True)
    usb = models.BooleanField(default=False, blank=True)
    aux = models.BooleanField(default=False, blank=True)
    bluetooth = models.BooleanField(default=False, blank=True)
    car = models.OneToOneField(Cars, on_delete=models.CASCADE, related_name='multimedia_features')

    def __str__(self):
        features = [
            feature for feature, present in self.__dict__.items()
            if present and feature != "id"
        ]
        return ", ".join(features)


class Requirements(models.Model):
    """
    Model representing the rental requirements for a car.
    Stores details about the mileage limit, deposit, and franchise amounts
    associated with a car rental.
    Methods:
        __str__(): Returns a string representation of the rental requirements,
                   including deposit, franchise, and mileage limit.
    """
    mileage_limit = models.PositiveSmallIntegerField(null=True, blank=True)
    deposit = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    franchise = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    car = models.OneToOneField(Cars, on_delete=models.CASCADE, related_name='requirements')

    def __str__(self):
        return (
            f"Deposit: {self.deposit}, Franchise: {self.franchise}, "
            f"Mileage Limit: {self.mileage_limit}"
        )


class CarImages(models.Model):
    """
    Model representing images associated with a car.
    Stores the URL for each image and links the images to a specific car.
    Methods:
        __str__(): Returns a string representation of the image,
                   including the car's brand and model.
    """
    car = models.ForeignKey(Cars, related_name='images', on_delete=models.CASCADE)
    image_url = models.URLField(max_length=500, unique=True)

    def __str__(self):
        return f'Image {self.id} for Car {self.car.brand} {self.car.model}'


class LocationPercentage(models.Model):
    """
    Model representing a location and its associated percentage.
    Stores the name of the location and a percentage value.
    Ensures the percentage is a decimal value with two decimal places
    and a minimum value of 0.00.
    Methods:
        __str__(): Returns a string representation of the location and its percentage.
    """
    location_name = models.CharField(max_length=100, unique=True)
    percentage = models.DecimalField(
        max_digits=6, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )

    def __str__(self):
        return f"{self.location_name} - {self.percentage}%"


class OptionalServices(models.Model):
    """
    Model representing optional services with a name and price.
    Stores the name of the service and its price.
    Ensures the price is a decimal value with two decimal places
    and a minimum value of 0.00.
    Methods:
        __str__(): Returns a string representation of the optional services.
    """
    service_name = models.CharField(max_length=50)
    price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.00'))]
        )

    def __str__(self):
        return f"{self.service_name} - {self.price}"


class Seasons(models.Model):
    """
    Model representing a seasonal period for rental pricing.
    Stores the season name and the start and end dates of the season.
    Methods:
        __str__(): Returns a string representation of the season's name.
    """
    season_name = models.CharField(max_length=20)
    start_month = models.SmallIntegerField()
    start_day = models.SmallIntegerField()
    end_month = models.SmallIntegerField()
    end_day = models.SmallIntegerField()

    def __str__(self):
        return f"{self.season_name}"


class Durations(models.Model):
    """
    Model representing the rental duration.
    Stores the minimum and maximum number of days for a rental period.
    Methods:
        __str__(): Returns a string representation of the rental duration.
    """
    min_days = models.PositiveSmallIntegerField()
    max_days = models.PositiveSmallIntegerField()

    def __str__(self):
        return f"{self.min_days} to {self.max_days}"

    class Meta:
        ordering = ["min_days"]


class SeasonalPricings(models.Model):
    """
    Model representing the seasonal pricing for a car.
    Stores the car, season, duration, and the price associated with that combination.
    Methods:
        __str__(): Returns a string representation of the car, season, duration, and price
    """

    class Meta:
        unique_together = ('car', 'season', 'duration')

    car = models.ForeignKey(Cars, on_delete=models.CASCADE)
    season = models.ForeignKey(Seasons, on_delete=models.CASCADE)
    duration = models.ForeignKey(Durations, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f'{self.car} - {self.season} - {self.duration} - {self.price}'


class Customers(models.Model):
    """
    Model representing a customer in the car rental system.
    Stores customer details, including full name, date of birth, email, phone numbers,
    and whether the customer uses messaging apps like Telegram, WhatsApp, or Viber.
    Methods:
        __str__(): Returns a string representation of the customer's full name.
    """
    full_name = models.CharField(max_length=255)
    date_of_birth = models.DateField()
    email = models.EmailField(max_length=255)
    contact_phone_number = models.CharField(max_length=20)
    additional_phone_number = models.CharField(max_length=20)
    telegram = models.BooleanField(default=False, blank=True)
    whatsapp = models.BooleanField(default=False, blank=True)
    viber = models.BooleanField(default=False, blank=True)

    def __str__(self):
        return f"{self.full_name}"


class Reservations(models.Model):
    """
    Model representing a car reservation made by a customer.
    Stores details about the customer, car, rental period, and pickup/drop-off locations
    as well as the fees for the rental and any services.
    Methods:
        __str__(): Returns a string representation of the reservation,
                   including the reservation ID and the customer name.
    """
    customer = models.ForeignKey(Customers, on_delete=models.PROTECT)
    car = models.ForeignKey(Cars, on_delete=models.SET_NULL, null=True)
    brand = models.CharField(max_length=30)
    model = models.CharField(max_length=30)
    license_plate_no = models.CharField(max_length=15)
    engine_capacity = models.DecimalField(
        max_digits=3, decimal_places=1,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    year = models.PositiveSmallIntegerField()
    transmission = models.CharField(max_length=20)
    fuel = models.CharField(max_length=20)
    start_date = models.DateField()
    end_date = models.DateField()
    pick_up_place = models.CharField(max_length=255)
    pick_up_address = models.CharField(max_length=255)
    pick_up_time = models.TimeField()
    drop_off_place = models.CharField(max_length=255)
    drop_off_address = models.CharField(max_length=255)
    drop_off_time = models.TimeField()
    rental_fee = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
        )
    total_service_fee = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
        )

    def __str__(self):
        return f"Reservation {self.pk} for {self.customer}"


class ReservationServices(models.Model):
    """
    Model representing the additional services added to a reservation.
    Stores the service, quantity, and total price for each service associated with a reservation.
    Automatically calculates the total price based on the service price and quantity.
    Methods:
        save(): Calculates and sets the total price for the service.
        __str__(): Returns a string representation of the service
                   and its quantity for a reservation.
    """
    reservation = models.ForeignKey(Reservations, on_delete=models.CASCADE)
    service = models.ForeignKey(OptionalServices, on_delete=models.CASCADE)
    quantity = models.PositiveSmallIntegerField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True)

    def save(self, *args, **kwargs):
        self.total_price = self.quantity * self.service.price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.quantity} x {self.service} for Reservation {self.reservation.id}"
