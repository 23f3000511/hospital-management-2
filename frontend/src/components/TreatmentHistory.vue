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
      <h1 style="margin: 30px 0;">Treatment History</h1>

      <div v-if="message" :class="messageClass">{{ message }}</div>

      <div class="card">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
          <h3>Complete Medical Records</h3>
          <button @click="exportCSV" class="btn btn-success" :disabled="exportLoading">
            {{ exportLoading ? 'Exporting...' : '📥 Export as CSV' }}
          </button>
        </div>
        
        <div v-if="exportTaskId" class="alert alert-info">
          Your CSV export is being prepared. You will receive an email with download link when it's ready.
        </div>
      </div>

      <div class="card">
        <h3>Treatment Records</h3>
        <div v-if="loading" class="loading">Loading...</div>
        <div v-else-if="history.length === 0" style="text-align: center; padding: 40px; color: #666;">
          <p>No treatment history available</p>
          <router-link to="/patient/book-appointment" class="btn btn-primary" style="text-decoration: none; margin-top: 15px;">
            Book Your First Appointment
          </router-link>
        </div>
        <div v-else>
          <div v-for="record in history" :key="record.appointment_id" 
               style="border: 1px solid #ddd; padding: 20px; margin-bottom: 20px; border-radius: 8px; background: white;">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 15px; padding-bottom: 15px; border-bottom: 2px solid #f5f5f5;">
              <div>
                <p style="color: #666; font-size: 13px; margin-bottom: 5px;">Appointment Date</p>
                <p style="font-weight: bold; color: #333;">{{ record.date }}</p>
              </div>
              <div>
                <p style="color: #666; font-size: 13px; margin-bottom: 5px;">Doctor</p>
                <p style="font-weight: bold; color: #333;">Dr. {{ record.doctor_name }}</p>
              </div>
              <div>
                <p style="color: #666; font-size: 13px; margin-bottom: 5px;">Specialization</p>
                <p style="font-weight: bold; color: #667eea;">{{ record.specialization }}</p>
              </div>
              <div v-if="record.next_visit_date">
                <p style="color: #666; font-size: 13px; margin-bottom: 5px;">Next Visit</p>
                <p style="font-weight: bold; color: #28a745;">{{ record.next_visit_date }}</p>
              </div>
            </div>
            
            <div style="margin-bottom: 15px;">
              <p style="color: #666; font-size: 13px; margin-bottom: 5px;">Diagnosis</p>
              <p style="background: #f8f9fa; padding: 10px; border-radius: 5px; white-space: pre-wrap;">{{ record.diagnosis }}</p>
            </div>
            
            <div style="margin-bottom: 15px;">
              <p style="color: #666; font-size: 13px; margin-bottom: 5px;">Prescription</p>
              <p style="background: #fff3cd; padding: 10px; border-radius: 5px; white-space: pre-wrap;">{{ record.prescription }}</p>
            </div>
            
            <div v-if="record.treatment_notes">
              <p style="color: #666; font-size: 13px; margin-bottom: 5px;">Treatment Notes</p>
              <p style="background: #d1ecf1; padding: 10px; border-radius: 5px; white-space: pre-wrap;">{{ record.treatment_notes }}</p>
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
  name: 'TreatmentHistory',
  data() {
    return {
      userName: localStorage.getItem('user_name') || 'Patient',
      history: [],
      exportTaskId: null,
      exportLoading: false,
      message: '',
      messageClass: '',
      loading: true
    }
  },
  mounted() {
    this.fetchHistory();
  },
  methods: {
    async fetchHistory() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('/api/patient/treatment-history', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.history = response.data;
        this.loading = false;
      } catch (error) {
        console.error('Error fetching treatment history:', error);
        this.loading = false;
      }
    },
    async exportCSV() {
      this.exportLoading = true;
      
      try {
        const token = localStorage.getItem('token');
        const response = await axios.post('/api/patient/export-csv', {}, {
          headers: { Authorization: `Bearer ${token}` }
        });

        this.exportTaskId = response.data.task_id;
        this.message = response.data.message;
        this.messageClass = 'alert alert-success';
        this.exportLoading = false;
        
        // Check export status periodically
        this.checkExportStatus();
      } catch (error) {
        this.message = 'Failed to start CSV export';
        this.messageClass = 'alert alert-danger';
        this.exportLoading = false;
      }
    },
    async checkExportStatus() {
      if (!this.exportTaskId) return;

      const token = localStorage.getItem('token');
      
      const checkStatus = async () => {
        try {
          const response = await axios.get(`/api/patient/export-status/${this.exportTaskId}`, {
            headers: { Authorization: `Bearer ${token}` }
          });

          if (response.data.status === 'completed') {
            this.message = 'CSV export completed! Check your email for the download link.';
            this.messageClass = 'alert alert-success';
            this.exportTaskId = null;
          } else {
            // Check again after 3 seconds
            setTimeout(checkStatus, 3000);
          }
        } catch (error) {
          console.error('Error checking export status:', error);
        }
      };

      checkStatus();
    },
    logout() {
      localStorage.clear();
      this.$router.push('/login');
    }
  }
}
</script>
