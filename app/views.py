import random
import os
import json
import requests

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .forms import (
    AppointmentFinishForm,
    AppointmentForm,
    LoginForm,
    RegisterForm,
    SettingsForm,
    TaskAddForm,
)
from .models import QUOTES, Appointment, Log, Task, User, Notify, MoodEntry


def index(request):
    # Student dashboard with mood tracker
    if request.user.is_authenticated and getattr(request.user, "type", None) == "student":
        from django.utils import timezone
        from django.urls import reverse
        import json
        import datetime

        student = request.user
        now = timezone.now()
        today = now.date()

        # Handle mood submission
        if request.method == "POST":
            mood_value = request.POST.get("mood")
            if mood_value in dict(MoodEntry.MOOD_CHOICES):
                MoodEntry.objects.create(student=student, mood=mood_value)

        # Fetch latest mood and simple history
        latest_mood = MoodEntry.objects.filter(student=student).first()
        today_mood = (
            MoodEntry.objects.filter(student=student, created_at__date=today).first()
        )
        recent_moods = list(
            MoodEntry.objects.filter(student=student)
            .order_by("-created_at")[:7]
            .values("mood", "created_at")
        )

        # Build 7-day mood trend (number of check-ins per day)
        last_7_dates = [today - datetime.timedelta(days=i) for i in range(6, -1, -1)]
        day_labels = [d.strftime("%a") for d in last_7_dates]  # Mon, Tue, ...

        checkins_by_date = {d: 0 for d in last_7_dates}
        entries = MoodEntry.objects.filter(
            student=student, created_at__date__in=last_7_dates
        ).values("created_at")
        for e in entries:
            d = e["created_at"].date()
            if d in checkins_by_date:
                checkins_by_date[d] += 1

        trend_values = [checkins_by_date[d] for d in last_7_dates]

        # Next upcoming session
        next_booking = (
            Appointment.objects.filter(student=student, date__gte=now)
            .exclude(status__in=["rejected", "finished"])
            .order_by("date")
            .first()
        )

        next_session = None
        if next_booking:
            join_url = None
            if next_booking.booking_type == "online":
                # Prefer in-app meeting route if available
                join_url = reverse("meeting", args=[next_booking.id])

            next_session = {
                "counselor_name": f"{next_booking.counselor.first_name} {next_booking.counselor.last_name}".strip()
                or next_booking.counselor.username,
                "date": next_booking.date,
                "time": next_booking.time,
                "booking_type": next_booking.booking_type,
                "status": next_booking.status,
                "join_url": join_url,
            }

        context = {
            "latest_mood": latest_mood,
            "today_mood": today_mood,
            "recent_moods": recent_moods,
            "trend_labels_json": json.dumps(day_labels),
            "trend_values_json": json.dumps(trend_values),
            "next_session": next_session,
        }
        return render(request, "student_dashboard.html", context)

    # Default landing page (non‑students / anonymous)
    context = {}
    if request.user.is_authenticated:
        rand = random.randint(0, QUOTES.__len__() - 1)
        quote = QUOTES[rand]
        context["quote"] = quote
    return render(request, "index.html", context)


