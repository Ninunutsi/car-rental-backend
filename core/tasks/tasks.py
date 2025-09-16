# pylint: disable=W0718
"""
This module handles background tasks related to sending emails for reservation confirmations.
"""
import logging
from smtplib import SMTPException
from background_task import background

from .tasks_helpers import create_email
from core.models import Reservations

logger = logging.getLogger('django')


@background
def send_reservation_email(reservation_id):
    """
    Sends a reservation confirmation email asynchronously.
    The email includes both the customer and superusers as recipients.
    """
    
    try:
        email = create_email(reservation_id)
        email.send()
    except Reservations.DoesNotExist:
        logger.warning("Skipping email: Reservation ID %s does not exist.", reservation_id)
        return
    except SMTPException as e:
        logger.error(
            "SMTP error occurred while sending reservation email %s: %s", reservation_id, e
        )
        raise
    except Exception as e:
        logger.error("Unexpected Error oocured while sending reservation email %s: %s", reservation_id, e)
        raise
