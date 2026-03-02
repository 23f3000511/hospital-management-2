from celery import shared_task
from .models import User, Doctor, Appointment, TreatmentHistory
from .database import db
import datetime
import csv
from jinja2 import Template
from .mail import send_email
import os

def format_mail_report(html_template, data):
    with open(html_template) as file:
        template = Template(file.read())
        return template.render(data=data)

@shared_task(ignore_results=False, name="daily_reminder")
def daily_reminder():
    """Send daily reminders to patients with appointments scheduled for today"""
    today = datetime.date.today()
    
    # Get all booked appointments for today
    appointments = Appointment.query.filter_by(
        appointment_date=today,
        status='Booked'
    ).all()
    
    reminder_count = 0
    for appointment in appointments:
        patient = User.query.get(appointment.patient_id)
        doctor_record = Doctor.query.get(appointment.doctor_id)
        doctor_user = User.query.get(doctor_record.user_id)
        
        # Create reminder message
        message = f"""
        <html>
        <head><style>
            body {{ font-family: Arial, sans-serif; }}
            .container {{ padding: 20px; background-color: #f5f5f5; }}
            .content {{ background-color: white; padding: 20px; border-radius: 5px; }}
            h2 {{ color: #2c3e50; }}
            .info {{ margin: 10px 0; }}
            .highlight {{ color: #e74c3c; font-weight: bold; }}
        </style></head>
        <body>
            <div class="container">
                <div class="content">
                    <h2>Hospital Appointment Reminder</h2>
                    <p>Dear {patient.full_name},</p>
                    <p>This is a friendly reminder about your appointment scheduled for today:</p>
                    <div class="info">
                        <p><strong>Doctor:</strong> Dr. {doctor_user.full_name}</p>
                        <p><strong>Specialization:</strong> {doctor_record.specialization}</p>
                        <p><strong>Date:</strong> {appointment.appointment_date}</p>
                        <p class="highlight">Time: {appointment.appointment_time}</p>
                        <p><strong>Reason:</strong> {appointment.reason or 'General Consultation'}</p>
                    </div>
                    <p>Please arrive 10 minutes before your scheduled time.</p>
                    <p>Thank you,<br>Hospital Management System</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        send_email(
            patient.email,
            subject="Appointment Reminder - Today",
            message=message,
        )
        reminder_count += 1
    
    return f"Sent {reminder_count} appointment reminders"

@shared_task(ignore_results=False, name="monthly_report")
def monthly_report():
    """Generate and send monthly activity reports to all doctors"""
    # Get previous month's date range
    today = datetime.date.today()
    first_day_current_month = today.replace(day=1)
    last_day_previous_month = first_day_current_month - datetime.timedelta(days=1)
    first_day_previous_month = last_day_previous_month.replace(day=1)
    
    # Get all doctors
    doctors = Doctor.query.filter_by(available=True).all()
    
    report_count = 0
    for doctor in doctors:
        doctor_user = User.query.get(doctor.user_id)
        
        # Get all completed appointments for this doctor in the previous month
        appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.status == 'Completed',
            Appointment.appointment_date >= first_day_previous_month,
            Appointment.appointment_date <= last_day_previous_month
        ).all()
        
        # Compile report data
        appointment_data = []
        total_patients = len(appointments)
        
        for appt in appointments:
            patient = User.query.get(appt.patient_id)
            treatment = TreatmentHistory.query.filter_by(appointment_id=appt.id).first()
            
            appt_info = {
                'date': appt.appointment_date.strftime('%Y-%m-%d'),
                'time': appt.appointment_time.strftime('%H:%M'),
                'patient_name': patient.full_name,
                'patient_phone': patient.phone,
                'reason': appt.reason or 'General Consultation',
                'diagnosis': treatment.diagnosis if treatment else 'N/A',
                'treatment': treatment.prescription if treatment else 'N/A',
                'next_visit': treatment.next_visit_date.strftime('%Y-%m-%d') if treatment and treatment.next_visit_date else 'N/A'
            }
            appointment_data.append(appt_info)
        
        # Generate HTML report
        report_data = {
            'doctor_name': doctor_user.full_name,
            'specialization': doctor.specialization,
            'month': last_day_previous_month.strftime('%B %Y'),
            'total_appointments': total_patients,
            'appointments': appointment_data
        }
        
        message = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; padding: 20px; }}
                .header {{ background-color: #3498db; color: white; padding: 20px; border-radius: 5px; }}
                .summary {{ background-color: #ecf0f1; padding: 15px; margin: 20px 0; border-radius: 5px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th {{ background-color: #34495e; color: white; padding: 12px; text-align: left; }}
                td {{ padding: 10px; border-bottom: 1px solid #ddd; }}
                tr:hover {{ background-color: #f5f5f5; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Monthly Activity Report</h1>
                <h2>Dr. {report_data['doctor_name']}</h2>
                <p>{report_data['specialization']}</p>
            </div>
            
            <div class="summary">
                <h3>Summary for {report_data['month']}</h3>
                <p><strong>Total Appointments Completed:</strong> {report_data['total_appointments']}</p>
            </div>
            
            <h3>Appointment Details</h3>
            <table>
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Time</th>
                        <th>Patient</th>
                        <th>Contact</th>
                        <th>Reason</th>
                        <th>Diagnosis</th>
                        <th>Treatment</th>
                        <th>Next Visit</th>
                    </tr>
                </thead>
                <tbody>
        """
        
        for appt in report_data['appointments']:
            message += f"""
                    <tr>
                        <td>{appt['date']}</td>
                        <td>{appt['time']}</td>
                        <td>{appt['patient_name']}</td>
                        <td>{appt['patient_phone']}</td>
                        <td>{appt['reason']}</td>
                        <td>{appt['diagnosis']}</td>
                        <td>{appt['treatment']}</td>
                        <td>{appt['next_visit']}</td>
                    </tr>
            """
        
        message += """
                </tbody>
            </table>
            <br>
            <p>This is an automated monthly report from Hospital Management System.</p>
        </body>
        </html>
        """
        
        send_email(
            doctor_user.email,
            subject=f"Monthly Activity Report - {report_data['month']}",
            message=message
        )
        report_count += 1
    
    return f"Sent monthly reports to {report_count} doctors"

