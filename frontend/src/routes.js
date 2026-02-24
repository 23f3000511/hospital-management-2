import { createWebHistory, createRouter } from "vue-router";
import Home from './components/Home.vue';
import Login from './components/Login.vue';
import Register from './components/Register.vue';
import AdminDashboard from './components/AdminDashboard.vue';
import AdminDepartments from './components/AdminDepartments.vue';
import AdminDoctors from './components/AdminDoctors.vue';
import AdminPatients from './components/AdminPatients.vue';
import AdminAppointments from './components/AdminAppointments.vue';
import DoctorDashboard from './components/DoctorDashboard.vue';
import DoctorAppointments from './components/DoctorAppointments.vue';
import PatientDashboard from './components/PatientDashboard.vue';
// import BookAppointment from './components/BookAppointment.vue';
// import PatientAppointments from './components/PatientAppointments.vue';
// import TreatmentHistory from './components/TreatmentHistory.vue';

const routes = [
    { path: '/', name: 'Home', component: Home },
    { path: '/login', name: 'Login', component: Login },
    { path: '/register', name: 'Register', component: Register },
    { path: '/admin/dashboard', name: 'AdminDashboard', component: AdminDashboard },
    { path: '/admin/departments', name: 'AdminDepartments', component: AdminDepartments },
    { path: '/admin/doctors', name: 'AdminDoctors', component: AdminDoctors },
    { path: '/admin/patients', name: 'AdminPatients', component: AdminPatients },
    { path: '/admin/appointments', name: 'AdminAppointments', component: AdminAppointments },
    { path: '/doctor/dashboard', name: 'DoctorDashboard', component: DoctorDashboard },
    { path: '/doctor/appointments', name: 'DoctorAppointments', component: DoctorAppointments },
    // { path: '/patient/dashboard', name: 'PatientDashboard', component: PatientDashboard },
    // { path: '/patient/book-appointment', name: 'BookAppointment', component: BookAppointment },
    // { path: '/patient/appointments', name: 'PatientAppointments', component: PatientAppointments },
    // { path: '/patient/treatment-history', name: 'TreatmentHistory', component: TreatmentHistory },
]

export const router = createRouter({
    history: createWebHistory(),
    routes
})