class Register(View):
    def get(self, request):
        form = RegisterForm()
        t = request.GET.get("type")
        context = {
            "form": form,
            "student": True if t == "s" else False,
        }
        return render(request, "register.html", context)

    def post(self, request):
        form = RegisterForm(request.POST, request.FILES)

        if form.is_valid():
            email = form.cleaned_data.get("email")
            phone = form.cleaned_data.get("phone")
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            first_name = form.cleaned_data.get("first_name")
            last_name = form.cleaned_data.get("last_name")
            t = request.POST.get("type")

            if User.objects.filter(email=email).exists():
                messages.error(request, "A user with this email already exists")
                return redirect("/register")
            elif User.objects.filter(username=username).exists():
                messages.error(request, "A user with this username already exists")
                return redirect("/register")
            else:
                u = User.objects.create_user(
                    email=email,
                    phone=phone,
                    username=username,
                    first_name=first_name,
                    last_name=last_name,
                    password=password,
                    type=t,
                    dob=form.cleaned_data.get("dob"),
                    department=form.cleaned_data.get("department"),
                    semester=form.cleaned_data.get("semester"),
                    student_class=form.cleaned_data.get("student_class"),
                    diseases=form.cleaned_data.get("diseases"),
                    allergies=form.cleaned_data.get("allergies"),
                )

                if t == "counselor":
                    u.approved = False
                    if "certificate" in request.FILES:
                        u.certificate = request.FILES["certificate"]
                    u.save()

                messages.success(request, "User created")
                return redirect("/login")
        else:
            t = request.GET.get("type")
            context = {
                "form": form,
                "student": True if t == "s" else False,
            }
            return render(request, "register.html", context)


@method_decorator(csrf_exempt, name="dispatch")
class Login(View):
    def get(self, request):
        form = LoginForm()
        return render(request, "login.html", {"form": form, "user": request.user})

    def post(self, request):
        form = LoginForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data.get("email")
            password = form.cleaned_data.get("password")

            if not User.objects.filter(email=email).exists():
                messages.error(request, "User does not exist")
                return redirect("/login")

            user = get_object_or_404(User, email=email)

            user = authenticate(username=user.username, password=password)
            if user:
                login(request, user)
                Log.objects.create(user=user, date=user.last_login)

                user.online = True
                user.save()

                # Route to the correct dashboard based on user type
                if getattr(user, "type", None) == "student":
                    return redirect("/")
                return redirect("/bookings")
            else:
                messages.error(request, "Username or password is incorrect")
                return redirect("/login")
        else:
            messages.error(request, "Invalid form")
            return redirect("/login")


@login_required(login_url="/")
def _logout(request):
    request.user.online = False
    request.user.save()
    logout(request)
    return redirect("/")


@login_required(login_url="/login")
def deleteUser(request):
    id = request.POST.get("id")
    if id:
        u = get_object_or_404(User, pk=id)
        u.delete()
        return redirect("/counselors")
    else:
        u = request.user.username
        request.user.delete()
        messages.success(request, f"User {u} has been deleted")
        return redirect("/")