@shared_task(ignore_results=False, name="export_treatment_csv")
def export_treatment_csv(patient_id):
    """Export treatment history for a patient as CSV"""
    patient = User.query.get(patient_id)
    if not patient:
        return "Patient not found"
    
    # Get all completed appointments for this patient
    appointments = Appointment.query.filter_by(
        patient_id=patient_id,
        status='Completed'
    ).order_by(Appointment.appointment_date.desc()).all()
    
    # Generate CSV filename
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_filename = f'treatment_history_{patient_id}_{timestamp}.csv'
    csv_path = f'./static/{csv_filename}'
    
    # Ensure static directory exists
    os.makedirs('./static', exist_ok=True)
    
    # Write CSV file
    with open(csv_path, 'w', newline='', encoding='utf-8') as file:
        csv_writer = csv.writer(file)
        
        # Write header
        csv_writer.writerow([
            'Appointment ID',
            'Patient ID',
            'Patient Name',
            'Doctor Name',
            'Specialization',
            'Appointment Date',
            'Diagnosis',
            'Prescription',
            'Treatment Notes',
            'Next Visit Date'
        ])
        
        # Write data
        for appt in appointments:
            doctor = Doctor.query.get(appt.doctor_id)
            doctor_user = User.query.get(doctor.user_id)
            treatment = TreatmentHistory.query.filter_by(appointment_id=appt.id).first()
            
            csv_writer.writerow([
                appt.id,
                patient.id,
                patient.full_name,
                doctor_user.full_name,
                doctor.specialization,
                appt.appointment_date.strftime('%Y-%m-%d'),
                treatment.diagnosis if treatment else 'N/A',
                treatment.prescription if treatment else 'N/A',
                treatment.treatment_notes if treatment else 'N/A',
                treatment.next_visit_date.strftime('%Y-%m-%d') if treatment and treatment.next_visit_date else 'N/A'
            ])
    
    # Send email notification to patient
    message = f"""
    <html>
    <body>
        <h2>Treatment History Export Ready</h2>
        <p>Dear {patient.full_name},</p>
        <p>Your treatment history has been exported successfully.</p>
        <p>The CSV file contains all your completed appointments and treatment details.</p>
        <p>You can download it from your dashboard.</p>
        <br>
        <p>Thank you,<br>Hospital Management System</p>
    </body>
    </html>
    """
    
    send_email(
        patient.email,
        subject="Treatment History Export Completed",
        message=message,
        attachment_file=csv_path
    )
    
    return csv_filename
