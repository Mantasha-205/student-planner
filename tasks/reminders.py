from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
from .models import Task


def send_deadline_reminders():
    now = timezone.now()
    upcoming_tasks = Task.objects.filter(
        completed=False,
        deadline__lte=now + timedelta(hours=24),
        deadline__gte=now
    )
    

    for task in upcoming_tasks:
        send_mail(
            subject='Task Reminder',
            message=f'Reminder: "{task.title}" is due soon!',
            from_email='mantasha205nasir@gmail.com',
            recipient_list=[task.user.email],
            fail_silently=False,
        )
