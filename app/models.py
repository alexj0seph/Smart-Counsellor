import os
from django.db import models
from django.contrib.auth.models import AbstractUser


QUOTES = [
    "Be yourself; everyone else is already taken ― Oscar Wilde",
    "We are all in the gutter, but some of us are looking at the stars ― Oscar Wilde",
    "It is never too late to be what you might have been ― George Eliot",
    "There is no greater agony than bearing an untold story inside you ― Maya Angelou",
    "Life isn't about finding yourself. Life is about creating yourself ― George Bernard Shaw",
    "It’s no use going back to yesterday, because I was a different person then ― Lewis Carroll",
    "Who controls the past controls the future. Who controls the present controls the past ― George Orwell",
    "Whatever you are, be a good one ― Abraham Lincoln",
    "Always do what you are afraid to do ― Ralph Waldo Emerson",
    "Never let your sense of morals prevent you from doing what is right ― Isaac Asimov",
    "None but ourselves can free our minds ― Bob Marley",
]


class User(AbstractUser):
    pic = models.ImageField(upload_to="profiles/", default="profiles/default.png")

    USER_TYPES = [
        ("student", "Student"),
        ("counselor", "Counselor"),
    ]

    username = models.CharField(max_length=150, unique=True)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    type = models.CharField(max_length=10, choices=USER_TYPES)
    online = models.BooleanField(default=False)
    approved = models.BooleanField(default=True)
    phone = models.CharField(max_length=14)

    dob = models.DateField(null=True, blank=True)
    department = models.CharField(max_length=100, null=True, blank=True)
    semester = models.CharField(max_length=20, null=True, blank=True)
    student_class = models.CharField(max_length=50, null=True, blank=True)
    diseases = models.TextField(null=True, blank=True)
    allergies = models.TextField(null=True, blank=True)
    certificate = models.FileField(upload_to="certificates/", null=True, blank=True)

    # Address info (optional)
    street_address = models.CharField(max_length=255, null=True, blank=True)
    city = models.CharField(max_length=120, null=True, blank=True)
    state = models.CharField(max_length=120, null=True, blank=True)
    zip_code = models.CharField(max_length=20, null=True, blank=True)

    # Counselor Availability Fields (Stored as JSON strings)
    offline_availability = models.TextField(null=True, blank=True)
    online_availability = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.username


class Log(models.Model):
    user = models.ForeignKey("User", on_delete=models.CASCADE)
    date = models.DateTimeField()


def get_upload_path(instance, filename):
    return f"resources/{instance.counselor.username}/{filename}"


class Appointment(models.Model):
    student = models.ForeignKey(
        "User", on_delete=models.CASCADE, related_name="appointment_student"
    )
    counselor = models.ForeignKey(
        "User", on_delete=models.CASCADE, related_name="appointment_counselor"
    )
    title = models.CharField(max_length=120)
    reason = models.TextField(max_length=500)
    link = models.CharField(max_length=120)
    result = models.TextField(max_length=500)
    status = models.CharField(max_length=20, default="pending")
    date = models.DateTimeField()
    file = models.FileField(upload_to=get_upload_path, null=True)
    feelings = models.CharField(max_length=255, null=True, blank=True)
    
    # New appointment fields
    booking_type = models.CharField(max_length=10, default="offline")
    time = models.CharField(max_length=20, null=True, blank=True)
    reschedule_msg = models.TextField(max_length=500, null=True, blank=True)

    def filename(self):
        return os.path.basename(self.file.name)


class Task(models.Model):
    student = models.ForeignKey(
        "User", on_delete=models.CASCADE, related_name="task_student"
    )
    counselor = models.ForeignKey(
        "User", on_delete=models.CASCADE, related_name="task_counselor"
    )
    title = models.CharField(max_length=120)
    text = models.TextField(max_length=500)
    status = models.CharField(max_length=10, default="pending")
    date = models.DateTimeField(auto_now_add=True)
    student_note = models.TextField(max_length=1000, null=True, blank=True)
    student_file = models.FileField(upload_to="task_responses/", null=True, blank=True)


class Notify(models.Model):
    counselor = models.ForeignKey(
        "User", on_delete=models.CASCADE, related_name="notify_counselor"
    )
    text = models.CharField(max_length=120)
    date = models.DateTimeField(auto_now_add=True)
    seen = models.BooleanField(default=False)
    cleared = models.BooleanField(default=False)


class MoodEntry(models.Model):
    MOOD_CHOICES = [
        ("very_happy", "Very Happy"),
        ("happy", "Happy"),
        ("neutral", "Neutral"),
        ("sad", "Sad"),
        ("very_sad", "Very Sad"),
    ]

    student = models.ForeignKey("User", on_delete=models.CASCADE, related_name="moods")
    mood = models.CharField(max_length=20, choices=MOOD_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
