<template>
  <div>
    <nav class="navbar">
      <div><h2>Hospital Admin Panel</h2></div>
      <div>
        <router-link to="/admin/dashboard">Dashboard</router-link>
        <router-link to="/admin/departments">Departments</router-link>
        <router-link to="/admin/doctors">Doctors</router-link>
        <router-link to="/admin/patients">Patients</router-link>
        <router-link to="/admin/appointments">Appointments</router-link>
        <a href="#" @click="logout" style="color: #ff6b6b;">Logout</a>
      </div>
    </nav>

    <div class="container">
      <h1 style="margin: 30px 0;">All Appointments</h1>

      <div class="card">
        <h3>Filter by Status</h3>
        <div style="display: flex; gap: 10px;">
          <button @click="filterStatus = ''" :class="filterStatus === '' ? 'btn btn-primary' : 'btn'" 
                  style="background-color: #666;">All</button>
           <button @click="filterStatus = 'Available'" :class="filterStatus === 'Available' ? 'btn btn-primary' : 'btn'"
                  style="background-color: cyan;">Available</button>
          <button @click="filterStatus = 'Booked'" :class="filterStatus === 'Booked' ? 'btn btn-primary' : 'btn'"
                  style="background-color: green;">Booked</button>
          <button @click="filterStatus = 'Completed'" :class="filterStatus === 'Completed' ? 'btn btn-primary' : 'btn'"
                  style="background-color: orange;">Completed</button>
          <button @click="filterStatus = 'Cancelled'" :class="filterStatus === 'Cancelled' ? 'btn btn-primary' : 'btn'"
                  style="background-color: red;">Cancelled</button>
        </div>
      </div>

      <div class="card">
        <h3>Appointments List</h3>
        <div v-if="loading" class="loading">Loading...</div>
        <table v-else>
          <thead>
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
            <tr v-for="appt in filteredAppointments" :key="appt.id">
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
</template>

<script>
import axios from 'axios';

export default {
  name: 'AdminAppointments',
  data() {
    return {
      appointments: [],
      filterStatus: '',
      loading: true
    }
  },
  computed: {
    filteredAppointments() {
      if (!this.filterStatus) return this.appointments;
      return this.appointments.filter(appt => appt.status === this.filterStatus);
    }
  },
  mounted() {
    this.fetchAppointments();
  },
  methods: {
    async fetchAppointments() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('/api/admin/appointments', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.appointments = response.data;
        this.loading = false;
      } catch (error) {
        console.error('Error fetching appointments:', error);
        this.loading = false;
      }
    },
    getStatusBadge(status) {
      if (status === 'Booked') return 'badge badge-info';
      if (status === 'Completed') return 'badge badge-success';
      if (status === 'Cancelled') return 'badge badge-danger';
      if (status === 'Available') return 'badge badge-warning';
      return 'badge';
    },
    logout() {
      localStorage.clear();
      this.$router.push('/login');
    }
  }
}
</script>
