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

bp_app = Blueprint('admin', __name__, url_prefix='/api/')


@bp_app.route('/admin/dashboard')
@role_required('admin')
@cache.cached(timeout=30, key_prefix='admin_dashboard')
def admin_dashboard():
    total_patients = User.query.filter_by(role='patient').count()
    total_doctors = Doctor.query.count()
    total_departments = Department.query.count()
    total_appointments = Appointment.query.count()
    
    recent_appointments = Appointment.query.order_by(Appointment.created_at.desc()).limit(10).all()
    
    appointments_data = []
    for appt in recent_appointments:
        
        doctor = Doctor.query.get(appt.doctor_id)
        doctor_user = User.query.get(doctor.user_id)
        
        
        patient = None
        if appt.patient_id is not None:
            patient = User.query.get(appt.patient_id)
        
        appointments_data.append({
            'id': appt.id,
            'patient_id': patient.id if patient else None,
            'patient_name': patient.full_name if patient else 'Not Booked',
            'doctor_id': doctor.id,
            'doctor_name': doctor_user.full_name,
            'date': appt.appointment_date.strftime('%Y-%m-%d'),
            'time': appt.appointment_time.strftime('%H:%M'),
            'status': appt.status,
            'reason': appt.reason if appt.reason else 'N/A'
        })
    
    return jsonify({
        'stats': {
            'total_patients': total_patients,
            'total_doctors': total_doctors,
            'total_departments': total_departments,
            'total_appointments': total_appointments
        },
        'recent_appointments': appointments_data
    })


# Departments
@bp_app.route('/admin/departments', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, key_prefix='all_departments')
def get_departments():
    departments = Department.query.all()
    dept_list = [{
        'id': dept.id,
        'name': dept.name,
        'description': dept.description
    } for dept in departments]
    return jsonify(dept_list)

# Adding Department 
@bp_app.route('/admin/departments', methods=['POST'])
@role_required('admin')
def add_department():
    cache.delete('all_departments')
    data = request.json
    name = data.get('name')
    description = data.get('description', '')

    if not name:
        return make_response(jsonify({"message": "Department name is required"}), 400)

    existing = Department.query.filter_by(name=name).first()
    if existing:
        return make_response(jsonify({"message": "Department already exists"}), 409)

    new_dept = Department(name=name, description=description)
    db.session.add(new_dept)
    db.session.commit()

    return make_response(jsonify({"message": "Department created successfully", "id": new_dept.id}), 201)

# Delete department   
@bp_app.route('/admin/departments/<int:dept_id>', methods=['DELETE'])   
@role_required('admin')
def delete_department(dept_id):
    cache.delete('all_departments')
    dept = Department.query.get(dept_id)
    
    if not dept:
        return make_response(jsonify({"message": "Department not found"}), 404)
    
    
    assigned_doctors = Doctor.query.filter_by(department_id=dept_id).count()
    if assigned_doctors > 0:
        return make_response(jsonify({"message": "Cannot delete department with assigned doctors"}), 400)
    
    db.session.delete(dept)
    db.session.commit()
    
    return jsonify({"message": "Department deleted successfully"})          

# Doctors by admin
@bp_app.route('/admin/doctors', methods=['GET'])
@jwt_required()
@cache.cached(timeout=30, key_prefix='all_doctors')
def get_doctors():
    doctors = Doctor.query.filter_by(available=True).all()
    doctor_list = []
    
    for doctor in doctors:
        user = User.query.get(doctor.user_id)
        dept = Department.query.get(doctor.department_id)
        doctor_list.append({
            'id': doctor.id,
            'name': user.full_name,
            'email': user.email,
            'phone': user.phone,
            'specialization': doctor.specialization,
            'department': dept.name if dept else 'N/A',
            'department_id': doctor.department_id,
            'qualification': doctor.qualification,
            'experience_years': doctor.experience_years,
            'consultation_fee': doctor.consultation_fee
        })
    
    return jsonify(doctor_list)

@bp_app.route('/admin/doctors/search', methods=['GET'])
@jwt_required()
def search_doctors():
    query = request.args.get('query', '').lower()
    
    doctors = Doctor.query.filter_by(available=True).all()
    results = []
    
    for doctor in doctors:
        user = User.query.get(doctor.user_id)
        dept = Department.query.get(doctor.department_id)
        
        if (query in user.full_name.lower() or 
            query in doctor.specialization.lower() or
            query in dept.name.lower()):
            results.append({
                'id': doctor.id,
                'name': user.full_name,
                'email': user.email,
                'phone': user.phone,
                'specialization': doctor.specialization,
                'department': dept.name,
                'department_id': doctor.department_id,
                'qualification': doctor.qualification,
                'consultation_fee': doctor.consultation_fee,
                'experience_years': doctor.experience_years
            })
    
    return jsonify(results)


