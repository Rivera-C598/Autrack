from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import connection
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import ClassroomForm, RegisterForm
from .models import Classroom, Department, Building, Report


def _dictfetchall(cursor):
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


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


# -------------------------
# Classroom views
# -------------------------

@login_required
def classroom_list(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM vw_classrooms_active")
        active = _dictfetchall(cursor)
        cursor.execute("SELECT * FROM vw_classrooms_inactive")
        inactive = _dictfetchall(cursor)
    return render(request, 'core/classroom_list.html', {'active': active, 'inactive': inactive})


@login_required
def classroom_create(request):
    if request.method == 'POST':
        form = ClassroomForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            with connection.cursor() as cursor:
                cursor.callproc('sp_create_classroom', [
                    d['building'].id,
                    d['department'].id if d['department'] else None,
                    d['room_number'],
                    d['capacity'],
                    d['status'],
                ])
            messages.success(request, 'Classroom created.')
            return redirect('classroom_list')
    else:
        form = ClassroomForm()
    return render(request, 'core/classroom_form.html', {'form': form, 'title': 'Add Classroom'})


@login_required
def classroom_update(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk)
    if request.method == 'POST':
        form = ClassroomForm(request.POST, instance=classroom)
        if form.is_valid():
            d = form.cleaned_data
            with connection.cursor() as cursor:
                cursor.callproc('sp_update_classroom', [
                    classroom.id,
                    d['building'].id,
                    d['department'].id if d['department'] else None,
                    d['room_number'],
                    d['capacity'],
                    d['status'],
                ])
            messages.success(request, 'Classroom updated.')
            return redirect('classroom_list')
    else:
        form = ClassroomForm(instance=classroom)
    return render(request, 'core/classroom_form.html', {'form': form, 'title': 'Edit Classroom'})


@login_required
def classroom_delete(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk)
    if request.method == 'POST':
        with connection.cursor() as cursor:
            cursor.callproc('sp_delete_classroom', [classroom.id])
        messages.success(request, 'Classroom deleted.')
        return redirect('classroom_list')
    return render(request, 'core/classroom_confirm_delete.html', {'classroom': classroom})
