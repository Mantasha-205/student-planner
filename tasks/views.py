from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.utils import timezone
from datetime import timedelta
from django.db.models.functions import TruncDate

from .models import Task
from .forms import TaskForm


def home(request):
    if request.user.is_authenticated:
        return redirect('task_list')
    return render(request, 'tasks/home.html')


@login_required
def task_list(request):
    now = timezone.now()
    today = now.date()
    today_end = now + timedelta(hours=24)

    # 🎯 Today's focus
    today_focus = Task.objects.filter(
        user=request.user,
        completed=False,
        deadline__date=today
    ).order_by('deadline').first()

    # 🔴 Overdue
    overdue_tasks = Task.objects.filter(
        user=request.user,
        completed=False,
        deadline__lt=now
    )

    # 🟡 Today
    today_tasks = Task.objects.filter(
        user=request.user,
        completed=False,
        deadline__gte=now,
        deadline__lte=today_end
    )

    # 🟢 Upcoming
    upcoming_tasks = Task.objects.filter(
        user=request.user,
        completed=False,
        deadline__gt=today_end
    )

    # 📊 Productivity
    total_tasks = Task.objects.filter(user=request.user).count()
    completed_count = Task.objects.filter(user=request.user, completed=True).count()
    pending_count = total_tasks - completed_count

    # 🔔 Phase 16 — Smart In-App Reminders
    reminders = []

    if overdue_tasks.exists():
        reminders.append({
            "type": "danger",
            "message": f"⚠ You have {overdue_tasks.count()} overdue task(s)."
        })

    if today_tasks.exists():
        reminders.append({
            "type": "warning",
            "message": f"📅 You have {today_tasks.count()} task(s) due today."
        })

    if today_focus:
        reminders.append({
            "type": "info",
            "message": f"🎯 Focus now on: {today_focus.title}"
        })

    # 📅 Weekly Insights
    week_start = now - timedelta(days=7)

    weekly_completed_tasks = Task.objects.filter(
        user=request.user,
        completed=True,
        deadline__gte=week_start
    )

    weekly_task_count = weekly_completed_tasks.count()
    weekly_hours = sum(task.estimated_hours for task in weekly_completed_tasks)

    # 🔥 PHASE 18 — DAILY STREAK LOGIC
    completed_dates = (
        Task.objects.filter(user=request.user, completed=True)
        .annotate(day=TruncDate('deadline'))
        .values_list('day', flat=True)
        .distinct()
    )

    completed_days_set = set(completed_dates)

    streak = 0
    streak_day = today

    while streak_day in completed_days_set:
        streak += 1
        streak_day -= timedelta(days=1)

    all_pending_tasks = Task.objects.filter(
        user=request.user,
        completed=False
    )

    recommended_task = None

    if all_pending_tasks.exists():
        recommended_task = max(
            all_pending_tasks,
            key=lambda task: task.ai_score()
        )

    context = {
        'total_tasks': total_tasks,
        'completed_count': completed_count,
        'pending_count': pending_count,

        'overdue_tasks': overdue_tasks,
        'today_tasks': today_tasks,
        'upcoming_tasks': upcoming_tasks,

        'today_focus': today_focus,
        'reminders': reminders,

        'weekly_task_count': weekly_task_count,
        'weekly_hours': weekly_hours,
        
        # 🔥 NEW
        'streak': streak,
        'recommended_task': recommended_task,
    }

    return render(request, 'tasks/task_list.html', context)


@login_required
def add_task(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            return redirect('task_list')
    else:
        form = TaskForm()

    return render(request, 'tasks/add_task.html', {'form': form})


@login_required
def complete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.completed = True
    task.save()
    return redirect('task_list')


@login_required
def completed_tasks(request):
    tasks = Task.objects.filter(user=request.user, completed=True)
    return render(request, 'tasks/completed_tasks.html', {'tasks': tasks})


def signup_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('task_list')
    else:
        form = UserCreationForm()

    return render(request, 'registration/signup.html', {'form': form})
