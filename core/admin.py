from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Department, Building, Classroom, Report, ReportDetail, Booking


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Extra info', {'fields': ('department', 'role', 'contact_no')}),
    )
    list_display = ('username', 'first_name', 'last_name', 'role', 'department')


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'head', 'field')


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ('name', 'location')


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = ('room_number', 'building', 'department', 'capacity', 'status')
    list_filter = ('status', 'building', 'department')


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'report_type', 'generated_date')
    list_filter = ('report_type',)


@admin.register(ReportDetail)
class ReportDetailAdmin(admin.ModelAdmin):
    list_display = ('report', 'classroom')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('classroom', 'booked_by', 'date', 'start_time', 'end_time', 'status')
    list_filter = ('status', 'date', 'classroom')
