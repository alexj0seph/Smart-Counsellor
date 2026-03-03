from django import forms
from django.utils import timezone
from django.core.validators import RegexValidator

user_regex = RegexValidator(
    regex=r"^[a-zA-Z_\-]+$",
    message="Username may only contain letters, underscore, and hyphen",
    code="invalid_username",
)

name_regex = RegexValidator(
    regex=r"^[A-Za-z\s\.\-]+$",
    message="First name may contain only letters, spaces, and hyphens",
    code="invalid_first_name",
)

phone_regex = RegexValidator(
    regex=r"^\d{1,3} \d{10}$",
    message="Phone number must be entered in the format: '1[00] 1111111111'",
    code="invalid phone number",
)


class RegisterForm(forms.Form):
    username = forms.CharField(
        max_length=30,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Username"}
        ),
        validators=[user_regex],
    )
    first_name = forms.CharField(
        max_length=80,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "First Name"}
        ),
        validators=[name_regex],
    )
    last_name = forms.CharField(
        max_length=80,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Last Name"}
        ),
        validators=[name_regex],
    )
    email = forms.EmailField(
        max_length=254,
        widget=forms.EmailInput(
            attrs={"class": "form-control", "placeholder": "Email address"}
        ),
    )
    phone = forms.CharField(
        min_length=12,
        max_length=14,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Phone Number",
            }
        ),
        validators=[phone_regex],
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Password"}
        )
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Confirm Password"}
        )
    )
    dob = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date", "placeholder": "Date of Birth"}),
        label="Date of Birth"
    )
    
    DEPARTMENT_CHOICES = [
        ("EEE", "EEE"),
        ("ECE", "ECE"),
        ("CSE", "CSE"),
    ]
    department = forms.ChoiceField(
        required=False,
        choices=DEPARTMENT_CHOICES,
        widget=forms.RadioSelect(attrs={"class": "mr-1"}),
        label="Department"
    )
    
    SEMESTER_CHOICES = [(f"S{i}", f"S{i}") for i in range(1, 9)]
    SEMESTER_CHOICES.insert(0, ("", "Select Semester"))
    semester = forms.ChoiceField(
        required=False,
        choices=SEMESTER_CHOICES,
        widget=forms.Select(attrs={"class": "form-control"})
    )
    
    student_class = forms.CharField(
        required=False,
        max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Class (A, B, C, etc.)"})
    )
    
    diseases = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control tags-input", "placeholder": "Type disease and press Enter (Optional)"})
    )
    allergies = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control tags-input", "placeholder": "Type allergy and press Enter (Optional)"})
    )
    certificate = forms.FileField(
        required=False,
        widget=forms.ClearableFileInput(attrs={"class": "form-control", "accept": ".pdf,image/*"}),
        label="Certified Counselor Proof (Required for Counselors)"
    )

    def clean(self):
        cleaned = super().clean()
        pw = cleaned.get("password")
        cpw = cleaned.get("confirm_password")
        if pw and cpw and pw != cpw:
            self.add_error("confirm_password", "Passwords do not match.")
        return cleaned


class LoginForm(forms.Form):
    email = forms.EmailField(
        max_length=254,
        widget=forms.EmailInput(
            attrs={"class": "form-control", "placeholder": "Email address"}
        ),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Password"}
        )
    )


