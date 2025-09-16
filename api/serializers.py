"""
Serializers for the API.
"""
from rest_framework import serializers

from core.models import (
    CarImages,
    Cars,
    Customers,
    LocationPercentage,
    MultimediaFeatures,
    OptionalServices,
    Requirements,
    ReservationServices,
    Reservations,
)
from .services import ReservationService, get_price_for_car, ReservationDTO
from api.enums import Locations


class CarCardSerializer(serializers.ModelSerializer):
    """
    Serializer class for the Cars model for card representation.
    Provides a serialized representation of car information for listing purposes,
    including dynamic price calculation based on context.
    Meta:
        model (Cars): The model that this serializer works with.
        fields (list): Specifies the fields to be serialized.
    """
    price = serializers.SerializerMethodField()

    class Meta:
        model = Cars
        fields = [
            'id', 'brand', 'model', 'body_type', 'tank_size',
            'transmission', 'seats', 'price', 'thumbnail_url'
        ]

    def get_price(self, obj):
        """
        Calculate and return the price for the car.
        """
        validated_data = self.context.get('validated_query_params')
        return get_price_for_car(obj, validated_data)


class RequirementsSerializer(serializers.ModelSerializer):
    """
    Serializer class for the Requirements model.
    Meta:
        model (Requirements): The model that this serializer works with.
        fields (list): Specifies the fields to be serialized.
    """
    class Meta:
        model = Requirements
        fields = ['mileage_limit', 'deposit', 'franchise']


class MultimediaFeaturesSerializer(serializers.ModelSerializer):
    """
    Serializer class for the MultimediaFeatures model.
    Meta:
        model (MultimediaFeatures): The model that this serializer works with.
        fields (list): Specifies the fields to be serialized.
    """
    class Meta:
        model = MultimediaFeatures
        fields = ['radio', 'audio_cd', 'mp3', 'usb', 'aux', 'bluetooth']


class OptionalServicesSerializer(serializers.ModelSerializer):
    """
    Serializer class for the OptionalServices model.
    This serializer handles the conversion of OptionalServices model instances
    into JSON and enforces validation rules.
    Meta:
        model (OptionalServices): The model that this serializer works with.
        fields (str): Specifies that all fields in the model should be serialized.
    """
    class Meta:
        model = OptionalServices
        fields = '__all__'


class CarImagesSerializer(serializers.ModelSerializer):
    """
    Serializer class for the CarImages model.
    Handles serialization of car image instances, providing image URLs.
    Meta:
        model (CarImages): The model that this serializer works with.
        fields (list): Specifies the fields to be serialized.
    """
    class Meta:
        model = CarImages
        fields = ['id', 'image_url']


class CarDetailSerializer(serializers.ModelSerializer):
    """
    Serializer class for the Cars model for detailed view.
    Provides a comprehensive serialized representation of car information,
    including related multimedia features, requirements, optional services, and images.
    Meta:
        model (Cars): The model that this serializer works with.
        fields (list): Specifies the fields to be serialized.
    """
    price = serializers.SerializerMethodField()
    multimedia_features = MultimediaFeaturesSerializer(required=False)
    requirements = RequirementsSerializer(required=False)
    car_images = CarImagesSerializer(many=True, source='images')

    class Meta:
        model = Cars
        fields = [
            'id', 'brand', 'model', 'license_plate_no', 'year',
            'body_color', 'body_type', 'engine_capacity', 'engine_power',
            'fuel', 'tank_size', 'fuel_consumption', 'transmission', 'drive',
            'abs', 'ebd', 'esp', 'driving_license_category', 'seats',
            'number_of_doors', 'air_conditioning', 'interior', 'roof',
            'powered_windows', 'airbags', 'side_wheel', 'cruise_control',
            'rear_view_camera', 'parking_assist', 'price', 'multimedia_features',
            'requirements', 'car_images'
        ]

    def get_price(self, obj):
        """
        Calculate and return the price for the car.
        """
        validated_data = self.context.get('validated_query_params')
        return get_price_for_car(obj, validated_data)


class CustomerSerializer(serializers.ModelSerializer):
    """
    Serializer class for the Customers model.
    Handles serialization and validation of customer data.
    Meta:
        model (Customers): The model that this serializer works with.
        fields (list): Specifies the fields to be serialized.
    """
    class Meta:
        model = Customers
        fields = [
            'full_name', 'date_of_birth', 'email', 'contact_phone_number',
            'additional_phone_number', 'telegram', 'whatsapp', 'viber']