@bp_app.route('/admin/doctors', methods=['POST'])  #adding doctor
@jwt_required()
@role_required('admin')
def add_doctor():
    cache.delete('all_doctors')
    data = request.json
    
    
    email = data.get('email')
    password = data.get('password')
    full_name = data.get('full_name')
    phone = data.get('phone')
    
   
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return make_response(jsonify({"message": "User with this email already exists"}), 409)
    
  
    new_user = User(
        email=email,
        password=generate_password_hash(password),
        full_name=full_name,
        phone=phone,
        role='doctor'
    )
    db.session.add(new_user)
    db.session.flush()  
    
    
    new_doctor = Doctor(
        user_id=new_user.id,
        department_id=data.get('department_id'),
        specialization=data.get('specialization'),
        qualification=data.get('qualification', ''),
        experience_years=data.get('experience_years', 0),
        consultation_fee=data.get('consultation_fee', 0.0)
    )
    db.session.add(new_doctor)
    db.session.commit()
    
    return make_response(jsonify({"message": "Doctor added successfully", "id": new_doctor.id}), 201)


@bp_app.route('/admin/doctors/<int:doctor_id>', methods=['PUT'])  # editing doctor
@jwt_required()
@role_required('admin')
def edit_doctor(doctor_id):
    cache.delete('all_doctors')
    doctor = Doctor.query.get(doctor_id)
    
    if not doctor:
        return make_response(jsonify({"message": "Doctor not found"}), 404)
    
    user = User.query.get(doctor.user_id)
    if not user or user.role != 'doctor':
        return make_response(jsonify({"message": "Doctor user not found"}), 404)
    
    data = request.json
    
    
    new_email = data.get('email')
    if new_email and new_email != user.email:
        existing_user = User.query.filter_by(email=new_email).first()
        if existing_user:
            return make_response(jsonify({"message": "Email already exists"}), 409)
        user.email = new_email
    
   
    user.full_name = data.get('full_name', user.full_name)
    user.phone = data.get('phone', user.phone)
    
    
    doctor.department_id = data.get('department_id', doctor.department_id)
    doctor.specialization = data.get('specialization', doctor.specialization)
    doctor.qualification = data.get('qualification', doctor.qualification)
    doctor.experience_years = data.get('experience_years', doctor.experience_years)
    doctor.consultation_fee = data.get('consultation_fee', doctor.consultation_fee)
    
   
    new_password = data.get('new_password')
    if new_password and new_password.strip():
        user.password = generate_password_hash(new_password)
    
    db.session.commit()
    return jsonify({"message": "Doctor updated successfully"})


@bp_app.route('/admin/doctors/<int:doctor_id>', methods=['DELETE'])  # deleting doctor with cascade delete effect for appointments and treatment history
@jwt_required()
@role_required('admin')
def delete_doctor(doctor_id):
    cache.delete('all_doctors')
    doctor = Doctor.query.get(doctor_id)
    
    if not doctor:
        return make_response(jsonify({"message": "Doctor not found"}), 404)
    
    user = User.query.get(doctor.user_id)
    if not user:
        return make_response(jsonify({"message": "Doctor user not found"}), 404)
    
    try:
       
        appointments = Appointment.query.filter_by(doctor_id=doctor_id).all()
        
      
        for appointment in appointments:
            treatment = TreatmentHistory.query.filter_by(appointment_id=appointment.id).first()
            if treatment:
                db.session.delete(treatment)
        
       
        for appointment in appointments:
            db.session.delete(appointment)

    
        availability_slots = DoctorAvailability.query.filter_by(doctor_id=doctor_id).all() # as per milstones
        for slot in availability_slots:
            db.session.delete(slot)
        
    
        db.session.delete(doctor)
        
        db.session.delete(user)
        
        db.session.commit()
        
        
        cache.delete('all_doctors') # Clear all related caches to remove error 
        cache.clear()
        
        return jsonify({"message": f"Doctor {user.full_name} and all related records have been permanently deleted from the database"})
    except Exception as e:
        db.session.rollback()
        return make_response(jsonify({"message": f"Failed to delete doctor: {str(e)}"}), 500)


