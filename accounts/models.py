from datetime import timedelta

from django.db import models
from django.utils import timezone

MAX_WRONG_TRIES = 5
MAX_WRONG_TRIES_PER_IP = 20
LOCKED_FOR = timedelta(minutes=15)


class LoginAttempt(models.Model):
    username = models.CharField(max_length=150)
    ip = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


def too_many_wrong_tries(username, ip):
    since = timezone.now() - LOCKED_FOR
    recent = LoginAttempt.objects.filter(created_at__gte=since)

    if recent.filter(username=username, ip=ip).count() >= MAX_WRONG_TRIES:
        return True
    if ip is not None and recent.filter(ip=ip).count() >= MAX_WRONG_TRIES_PER_IP:
        return True
    return False


def remember_wrong_try(username, ip):
    LoginAttempt.objects.create(username=username, ip=ip)

    too_old = timezone.now() - LOCKED_FOR
    LoginAttempt.objects.filter(created_at__lt=too_old).delete()


def forget_wrong_tries(username, ip):
    LoginAttempt.objects.filter(username=username, ip=ip).delete()


EMAIL_AGAIN_AFTER = timedelta(minutes=5)


class SentEmail(models.Model):
    email = models.EmailField()
    kind = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)


def email_sent_recently(email, kind):
    since = timezone.now() - EMAIL_AGAIN_AFTER
    return SentEmail.objects.filter(email=email.lower(), kind=kind, created_at__gte=since).exists()


def count_sent_recently(email, kind):
    since = timezone.now() - EMAIL_AGAIN_AFTER
    return SentEmail.objects.filter(email=email.lower(), kind=kind, created_at__gte=since).count()


def remember_sent_email(email, kind):
    SentEmail.objects.create(email=email.lower(), kind=kind)

    too_old = timezone.now() - EMAIL_AGAIN_AFTER
    SentEmail.objects.filter(created_at__lt=too_old).delete()
