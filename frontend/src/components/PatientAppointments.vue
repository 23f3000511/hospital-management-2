<template>
  <div>
    <nav class="navbar">
      <div><h2>Patient Portal - {{ userName }}</h2></div>
      <div>
        <router-link to="/patient/dashboard">Dashboard</router-link>
        <router-link to="/patient/book-appointment">Book Appointment</router-link>
        <router-link to="/patient/appointments">My Appointments</router-link>
        <router-link to="/patient/treatment-history">Treatment History</router-link>
        <a href="#" @click="logout" style="color: #ff6b6b;">Logout</a>
      </div>
    </nav>

    <div class="container">
      <h1 style="margin: 30px 0;">My Appointments</h1>

      <div v-if="message" :class="messageClass">{{ message }}</div>

      <div class="card">
        <h3>Filter by Status</h3>
        <div style="display: flex; gap: 10px;">
          <button @click="filterStatus = ''" :class="filterStatus === '' ? 'btn btn-primary' : 'btn'" 
                  style="background-color: #666;">All</button>
          <button @click="filterStatus = 'Booked'" :class="filterStatus === 'Booked' ? 'btn btn-primary' : 'btn'"
                  style="background-color: #17a2b8;">Booked</button>
          <button @click="filterStatus = 'Completed'" :class="filterStatus === 'Completed' ? 'btn btn-primary' : 'btn'"
                  style="background-color: #28a745;">Completed</button>
          <button @click="filterStatus = 'Cancelled'" :class="filterStatus === 'Cancelled' ? 'btn btn-primary' : 'btn'"
                  style="background-color: #dc3545;">Cancelled</button>
        </div>
      </div>

      <div class="card">
        <h3>Appointments List</h3>
        <div v-if="loading" class="loading">Loading...</div>
        <div v-else-if="filteredAppointments.length === 0" style="text-align: center; padding: 40px; color: #666;">
          <p>No appointments found</p>
        </div>
        <table v-else>
          <thead>
            <tr>
              <th>Date</th>
              <th>Time</th>
              <th>Doctor</th>
              <th>Department</th>
              <th>Specialization</th>
              <th>Reason</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="appt in filteredAppointments" :key="appt.id">
              <td>{{ appt.date }}</td>
              <td>{{ appt.time }}</td>
              <td>Dr. {{ appt.doctor_name }}</td>
              <td>{{ appt.department }}</td>
              <td>{{ appt.specialization }}</td>
              <td>{{ appt.reason || 'N/A' }}</td>
              <td>
                <span :class="getStatusBadge(appt.status)">{{ appt.status }}</span>
              </td>
              <td>
                <button v-if="appt.status === 'Booked'" @click="cancelAppointment(appt.id)" 
                        class="btn btn-danger" style="padding: 5px 15px; font-size: 13px;">
                  Cancel
                </button>
                <span v-else style="color: #999;">-</span>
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
  name: 'PatientAppointments',
  data() {
    return {
      userName: localStorage.getItem('user_name') || 'Patient',
      appointments: [],
      filterStatus: '',
      message: '',
      messageClass: '',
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
        const response = await axios.get('/api/patient/appointments', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.appointments = response.data;
        this.loading = false;
      } catch (error) {
        console.error('Error fetching appointments:', error);
        this.loading = false;
      }
    },
    async cancelAppointment(appointmentId) {
      if (!confirm('Are you sure you want to cancel this appointment?')) {
        return;
      }

      try {
        const token = localStorage.getItem('token');
        await axios.put(`/api/patient/appointments/${appointmentId}/cancel`, {}, {
          headers: { Authorization: `Bearer ${token}` }
        });

        this.message = 'Appointment cancelled successfully';
        this.messageClass = 'alert alert-success';
        this.fetchAppointments();
        
        setTimeout(() => { this.message = ''; }, 3000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to cancel appointment';
        this.messageClass = 'alert alert-danger';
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