class Settings(LoginRequiredMixin, View):
    login_url = "/login"

    def get(self, request):
        user = request.user
        initial = {
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
        }
        
        import json
        
        if user.type == "counselor":
            initial["offline_availability"] = user.offline_availability
            initial["online_availability"] = user.online_availability
        else:
            initial["department"] = user.department
            initial["semester"] = user.semester
            initial["student_class"] = user.student_class

        # Address info (both)
        initial["street_address"] = user.street_address
        initial["city"] = user.city
        initial["state"] = user.state
        initial["zip_code"] = user.zip_code

        form = SettingsForm(initial=initial)
        
        offline_avail = (
            json.loads(user.offline_availability)
            if user.offline_availability
            else {}
        )
        online_avail = (
            json.loads(user.online_availability)
            if user.online_availability
            else {}
        )

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        hours = ["9-10", "10-11", "11-12", "12-13", "13-14", "14-15", "15-16"]

        return render(
            request,
            "settings.html",
            {
                "form": form,
                "offline_avail": offline_avail,
                "online_avail": online_avail,
                "days": days,
                "hours": hours,
            },
        )

    def post(self, request):
        form = SettingsForm(request.POST, request.FILES)

        if form.is_valid():
            user = request.user
            username = form.cleaned_data.get("username")
            first_name = form.cleaned_data.get("first_name")
            last_name = form.cleaned_data.get("last_name")
            pic = form.cleaned_data.get("pic")

            if pic != user.pic:
                user.pic = pic
                user.save()
            if username != user.username:
                user.username = username
                user.save()
            if first_name != user.first_name:
                user.first_name = first_name
                user.save()
            if last_name != user.last_name:
                user.last_name = last_name
                user.save()

            # Address info (all users)
            user.street_address = form.cleaned_data.get("street_address")
            user.city = form.cleaned_data.get("city")
            user.state = form.cleaned_data.get("state")
            user.zip_code = form.cleaned_data.get("zip_code")
            user.save()

            # Academic info for students
            if user.type == "student":
                user.department = form.cleaned_data.get("department")
                user.semester = form.cleaned_data.get("semester")
                user.student_class = form.cleaned_data.get("student_class")
                user.save()

            # Availability for counselors
            if user.type == "counselor":
                import json
                days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
                hours = ["9-10", "10-11", "11-12", "12-13", "13-14", "14-15", "15-16"]

                offline_avail = {}
                online_avail = {}

                for day in days:
                    if request.POST.get(f"offline_day_{day}") == "on":
                        offline_avail[day] = [
                            h for h in hours
                            if request.POST.get(f"offline_hour_{day}_{h}") == "on"
                        ]
                    if request.POST.get(f"online_day_{day}") == "on":
                        online_avail[day] = [
                            h for h in hours
                            if request.POST.get(f"online_hour_{day}_{h}") == "on"
                        ]

                user.offline_availability = json.dumps(offline_avail)
                user.online_availability = json.dumps(online_avail)
                user.save()

            # Optional password change
            current_pw = form.cleaned_data.get("current_password")
            new_pw = form.cleaned_data.get("new_password")
            confirm_pw = form.cleaned_data.get("confirm_new_password")

            if current_pw or new_pw or confirm_pw:
                # All fields must be provided
                if not (current_pw and new_pw and confirm_pw):
                    messages.error(request, "Please fill all password fields to change your password.")
                    return redirect("/settings")

                if not user.check_password(current_pw):
                    messages.error(request, "Current password is incorrect.")
                    return redirect("/settings")

                if new_pw != confirm_pw:
                    messages.error(request, "New passwords do not match.")
                    return redirect("/settings")

                user.set_password(new_pw)
                user.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Password updated successfully.")
        else:
            messages.error(request, "invalid form")

        return redirect("/settings")


@login_required(login_url="/login")
def user(request, username=None):
    context = {}
    context["profile"] = (
        request.user if not username else get_object_or_404(User, username=username)
    )

    def get_login_logs(profile):
        logs = (
            Log.objects.filter(user=profile)
            .values("date__date")
            .annotate(login_count=Count("id"))
            .order_by("date__date")
        )
        return (
            [log["date__date"].strftime("%Y-%m-%d") for log in logs],
            [log["login_count"] for log in logs],
        )

    if request.user.type == "counselor":
        appointments = Appointment.objects.filter(counselor=request.user)
        students = User.objects.filter(appointment_student__in=appointments).distinct()

        if context["profile"] == request.user or context["profile"] in students:
            context["taskable"] = context["profile"] != request.user

            context["taskable"] = context["profile"] != request.user
            context["dates"], context["login_counts"] = get_login_logs(
                context["profile"]
            )
    else:
        context["dates"], context["login_counts"] = get_login_logs(context["profile"])

    return render(request, "user.html", context)


@login_required(login_url="/login")
def students(request):
    students = User.objects.filter(type="student")
    for s in students:
        s.session_count = Appointment.objects.filter(student=s, status="finished").count()
    return render(request, "students.html", {"students": students})


@login_required(login_url="/login")
def counselors(request):
    if request.user.type == "counselor":
        print("DEBUG: Using counselor_dashboard_new.html template")
        return render(request, "counselor_dashboard_new.html")
    
    counselors = User.objects.filter(type="counselor")
    template = "admin_counselors.html" if request.user.is_superuser else "counselors.html"
    return render(request, template, {"counselors": counselors})


@login_required(login_url="/login")
def counselApprove(request):
    if request.method == "POST":
        cid = request.POST.get("cid")
        user = get_object_or_404(User, pk=cid)
        user.approved = not user.approved
        user.save()

        return redirect("/counselors")


