from flask import Blueprint, request, jsonify, make_response, send_from_directory
from flask_jwt_extended import jwt_required, current_user, create_access_token
from functools import wraps
from datetime import datetime, date, time
from application.models import *
from application.database import db
from application.caching import cache
from celery.result import AsyncResult
from .tasks import export_treatment_csv, daily_reminder, monthly_report
from werkzeug.security import check_password_hash, generate_password_hash
from application.security import role_required
import os

bp_app = Blueprint('doctor', __name__, url_prefix='/api/doctor')
@bp_app.route('/doctor/dashboard')
@role_required('doctor')
def doctor_dashboard():
    # Get doctor profile
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if not doctor:
        return make_response(jsonify({"message": "Doctor profile not found"}), 404)
    
    # Get today's appointments
    today = date.today()
    today_appointments = Appointment.query.filter_by(
        doctor_id=doctor.id,
        appointment_date=today
    ).order_by(Appointment.appointment_time).all()
    
    # Get upcoming appointments
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date > today,
        Appointment.status == 'Booked'
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).limit(10).all()
    
    today_list = []
    for appt in today_appointments:
        patient = User.query.get(appt.patient_id)
        today_list.append({
            'id': appt.id,
            'patient_name': patient.full_name,
            'patient_phone': patient.phone,
            'time': appt.appointment_time.strftime('%H:%M'),
            'status': appt.status,
            'reason': appt.reason
        })
    
    upcoming_list = []
    for appt in upcoming_appointments:
        patient = User.query.get(appt.patient_id)
        upcoming_list.append({
            'id': appt.id,
            'patient_name': patient.full_name,
            'date': appt.appointment_date.strftime('%Y-%m-%d'),
            'time': appt.appointment_time.strftime('%H:%M'),
            'reason': appt.reason
        })
    
    return jsonify({
        'today_appointments': today_list,
        'upcoming_appointments': upcoming_list,
        'total_today': len(today_appointments)
    })

# Get doctor's appointments
@bp_app.route('/doctor/appointments', methods=['GET'])
@role_required('doctor')
def get_doctor_appointments():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if not doctor:
        return make_response(jsonify({"message": "Doctor profile not found"}), 404)
    
    status = request.args.get('status')  # Filter by status if provided
    
    query = Appointment.query.filter_by(doctor_id=doctor.id)
    
    if status:
        query = query.filter_by(status=status)
    
    appointments = query.order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc()).all()
    
    appt_list = []
    for appt in appointments:
        patient = User.query.get(appt.patient_id)
        appt_list.append({
            'id': appt.id,
            'patient_id': patient.id,
            'patient_name': patient.full_name,
            'patient_phone': patient.phone,
            'date': appt.appointment_date.strftime('%Y-%m-%d'),
            'time': appt.appointment_time.strftime('%H:%M'),
            'status': appt.status,
            'reason': appt.reason
        })
    
    return jsonify(appt_list)

# Complete appointment (Doctor)
@bp_app.route('/doctor/appointments/<int:appointment_id>/complete', methods=['PUT'])
@role_required('doctor')
def complete_appointment(appointment_id):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    appointment = Appointment.query.get(appointment_id)
    
    if not appointment or appointment.doctor_id != doctor.id:
        return make_response(jsonify({"message": "Appointment not found or unauthorized"}), 404)
    
    if appointment.status != 'Booked':
        return make_response(jsonify({"message": "Only booked appointments can be completed"}), 400)
    
    appointment.status = 'Completed'
    db.session.commit()
    
    return jsonify({"message": "Appointment completed successfully"})

# Cancel appointment (Doctor)
@bp_app.route('/doctor/appointments/<int:appointment_id>/cancel', methods=['PUT'])
@role_required('doctor')
def doctor_cancel_appointment(appointment_id):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    appointment = Appointment.query.get(appointment_id)
    
    if not appointment or appointment.doctor_id != doctor.id:
        return make_response(jsonify({"message": "Appointment not found or unauthorized"}), 404)
    
    if appointment.status != 'Booked':
        return make_response(jsonify({"message": "Only booked appointments can be cancelled"}), 400)
    
    appointment.status = 'Cancelled'
    db.session.commit()
    
    return jsonify({"message": "Appointment cancelled successfully"})