# Delete patient
@bp_app.route('/admin/patients/<int:patient_id>', methods=['DELETE'])
@role_required('admin')
@jwt_required()
def delete_patient(patient_id):
    cache.delete('all_patients')
    patient = User.query.get(patient_id)
    
    if not patient or patient.role != 'patient':
        return make_response(jsonify({"message": "Patient not found"}), 404)
    
    try:
        
        appointments = Appointment.query.filter_by(patient_id=patient_id).all()
        
        
        for appointment in appointments:
            treatment = TreatmentHistory.query.filter_by(appointment_id=appointment.id).first()
            if treatment:
                db.session.delete(treatment)
        
       
        for appointment in appointments:
            db.session.delete(appointment)
        
        
        db.session.delete(patient)
        
        db.session.commit()
        
     
        cache.delete('all_patients') #same logic used avobe for doctor to clear cache after deleting patient
        cache.clear()
        
        return jsonify({"message": f"Patient {patient.full_name} and all related records have been permanently deleted from the database"})
    except Exception as e:
        db.session.rollback()
        return make_response(jsonify({"message": f"Failed to delete patient: {str(e)}"}), 500)


@bp_app.route('/admin/patients', methods=['GET']) #patients routes
@role_required('admin')
@cache.cached(timeout=30, key_prefix='all_patients')
def get_patients():
    patients = User.query.filter_by(role='patient').all()
    patient_list = [{
        'id': patient.id,
        'name': patient.full_name,
        'email': patient.email,
        'phone': patient.phone,
        'address': patient.address,
        'created_at': patient.created_at.strftime('%Y-%m-%d')
    } for patient in patients]
    
    return jsonify(patient_list)


@bp_app.route('/admin/patients/search', methods=['GET']) # same as doctor
@role_required('admin')
def search_patients():
    query = request.args.get('query', '').lower()
    
    patients = User.query.filter_by(role='patient').all()
    results = []
    
    for patient in patients:
        if (query in patient.full_name.lower() or 
            query in patient.email.lower() or 
            query in patient.phone or
            query in str(patient.id)):
            results.append({
                'id': patient.id,
                'name': patient.full_name,
                'email': patient.email,
                'phone': patient.phone,
                'address': patient.address
            })
    
    return jsonify(results)

@bp_app.route('/admin/patients/<int:patient_id>', methods=['PUT'])
@role_required('admin')
def edit_patient(patient_id):
    cache.delete('all_patients')
    patient = User.query.get(patient_id)
    
    if not patient or patient.role != 'patient':
        return make_response(jsonify({"message": "Patient not found"}), 404)
    
    data = request.json
    
    
    new_email = data.get('email')
    if new_email and new_email != patient.email:
        existing_user = User.query.filter_by(email=new_email).first()
        if existing_user:
            return make_response(jsonify({"message": "Email already exists"}), 409)
        patient.email = new_email
    
    patient.full_name = data.get('full_name', patient.full_name)
    patient.phone = data.get('phone', patient.phone)
    patient.address = data.get('address', patient.address)
    
   
    if 'gender' in data:
        patient.gender = data.get('gender')
    
    
    dob = data.get('dob')
    if dob:
        try:
            patient.dob = datetime.strptime(dob, '%Y-%m-%d').date()
            patient.age = datetime.now().year - patient.dob.year
        except ValueError:
            pass
    
  
    new_password = data.get('new_password')
    if new_password and new_password.strip():
        patient.password = generate_password_hash(new_password)
    
    db.session.commit()
    return jsonify({"message": "Patient updated successfully"})


@bp_app.route('/admin/appointments', methods=['GET'])
@role_required('admin')
def get_all_appointments():
    appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
    
    appt_list = []
    for appt in appointments:
        
        doctor = Doctor.query.get(appt.doctor_id)
        doctor_user = User.query.get(doctor.user_id)
        
        
        patient = None
        if appt.patient_id is not None:
            patient = User.query.get(appt.patient_id)
        
        
        appt_list.append({
            'id': appt.id,
            'patient_id': patient.id if patient else None,
            'patient_name': patient.full_name if patient else 'Not Booked',
            'doctor_id': doctor.id,
            'doctor_name': doctor_user.full_name,
            'date': appt.appointment_date.strftime('%Y-%m-%d'),
            'time': appt.appointment_time.strftime('%H:%M'),
            'status': appt.status,
            'reason': appt.reason if appt.reason else 'N/A'
        })
    
    return jsonify(appt_list)

@bp_app.route('/admin/appointments/<int:appointment_id>/status', methods=['PUT'])
@role_required('admin')
def update_appointment_status(appointment_id):
    appointment = Appointment.query.get(appointment_id)
    
    if not appointment:
        return make_response(jsonify({"message": "Appointment not found"}), 404)
    
    data = request.json
    status = data.get('status')
    
    if status not in ['Available', 'Booked', 'Cancelled', 'Completed']:
        return make_response(jsonify({"message": "Invalid status"}), 400)
    
    appointment.status = status
    db.session.commit()
    
    return jsonify({"message": "Appointment status updated successfully"})