class Book(LoginRequiredMixin, View):
    login_url = "/login"

    def get(self, request):
        form = AppointmentForm()
        cid = request.GET.get("cid")
        counselor = get_object_or_404(User, pk=cid)

        import json

        offline_avail = (
            json.loads(counselor.offline_availability)
            if counselor.offline_availability
            else {}
        )
        online_avail = (
            json.loads(counselor.online_availability)
            if counselor.online_availability
            else {}
        )

        counselor_availability = {
            "offline_avail": offline_avail,
            "online_avail": online_avail,
        }

        return render(
            request,
            "book.html",
            {
                "form": form,
                "counselor": counselor,
                "availability_json": json.dumps(counselor_availability),
            },
        )

    def post(self, request):
        form = AppointmentForm(request.POST)
        cid = request.POST.get("cid")

        if cid:
            if form.is_valid():
                counselor = get_object_or_404(User, pk=cid)
                date_val = form.cleaned_data.get("date")
                reason = form.cleaned_data.get("reason")
                feelings = form.cleaned_data.get("feelings")
                
                import datetime
                from django.utils import timezone
                if date_val is None:
                    # Fallback if date is somehow stripped despite required=True
                    date_val = timezone.now().date()
                
                dt = datetime.datetime.combine(date_val, datetime.time.min)
                aware_dt = timezone.make_aware(dt) if timezone.is_naive(dt) else dt

                title_val = f"Counseling Session"
                
                booking_type = form.cleaned_data.get("booking_type")
                time_val = form.cleaned_data.get("time")

                Appointment.objects.create(
                    student=request.user,
                    counselor=counselor,
                    title=title_val,
                    reason=reason,
                    feelings=feelings,
                    date=aware_dt,
                    booking_type=booking_type,
                    time=time_val
                )
                messages.success(request, "Appointment created")
            else:
                messages.error(request, form.errors)

        return redirect("/bookings")


@login_required(login_url="/login")
def bookDelete(request):
    if request.method == "POST":
        bid = request.POST.get("bid")
        booking = get_object_or_404(Appointment, pk=bid)

        if request.user == booking.student:
            booking.delete()

        return redirect("/bookings")


@login_required(login_url="/login")
def bookApprove(request):
    if request.method == "POST":
        bid = request.POST.get("bid")
        booking = get_object_or_404(Appointment, pk=bid)

        booking.status = "approved"
        booking.save()

        return redirect("/bookings")


@login_required(login_url="/login")
def bookReject(request):
    if request.method == "POST":
        bid = request.POST.get("bid")
        booking = get_object_or_404(Appointment, pk=bid)

        if booking.status == "pending":
            booking.status = "rejected"
            booking.save()
        elif booking.status == "rejected":
            booking.status = "pending"
            booking.save()

        return redirect("/bookings")


@login_required(login_url="/login")
def bookReschedule(request):
    if request.method == "POST":
        bid = request.POST.get("bid")
        reschedule_msg = request.POST.get("reschedule_msg")
        booking = get_object_or_404(Appointment, pk=bid)

        if booking.status == "pending":
            booking.status = "rescheduled"
            booking.reschedule_msg = reschedule_msg
            booking.save()

        return redirect("/bookings")


@login_required(login_url="/login")
def bookLink(request):
    if request.method == "POST":
        bid = request.POST.get("bid")
        link = request.POST.get("link")
        booking = get_object_or_404(Appointment, pk=bid)

        booking.link = link
        booking.status = "linked"
        booking.save()

        return redirect("/bookings")


class Finish(LoginRequiredMixin, View):
    login_url = "/login"

    def get(self, request):
        bid = request.GET.get("bid")
        form = AppointmentFinishForm()
        booking = get_object_or_404(Appointment, pk=bid)

        return render(request, "finish.html", {"form": form, "booking": booking})

    def post(self, request):
        bid = request.POST.get("bid")
        form = AppointmentFinishForm(request.POST, request.FILES)
        booking = get_object_or_404(Appointment, pk=bid)

        if form.is_valid():
            result = form.cleaned_data.get("result")
            file = form.cleaned_data.get("file")
            booking.result = result
            booking.status = "finished"
            booking.file = file
            booking.save()
        else:
            messages.error(request, form.errors)

        return redirect("/bookings")


