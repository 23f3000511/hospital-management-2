# 🏥 Hospital Management System

A comprehensive web-based hospital management system built with Flask (Backend) and Vue.js (Frontend). This application streamlines hospital operations by managing patients, doctors, departments, appointments, and treatment histories.

## ✨ Features

### 👨‍💼 Admin Dashboard

- **Patient Management**: View, search, edit, and delete patient records
- **Doctor Management**: Add, update, and manage doctor profiles with specializations
- **Department Management**: Create and organize hospital departments
- **Appointment Overview**: Monitor all appointments across the hospital
- **Real-time Search**: Quick search functionality for patients and doctors

### 👨‍⚕️ Doctor Portal

- **Appointment Management**: View and manage assigned appointments
- **Patient Records**: Access patient information and medical history
- **Treatment History**: Add and update treatment notes
- **Export Reports**: Download patient treatment history as CSV files
- **Status Updates**: Mark appointments as completed or cancelled

### 👤 Patient Portal

- **Book Appointments**: Schedule appointments with available doctors
- **View Appointments**: Track upcoming and past appointments
- **Treatment History**: Access personal medical records and treatment details
- **Profile Management**: Update personal information

### 🔐 Security Features

- JWT-based authentication and authorization
- Role-based access control (Admin, Doctor, Patient)
- Secure password hashing
- Protected API endpoints

### 📊 Advanced Features

- **Caching**: Redis-based caching for improved performance
- **Background Tasks**: Celery integration for asynchronous task processing
- **Scheduled Jobs**: Automated reminders and notifications using Celery Beat
- **Email Notifications**: Automated email alerts for appointments
- **CSV Export**: Generate treatment history reports

## 🛠️ Technology Stack

### Backend

- **Framework**: Flask 3.1.1
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-JWT-Extended
- **Caching**: Redis with Flask-Caching
- **Task Queue**: Celery 5.5.3 with Redis broker
- **Scheduler**: Celery Beat for periodic tasks
- **Email**: Flask-Mail
- **CORS**: Flask-CORS for cross-origin requests

### Frontend

- **Framework**: Vue.js 3.5.24
- **Build Tool**: Vite 7.2.2
- **Routing**: Vue Router 4.6.3
- **HTTP Client**: Axios 1.13.2
- **Styling**: Custom CSS with responsive design

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8+** (Python 3.13 recommended)
- **Node.js 16+** and npm
- **Redis Server** (for caching and Celery)
- **Git**

## 🚀 Installation & Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd hospital-management-2
```

### 2. Backend Setup

#### Create Virtual Environment

```bash
cd backend
python -m venv venv
```

#### Activate Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux/Mac:**

```bash
source venv/bin/activate
```

#### Install Dependencies

```bash
pip install -r requirements.txt
```

#### Configure Environment Variables

Create a `.env` file in the `backend` directory (optional):

```env
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret-key
SQLALCHEMY_DATABASE_URI=sqlite:///instance/hospital.sqlite3
REDIS_URL=redis://localhost:6379/0
```

#### Initialize Database

```bash
python app.py
```

The database will be automatically created with a default admin account.

**Default Admin Credentials:**

- Email: `admin@hospital.com`
- Password: `admin123`

### 3. Frontend Setup

#### Install Dependencies

```bash
cd ../frontend
npm install
```

#### Configure API URL (if needed)

Update `vite.config.js` if your backend runs on a different port:

```javascript
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    }
  }
})
```

### 4. Redis Setup

#### Install Redis

**Windows:**

- Download Redis from [https://github.com/microsoftarchive/redis/releases](https://github.com/microsoftarchive/redis/releases)
- Or use WSL2 with Ubuntu

**Linux:**

```bash
sudo apt-get install redis-server
sudo systemctl start redis
```

**Mac:**

```bash
brew install redis
brew services start redis
```

#### Verify Redis is Running

```bash
redis-cli ping
# Should return: PONG
```

## ▶️ Running the Application

You need to run **4 separate terminals** for full functionality:

### Terminal 1: Backend Server

```bash
cd backend
venv\Scripts\activate  # Windows
# or: source venv/bin/activate  # Linux/Mac
python app.py
```

Backend will run on: `http://localhost:5000`

### Terminal 2: Frontend Development Server

```bash
cd frontend
npm run dev
```

Frontend will run on: `http://localhost:5173`

### Terminal 3: Celery Worker (Background Tasks)

```bash
cd backend
venv\Scripts\activate
celery -A app.celery worker --loglevel=info
```

### Terminal 4: Celery Beat (Scheduled Tasks)

```bash
cd backend
venv\Scripts\activate
celery -A app.celery beat --loglevel=info
```

## 🌐 Accessing the Application

