from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import Classroom, User


class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'department', 'role', 'contact_no')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-select' if field.widget.__class__.__name__ == 'Select' else 'form-control'


class LoginForm(AuthenticationForm):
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