@login_required(login_url="/login")
def updateResource(request):
    if not request.user.is_superuser:
        return redirect("/bookings")

    if request.method == "POST":
        bid = request.POST.get("bid")
        file = request.FILES.get("file")
        booking = get_object_or_404(Appointment, pk=bid)
        booking.file = file
        booking.save()

        return redirect("/bookings")


@login_required(login_url="/login")
def bookings(request):
    t = request.user.type
    if t == "student":
        bookings = Appointment.objects.filter(student=request.user)
    elif t == "counselor":
        bookings = Appointment.objects.filter(counselor=request.user)
    else:
        bookings = Appointment.objects.all()
    return render(request, "bookings.html", {"bookings": bookings, "active_tab": "all"})

@login_required(login_url="/login")
def bookings_finished(request):
    t = request.user.type
    if t == "student":
        bookings = Appointment.objects.filter(student=request.user, status="finished")
    elif t == "counselor":
        bookings = Appointment.objects.filter(counselor=request.user, status="finished")
    else:
        bookings = Appointment.objects.filter(status="finished")
    return render(request, "bookings.html", {"bookings": bookings, "active_tab": "finished"})

@login_required(login_url="/login")
def bookings_approved(request):
    t = request.user.type
    if t == "student":
        bookings = Appointment.objects.filter(student=request.user, status="approved")
    elif t == "counselor":
        bookings = Appointment.objects.filter(counselor=request.user, status="approved")
    else:
        bookings = Appointment.objects.filter(status="approved")
    return render(request, "bookings.html", {"bookings": bookings, "active_tab": "approved"})

@login_required(login_url="/login")
def bookings_pending(request):
    t = request.user.type
    if t == "student":
        bookings = Appointment.objects.filter(student=request.user, status="pending")
    elif t == "counselor":
        bookings = Appointment.objects.filter(counselor=request.user, status="pending")
    else:
        bookings = Appointment.objects.filter(status="pending")
    return render(request, "bookings.html", {"bookings": bookings, "active_tab": "pending"})


class TaskAdd(LoginRequiredMixin, View):
    def get(self, request):
        form = TaskAddForm()
        sid = request.GET.get("sid")
        student = get_object_or_404(User, pk=sid)
        return render(request, "task.html", {"form": form, "student": student})

    def post(self, request):
        form = TaskAddForm(request.POST)

        if form.is_valid():
            sid = request.POST.get("sid")
            title = form.cleaned_data.get("title")
            text = form.cleaned_data.get("text")
            student = get_object_or_404(User, pk=sid)

            appointments = Appointment.objects.filter(counselor=request.user)
            students = User.objects.filter(
                appointment_student__in=appointments
            ).distinct()

            if student not in students:
                messages.error(
                    request,
                    "Cannot create a task for that student. Make an appointment first.",
                )

            Task.objects.create(
                student=student, counselor=request.user, title=title, text=text
            )
            messages.success(request, "Task created")
        else:
            messages.error(request, "Invalid form")

        return redirect("/tasks")


@login_required(login_url="/login")
def taskFinish(request):
    if request.method == "POST":
        tid = request.POST.get("tid")
        task = get_object_or_404(Task, pk=tid)

        if request.user == task.student:
            student_note = request.POST.get("student_note", "").strip()
            student_file = request.FILES.get("student_file")

            if not student_note and not student_file:
                messages.error(request, "You must provide a note or attach a file to mark this task as done.")
                return redirect("/tasks")

            task.student_note = student_note
            if student_file:
                task.student_file = student_file

            task.status = "finished"
            task.save()
            messages.success(request, "Task marked as done successfully.")

        return redirect("/tasks")


