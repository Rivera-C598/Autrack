from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import RegisterForm
from .models import Classroom, Department, Building, Report


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Account created. You can log in now.')
        return response


@login_required
def dashboard(request):
    context = {
        'classroom_count': Classroom.objects.count(),
        'department_count': Department.objects.count(),
        'building_count': Building.objects.count(),
        'report_count': Report.objects.count(),
    }
    return render(request, 'core/dashboard.html', context)
