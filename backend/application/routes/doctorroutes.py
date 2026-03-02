from flask import Blueprint, request, jsonify, make_response, send_from_directory
from flask_jwt_extended import jwt_required, current_user, create_access_token
from functools import wraps
from datetime import datetime, date, time
from application.models import *
from application.database import db
from application.caching import cache
from celery.result import AsyncResult
from application.tasks import export_treatment_csv, daily_reminder, monthly_report
from werkzeug.security import check_password_hash, generate_password_hash
from application.security import role_required
import os


bp_app = Blueprint('doctor', __name__, url_prefix='/api/doctor')
@bp_app.route('/doctor/dashboard')
@role_required('doctor')
@cache.cached(timeout=30, key_prefix='admin_dashboard')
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
        # These are filtered by status='Booked', so patient should exist
        # But we add safety check for consistency
        patient = User.query.get(appt.patient_id)
        if patient:  # Safety check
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
        # These are filtered by status='Booked', so patient should exist
        # But we add safety check for consistency
        patient = User.query.get(appt.patient_id)
        if patient:  # Safety check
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
        # Get patient information (may be None for available slots)
        patient = None
        if appt.patient_id is not None:
            patient = User.query.get(appt.patient_id)
        
        appt_list.append({
            'id': appt.id,
            'patient_id': patient.id if patient else None,
            'patient_name': patient.full_name if patient else 'Not Booked',
            'patient_phone': patient.phone if patient else 'N/A',
            'date': appt.appointment_date.strftime('%Y-%m-%d'),
            'time': appt.appointment_time.strftime('%H:%M'),
            'status': appt.status,
            'reason': appt.reason if appt.reason else 'N/A'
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

# Doctor creates a new appointment slot
@bp_app.route('/doctor/appointment-slots', methods=['POST'])
@role_required('doctor')
def create_appointment_slot():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if not doctor:
        return make_response(jsonify({"message": "Doctor profile not found"}), 404)
    
    data = request.json
    appointment_date = data.get('appointment_date')
    appointment_time = data.get('appointment_time')
    
    if not appointment_date or not appointment_time:
        return make_response(jsonify({"message": "Date and time are required"}), 400)
    
    # Parse date and time
    from datetime import datetime as dt
    try:
        date_obj = dt.strptime(appointment_date, '%Y-%m-%d').date()
        time_obj = dt.strptime(appointment_time, '%H:%M').time()
    except ValueError:
        return make_response(jsonify({"message": "Invalid date or time format"}), 400)
    
    # Check if slot already exists for this doctor at this date and time
    existing_slot = Appointment.query.filter_by(
        doctor_id=doctor.id,
        appointment_date=date_obj,
        appointment_time=time_obj
    ).first()
    
    if existing_slot:
        return make_response(jsonify({"message": "You already have a slot at this date and time"}), 409)
    
    # Create new appointment slot with status='Available'
    new_slot = Appointment(
        doctor_id=doctor.id,
        appointment_date=date_obj,
        appointment_time=time_obj,
        status='Available',
        patient_id=None
    )
    
    db.session.add(new_slot)
    db.session.commit()
    
    return make_response(jsonify({
        "message": "Appointment slot created successfully",
        "slot_id": new_slot.id
    }), 201)

# Get available slots for a specific doctor (used by patients)
@bp_app.route('/doctors/<int:doctor_id>/available-slots', methods=['GET'])
@jwt_required()
def get_available_slots(doctor_id):
    # Get all available appointment slots for this doctor
    from datetime import date as dt_date
    today = dt_date.today()
    
    available_slots = Appointment.query.filter_by(
        doctor_id=doctor_id,
        status='Available'
    ).filter(
        Appointment.appointment_date >= today
    ).order_by(
        Appointment.appointment_date, 
        Appointment.appointment_time
    ).all()
    
    slots_data = [{
        'id': slot.id,
        'date': slot.appointment_date.strftime('%Y-%m-%d'),
        'time': slot.appointment_time.strftime('%H:%M'),
        'display': f"{slot.appointment_date.strftime('%b %d, %Y')} at {slot.appointment_time.strftime('%I:%M %p')}"
    } for slot in available_slots]
    
    return jsonify(slots_data)

# Get doctor's own appointment slots (both available and booked)
@bp_app.route('/doctor/appointment-slots', methods=['GET'])
@role_required('doctor')
def get_doctor_appointment_slots():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if not doctor:
        return make_response(jsonify({"message": "Doctor profile not found"}), 404)
    
    from datetime import date as dt_date
    today = dt_date.today()
    
    # Get all appointment slots (available and booked)
    slots = Appointment.query.filter_by(
        doctor_id=doctor.id
    ).filter(
        Appointment.appointment_date >= today
    ).order_by(
        Appointment.appointment_date, 
        Appointment.appointment_time
    ).all()
    
    slots_data = [{
        'id': slot.id,
        'date': slot.appointment_date.strftime('%Y-%m-%d'),
        'time': slot.appointment_time.strftime('%H:%M'),
        'status': slot.status,
        'patient_name': User.query.get(slot.patient_id).full_name if slot.patient_id else None
    } for slot in slots]
    
    return jsonify(slots_data)