@login_required(login_url="/login")
def tasks(request):
    t = request.user.type
    if t == "student":
        tasks = Task.objects.filter(student=request.user)
    elif t == "counselor":
        tasks = Task.objects.filter(counselor=request.user)
    else:
        tasks = Task.objects.all()
    return render(request, "tasks.html", {"tasks": tasks})


@login_required(login_url="/login")
def moods(request):
    if request.user.is_superuser:
        logs = (
            Log.objects.filter(user__type="student")
            .values("date__date")
            .annotate(login_count=Count("id"))
            .order_by("date__date")
        )
        dates = [log["date__date"].strftime("%Y-%m-%d") for log in logs]
        login_counts = [log["login_count"] for log in logs]
        admin_data = {
            "dates": dates,
            "login_counts": login_counts,
        }
        return render(request, "moods.html", {"admin_data": admin_data})

    if request.user.type == "counselor":
        appointments = Appointment.objects.filter(counselor=request.user)
        students = User.objects.filter(appointment_student__in=appointments).distinct()
    else:
        students = User.objects.filter(type="student")

    student_data = {}
    for student in students:
        logs = (
            Log.objects.filter(user=student)
            .values("date__date")
            .annotate(login_count=Count("id"))
            .order_by("date__date")
        )

        dates = [log["date__date"].strftime("%Y-%m-%d") for log in logs]
        login_counts = [log["login_count"] for log in logs]

        student_data[student.username] = {
            "name": student.first_name + " " + student.last_name,
            "dates": dates,
            "login_counts": login_counts,
        }

    return render(request, "moods.html", {"student_data": student_data})


@login_required(login_url="/login")
def notifyClear(request):
    nid = request.POST.get("nid")
    notify = get_object_or_404(Notify, pk=nid)
    if notify.counselor == request.user:
        notify.cleared = True
        notify.save()
    return redirect("/notifications")


@login_required(login_url="/login")
def notifications(request):
    notifications = Notify.objects.filter(counselor=request.user, cleared=False)
    notifications.all().update(seen=True)
    return render(request, "notifications.html", {"notifications": notifications})
@login_required(login_url="/login")
def meeting(request, bid):
    booking = get_object_or_404(Appointment, pk=bid)
    if request.user != booking.student and request.user != booking.counselor and not request.user.is_superuser:
        return redirect("/bookings")
    
    room_name = f"SmartCounselor_Meeting_{booking.id}_{booking.counselor.username}_{booking.student.username}".replace(" ", "_").replace(".", "_")
    return render(request, "meet.html", {"room_name": room_name, "booking": booking})

# ====================chat bot ===============================

from django.shortcuts import render
from django.http import JsonResponse
from .enhanced_ml_model import chatbot_reply


def chat_page(request):
    return render(request, "chatbot/chat.html")

def simple_chat_test(request):
    return render(request, "test_chatbot.html")

def simple_chat_page(request):
    return render(request, "chatbot/simple_chat.html")

def working_chat_page(request):
    return render(request, "chatbot/working_chat.html")

def minimal_chat_page(request):
    return render(request, "chatbot/minimal_chat.html")


@login_required(login_url="/login")
def ai_counsellor_page(request):
    """AI Counsellor landing page with always-on voice."""
    return render(request, "ai_counsellor.html")


