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
      <h1 style="margin: 30px 0;">Patient Dashboard</h1>

      <div class="card" style="background: white; color: black;">
        <h2>Welcome, {{ userName }}!</h2>
        <p>Manage your healthcare appointments and records</p>
      </div>

      <div class="card">
        <h3>Upcoming Appointments</h3>
        <div v-if="loading" class="loading">Loading...</div>
        <div v-else-if="upcomingAppointments.length === 0" style="text-align: center; padding: 40px; color: #666;">
          <p>No upcoming appointments</p>
          <router-link to="/patient/book-appointment" class="btn btn-primary" style="text-decoration: none; margin-top: 15px;">
            Book an Appointment
          </router-link>
        </div>
        <table v-else>
          <thead>
            <tr>
              <th>Date</th>
              <th>Time</th>
              <th>Doctor</th>
              <th>Specialization</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="appt in upcomingAppointments" :key="appt.id">
              <td>{{ appt.date }}</td>
              <td>{{ appt.time }}</td>
              <td>Dr. {{ appt.doctor_name }}</td>
              <td>{{ appt.specialization }}</td>
              <td>
                <span :class="getStatusBadge(appt.status)">{{ appt.status }}</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="card">
        <h3>Recent Visits</h3>
        <div v-if="recentAppointments.length === 0" style="text-align: center; padding: 20px; color: #666;">
          <p>No recent visits</p>
        </div>
        <table v-else>
          <thead>
            <tr>
              <th>Date</th>
              <th>Time</th>
              <th>Doctor</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="appt in recentAppointments" :key="appt.id">
              <td>{{ appt.date }}</td>
              <td>{{ appt.time }}</td>
              <td>Dr. {{ appt.doctor_name }}</td>
              <td>
                <span :class="getStatusBadge(appt.status)">{{ appt.status }}</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="card">
        <h3>My Profile</h3>
        <div v-if="message" :class="messageClass" style="margin-bottom: 15px;">{{ message }}</div>
        
        <form @submit.prevent="updateProfile" style="max-width: 600px;">
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
            <div class="form-group">
              <label>Full Name</label>
              <input type="text" v-model="profile.full_name" required />
            </div>
            <div class="form-group">
              <label>Email (Read-only)</label>
              <input type="email" v-model="profile.email" disabled style="background: #f0f0f0;" />
            </div>
            <div class="form-group">
              <label>Phone</label>
              <input type="tel" v-model="profile.phone" required />
            </div>
            <div class="form-group" style="grid-column: 1 / -1;">
              <label>Address</label>
              <textarea v-model="profile.address" rows="3"></textarea>
            </div>
          </div>
          
          <div style="border-top: 1px solid #ddd; margin: 20px 0; padding-top: 20px;">
            <h4 style="margin-bottom: 15px;">Change Password (Optional)</h4>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
              <div class="form-group">
                <label>Current Password</label>
                <input type="password" v-model="passwordData.current_password" />
              </div>
              <div class="form-group">
                <label>New Password</label>
                <input type="password" v-model="passwordData.new_password" />
              </div>
            </div>
            <p style="font-size: 13px; color: #666; margin-top: 5px;">
              Leave blank if you don't want to change your password
            </p>
          </div>
          
          <button type="submit" class="btn btn-primary">Update Profile</button>
        </form>
      </div>

      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-top: 30px;">
        <router-link to="/patient/book-appointment" style="text-decoration: none;">
          <div class="card" style="background: white; color: black; cursor: pointer; text-align: center;">
            <h3>Book Appointment</h3>
            <p>Schedule a new appointment with a doctor</p>
          </div>
        </router-link>
        
        <router-link to="/patient/treatment-history" style="text-decoration: none;">
          <div class="card" style="background: white; color: black; cursor: pointer; text-align: center;">
            <h3>Treatment History</h3>
            <p>View your complete medical records</p>
          </div>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'PatientDashboard',
  data() {
    return {
      userName: localStorage.getItem('user_name') || 'Patient',
      upcomingAppointments: [],
      recentAppointments: [],
      loading: true,
      profile: {
        full_name: '',
        email: '',
        phone: '',
        address: ''
      },
      passwordData: {
        current_password: '',
        new_password: ''
      },
      message: '',
      messageClass: ''
    }
  },
  mounted() {
    this.fetchDashboardData();
    this.fetchProfile();
  },
  methods: {
    async fetchDashboardData() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('/api/patient/dashboard', {
          headers: { Authorization: `Bearer ${token}` }
        });

        this.upcomingAppointments = response.data.upcoming_appointments;
        this.recentAppointments = response.data.recent_appointments;
        this.loading = false;
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
        if (error.response?.status === 401 || error.response?.status === 403) {
          this.$router.push('/login');
        }
        this.loading = false;
      }
    },
    async fetchProfile() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('/api/patient/profile', {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.profile = response.data;
      } catch (error) {
        console.error('Error fetching profile:', error);
      }
    },
    async updateProfile() {
      try {
        const token = localStorage.getItem('token');
        const updateData = {
          full_name: this.profile.full_name,
          phone: this.profile.phone,
          address: this.profile.address
        };
        
        // Include password data if provided
        if (this.passwordData.new_password) {
          if (!this.passwordData.current_password) {
            this.message = 'Please enter your current password to change it';
            this.messageClass = 'alert alert-danger';
            setTimeout(() => { this.message = ''; }, 3000);
            return;
          }
          updateData.current_password = this.passwordData.current_password;
          updateData.new_password = this.passwordData.new_password;
        }
        
        await axios.put('/api/patient/profile', updateData, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        // Update local storage name
        localStorage.setItem('user_name', this.profile.full_name);
        this.userName = this.profile.full_name;
        
        // Clear password fields
        this.passwordData.current_password = '';
        this.passwordData.new_password = '';
        
        this.message = 'Profile updated successfully!';
        this.messageClass = 'alert alert-success';
        setTimeout(() => { this.message = ''; }, 3000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to update profile';
        this.messageClass = 'alert alert-danger';
        setTimeout(() => { this.message = ''; }, 3000);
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