1. Open your browser and navigate to: `http://localhost:5173`
2. Login with default admin credentials or register a new account
3. Explore the different dashboards based on your role

## 📁 Project Structure

```
hospital-management-2/
├── backend/
│   ├── app.py                      # Main Flask application
│   ├── celery_config.py            # Celery configuration
│   ├── requirements.txt            # Python dependencies
│   ├── application/
│   │   ├── models.py               # Database models
│   │   ├── config.py               # Application configuration
│   │   ├── database.py             # Database initialization
│   │   ├── security.py             # JWT configuration
│   │   ├── tasks.py                # Celery background tasks
│   │   ├── caching.py              # Redis cache setup
│   │   ├── mail.py                 # Email configuration
│   │   └── routes/
│   │       ├── auth.py             # Authentication routes
│   │       ├── adminroutes.py      # Admin API endpoints
│   │       ├── doctorroutes.py     # Doctor API endpoints
│   │       └── patientroutes.py    # Patient API endpoints
│   └── instance/
│       └── hospital.sqlite3        # SQLite database
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js              # Vite configuration
│   └── src/
│       ├── App.vue                 # Root component
│       ├── main.js                 # Application entry point
│       ├── routes.js               # Vue Router configuration
│       ├── style.css               # Global styles
│       └── components/
│           ├── Home.vue
│           ├── Login.vue
│           ├── Register.vue
│           ├── AdminDashboard.vue
│           ├── AdminPatients.vue
│           ├── AdminDoctors.vue
│           ├── AdminDepartments.vue
│           ├── AdminAppointments.vue
│           ├── DoctorDashboard.vue
│           ├── DoctorAppointments.vue
│           ├── PatientDashboard.vue
│           ├── PatientAppointments.vue
│           ├── BookAppointment.vue
│           └── TreatmentHistory.vue
└── README.md
```

## 🔑 API Endpoints

### Authentication

- `POST /api/register` - Register new user
- `POST /api/login` - User login

### Admin Routes

- `GET /api/admin/patients` - Get all patients
- `GET /api/admin/patients/search` - Search patients
- `PUT /api/admin/patients/:id` - Update patient
- `DELETE /api/admin/patients/:id` - Delete patient
- `GET /api/admin/doctors` - Get all doctors
- `POST /api/admin/doctors` - Add new doctor
- `PUT /api/admin/doctors/:id` - Update doctor
- `DELETE /api/admin/doctors/:id` - Delete doctor
- `GET /api/admin/departments` - Get departments
- `POST /api/admin/departments` - Create department
- `GET /api/admin/appointments` - Get all appointments

### Doctor Routes

- `GET /api/doctor/appointments` - Get doctor's appointments
- `PUT /api/doctor/appointments/:id` - Update appointment status
- `POST /api/doctor/treatment` - Add treatment history
- `GET /api/doctor/treatment/export/:id` - Export treatment history

### Patient Routes

- `GET /api/patient/doctors` - Get available doctors
- `POST /api/patient/appointments` - Book appointment
- `GET /api/patient/appointments` - Get patient appointments
- `GET /api/patient/treatment` - Get treatment history

## ⚙️ Configuration

### Backend Configuration (`application/config.py`)

```python
SQLALCHEMY_DATABASE_URI = 'sqlite:///instance/hospital.sqlite3'
SECRET_KEY = 'your-secret-key'
CACHE_TYPE = 'redis'
CACHE_REDIS_URL = 'redis://localhost:6379/0'
```

### Celery Configuration

- Broker: Redis
- Backend: Redis
- Scheduled tasks for appointment reminders and notifications

## 🧪 Default Test Accounts

**Admin:**

- Email: `admin@hospital.com`
- Password: `admin123`

**Note:** Create doctor and patient accounts through the registration page or admin panel.

## 🐛 Troubleshooting

### Common Issues

1. **Port already in use:**

   - Backend: Change port in `app.py`
   - Frontend: Change port in `vite.config.js`
2. **Database errors:**

   - Delete `instance/hospital.sqlite3` and restart the backend to recreate tables
3. **Redis connection error:**

   - Ensure Redis server is running: `redis-cli ping`
4. **Celery not processing tasks:**

   - Verify Redis is running
   - Check Celery worker and beat are both active
5. **CORS errors:**

   - Verify Flask-CORS is properly configured
   - Check frontend proxy settings in `vite.config.js`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

MIT

## 👥 Authors

- Gourav Rustagi

## 🙏 Acknowledgments

- Flask documentation
- Vue.js community
- Celery documentation
- All contributors and testers

## 📧 Contact

For questions or support, please contact: 23f3000511@ds.study.iitm.ac.in

---

**Note:** Remember to change default passwords and configure proper security measures before deploying to production.