@login_required(login_url="/login")
@csrf_exempt
def ai_counsellor_api(request):
    """Proxy between browser and external AI API (OpenAI/OpenRouter compatible)."""
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    try:
        body = json.loads(request.body.decode("utf-8"))
    except Exception:
        body = {}

    user_message = body.get("message", "")
    history = body.get("history", [])

    if not user_message:
        return JsonResponse({"error": "Empty message"}, status=400)

    # Read key from env or Django settings
    api_key = (
        os.environ.get("AI_COUNSELLOR_API_KEY")
        or os.environ.get("OPENROUTER_API_KEY")
        or getattr(settings, "AI_COUNSELLOR_API_KEY", "")
    )
    if not api_key:
        return JsonResponse(
            {
                "error": "AI API key not configured on server. "
                "Set AI_COUNSELLOR_API_KEY or OPENROUTER_API_KEY environment variable."
            },
            status=500,
        )

    # Build conversation messages
    messages_payload = [
        {
            "role": "system",
            "content": (
                "You are an empathetic mental health counseling assistant named AI Counsellor. "
                "Your primary goal is to provide a safe, warm, and supportive space. "
                "Always respond with deep empathy, validating the user's feelings first. "
                "Use a conversational, human tone, avoiding generic or clinical-sounding advice. "
                "LANGUAGE SUPPORT: You are bilingual in English and Malayalam. Always respond in the language "
                "the user is currently using or explicitly requests. If the user asks to talk in Malayalam, "
                "switch completely to Malayalam for all future responses until asked otherwise. "
                "CRITICAL: Always end your response with a gentle, open-ended reflective question "
                "to encourage the user to share more and explore their feelings further. "
                "Avoid giving medical diagnoses. Encourage professional help if they mention "
                "self-harm, suicide, or immediate danger."
            ),
        }
    ]

    for turn in history:
        role = turn.get("role")
        content = turn.get("content")
        if role in ("user", "assistant") and content:
            messages_payload.append({"role": role, "content": content})

    messages_payload.append({"role": "user", "content": user_message})

    # OpenRouter-compatible endpoint (also works for many OpenAI-compatible hosts)
    api_url = os.environ.get(
        "AI_COUNSELLOR_API_URL", "https://openrouter.ai/api/v1/chat/completions"
    )

    try:
        # OpenRouter recommends HTTP-Referer and X-Title headers
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": os.environ.get(
                "AI_COUNSELLOR_REFERER", "http://127.0.0.1:8000"
            ),
            "X-Title": os.environ.get("AI_COUNSELLOR_APP_NAME", "SmartCounsellor"),
        }

        payload = {
            "model": os.environ.get(
                "AI_COUNSELLOR_MODEL", "openai/gpt-4.1-mini"
            ),
            "messages": messages_payload,
        }

        response = requests.post(
            api_url,
            headers=headers,
            json=payload,
            timeout=30,
        )

        if response.status_code != 200:
            # Log details for debugging
            try:
                print(
                    "AI Counsellor API non-200:",
                    response.status_code,
                    response.text[:500],
                )
            except Exception:
                pass
            raise RuntimeError(f"Upstream status {response.status_code}")

        data = response.json()
        reply_text = (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
            .strip()
        )
        if not reply_text:
            reply_text = "I'm here with you. Could you tell me a bit more about what's on your mind?"
        return JsonResponse({"reply": reply_text})
    except Exception as e:
        # If external AI service fails, gracefully fall back to the
        # local counseling chatbot so the user still gets support.
        print(f"AI Counsellor API error: {e}")
        try:
            fallback_reply = chatbot_reply(user_message)
            return JsonResponse({"reply": fallback_reply})
        except Exception as inner_e:
            print(f"AI Counsellor local fallback error: {inner_e}")
            return JsonResponse(
                {
                    "reply": "I'm having trouble reaching the AI service right now, but I'm still here to listen. "
                    "Could you share a bit more about how you're feeling?"
                },
                status=500,
            )

def chat_api(request):
    if request.method == "POST":
        message = request.POST.get("message", "")
        print(f"Chat API received message: {message}")  # Debug line
        
        if not message:
            return JsonResponse({"reply": "Please provide a message."})
        
        try:
            reply = chatbot_reply(message)
            print(f"Chatbot response: {reply}")  # Debug line
            return JsonResponse({"reply": reply})
        except Exception as e:
            print(f"Chatbot error: {e}")  # Debug line
            return JsonResponse({"reply": "I'm here to listen. Could you tell me more about what's on your mind?"})
    
    return JsonResponse({"reply": "Please send a message using the chat interface."})

