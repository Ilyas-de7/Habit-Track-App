import json
from django.shortcuts import render, redirect
from .models import Habit, HabitLog
from datetime import date
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from datetime import date
from django.db.models.functions import TruncDate
from django.db.models import Count
from datetime import date, timedelta
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

def habit_list(request):

    if request.user.is_authenticated:
        habits = Habit.objects.filter(user=request.user)
    else:
        habits = []
    

    if request.user.is_authenticated:

        logs = (
            HabitLog.objects
            .filter(habit__user=request.user)
            .annotate(day=TruncDate('completed_at'))
            .values('day')
            .annotate(count=Count('id'))
            .order_by('day')
            )

    else:
        logs = []

    labels = []
    data = []

    for log in logs:
        labels.append(log['day'].strftime("%d %b"))
        data.append(log['count'])

    return render(
        request,
        'tasks/list.html',
        {
            'habits': habits,
            'labels': labels,
            'data': data
        }
    )


def add_habit(request):
    if request.method == "POST":
        name = request.POST.get("name")
        if not name:

            return render(
                request,
                'tasks/add.html',
                {
                    'error': 'Habit name cannot be empty'
                }
    )
        Habit.objects.create(name=name, user=request.user)
        return redirect('/')
    
    return render(request, 'tasks/add.html')


@login_required
def done_habit(request, habit_id):

    habit = Habit.objects.get(id=habit_id)

    today = date.today()

    if habit.last_done == today:
        return redirect('/')

    yesterday = today - timedelta(days=1)

    if habit.last_done == yesterday:
        habit.streak += 1

    else:
        habit.streak = 1

    habit.last_done = today

    habit.save()

    HabitLog.objects.create(
        habit=habit
    )

    return redirect('/')

def delete_habit(request, habit_id):
    habit = get_object_or_404(Habit, id=habit_id)
    habit.delete()
    return redirect('/')

@login_required
def assistant(request):

    response = ""

    if request.method == "POST":

        message = request.POST.get(
            "message"
        ).strip()

        lower_message = message.lower()

        if lower_message == "/start":

            response = (
                "🤖 Welcome to Habit Assistant!\n\n"
                "Commands:\n"
                "/add NAME\n"
                "/done NAME\n"
                "/delete NAME\n"
                "/list\n"
                "/stats\n"
                "/help"
            )

        elif lower_message == "/help":

            response = (
                "📚 Available commands:\n\n"
                "/add NAME\n"
                "/done NAME\n"
                "/delete NAME\n"
                "/list\n"
                "/stats"
            )

        elif lower_message.startswith("/add "):

            name = message[5:]

            if name.strip() == "":

                response = (
                    "Habit name cannot be empty."
                )

            else:

                Habit.objects.create(
                    name=name,
                    user=request.user
                )

                response = (
                    f"✅ Habit '{name}' added."
                )

        elif lower_message == "/list":

            habits_list = Habit.objects.filter(
                user=request.user
            )

            if habits_list:

                response = "📋 Your habits:\n"

                for habit in habits_list:

                    response += (
                        f"- {habit.name}\n"
                    )

            else:

                response = (
                    "You have no habits."
                )

        elif lower_message.startswith("/delete "):

            name = message[8:]

            habit = Habit.objects.filter(
                user=request.user,
                name=name
            ).first()

            if habit:

                habit.delete()

                response = (
                    f"❌ Habit '{name}' deleted."
                )

            else:

                response = (
                    "Habit not found."
                )

        elif lower_message.startswith("/done "):

            name = message[6:]

            habit = Habit.objects.filter(
                user=request.user,
                name=name
            ).first()

            if habit:

                today = date.today()

                if habit.last_done != today:

                    yesterday = today - timedelta(days=1)

                    if habit.last_done == yesterday:

                        habit.streak += 1

                    else:

                        habit.streak = 1

                    habit.last_done = today

                    habit.save()

                    HabitLog.objects.create(
                        habit=habit
                    )

                    response = (
                        f"🔥 Habit '{name}' completed!"
                    )

                else:

                    response = (
                        "Already completed today."
                    )

            else:

                response = (
                    "Habit not found."
                )

        elif lower_message == "/stats":

            habits_count = Habit.objects.filter(
                user=request.user
            ).count()

            logs_count = HabitLog.objects.filter(
                habit__user=request.user
            ).count()

            response = (
                f"📊 Statistics:\n"
                f"Total habits: {habits_count}\n"
                f"Completed habits: {logs_count}"
            )

        elif "add habit" in lower_message:

            response = (
                "Click Add Habit to create a new habit.\n"
                "The rule is the name cannot be null"
            )

        elif "streak" in lower_message:

            response = (
                "Your streak increases when you complete "
                "a habit every new day.\n"
                "You'll lose your whole streak after skipping a day"
            )

        elif "weekly activity" in lower_message:

            response = (
                "Weekly Activity shows how many habits "
                "you completed each day in a week.\n"
                "It's usefull to see your productivity"
            )

        elif "help" in lower_message:

            response = (
                "You can ask about:\n"
                "- adding habits\n"
                "- streaks\n"
                "- weekly activity\n"
                "- deleting habits\n"
                "- if you want me to do something type '/start'"
            )

        elif "delete habit" in lower_message:

            response = (
                "Press Delete button to remove a habit.\n"
                "Deleted habits cannot be recovered."
            )

        else:

            response = (
                "Sorry, I don't understand."
            )

    habits = Habit.objects.filter(
        user=request.user
    )

    logs = HabitLog.objects.filter(
        habit__user=request.user
    )

    return render(
        request,
        'tasks/list.html',
        {
            'habits': habits,
            'bot_response': response
        }
    )

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Account created successfully! Please login."
            )

            return redirect('/login/')

        else:
            messages.error(
                request,
                "Registration failed. Check the data."
            )

    else:
        form = UserCreationForm()

    return render(request, 'tasks/register.html', {'form': form})