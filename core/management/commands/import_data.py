# pylint: disable=W0718
"""
This module allows to import data from csv files into database tables via Django management command.
"""
import logging
import csv
import decimal

from django.db import transaction
from django.core.management.base import BaseCommand

from core.models import (
    MultimediaFeatures, OptionalServices, Cars,
    CarImages, Seasons, Durations, SeasonalPricings,
    Requirements, LocationPercentage
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s:%(message)s',
    handlers=[
        logging.FileHandler("data_import.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class BaseImporter:
    """
    Base class for importing data from a CSV file into a Django model.
    Subclasses should define the 'model' attribute and implement the 'parse_row' method.
    """

    def __init__(self, csv_file):
        self.csv_file = csv_file

    def parse_row(self, row):
        """
        Parses a CSV row and returns a dictionary of model fields and values.
        Should be implemented in subclasses.
        """
        raise NotImplementedError

    def import_data(self):
        with open(self.csv_file, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    data = self.parse_row(row)
                    instance = self.model.objects.create(**data)
                    logger.info("Added new %s: %s", self.model.__name__, instance)
                except Exception as e:
                    logger.error("Error importing %s: %s", self.model.__name__, e)
                    raise


class CarsImporter(BaseImporter):
    model = Cars

    def parse_row(self, row):
        data = {
            'brand': row['brand'].strip(),
            'model': row['model'].strip(),
            'license_plate_no': row['license_plate_no'].strip(),
            'year': int(row['year']),
            'body_color': row['body_color'].strip(),
            'body_type': row['body_type'].strip(),
            'engine_capacity': decimal.Decimal(row['engine_capacity']),
            'engine_power': int(row['engine_power']),
            'fuel': row['fuel'].strip(),
            'tank_size': int(row['tank_size']),
            'fuel_consumption': decimal.Decimal(row['fuel_consumption']),
            'transmission': row['transmission'].strip(),
            'drive': row['drive'].strip() or None,
            'abs': row['abs'].strip(),
            'ebd': row['ebd'].strip(),
            'esp': row['esp'].strip(),
            'driving_license_category': row['driving_license_category'].strip(),
            'seats': int(row['seats']),
            'number_of_doors': int(row['number_of_doors']) if row['number_of_doors'] else None,
            'air_conditioning': row['air_conditioning'].strip() or None,
            'interior': row['interior'].strip() or None,
            'roof': row['roof'].strip() or None,
            'powered_windows': int(row['powered_windows']) if row['powered_windows'] else None,
            'airbags': int(row['airbags']) if row['airbags'] else None,
            'side_wheel': row['side_wheel'].strip() or None,
            'cruise_control': row['cruise_control'].strip(),
            'rear_view_camera': row['rear_view_camera'].strip(),
            'parking_assist': row['parking_assist'].strip(),
            'thumbnail_url': row['thumbnail_url'].strip(),
        }
        return data


class MultimediaFeaturesImporter(BaseImporter):
    model = MultimediaFeatures

    def parse_row(self, row):
        car_instance = Cars.objects.get(id=int(row['car_id']))
        data = {
            'car': car_instance,
            'radio': row['radio'].strip(),
            'audio_cd': row['audio_cd'].strip(),
            'mp3': row['mp3'].strip(),
            'usb': row['usb'].strip(),
            'aux': row['aux'].strip(),
            'bluetooth': row['bluetooth'].strip(),
        }
        return data


class RequirementsImporter(BaseImporter):
    model = Requirements

    def parse_row(self, row):
        car_instance = Cars.objects.get(id=int(row['car_id']))
        data = {
            'car': car_instance,
            'mileage_limit': row['mileage_limit'].strip(),
            'deposit': row['deposit'].strip(),
            'franchise': row['franchise'].strip(),
        }
        return data


class CarImagesImporter(BaseImporter):
    model = CarImages

    def parse_row(self, row):
        car_instance = Cars.objects.get(id=int(row['car_id']))
        data = {
            'car': car_instance,
            'image_url': row['image_url'].strip(),
        }
        return data


class OptionalServicesImporter(BaseImporter):
    model = OptionalServices

    def parse_row(self, row):
        data = {
            'service_name': row['service_name'].strip(),
            'price': decimal.Decimal(row['price']) if row['price'] else None,
        }
        return data


class SeasonsImporter(BaseImporter):
    model = Seasons

    def parse_row(self, row):
        data = {
            'season_name': row['season_name'].strip(),
            'start_month': int(row['start_month']),
            'start_day': int(row['start_day']),
            'end_month': int(row['end_month']),
            'end_day': int(row['end_day']),
        }
        return data


class DurationsImporter(BaseImporter):
    model = Durations

    def parse_row(self, row):
        data = {
            'min_days': int(row['min_days']),
            'max_days': int(row['max_days']),
        }
        return data


class SeasonalPricingsImporter(BaseImporter):
    model = SeasonalPricings

    def parse_row(self, row):
        car_instance = Cars.objects.get(id=int(row['car_id']))
        season_instance = Seasons.objects.get(id=int(row['season_id']))
        duration_instance = Durations.objects.get(id=int(row['duration_id']))
        data = {
            'car': car_instance,
            'season': season_instance,
            'duration': duration_instance,
            'price': decimal.Decimal(row['price']),
        }
        return data


class LocationPercentageImporter(BaseImporter):
    model = LocationPercentage

    def parse_row(self, row):
        data = {
            'location_name': row['location_name'].strip(),
            'percentage': decimal.Decimal(row['percentage']),
        }
        return data


class Command(BaseCommand):
    """
    Django management command to import data for specified table.

    Arguments:
        --table: Specify the table name to import data for.
    """
    help = 'Imports data from CSV files into the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--table',
            type=str,
            help='Specify the table to import data for.'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting import...'))

        table = options.get('table')

        importer_mapping = {
            'cars': CarsImporter('core/data/cars.csv'),
            'multimedia_features': MultimediaFeaturesImporter('core/data/multimedia_features.csv'),
            'requirements': RequirementsImporter('core/data/requirements.csv'),
            'car_images': CarImagesImporter('core/data/car_images.csv'),
            'optional_services': OptionalServicesImporter('core/data/optional_services.csv'),
            'seasons': SeasonsImporter('core/data/seasons.csv'),
            'durations': DurationsImporter('core/data/durations.csv'),
            'seasonal_pricings': SeasonalPricingsImporter('core/data/seasonal_pricings.csv'),
            'location_percentage': LocationPercentageImporter('core/data/location_percentage.csv'),
        }

        try:
            with transaction.atomic():
                if table:
                    importer = importer_mapping.get(table)
                    if importer:
                        importer.import_data()
                    else:
                        self.stdout.write(self.style.ERROR(f"Unknown table '{table}'"))
                else:
                    for importer in importer_mapping.values():
                        importer.import_data()
            self.stdout.write(self.style.SUCCESS('Successfully imported data.'))
        except Exception as e:
            logger.error("Error during import: %s", e)
            self.stdout.write(self.style.ERROR(f"Error importing data: {e}"))
            raise