# Add/Update treatment history
@bp_app.route('/doctor/appointments/<int:appointment_id>/treatment', methods=['POST'])
@role_required('doctor')
def add_treatment_history(appointment_id):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    appointment = Appointment.query.get(appointment_id)
    
    if not appointment or appointment.doctor_id != doctor.id:
        return make_response(jsonify({"message": "Appointment not found or unauthorized"}), 404)
    
    data = request.json
    
    # Check if treatment history already exists
    treatment = TreatmentHistory.query.filter_by(appointment_id=appointment_id).first()
    
    if treatment:
        # Update existing treatment
        treatment.diagnosis = data.get('diagnosis', treatment.diagnosis)
        treatment.prescription = data.get('prescription', treatment.prescription)
        treatment.treatment_notes = data.get('treatment_notes', treatment.treatment_notes)
        
        next_visit = data.get('next_visit_date')
        if next_visit:
            treatment.next_visit_date = datetime.strptime(next_visit, '%Y-%m-%d').date()
        
        treatment.updated_at = datetime.utcnow()
    else:
        # Create new treatment history
        next_visit_date = None
        if data.get('next_visit_date'):
            next_visit_date = datetime.strptime(data['next_visit_date'], '%Y-%m-%d').date()
        
        treatment = TreatmentHistory(
            appointment_id=appointment_id,
            diagnosis=data.get('diagnosis', ''),
            prescription=data.get('prescription', ''),
            treatment_notes=data.get('treatment_notes', ''),
            next_visit_date=next_visit_date
        )
        db.session.add(treatment)
    
    # Update appointment status to completed
    appointment.status = 'Completed'
    
    db.session.commit()
    
    return jsonify({"message": "Treatment history saved successfully"})

# View patient history (for doctor)
@bp_app.route('/doctor/patients/<int:patient_id>/history', methods=['GET'])
@role_required('doctor')
def view_patient_history_doctor(patient_id):
    patient = User.query.get(patient_id)
    
    if not patient or patient.role != 'patient':
        return make_response(jsonify({"message": "Patient not found"}), 404)
    
    # Get all completed appointments for this patient
    appointments = Appointment.query.filter_by(
        patient_id=patient_id,
        status='Completed'
    ).order_by(Appointment.appointment_date.desc()).all()
    
    history = []
    for appt in appointments:
        doctor = Doctor.query.get(appt.doctor_id)
        doctor_user = User.query.get(doctor.user_id)
        treatment = TreatmentHistory.query.filter_by(appointment_id=appt.id).first()
        
        history.append({
            'appointment_id': appt.id,
            'date': appt.appointment_date.strftime('%Y-%m-%d'),
            'doctor_name': doctor_user.full_name,
            'specialization': doctor.specialization,
            'diagnosis': treatment.diagnosis if treatment else '',
            'prescription': treatment.prescription if treatment else '',
            'treatment_notes': treatment.treatment_notes if treatment else '',
            'next_visit_date': treatment.next_visit_date.strftime('%Y-%m-%d') if treatment and treatment.next_visit_date else None
        })
    
    return jsonify({
        'patient_name': patient.full_name,
        'patient_phone': patient.phone,
        'history': history
    })

# Set doctor availability for next 7 days
@bp_app.route('/doctor/availability', methods=['POST'])
@role_required('doctor')
def set_doctor_availability():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if not doctor:
        return make_response(jsonify({"message": "Doctor profile not found"}), 404)
    
    data = request.json
    availability_slots = data.get('slots', [])
    
    if not availability_slots:
        return make_response(jsonify({"message": "No availability slots provided"}), 400)
    
    # Clear existing future availability
    from datetime import date, timedelta
    today = date.today()
    next_7_days = today + timedelta(days=7)
    
    DoctorAvailability.query.filter(
        DoctorAvailability.doctor_id == doctor.id,
        DoctorAvailability.date >= today,
        DoctorAvailability.date <= next_7_days
    ).delete()
    
    # Add new availability slots
    from datetime import datetime as dt
    for slot in availability_slots:
        date_obj = dt.strptime(slot['date'], '%Y-%m-%d').date()
        start_time = dt.strptime(slot['start_time'], '%H:%M').time()
        end_time = dt.strptime(slot['end_time'], '%H:%M').time()
        
        new_slot = DoctorAvailability(
            doctor_id=doctor.id,
            date=date_obj,
            start_time=start_time,
            end_time=end_time,
            is_available=True
        )
        db.session.add(new_slot)
    
    db.session.commit()
    return jsonify({"message": "Availability set successfully"})

# Get doctor availability
@bp_app.route('/doctor/availability', methods=['GET'])
@role_required('doctor')
def get_doctor_availability():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if not doctor:
        return make_response(jsonify({"message": "Doctor profile not found"}), 404)
    
    from datetime import date, timedelta
    today = date.today()
    next_7_days = today + timedelta(days=7)
    
    slots = DoctorAvailability.query.filter(
        DoctorAvailability.doctor_id == doctor.id,
        DoctorAvailability.date >= today,
        DoctorAvailability.date <= next_7_days
    ).order_by(DoctorAvailability.date, DoctorAvailability.start_time).all()
    
    availability_data = [{
        'id': slot.id,
        'date': slot.date.strftime('%Y-%m-%d'),
        'start_time': slot.start_time.strftime('%H:%M'),
        'end_time': slot.end_time.strftime('%H:%M'),
        'is_available': slot.is_available
    } for slot in slots]
    
    return jsonify(availability_data)
