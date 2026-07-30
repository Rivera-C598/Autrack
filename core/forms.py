from datetime import datetime

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import Booking, Building, Classroom, Department, Report, User


class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'department', 'contact_no')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-select' if field.widget.__class__.__name__ == 'Select' else 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        # Public registration always creates a Teacher account. Admin role is
        # granted only by an existing admin via /admin/, never self-selected.
        user.role = 'T'
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ('name', 'head', 'field')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-select' if field.widget.__class__.__name__ == 'Select' else 'form-control'


class BuildingForm(forms.ModelForm):
    class Meta:
        model = Building
        fields = ('name', 'location')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class ClassroomForm(forms.ModelForm):
    class Meta:
        model = Classroom
        fields = ('building', 'department', 'room_number', 'capacity', 'status')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-select' if field.widget.__class__.__name__ == 'Select' else 'form-control'


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ('classroom', 'date', 'start_time', 'end_time', 'purpose')
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['classroom'].queryset = Classroom.objects.filter(status='active')
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-select' if field.widget.__class__.__name__ == 'Select' else 'form-control'

    def clean(self):
        cleaned_data = super().clean()
        classroom = cleaned_data.get('classroom')
        date = cleaned_data.get('date')
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if start_time and end_time:
            if start_time >= end_time:
                raise forms.ValidationError('End time must be after start time.')
            duration_minutes = (
                datetime.combine(date.min, end_time) - datetime.combine(date.min, start_time)
            ).total_seconds() / 60
            if duration_minutes < 30:
                raise forms.ValidationError('Bookings must be at least 30 minutes long.')

        if classroom and date and start_time and end_time:
            conflicts = Booking.objects.filter(
                classroom=classroom, date=date, status='confirmed',
                start_time__lt=end_time, end_time__gt=start_time,
            )
            if self.instance.pk:
                conflicts = conflicts.exclude(pk=self.instance.pk)
            if conflicts.exists():
                raise forms.ValidationError(
                    f'{classroom} is already booked on {date} during that time.'
                )

        return cleaned_data


class AdminUserCreateForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'department', 'contact_no', 'is_staff')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name == 'is_staff':
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-select' if field.widget.__class__.__name__ == 'Select' else 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        # Role is a leftover ERD field with no real behavior — Admin-ness is
        # is_staff (set above), everyone else is just "Teacher" in practice.
        user.role = 'T'
        if commit:
            user.save()
        return user


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('department', 'contact_no', 'is_staff', 'is_active')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name in ('is_staff', 'is_active'):
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-select' if field.widget.__class__.__name__ == 'Select' else 'form-control'


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'contact_no')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class ReportForm(forms.ModelForm):
    classrooms = forms.ModelMultipleChoiceField(
        queryset=Classroom.objects.all(),
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Report
        fields = ('report_type', 'description', 'classrooms')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['report_type'].widget.attrs['class'] = 'form-select'
        self.fields['description'].widget.attrs['class'] = 'form-control'