class ReservationServicesSerializer(serializers.ModelSerializer):
    """
    Serializer class for the ReservationServices model.
    Handles serialization and validation of reservation services,
    including the related optional service data.
    Meta:
        model (ReservationServices): The model that this serializer works with.
        fields (list): Specifies the fields to be serialized.
        read_only_fields (list): Fields that are read-only.
    """
    service_id = serializers.PrimaryKeyRelatedField(
        queryset=OptionalServices.objects.all(),
        source='service'
    )
    service_name = serializers.CharField(source='service.service_name', read_only=True)

    class Meta:
        model = ReservationServices
        fields = ['service_id', 'service_name', 'quantity', 'total_price']
        read_only_fields = ['total_price']


class ReservationSerializer(serializers.ModelSerializer):
    """
    Serializer class for the Reservations model.
    Handles serialization and creation of reservation instances,
    including nested customer data and reservation services.
    Meta:
        model (Reservations): The model that this serializer works with.
        fields (list): Specifies the fields to be serialized.
    """
    customer = CustomerSerializer()
    car_id = serializers.PrimaryKeyRelatedField(queryset=Cars.objects.all(), source='car')
    reservation_services = ReservationServicesSerializer(
        many=True, required=False,
        source='reservationservices_set'
    )
    pick_up_time = serializers.TimeField(
        format='%H:%M',  # Ensures output format is HH:MM
        input_formats=['%H:%M'],  # Accepts HH:MM as input
        error_messages={'invalid': 'Pick-up time must be in the format HH:MM.'}
    )
    drop_off_time = serializers.TimeField(
        format='%H:%M',
        input_formats=['%H:%M'],
        error_messages={'invalid': 'Drop-off time must be the format HH:MM.'}
    )

    class Meta:
        model = Reservations
        fields = [
            'customer', 'car_id', 'start_date', 'end_date',
            'pick_up_place', 'pick_up_address', 'pick_up_time',
            'drop_off_place', 'drop_off_address', 'drop_off_time',
            'rental_fee', 'total_service_fee', 'reservation_services'
        ]

    def create(self, validated_data):
        """
        Create a new reservation instance.
        """
        car = validated_data.get('car')

        # Populate related fields from the car instance
        validated_data['brand'] = car.brand
        validated_data['model'] = car.model
        validated_data['license_plate_no'] = car.license_plate_no
        validated_data['engine_capacity'] = car.engine_capacity
        validated_data['year'] = car.year
        validated_data['transmission'] = car.transmission
        validated_data['fuel'] = car.fuel

        dto = ReservationDTO(validated_data)

        reservation_service = ReservationService(dto)

        return reservation_service.create_reservation()


class LocationsSerializer(serializers.ModelSerializer):
    """
    Serializer class for the LocationPercentage model.
    Handles serialization of location data.
    Meta:
        model (LocationPercentage): The model that this serializer works with.
        fields (list): Specifies the fields to be serialized.
    """
    class Meta:
        model = LocationPercentage
        fields = ['location_name']


class CarQuerySerializer(serializers.Serializer):
    start_date = serializers.DateTimeField(
        required=True,
        input_formats=['%Y-%m-%dT%H:%M', '%Y-%m-%dT%H:%M:%S']
    )
    end_date = serializers.DateTimeField(
        required=True,
        input_formats=['%Y-%m-%dT%H:%M', '%Y-%m-%dT%H:%M:%S']
    )
    location = serializers.ChoiceField(choices=[(loc.value, loc.value) for loc in Locations], required=True)

    def validate(self, data):
        """
        Perform validations.
        """
        self.validate_date_range(data)
        return data

    def validate_date_range(self, data):
        """
        Ensure start_date is before end_date.
        """
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError({
                "end_date": "end_date must be after start_date."
            })


class CarFilterQuerySerializer(CarQuerySerializer):
    page_size = serializers.IntegerField(min_value=1, max_value=100, required=False)
    min_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    max_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    ordering = serializers.ChoiceField(
        choices=[
            ('price', 'price'),
            ('-price', '-price'),
            ('brand', 'brand'),
            ('-brand', '-brand')
        ],
        required=False
    )
    body_type = serializers.CharField(max_length=100, required=False)
    seats = serializers.IntegerField(min_value=1, max_value=30, required=False)

    def validate(self, data):
        """
        Perform validations.
        """
        data = super().validate(data)
        self.validate_price_range(data)
        return data

    def validate_price_range(self, data):
        """
        Ensure min_price is less than or equal to max_price.
        """
        min_price = data.get('min_price')
        max_price = data.get('max_price')
        if min_price is not None and max_price is not None and min_price > max_price:
            raise serializers.ValidationError({
                "max_price": "max_price must be greater than or equal to min_price."
            })
