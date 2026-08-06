from functools import wraps

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import connection, transaction, IntegrityError
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import (
    AdminUserCreateForm, BookingForm, BuildingForm, ClassroomForm, DepartmentForm,
    ProfileForm, ReportForm, RegisterForm, UserEditForm,
)
from .models import Booking, Classroom, Department, Building, Report, ReportDetail, User


def _dictfetchall(cursor):
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def teacher_required(view_func):
    """Teacher or Admin (staff/superuser) — for booking rooms."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not (request.user.role == 'T' or request.user.is_staff or request.user.is_superuser):
            messages.error(request, 'Teachers/Admins only.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """Admin (staff/superuser) only — for managing classroom inventory."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not (request.user.is_staff or request.user.is_superuser):
            messages.error(request, 'Admins only.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Account created. You can log in now.')
        return response


def dashboard(request):
    if not request.user.is_authenticated:
        return render(request, 'core/landing.html')
    if request.user.role == 'T' and not (request.user.is_staff or request.user.is_superuser):
        # Teachers don't manage inventory — send them straight to their
        # actual task instead of an admin-oriented stats page. (Only redirect
        # users who actually pass teacher_required, or this loops back here.)
        return redirect('classroom_availability')
    context = {
        'classroom_count': Classroom.objects.count(),
        'department_count': Department.objects.count(),
        'building_count': Building.objects.count(),
        'report_count': Report.objects.count(),
    }
    return render(request, 'core/dashboard.html', context)


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'core/profile.html', {'form': form})


# -------------------------
# User management views (admin only)
# -------------------------

@admin_required
def user_list(request):
    users = User.objects.select_related('department').order_by('username')
    return render(request, 'core/user_list.html', {'users': users})


@admin_required
def user_create(request):
    if request.method == 'POST':
        form = AdminUserCreateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'User created.')
            return redirect('user_list')
    else:
        form = AdminUserCreateForm()
    return render(request, 'core/user_form.html', {'form': form, 'title': 'Add User', 'is_create': True})


@admin_required
def user_update(request, pk):
    target = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=target)
        if form.is_valid():
            if target == request.user and not form.cleaned_data['is_staff']:
                # Don't let an admin strip their own staff access — they'd be
                # locked out with no one left able to restore it via the UI.
                form.add_error('is_staff', "You can't remove your own admin access.")
            else:
                form.save()
                messages.success(request, 'User updated.')
                return redirect('user_list')
    else:
        form = UserEditForm(instance=target)
    return render(request, 'core/user_form.html', {'form': form, 'title': f'Edit {target.username}', 'is_create': False})


@admin_required
def user_delete(request, pk):
    target = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        if target == request.user:
            messages.error(request, "You can't delete your own account.")
            return redirect('user_list')
        try:
            target.delete()
            messages.success(request, 'User deleted.')
        except ProtectedError:
            messages.error(request, 'Cannot delete: this user still has bookings or reports on record.')
        return redirect('user_list')
    return render(request, 'core/user_confirm_delete.html', {'target': target})


# -------------------------
# Department views
# -------------------------

@login_required
def department_list(request):
    departments = Department.objects.select_related('head').all()
    return render(request, 'core/department_list.html', {'departments': departments})


