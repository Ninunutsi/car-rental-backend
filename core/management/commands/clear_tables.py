# pylint: disable=W0718
"""
This module allows to clears database tables and reset index via Django management command.
"""
import logging
from django.core.management.base import BaseCommand
from django.db import transaction, connection
from core.models import (
    MultimediaFeatures, OptionalServices, Cars,
    CarImages, Seasons, Durations, SeasonalPricings,
    Requirements, Customers, LocationPercentage, Reservations, ReservationServices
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


class Command(BaseCommand):
    """
    Django management command to clear data from specified database tables.

    Arguments:
        --table: Specify the table name to clear data for.
    """
    help = 'Clears the data from specified tables'

    def add_arguments(self, parser):
        parser.add_argument(
            '--table',
            type=str,
            help='Specify the table to clear data for.'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting table clearing...'))

        table = options.get('table')

        # Mapping of allowed tables for the --table option
        ALLOWED_TABLES = {
            'multimedia_features': MultimediaFeatures,
            'cars': Cars,
            'optional_services': OptionalServices,
            'car_images': CarImages,
            'seasons': Seasons,
            'durations': Durations,
            'seasonal_pricings': SeasonalPricings,
            'requirements': Requirements,
            'reservations': Reservations,
            'customers': Customers,
            'location_percentage': LocationPercentage,
        }

        # All tables to be cleared when no specific table is provided
        ALL_TABLES = {
            'multimedia_features': MultimediaFeatures,
            'cars': Cars,
            'optional_services': OptionalServices,
            'car_images': CarImages,
            'seasons': Seasons,
            'durations': Durations,
            'seasonal_pricings': SeasonalPricings,
            'requirements': Requirements,
            'reservations': Reservations,
            'customers': Customers,
            'location_percentage': LocationPercentage,
            'reservationservices': ReservationServices
        }

        try:
            with transaction.atomic():
                if table:
                    model = ALLOWED_TABLES.get(table)
                    if model:
                        self.clear_table(model)
                    else:
                        self.stdout.write(self.style.ERROR(f"Unknown or unsupported table '{table}'"))
                        return
                else:
                    for model in ALL_TABLES.values():
                        self.clear_table(model)

                # Reset the primary key indexes for SQLite
                if connection.vendor == 'sqlite':
                    self.reset_sqlite_sequences(ALL_TABLES.values())
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Failed to clear tables: {e}"))
            raise
        else:
            self.stdout.write(self.style.SUCCESS('Successfully cleared tables.'))

    def clear_table(self, model):
        """
        Clears all data from the specified model's table.
        """
        try:
            model.objects.all().delete()
            logger.info(f"Cleared {model.__name__} table")
        except Exception as e:
            logger.error(f"Error clearing {model.__name__} table: {e}")
            raise

    def reset_sqlite_sequences(self, models):
        """
        Resets the auto-increment sequences for SQLite tables.
        """
        try:
            with connection.cursor() as cursor:
                for model in models:
                    table_name = model._meta.db_table
                    cursor.execute(f'DELETE FROM sqlite_sequence WHERE name="{table_name}";')
                    logger.info(f"Reset index for {table_name} table")
        except Exception as e:
            logger.error(f"Failed to reset index for tables: {e}")
            raise
