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

bp_app = Blueprint('patient', __name__, url_prefix='/api/patient')


@bp_app.route('/patient/dashboard')
@role_required('patient')
@cache.cached(timeout=30, key_prefix='patient_dashboard')
def patient_dashboard():
    # Get upcoming appointments
    today = date.today()
    upcoming = Appointment.query.filter(
        Appointment.patient_id == current_user.id,
        Appointment.appointment_date >= today,
        Appointment.status == 'Booked'
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()
    
    # Get recent appointments
    recent = Appointment.query.filter_by(
        patient_id=current_user.id
    ).order_by(Appointment.appointment_date.desc()).limit(5).all()
    
    upcoming_list = []
    for appt in upcoming:
        doctor = Doctor.query.get(appt.doctor_id)
        doctor_user = User.query.get(doctor.user_id)
        upcoming_list.append({
            'id': appt.id,
            'doctor_name': doctor_user.full_name,
            'specialization': doctor.specialization,
            'date': appt.appointment_date.strftime('%Y-%m-%d'),
            'time': appt.appointment_time.strftime('%H:%M'),
            'status': appt.status
        })
    
    recent_list = []
    for appt in recent:
        doctor = Doctor.query.get(appt.doctor_id)
        doctor_user = User.query.get(doctor.user_id)
        recent_list.append({
            'id': appt.id,
            'doctor_name': doctor_user.full_name,
            'date': appt.appointment_date.strftime('%Y-%m-%d'),
            'time': appt.appointment_time.strftime('%H:%M'),
            'status': appt.status
        })
    
    return jsonify({
        'upcoming_appointments': upcoming_list,
        'recent_appointments': recent_list
    })


@bp_app.route('/patient/appointments', methods=['POST'])
@role_required('patient')
def book_appointment():
    data = request.json
    slot_id = data.get('slot_id')
    reason = data.get('reason', '')
    
    if not slot_id:
        return make_response(jsonify({"message": "Slot ID is required"}), 400)
    
    # Get the appointment slot
    appointment_slot = Appointment.query.get(slot_id)
    
    if not appointment_slot:
        return make_response(jsonify({"message": "Appointment slot not found"}), 404)
    
    # Check if slot is available
    if appointment_slot.status != 'Available':
        return make_response(jsonify({"message": "This slot is no longer available"}), 409)
    
    # Book the slot
    appointment_slot.patient_id = current_user.id
    appointment_slot.status = 'Booked'
    appointment_slot.reason = reason
    
    db.session.commit()
    
    return make_response(jsonify({
        "message": "Appointment booked successfully",
        "appointment_id": appointment_slot.id
    }), 200)
# Get patient's appointments
@bp_app.route('/patient/appointments', methods=['GET'])
@role_required('patient')
def get_patient_appointments():
    appointments = Appointment.query.filter_by(
        patient_id=current_user.id
    ).order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc()).all()
    
    appt_list = []
    for appt in appointments:
        doctor = Doctor.query.get(appt.doctor_id)
        doctor_user = User.query.get(doctor.user_id)
        dept = Department.query.get(doctor.department_id)
        
        appt_list.append({
            'id': appt.id,
            'doctor_name': doctor_user.full_name,
            'specialization': doctor.specialization,
            'department': dept.name,
            'date': appt.appointment_date.strftime('%Y-%m-%d'),
            'time': appt.appointment_time.strftime('%H:%M'),
            'status': appt.status,
            'reason': appt.reason
        })
    
    return jsonify(appt_list)

# Cancel appointment
@bp_app.route('/patient/appointments/<int:appointment_id>/cancel', methods=['PUT'])
@role_required('patient')
def cancel_appointment(appointment_id):
    appointment = Appointment.query.get(appointment_id)
    
    if not appointment or appointment.patient_id != current_user.id:
        return make_response(jsonify({"message": "Appointment not found"}), 404)
    
    if appointment.status != 'Booked':
        return make_response(jsonify({"message": "Only booked appointments can be cancelled"}), 400)
    
    appointment.status = 'Cancelled'
    db.session.commit()
    
    return jsonify({"message": "Appointment cancelled successfully"})

# View treatment history (for patient)
@bp_app.route('/patient/treatment-history', methods=['GET'])
@role_required('patient')
def view_treatment_history():
    # Get all completed appointments
    appointments = Appointment.query.filter_by(
        patient_id=current_user.id,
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
            'diagnosis': treatment.diagnosis if treatment else 'N/A',
            'prescription': treatment.prescription if treatment else 'N/A',
            'treatment_notes': treatment.treatment_notes if treatment else 'N/A',
            'next_visit_date': treatment.next_visit_date.strftime('%Y-%m-%d') if treatment and treatment.next_visit_date else None
        })
    
    return jsonify(history)

# Get patient profile
@bp_app.route('/patient/profile', methods=['GET'])
@role_required('patient')
def get_patient_profile():
    patient = User.query.get(current_user.id)
    
    if not patient:
        return make_response(jsonify({"message": "Patient not found"}), 404)
    
    return jsonify({
        'id': patient.id,
        'full_name': patient.full_name,
        'email': patient.email,
        'phone': patient.phone,
        'address': patient.address
    })

# Update patient profile
@bp_app.route('/patient/profile', methods=['PUT'])
@role_required('patient')
def update_patient_profile():
    patient = User.query.get(current_user.id)
    
    if not patient:
        return make_response(jsonify({"message": "Patient not found"}), 404)
    
    data = request.json
    
    # Update allowed fields
    if 'full_name' in data:
        patient.full_name = data['full_name']
    
    if 'phone' in data:
        patient.phone = data['phone']
    
    if 'address' in data:
        patient.address = data['address']
    
    # Handle password update if provided
    if 'new_password' in data and data['new_password']:
        # Verify current password first
        current_password = data.get('current_password')
        if not current_password or not check_password_hash(patient.password, current_password):
            return make_response(jsonify({"message": "Current password is incorrect"}), 400)
        
        patient.password = generate_password_hash(data['new_password'])
    
    try:
        db.session.commit()
        return jsonify({"message": "Profile updated successfully"})
    except Exception as e:
        db.session.rollback()
        return make_response(jsonify({"message": f"Failed to update profile: {str(e)}"}), 500)
    
    
# Export treatment history as CSV (async job)
@bp_app.route('/patient/export-csv', methods=['POST'])
@role_required('patient')
def export_csv():
    # Trigger async Celery task
    task = export_treatment_csv.delay(current_user.id)
    
    return jsonify({
        "message": "Export started. You will receive an email when it's ready.",
        "task_id": task.id
    })

# Check CSV export status
@bp_app.route('/patient/export-status/<task_id>', methods=['GET'])
@role_required('patient')
def check_export_status(task_id):
    task_result = AsyncResult(task_id)
    
    if task_result.ready():
        return jsonify({
            "status": "completed",
            "filename": task_result.result
        })
    else:
        return jsonify({
            "status": "processing"
        })

# Download CSV file
@bp_app.route('/patient/download/<filename>', methods=['GET'])
@role_required('patient')
def download_csv(filename):
    return send_from_directory('static', filename, as_attachment=True)