@admin_required
def department_create(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department created.')
            return redirect('department_list')
    else:
        form = DepartmentForm()
    return render(request, 'core/department_form.html', {'form': form, 'title': 'Add Department'})


@admin_required
def department_update(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated.')
            return redirect('department_list')
    else:
        form = DepartmentForm(instance=department)
    return render(request, 'core/department_form.html', {'form': form, 'title': 'Edit Department'})


@admin_required
def department_delete(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        try:
            department.delete()
            messages.success(request, 'Department deleted.')
        except ProtectedError:
            messages.error(request, 'Cannot delete: users are still assigned to this department.')
        return redirect('department_list')
    return render(request, 'core/department_confirm_delete.html', {'department': department})


# -------------------------
# Building views
# -------------------------

@login_required
def building_list(request):
    buildings = Building.objects.all()
    return render(request, 'core/building_list.html', {'buildings': buildings})


@admin_required
def building_create(request):
    if request.method == 'POST':
        form = BuildingForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Building created.')
            return redirect('building_list')
    else:
        form = BuildingForm()
    return render(request, 'core/building_form.html', {'form': form, 'title': 'Add Building'})


@admin_required
def building_update(request, pk):
    building = get_object_or_404(Building, pk=pk)
    if request.method == 'POST':
        form = BuildingForm(request.POST, instance=building)
        if form.is_valid():
            form.save()
            messages.success(request, 'Building updated.')
            return redirect('building_list')
    else:
        form = BuildingForm(instance=building)
    return render(request, 'core/building_form.html', {'form': form, 'title': 'Edit Building'})


@admin_required
def building_delete(request, pk):
    building = get_object_or_404(Building, pk=pk)
    if request.method == 'POST':
        try:
            building.delete()
            messages.success(request, 'Building deleted.')
        except ProtectedError:
            messages.error(request, 'Cannot delete: classrooms still belong to this building.')
        return redirect('building_list')
    return render(request, 'core/building_confirm_delete.html', {'building': building})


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


@admin_required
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


@admin_required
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


@admin_required
def classroom_delete(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk)
    if request.method == 'POST':
        try:
            with connection.cursor() as cursor:
                cursor.callproc('sp_delete_classroom', [classroom.id])
            messages.success(request, 'Classroom deleted.')
        except IntegrityError:
            messages.error(request, 'Cannot delete: this classroom still has bookings or reports referencing it.')
        return redirect('classroom_list')
    return render(request, 'core/classroom_confirm_delete.html', {'classroom': classroom})


# -------------------------
# Booking views
# -------------------------

@teacher_required
def booking_list(request):
    bookings = Booking.objects.filter(booked_by=request.user).select_related('classroom').order_by('-date', '-start_time')
    return render(request, 'core/booking_list.html', {'bookings': bookings})


@teacher_required
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk, booked_by=request.user)
    if request.method == 'POST':
        booking.status = 'cancelled'
        booking.save(update_fields=['status'])
        messages.success(request, 'Booking cancelled.')
        return redirect('booking_list')
    return render(request, 'core/booking_confirm_cancel.html', {'booking': booking})


# -------------------------
# Report views
# -------------------------

@teacher_required
def report_list(request):
    reports = Report.objects.select_related('user').prefetch_related('details__classroom').order_by('-generated_date')
    return render(request, 'core/report_list.html', {'reports': reports})


@teacher_required
def report_create(request):
    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                report = form.save(commit=False)
                report.user = request.user
                report.save()
                ReportDetail.objects.bulk_create([
                    ReportDetail(report=report, classroom=classroom)
                    for classroom in form.cleaned_data['classrooms']
                ])
            messages.success(request, 'Report submitted.')
            return redirect('report_list')
    else:
        form = ReportForm()
    return render(request, 'core/report_form.html', {'form': form})


@admin_required
def report_delete(request, pk):
    report = get_object_or_404(Report, pk=pk)
    if request.method == 'POST':
        report.delete()
        messages.success(request, 'Report deleted.')
        return redirect('report_list')
    return render(request, 'core/report_confirm_delete.html', {'report': report})


@teacher_required
def classroom_availability(request):
    """Combined check-availability + book-a-room page: picking a classroom
    and date shows what's already booked right there, and the same form
    books the free slot — no separate destination needed."""
    classroom_id = request.GET.get('classroom') or request.POST.get('classroom')
    date = request.GET.get('date') or request.POST.get('date')

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                d = form.cleaned_data
                # Re-check for conflicts inside the transaction, row-locked,
                # so two simultaneous submissions for the same slot can't both succeed.
                conflicts = Booking.objects.select_for_update().filter(
                    classroom=d['classroom'], date=d['date'], status='confirmed',
                    start_time__lt=d['end_time'], end_time__gt=d['start_time'],
                )
                if conflicts.exists():
                    form.add_error(None, f"{d['classroom']} was just booked for that time by someone else.")
                else:
                    booking = form.save(commit=False)
                    booking.booked_by = request.user
                    booking.save()
                    messages.success(request, 'Room booked.')
                    return redirect('booking_list')
    else:
        initial = {}
        if classroom_id:
            initial['classroom'] = classroom_id
        if date:
            initial['date'] = date
        form = BookingForm(initial=initial)

    bookings = []
    classroom = None
    if classroom_id and date:
        classroom = get_object_or_404(Classroom, pk=classroom_id)
        bookings = Booking.objects.filter(
            classroom=classroom, date=date, status='confirmed'
        ).order_by('start_time')

    return render(request, 'core/availability.html', {
        'form': form,
        'classrooms': Classroom.objects.filter(status='active'),
        'classroom': classroom,
        'date': date,
        'bookings': bookings,
    })
