from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import face_recognition
import cv2
import numpy as np
import os
import json
from werkzeug.utils import secure_filename
import base64
from io import BytesIO
from PIL import Image
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField, FileField, TextAreaField
from wtforms.validators import DataRequired, Email, Length

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bus_tracking.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Create upload directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)  # 'parent', 'admin', 'driver'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Bus(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bus_number = db.Column(db.String(20), unique=True, nullable=False)
    driver_name = db.Column(db.String(100), nullable=False)
    route_name = db.Column(db.String(100), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    current_latitude = db.Column(db.Float)
    current_longitude = db.Column(db.Float)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    students = db.relationship('Student', backref='bus', lazy=True)
    attendance_records = db.relationship('Attendance', backref='bus', lazy=True)
    location_history = db.relationship('LocationHistory', backref='bus', lazy=True)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    grade = db.Column(db.String(20), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    bus_id = db.Column(db.Integer, db.ForeignKey('bus.id'), nullable=True)
    face_encoding = db.Column(db.Text)  # Store face encoding as JSON string
    photo_path = db.Column(db.String(200))
    
    # Relationships
    attendance_records = db.relationship('Attendance', backref='student', lazy=True)

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    bus_id = db.Column(db.Integer, db.ForeignKey('bus.id'), nullable=False)
    attendance_time = db.Column(db.DateTime, default=datetime.utcnow)
    attendance_type = db.Column(db.String(20), nullable=False)  # 'boarding', 'alighting'
    confidence_score = db.Column(db.Float)

class LocationHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bus_id = db.Column(db.Integer, db.ForeignKey('bus.id'), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    speed = db.Column(db.Float)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Forms
class StudentForm(FlaskForm):
    student_id = StringField('Student ID', validators=[DataRequired(), Length(min=1, max=20)])
    name = StringField('Full Name', validators=[DataRequired(), Length(min=1, max=100)])
    grade = StringField('Grade', validators=[DataRequired(), Length(min=1, max=20)])
    parent_username = StringField('Parent Username', validators=[DataRequired()])
    bus_id = SelectField('Bus Assignment', coerce=int)
    photo = FileField('Student Photo')
    submit = SubmitField('Add Student')

class BusForm(FlaskForm):
    bus_number = StringField('Bus Number', validators=[DataRequired(), Length(min=1, max=20)])
    driver_name = StringField('Driver Name', validators=[DataRequired(), Length(min=1, max=100)])
    route_name = StringField('Route Name', validators=[DataRequired(), Length(min=1, max=100)])
    capacity = StringField('Capacity', validators=[DataRequired()])
    submit = SubmitField('Add Bus')

# Removed DriverAssignmentForm - simplified system

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            if user.user_type == 'parent':
                return redirect(url_for('parent_dashboard'))
            elif user.user_type == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('driver_dashboard'))
        else:
            flash('Invalid username or password')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        user_type = request.form['user_type']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return render_template('register.html')
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            user_type=user_type
        )
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/parent/dashboard')
@login_required
def parent_dashboard():
    if current_user.user_type != 'parent':
        flash('Access denied')
        return redirect(url_for('index'))
    
    # Get student's bus information
    student = Student.query.filter_by(parent_id=current_user.id).first()
    bus = None
    location_history = []
    
    if student and student.bus_id:
        bus = Bus.query.get(student.bus_id)
        # Get recent location history
        location_history = LocationHistory.query.filter_by(bus_id=bus.id)\
            .order_by(LocationHistory.timestamp.desc()).limit(50).all()
    
    return render_template('parent_dashboard.html', student=student, bus=bus, location_history=location_history)

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.user_type != 'admin':
        flash('Access denied')
        return redirect(url_for('index'))
    
    # Get page numbers from request
    student_page = request.args.get('student_page', 1, type=int)
    attendance_page = request.args.get('attendance_page', 1, type=int)
    
    buses = Bus.query.all()
    
    # Paginate students (10 per page)
    students_pagination = Student.query.paginate(
        page=student_page, per_page=10, error_out=False
    )
    students = students_pagination.items
    
    parents = User.query.filter_by(user_type='parent').all()
    drivers = User.query.filter_by(user_type='driver').all()
    
    # Paginate attendance records (10 per page)
    attendance_pagination = Attendance.query.order_by(Attendance.attendance_time.desc()).paginate(
        page=attendance_page, per_page=10, error_out=False
    )
    recent_attendance = attendance_pagination.items
    
    # Calculate statistics
    total_attendance_today = Attendance.query.filter(
        Attendance.attendance_time >= datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    ).count()
    
    boarding_today = Attendance.query.filter(
        Attendance.attendance_time >= datetime.now().replace(hour=0, minute=0, second=0, microsecond=0),
        Attendance.attendance_type == 'boarding'
    ).count()
    
    alighting_today = Attendance.query.filter(
        Attendance.attendance_time >= datetime.now().replace(hour=0, minute=0, second=0, microsecond=0),
        Attendance.attendance_type == 'alighting'
    ).count()
    
    return render_template('admin_dashboard.html', 
                         buses=buses, 
                         students=students, 
                         students_pagination=students_pagination,
                         parents=parents,
                         drivers=drivers,
                         recent_attendance=recent_attendance,
                         attendance_pagination=attendance_pagination,
                         total_attendance_today=total_attendance_today,
                         boarding_today=boarding_today,
                         alighting_today=alighting_today)

@app.route('/admin/add_student', methods=['GET', 'POST'])
@login_required
def add_student():
    if current_user.user_type != 'admin':
        flash('Access denied')
        return redirect(url_for('index'))
    
    form = StudentForm()
    
    # Populate bus choices
    form.bus_id.choices = [(0, 'No Bus Assigned')] + [(bus.id, f"{bus.bus_number} - {bus.route_name}") for bus in Bus.query.all()]
    
    if form.validate_on_submit():
        # Check if student ID already exists
        if Student.query.filter_by(student_id=form.student_id.data).first():
            flash('Student ID already exists')
            return render_template('add_student.html', form=form)
        
        # Find parent by username
        parent = User.query.filter_by(username=form.parent_username.data, user_type='parent').first()
        if not parent:
            flash('Parent username not found')
            return render_template('add_student.html', form=form)
        
        # Create student
        student = Student(
            student_id=form.student_id.data,
            name=form.name.data,
            grade=form.grade.data,
            parent_id=parent.id,
            bus_id=form.bus_id.data if form.bus_id.data != 0 else None
        )
        
        # Handle photo upload
        if form.photo.data:
            filename = secure_filename(f"{form.student_id.data}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg")
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            form.photo.data.save(filepath)
            student.photo_path = filepath
            
            # Generate face encoding
            try:
                image = face_recognition.load_image_file(filepath)
                face_locations = face_recognition.face_locations(image)
                
                if face_locations:
                    face_encodings = face_recognition.face_encodings(image, face_locations)
                    if face_encodings:
                        student.face_encoding = json.dumps(face_encodings[0].tolist())
                    else:
                        flash('Could not encode face from photo')
                else:
                    flash('No face detected in photo')
            except Exception as e:
                flash(f'Error processing photo: {str(e)}')
        
        db.session.add(student)
        db.session.commit()
        
        flash('Student added successfully!')
        return redirect(url_for('admin_dashboard'))
    
    return render_template('add_student.html', form=form)

@app.route('/admin/add_bus', methods=['GET', 'POST'])
@login_required
def add_bus():
    if current_user.user_type != 'admin':
        flash('Access denied')
        return redirect(url_for('index'))
    
    form = BusForm()
    
    if form.validate_on_submit():
        # Check if bus number already exists
        if Bus.query.filter_by(bus_number=form.bus_number.data).first():
            flash('Bus number already exists')
            return render_template('add_bus.html', form=form)
        
        # Create bus
        bus = Bus(
            bus_number=form.bus_number.data,
            driver_name=form.driver_name.data,
            route_name=form.route_name.data,
            capacity=int(form.capacity.data)
        )
        
        db.session.add(bus)
        db.session.commit()
        
        flash('Bus added successfully!')
        return redirect(url_for('admin_dashboard'))
    
    return render_template('add_bus.html', form=form)

@app.route('/admin/edit_bus/<int:bus_id>', methods=['GET', 'POST'])
@login_required
def edit_bus(bus_id):
    if current_user.user_type != 'admin':
        flash('Access denied')
        return redirect(url_for('index'))
    
    bus = Bus.query.get_or_404(bus_id)
    form = BusForm(obj=bus)
    
    if form.validate_on_submit():
        # Check if bus number already exists (excluding current bus)
        existing_bus = Bus.query.filter_by(bus_number=form.bus_number.data).first()
        if existing_bus and existing_bus.id != bus.id:
            flash('Bus number already exists')
            return render_template('edit_bus.html', form=form, bus=bus)
        
        # Update bus information
        bus.bus_number = form.bus_number.data
        bus.driver_name = form.driver_name.data
        bus.route_name = form.route_name.data
        bus.capacity = int(form.capacity.data)
        
        db.session.commit()
        flash('Bus updated successfully!')
        return redirect(url_for('admin_dashboard'))
    
    return render_template('edit_bus.html', form=form, bus=bus)

@app.route('/admin/delete_bus/<int:bus_id>')
@login_required
def delete_bus(bus_id):
    if current_user.user_type != 'admin':
        flash('Access denied')
        return redirect(url_for('index'))
    
    bus = Bus.query.get_or_404(bus_id)
    
    # Check if bus has students assigned
    students_on_bus = Student.query.filter_by(bus_id=bus.id).all()
    if students_on_bus:
        flash(f'Cannot delete bus {bus.bus_number}. It has {len(students_on_bus)} student(s) assigned. Please reassign students first.')
        return redirect(url_for('admin_dashboard'))
    
    db.session.delete(bus)
    db.session.commit()
    
    flash(f'Bus {bus.bus_number} deleted successfully!')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/edit_student/<int:student_id>', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    if current_user.user_type != 'admin':
        flash('Access denied')
        return redirect(url_for('index'))
    
    student = Student.query.get_or_404(student_id)
    form = StudentForm(obj=student)
    
    # Populate bus choices
    form.bus_id.choices = [(0, 'No Bus Assigned')] + [(bus.id, f"{bus.bus_number} - {bus.route_name}") for bus in Bus.query.all()]
    
    if form.validate_on_submit():
        # Update student information
        student.name = form.name.data
        student.grade = form.grade.data
        student.bus_id = form.bus_id.data if form.bus_id.data != 0 else None
        
        # Handle parent change
        parent = User.query.filter_by(username=form.parent_username.data, user_type='parent').first()
        if parent:
            student.parent_id = parent.id
        else:
            flash('Parent username not found')
            return render_template('edit_student.html', form=form, student=student)
        
        # Handle photo update
        if form.photo.data:
            filename = secure_filename(f"{student.student_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg")
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            form.photo.data.save(filepath)
            student.photo_path = filepath
            
            # Generate new face encoding
            try:
                image = face_recognition.load_image_file(filepath)
                face_locations = face_recognition.face_locations(image)
                
                if face_locations:
                    face_encodings = face_recognition.face_encodings(image, face_locations)
                    if face_encodings:
                        student.face_encoding = json.dumps(face_encodings[0].tolist())
                    else:
                        flash('Could not encode face from photo')
                else:
                    flash('No face detected in photo')
            except Exception as e:
                flash(f'Error processing photo: {str(e)}')
        
        db.session.commit()
        flash('Student updated successfully!')
        return redirect(url_for('admin_dashboard'))
    
    # Pre-populate parent username
    parent = User.query.get(student.parent_id)
    form.parent_username.data = parent.username if parent else ''
    
    return render_template('edit_student.html', form=form, student=student)

@app.route('/admin/delete_student/<int:student_id>')
@login_required
def delete_student(student_id):
    if current_user.user_type != 'admin':
        flash('Access denied')
        return redirect(url_for('index'))
    
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    
    flash('Student deleted successfully!')
    return redirect(url_for('admin_dashboard'))

# Removed complex driver assignment routes - simplified system

@app.route('/driver/dashboard')
@login_required
def driver_dashboard():
    if current_user.user_type != 'driver':
        flash('Access denied')
        return redirect(url_for('index'))
    
    # Get driver's assigned bus
    bus = Bus.query.filter_by(driver_name=current_user.username).first()
    students_on_bus = []
    attendance_records = []
    
    if bus:
        students_on_bus = Student.query.filter_by(bus_id=bus.id).all()
        # Get recent attendance records (last 50)
        attendance_records = Attendance.query.filter_by(bus_id=bus.id)\
            .order_by(Attendance.attendance_time.desc()).limit(50).all()
    
    return render_template('driver_dashboard.html', bus=bus, students=students_on_bus, attendance_records=attendance_records)

# API Routes for ESP32
@app.route('/api/update_location', methods=['POST'])
def update_location():
    data = request.get_json()
    
    if not data or 'bus_id' not in data or 'latitude' not in data or 'longitude' not in data:
        return jsonify({'error': 'Missing required data'}), 400
    
    bus = Bus.query.get(data['bus_id'])
    if not bus:
        return jsonify({'error': 'Bus not found'}), 404
    
    # Update bus location
    bus.current_latitude = float(data['latitude'])
    bus.current_longitude = float(data['longitude'])
    bus.last_updated = datetime.utcnow()
    
    # Add to location history
    location_entry = LocationHistory(
        bus_id=bus.id,
        latitude=float(data['latitude']),
        longitude=float(data['longitude']),
        speed=data.get('speed', 0)
    )
    db.session.add(location_entry)
    db.session.commit()
    
    return jsonify({'status': 'success'})

@app.route('/api/get_bus_location/<int:bus_id>')
def get_bus_location(bus_id):
    bus = Bus.query.get(bus_id)
    if not bus:
        return jsonify({'error': 'Bus not found'}), 404
    
    return jsonify({
        'bus_id': bus.id,
        'bus_number': bus.bus_number,
        'latitude': bus.current_latitude,
        'longitude': bus.current_longitude,
        'last_updated': bus.last_updated.isoformat(),
        'is_active': bus.is_active
    })

@app.route('/api/face_recognition', methods=['POST'])
def face_recognition_attendance():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    bus_id = request.form.get('bus_id')
    
    if not bus_id:
        return jsonify({'error': 'Bus ID required'}), 400
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Read image
    image = face_recognition.load_image_file(file)
    face_locations = face_recognition.face_locations(image)
    
    if not face_locations:
        return jsonify({'error': 'No faces detected'}), 400
    
    # Get face encodings
    face_encodings = face_recognition.face_encodings(image, face_locations)
    
    # Get all students on this bus
    students = Student.query.filter_by(bus_id=bus_id).all()
    
    recognized_students = []
    
    for face_encoding in face_encodings:
        best_match = None
        best_distance = 1.0
        
        for student in students:
            if student.face_encoding:
                stored_encoding = json.loads(student.face_encoding)
                stored_encoding = np.array(stored_encoding)
                
                # Compare faces
                distances = face_recognition.face_distance([stored_encoding], face_encoding)
                distance = distances[0]
                
                if distance < best_distance and distance < 0.6:  # Threshold for recognition
                    best_distance = distance
                    best_match = student
        
        if best_match:
            # Record attendance
            attendance = Attendance(
                student_id=best_match.id,
                bus_id=bus_id,
                attendance_type='boarding',
                confidence_score=1 - best_distance
            )
            db.session.add(attendance)
            recognized_students.append({
                'student_id': best_match.student_id,
                'name': best_match.name,
                'confidence': 1 - best_distance
            })
    
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'recognized_students': recognized_students,
        'faces_detected': len(face_locations)
    })

@app.route('/api/register_student_face', methods=['POST'])
def register_student_face():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    student_id = request.form.get('student_id')
    if not student_id:
        return jsonify({'error': 'Student ID required'}), 400
    
    student = Student.query.filter_by(student_id=student_id).first()
    if not student:
        return jsonify({'error': 'Student not found'}), 404
    
    file = request.files['image']
    image = face_recognition.load_image_file(file)
    face_locations = face_recognition.face_locations(image)
    
    if not face_locations:
        return jsonify({'error': 'No faces detected'}), 400
    
    # Get face encoding
    face_encodings = face_recognition.face_encodings(image, face_locations)
    
    if not face_encodings:
        return jsonify({'error': 'Could not encode face'}), 400
    
    # Store face encoding
    face_encoding = face_encodings[0].tolist()
    student.face_encoding = json.dumps(face_encoding)
    
    # Save image
    filename = secure_filename(f"{student_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg")
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    student.photo_path = filepath
    
    db.session.commit()
    
    return jsonify({'status': 'success', 'message': 'Face registered successfully'})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5004)
