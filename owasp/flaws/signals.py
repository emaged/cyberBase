import logging

from django.contrib.auth.signals import (
    user_logged_in,
    user_logged_out,
    user_login_failed,
)
from django.dispatch import receiver

logger = logging.getLogger(__name__)


@receiver(user_logged_in)
def log_login(sender, request, user, **kwargs):
    logger.info('Successful login: %r', user.username)


@receiver(user_logged_out)
def log_logout(sender, request, user, **kwargs):
    if user is not None:
        logger.info('Successful logout: %r', user.username)


@receiver(user_login_failed)
def log_failed_login(sender, credentials, request, **kwargs):
    logger.warning('Login failed: %r', credentials.get('username'))
