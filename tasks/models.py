from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Task(models.Model):

    TASK_TYPES = [
        ('assignment', 'Assignment'),
        ('project', 'Project'),
        ('exam', 'Exam'),
        ('study','Study')
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    task_type = models.CharField(max_length=20, choices=TASK_TYPES)
    deadline = models.DateTimeField()
    estimated_hours = models.FloatField()
    completed = models.BooleanField(default=False)

    def __str__(self):
        return self.title
    
    def priority(self):
        remaining_days = (self.deadline - timezone.now()).days

        if remaining_days <= 1:
            return "HIGH"
        elif remaining_days <= 3:
            return "MEDIUM"
        else:
            return "LOW"
        
    def daily_plan(self):
        remaining_days = (self.deadline.date() - timezone.now().date()).days

        if remaining_days <= 0:
            return f"URGENT: Do {self.estimated_hours} hours today"

        daily_hours = round(self.estimated_hours / remaining_days, 2)
        return f"Study {daily_hours} hrs/day for next {remaining_days} days"
   
    def is_due_today(self):
        return self.deadline.date() == timezone.now().date()

    def is_overdue(self):
        return self.deadline < timezone.now()
    
    def ai_score(self):
        score = 0
        now = timezone.now()

        if self.deadline < now:
            score += 100
        elif self.deadline.date() == now.date():
            score += 80
        elif self.deadline.date() == (now + timezone.timedelta(days=1)).date():
            score += 60

        if self.priority() == "HIGH":
            score += 40
        elif self.priority() == "MEDIUM":
            score += 20

        if self.estimated_hours >= 5:
            score += 20

        return score

