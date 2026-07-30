from django.contrib.auth.models import AbstractUser
from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=100)
    head = models.ForeignKey(
        'User', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='headed_department',
    )
    field = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    # Admin-ness is Django's built-in is_staff/is_superuser, not a role value here
    # (avoids having two separate, easily-out-of-sync notions of "admin").
    ROLE_CHOICES = (('S', 'Student'), ('T', 'Teacher'))
    department = models.ForeignKey(
        Department, null=True, blank=True,
        on_delete=models.PROTECT, related_name='users',
    )
    role = models.CharField(max_length=1, choices=ROLE_CHOICES, null=True, blank=True)
    contact_no = models.CharField(max_length=20, null=True, blank=True)


class Building(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=150, null=True, blank=True)

    def __str__(self):
        return self.name


class Classroom(models.Model):
    STATUS_CHOICES = (('active', 'Active'), ('inactive', 'Inactive'))
    building = models.ForeignKey(Building, on_delete=models.PROTECT, related_name='classrooms')
    department = models.ForeignKey(
        Department, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='classrooms',
    )
    room_number = models.CharField(max_length=20)
    capacity = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')

    def __str__(self):
        return self.room_number


class Report(models.Model):
    REPORT_TYPE_CHOICES = (
        ('usage', 'Usage'),
        ('maintenance', 'Maintenance'),
        ('activity', 'Activity'),
    )
    user = models.ForeignKey('User', on_delete=models.PROTECT, related_name='reports')
    report_type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES)
    description = models.TextField(blank=True)
    generated_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.report_type} report by {self.user} on {self.generated_date:%Y-%m-%d}'


class ReportDetail(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='details')
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name='report_details')

    class Meta:
        unique_together = ('report', 'classroom')


class Booking(models.Model):
    STATUS_CHOICES = (('confirmed', 'Confirmed'), ('cancelled', 'Cancelled'))
    classroom = models.ForeignKey(Classroom, on_delete=models.PROTECT, related_name='bookings')
    booked_by = models.ForeignKey('User', on_delete=models.PROTECT, related_name='bookings')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    purpose = models.CharField(max_length=150, null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='confirmed')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.classroom} on {self.date} {self.start_time}-{self.end_time}'
