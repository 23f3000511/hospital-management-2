<template>
  <div>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
      <div class="container-fluid">
        <span class="navbar-brand"><i class="fas fa-hospital"></i> Admin Panel</span>
        <div class="navbar-nav ms-auto">
          <router-link to="/admin/dashboard" class="nav-link"><i class="fas fa-tachometer-alt"></i> Dashboard</router-link>
          <router-link to="/admin/departments" class="nav-link"><i class="fas fa-building"></i> Departments</router-link>
          <router-link to="/admin/doctors" class="nav-link"><i class="fas fa-user-md"></i> Doctors</router-link>
          <router-link to="/admin/patients" class="nav-link"><i class="fas fa-users"></i> Patients</router-link>
          <router-link to="/admin/appointments" class="nav-link"><i class="fas fa-calendar-check"></i> Appointments</router-link>
          <a href="#" @click.prevent="logout" style="color: orangered;" class="nav-link text-danger"><i class="fas fa-sign-out-alt"></i> Logout</a>
        </div>
      </div>
    </nav>

    <div class="container-fluid mt-4">
      <div class="row mb-4">
        <div class="col-12">
          <h1 class="fw-bold"><i class="fas fa-tachometer-alt"></i> Admin Dashboard</h1>
          <p class="text-muted">Welcome back, {{ userName }}!</p>
        </div>
      </div>

      <div class="stats-container">
        <div class="stat-card">
          <h2 class="stat-number">{{ stats.total_departments }}</h2>
          <p class="stat-label">Departments</p>
        </div>
        <div class="stat-card">
          <h2 class="stat-number">{{ stats.total_doctors }}</h2>
          <p class="stat-label">Doctors</p>
        </div>
        <div class="stat-card">
          <h2 class="stat-number">{{ stats.total_patients }}</h2>
          <p class="stat-label">Patients</p>
        </div>
        <div class="stat-card">
          <h2 class="stat-number">{{ stats.total_appointments }}</h2>
          <p class="stat-label">Appointments</p>
        </div>
      </div>

      <div class="quick-actions-section">
        <h5 class="section-title">Quick Actions</h5>
        <div class="actions-container">
          <button @click="$router.push('/admin/departments')" class="action-btn action-btn-primary">
            <i class="fas fa-plus-circle"></i> Manage Departments
          </button>
          <button @click="$router.push('/admin/doctors')" class="action-btn action-btn-success">
            <i class="fas fa-user-plus"></i> Manage Doctors
          </button>
          <button @click="$router.push('/admin/appointments')" class="action-btn action-btn-warning">
            <i class="fas fa-calendar-alt"></i> View Appointments
          </button>
          <button @click="$router.push('/admin/patients')" class="action-btn action-btn-info">
            <i class="fas fa-users"></i> Manage Patients
          </button>
        </div>
      </div>

      <div class="row">
        <div class="col-12">
          <div class="card">
            <div class="card-header bg-white">
              <h5 class="mb-0"><i class="fas fa-calendar-check"></i> Recent Appointments</h5>
            </div>
            <div class="card-body">
              <div v-if="loading" class="text-center py-4">
                <div class="spinner-border text-primary" role="status">
                  <span class="visually-hidden">Loading...</span>
                </div>
              </div>
              <div v-else-if="recentAppointments.length === 0" class="text-center text-muted py-4">
                No recent appointments found.
              </div>
              <div v-else class="table-responsive">
                <table class="table table-hover">
          <thead class="table-light">
             <tr>
              <th>ID</th>
              <th>Patient</th>
              <th>Doctor</th>
              <th>Date</th>
              <th>Time</th>
              <th>Reason</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="appt in recentAppointments" :key="appt.id">
              <td>{{ appt.id }}</td>
              <td>{{ appt.patient_name }}</td>
              <td>{{ appt.doctor_name }}</td>
              <td>{{ appt.date }}</td>
              <td>{{ appt.time }}</td>
              <td>{{ appt.reason || 'N/A' }}</td>
              <td>
                <span :class="getStatusBadge(appt.status)">{{ appt.status }}</span>
              </td>
            </tr>
          </tbody>
        </table>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'AdminDashboard',
  data() {
    return {
      stats: {
        total_patients: 0,
        total_doctors: 0,
        total_departments: 0,
        total_appointments: 0
      },
      recentAppointments: [],
      loading: true
    }
  },
  mounted() {
    this.fetchDashboardData();
  },
  methods: {
    async fetchDashboardData() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('/api/admin/dashboard', {
          headers: { Authorization: `Bearer ${token}` }
        });

        this.stats = response.data.stats;
        this.recentAppointments = response.data.recent_appointments;
        this.loading = false;
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
        if (error.response?.status === 401 || error.response?.status === 403) {
          this.$router.push('/login');
        }
      }
    },
    getStatusBadge(status) {
      if (status === 'Booked') return 'badge badge-info';
      if (status === 'Completed') return 'badge badge-success';
      if (status === 'Cancelled') return 'badge badge-danger';
      return 'badge';
    },
    logout() {
      localStorage.clear();
      this.$router.push('/login');
    }
  }
}
</script>
