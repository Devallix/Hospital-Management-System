import json
from datetime import timedelta
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Count, Sum, Q
from patients.models import Patient
from appointments.models import Appointment
from billing.models import Bill
from rooms.models import Room, Bed
from laboratory.models import LabOrder, LabReport
from pharmacy.models import Medicine
from departments.models import Department


@login_required
def dashboard(request):
    today = timezone.now().date()
    month_start = today.replace(day=1)

    total_patients = Patient.objects.count()
    today_appointments = Appointment.objects.filter(appointment_date=today).count()
    revenue_this_month = Bill.objects.filter(
        created_at__date__gte=month_start,
        status='paid'
    ).aggregate(total=Sum('paid_amount'))['total'] or 0

    total_beds = Bed.objects.count()
    occupied_beds = Bed.objects.filter(status='occupied').count()
    bed_occupancy = round((occupied_beds / total_beds * 100) if total_beds > 0 else 0, 1)

    pending_lab_reports = LabReport.objects.filter(
        is_normal__isnull=True,
        lab_order__status='completed'
    ).count()

    low_stock_medicines = Medicine.objects.filter(
        quantity_in_stock__lte=10,
        is_active=True
    ).count()

    admissions_data = []
    admissions_labels = []
    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        count = Appointment.objects.filter(
            appointment_date=date,
            status__in=['completed', 'in_progress']
        ).count()
        admissions_data.append(count)
        admissions_labels.append(date.strftime('%b %d'))

    revenue_data = []
    revenue_labels = []
    for i in range(5, -1, -1):
        month_date = today.replace(day=1) - timedelta(days=30 * i)
        month_end = (month_date.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        month_revenue = Bill.objects.filter(
            created_at__date__gte=month_date.replace(day=1),
            created_at__date__lte=month_end,
            status='paid'
        ).aggregate(total=Sum('paid_amount'))['total'] or 0
        revenue_data.append(float(month_revenue))
        revenue_labels.append(month_date.strftime('%b %Y'))

    dept_appointments = Department.objects.annotate(
        appointment_count=Count('doctors__appointments')
    ).filter(appointment_count__gt=0).order_by('-appointment_count')[:6]
    dept_labels = [d.name for d in dept_appointments]
    dept_data = [d.appointment_count for d in dept_appointments]

    context = {
        'total_patients': total_patients,
        'today_appointments': today_appointments,
        'revenue_this_month': revenue_this_month,
        'bed_occupancy': bed_occupancy,
        'occupied_beds': occupied_beds,
        'total_beds': total_beds,
        'pending_lab_reports': pending_lab_reports,
        'low_stock_medicines': low_stock_medicines,
        'admissions_labels_json': json.dumps(admissions_labels),
        'admissions_data_json': json.dumps(admissions_data),
        'revenue_labels_json': json.dumps(revenue_labels),
        'revenue_data_json': json.dumps(revenue_data),
        'dept_labels_json': json.dumps(dept_labels),
        'dept_data_json': json.dumps(dept_data),
    }
    return render(request, 'reports/dashboard.html', context)


@login_required
def report_list(request):
    reports = [
        {
            'title': 'Patient Report',
            'description': 'Overview of all patients including demographics, admission history, and medical records.',
            'icon': 'bi-people',
            'color': 'primary',
            'url': 'report_patient',
        },
        {
            'title': 'Revenue Report',
            'description': 'Financial overview including billing, payments, and revenue analytics.',
            'icon': 'bi-currency-dollar',
            'color': 'success',
            'url': 'report_revenue',
        },
        {
            'title': 'Appointment Report',
            'description': 'Appointment statistics, doctor workload, and scheduling analytics.',
            'icon': 'bi-calendar-check',
            'color': 'info',
            'url': 'report_appointment',
        },
    ]
    context = {'reports': reports}
    return render(request, 'reports/report_list.html', context)


@login_required
def report_patient(request):
    today = timezone.now().date()
    month_start = today.replace(day=1)

    total_patients = Patient.objects.count()
    new_this_month = Patient.objects.filter(created_at__date__gte=month_start).count()
    male_count = Patient.objects.filter(gender='M').count()
    female_count = Patient.objects.filter(gender='F').count()

    recent_patients = Patient.objects.all()[:10]

    gender_labels = json.dumps(['Male', 'Female', 'Other'])
    gender_data = json.dumps([male_count, female_count, total_patients - male_count - female_count])

    blood_groups = Patient.objects.values('blood_group').annotate(count=Count('id')).exclude(blood_group='').order_by('-count')
    blood_labels = json.dumps([b['blood_group'] for b in blood_groups])
    blood_data = json.dumps([b['count'] for b in blood_groups])

    context = {
        'total_patients': total_patients,
        'new_this_month': new_this_month,
        'male_count': male_count,
        'female_count': female_count,
        'recent_patients': recent_patients,
        'gender_labels_json': gender_labels,
        'gender_data_json': gender_data,
        'blood_labels_json': blood_labels,
        'blood_data_json': blood_data,
    }
    return render(request, 'reports/report_patient.html', context)


@login_required
def report_revenue(request):
    today = timezone.now().date()
    month_start = today.replace(day=1)

    total_revenue = Bill.objects.filter(status='paid').aggregate(total=Sum('paid_amount'))['total'] or 0
    monthly_revenue = Bill.objects.filter(
        created_at__date__gte=month_start,
        status='paid'
    ).aggregate(total=Sum('paid_amount'))['total'] or 0

    total_bills = Bill.objects.count()
    paid_bills = Bill.objects.filter(status='paid').count()
    unpaid_bills = Bill.objects.filter(status__in=['unpaid', 'overdue']).count()
    partial_bills = Bill.objects.filter(status='partial').count()

    revenue_data = []
    revenue_labels = []
    for i in range(5, -1, -1):
        month_date = today.replace(day=1) - timedelta(days=30 * i)
        month_end = (month_date.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        month_revenue = Bill.objects.filter(
            created_at__date__gte=month_date.replace(day=1),
            created_at__date__lte=month_end,
            status='paid'
        ).aggregate(total=Sum('paid_amount'))['total'] or 0
        revenue_data.append(float(month_revenue))
        revenue_labels.append(month_date.strftime('%b %Y'))

    status_labels = json.dumps(['Paid', 'Unpaid', 'Partial', 'Overdue'])
    status_data = json.dumps([paid_bills, unpaid_bills, partial_bills, Bill.objects.filter(status='overdue').count()])

    recent_bills = Bill.objects.select_related('patient').all()[:10]

    context = {
        'total_revenue': total_revenue,
        'monthly_revenue': monthly_revenue,
        'total_bills': total_bills,
        'paid_bills': paid_bills,
        'unpaid_bills': unpaid_bills,
        'partial_bills': partial_bills,
        'revenue_labels_json': json.dumps(revenue_labels),
        'revenue_data_json': json.dumps(revenue_data),
        'status_labels_json': status_labels,
        'status_data_json': status_data,
        'recent_bills': recent_bills,
    }
    return render(request, 'reports/report_revenue.html', context)


@login_required
def report_appointment(request):
    today = timezone.now().date()
    month_start = today.replace(day=1)

    total_appointments = Appointment.objects.count()
    today_appointments = Appointment.objects.filter(appointment_date=today).count()
    completed_appointments = Appointment.objects.filter(status='completed').count()
    cancelled_appointments = Appointment.objects.filter(status='cancelled').count()
    monthly_appointments = Appointment.objects.filter(appointment_date__gte=month_start).count()

    appointments_data = []
    appointments_labels = []
    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        count = Appointment.objects.filter(appointment_date=date).count()
        appointments_data.append(count)
        appointments_labels.append(date.strftime('%b %d'))

    status_labels = json.dumps(['Scheduled', 'Confirmed', 'In Progress', 'Completed', 'Cancelled', 'No Show'])
    status_data = json.dumps([
        Appointment.objects.filter(status='scheduled').count(),
        Appointment.objects.filter(status='confirmed').count(),
        Appointment.objects.filter(status='in_progress').count(),
        Appointment.objects.filter(status='completed').count(),
        Appointment.objects.filter(status='cancelled').count(),
        Appointment.objects.filter(status='no_show').count(),
    ])

    dept_appointments = Department.objects.annotate(
        appointment_count=Count('doctors__appointments')
    ).filter(appointment_count__gt=0).order_by('-appointment_count')[:6]
    dept_labels = json.dumps([d.name for d in dept_appointments])
    dept_data = json.dumps([d.appointment_count for d in dept_appointments])

    recent_appointments = Appointment.objects.select_related('patient', 'doctor').all()[:10]

    context = {
        'total_appointments': total_appointments,
        'today_appointments': today_appointments,
        'completed_appointments': completed_appointments,
        'cancelled_appointments': cancelled_appointments,
        'monthly_appointments': monthly_appointments,
        'appointments_labels_json': json.dumps(appointments_labels),
        'appointments_data_json': json.dumps(appointments_data),
        'status_labels_json': status_labels,
        'status_data_json': status_data,
        'dept_labels_json': dept_labels,
        'dept_data_json': dept_data,
        'recent_appointments': recent_appointments,
    }
    return render(request, 'reports/report_appointment.html', context)