class SettingsForm(forms.Form):
    pic = forms.FileField(
        widget=forms.ClearableFileInput(
            attrs={"class": "form-control", "accept": "image/*"}
        ),
        label="Profile picture",
        required=False,
    )
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Username"}
        ),
    )
    first_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "First Name"}
        ),
    )
    last_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Last Name"}
        ),
    )

    # Academic info (for students)
    DEPARTMENT_CHOICES = [
        ("EEE", "EEE"),
        ("ECE", "ECE"),
        ("CSE", "CSE"),
    ]
    department = forms.ChoiceField(
        required=False,
        choices=DEPARTMENT_CHOICES,
        widget=forms.Select(attrs={"class": "form-control"}),
        label="Department",
    )

    SEMESTER_CHOICES = [(f"S{i}", f"S{i}") for i in range(1, 9)]
    SEMESTER_CHOICES.insert(0, ("", "Select Semester"))
    semester = forms.ChoiceField(
        required=False,
        choices=SEMESTER_CHOICES,
        widget=forms.Select(attrs={"class": "form-control"}),
        label="Semester",
    )

    student_class = forms.CharField(
        required=False,
        max_length=50,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Class (A, B, C, etc.)"}
        ),
        label="Class",
    )

    # Address info (optional)
    street_address = forms.CharField(
        required=False,
        max_length=255,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Street address"}
        ),
        label="Street Address",
    )
    city = forms.CharField(
        required=False,
        max_length=120,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "City"}),
        label="City",
    )
    state = forms.CharField(
        required=False,
        max_length=120,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "State"}),
        label="State",
    )
    zip_code = forms.CharField(
        required=False,
        max_length=20,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "ZIP Code"}),
        label="ZIP Code",
    )

    # Password change (optional)
    current_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Current password"}
        ),
        label="Current Password",
    )
    new_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "New password"}
        ),
        label="New Password",
    )
    confirm_new_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Confirm new password"}
        ),
        label="Confirm New Password",
    )

    OFFLINE_DAYS_CHOICES = [
        ("Monday", "Monday"), ("Tuesday", "Tuesday"), ("Wednesday", "Wednesday"),
        ("Thursday", "Thursday"), ("Friday", "Friday"), ("Saturday", "Saturday")
    ]
    offline_days = forms.MultipleChoiceField(
        choices=OFFLINE_DAYS_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Offline Days"
    )

    OFFLINE_HOURS_CHOICES = [
        ("9-10", "9 AM - 10 AM"), ("10-11", "10 AM - 11 AM"),
        ("11-12", "11 AM - 12 PM"), ("12-13", "12 PM - 1 PM"),
        ("13-14", "1 PM - 2 PM"), ("14-15", "2 PM - 3 PM"),
        ("15-16", "3 PM - 4 PM")
    ]
    offline_hours = forms.MultipleChoiceField(
        choices=OFFLINE_HOURS_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Offline Hours"
    )

    online_days = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Monday, Wednesday"}),
        label="Online Days"
    )

    online_hours = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., 6 PM - 8 PM, 9 PM - 10 PM"}),
        label="Online Hours"
    )


class AppointmentForm(forms.Form):
    date = forms.DateField(
        label="Date",
        widget=forms.DateInput(
            attrs={"type": "date", "class": "form-control"}
        )
    )
    REASON_CHOICES = [
        ("", "Choose..."),
        ("Academic issue", "Academic issue"),
        ("Relationship issue", "Relationship issue"),
        ("Family issue", "Family issue"),
        ("Financial issue", "Financial issue"),
        ("Others", "Others"),
    ]
    reason = forms.ChoiceField(
        label="Reason",
        choices=REASON_CHOICES,
        widget=forms.Select(
            attrs={"class": "form-control"}
        ),
    )
    feelings = forms.CharField(
        label="How do you feel?",
        max_length=255,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "e.g., Anxious, sad, overwhelmed...",
            }
        ),
    )
    
    BOOKING_TYPE_CHOICES = [
        ("offline", "Offline (at college)"),
        ("online", "Online"),
    ]
    booking_type = forms.ChoiceField(
        label="Booking Type",
        choices=BOOKING_TYPE_CHOICES,
        widget=forms.RadioSelect(attrs={"class": "mr-1"}),
        initial="offline"
    )

    time = forms.CharField(
        label="Time",
        max_length=20,
        widget=forms.Select(
            attrs={"class": "form-control"}
        )
    )

    def clean_date(self):
        date = self.cleaned_data.get("date")
        if not date:
            raise forms.ValidationError("Please provide a valid date.")
        if date < timezone.localtime().date():
            raise forms.ValidationError("The date cannot be in the past!")
        return date


class AppointmentFinishForm(forms.Form):
    result = forms.CharField(
        max_length=500,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "placeholder": "Session summary and results",
            }
        ),
    )
    file = forms.FileField(
        widget=forms.ClearableFileInput(
            attrs={"class": "form-control", "accept": "image/*,.pdf"}
        ),
        label="Mental Health Resource",
        required=False,
    )


class TaskAddForm(forms.Form):
    title = forms.CharField(
        max_length=120,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Title",
            }
        ),
    )
    text = forms.CharField(
        max_length=500,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "placeholder": "Details",
            }
        ),
    )
