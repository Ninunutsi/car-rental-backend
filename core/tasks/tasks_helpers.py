import logging
import os

from django.contrib.auth import get_user_model
from django.core.mail import EmailMessage
from django.db.models import Prefetch
from django.template.loader import render_to_string
from premailer import transform

from core.models import Reservations, ReservationServices

logger = logging.getLogger('django')


def fetch_reservation(reservation_id):
    """
    Fetches the reservation details along with related services.
    """
    try:
        reservation = Reservations.objects.prefetch_related(
            Prefetch(
                'reservationservices_set',
                queryset=ReservationServices.objects.select_related('service'))
        ).get(id=reservation_id)
    except Reservations.DoesNotExist:
        logger.error("Reservation with ID %s does not exist.", reservation_id)
        raise

    rental_duration = (reservation.end_date - reservation.start_date).days

    return reservation, rental_duration


def get_admin_emails():
    """
    Retrieves the email addresses of all superusers.
    Returns:
        list: List of superuser email addresses.
    """
    admin_emails = list(
        get_user_model().objects.filter(is_superuser=True).values_list('email', flat=True)
    )
    return admin_emails


def render_email_content(context):
    """
    Renders the HTML content for the email using the provided context.
    Args:
        context (dict): Context data for rendering the template.
    Returns:
        str: Rendered HTML content with inlined CSS.
    """
    html_content = render_to_string('reservation_email.html', context)
    inlined_html = transform(html_content)
    return inlined_html


def create_email(reservation_id):
    """
    Creates an EmailMessage object with the provided content and recipients.
    """
    # Fetch reservation details
    reservation, rental_duration_days = fetch_reservation(reservation_id)

    # Prepare email context
    context = {
        'reservation': reservation,
        'rental_duration_days': rental_duration_days
    }

    # Get admin emails
    admin_emails = get_admin_emails()

    # Render email content
    inlined_html = render_email_content(context)

    email = EmailMessage(
        subject='Reservation Confirmation',
        body=inlined_html,
        from_email=os.getenv('DEFAULT_FROM_EMAIL'),
        to=[reservation.customer.email],
        bcc=admin_emails
    )
    email.content_subtype = 'html'
    return email
