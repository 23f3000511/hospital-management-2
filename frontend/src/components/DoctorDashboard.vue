<template>
  <div>
    <nav class="navbar">
      <div><h2>Doctor Portal - {{ userName }}</h2></div>
      <div>
        <router-link to="/doctor/dashboard">Dashboard</router-link>
        <router-link to="/doctor/appointments">My Appointments</router-link>
        <a href="#" @click="logout" style="color: #ff6b6b;">Logout</a>
      </div>
    </nav>

    <div class="container">
      <h1 style="margin: 30px 0;">Doctor Dashboard</h1>

      <div class="card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
        <h2>Today's Appointments: {{ todayAppointments.length }}</h2>
      </div>

      <div class="card">
        <h3>Set My Availability (Next 7 Days)</h3>
        <div v-if="message" :class="messageClass" style="margin-bottom: 15px;">{{ message }}</div>
        
        <p style="margin-bottom: 15px; color: #666;">
          Configure your available time slots for the next 7 days. Patients can only book appointments during these times.
        </p>
        
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 15px; margin-bottom: 20px;">
          <div v-for="(day, index) in next7Days" :key="index" 
               style="border: 1px solid #ddd; padding: 15px; border-radius: 5px;">
            <h4 style="margin-bottom: 10px;">{{ day.label }}</h4>
            <p style="font-size: 13px; color: #666; margin-bottom: 10px;">{{ day.date }}</p>
            
            <div class="form-group" style="margin-bottom: 10px;">
              <label style="display: flex; align-items: center; gap: 5px;">
                <input type="checkbox" v-model="day.enabled" />
                <span>Available this day</span>
              </label>
            </div>
            
            <div v-if="day.enabled">
              <div class="form-group">
                <label>Start Time</label>
                <input type="time" v-model="day.start_time" />
              </div>
              <div class="form-group">
                <label>End Time</label>
                <input type="time" v-model="day.end_time" />
              </div>
            </div>
          </div>
        </div>
        
        <button @click="saveAvailability" class="btn btn-primary">Save Availability</button>
        <button @click="loadAvailability" class="btn" style="margin-left: 10px; background: #6c757d;">Load Current</button>
      </div>

      <div class="card">
        <h3>Today's Schedule</h3>
        <div v-if="loading" class="loading">Loading...</div>
        <div v-else-if="todayAppointments.length === 0" style="text-align: center; padding: 40px; color: #666;">
          <p>No appointments scheduled for today</p>
        </div>
        <table v-else>
          <thead>
            <tr>
              <th>Time</th>
              <th>Patient Name</th>
              <th>Phone</th>
              <th>Reason</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="appt in todayAppointments" :key="appt.id">
              <td>{{ appt.time }}</td>
              <td>{{ appt.patient_name }}</td>
              <td>{{ appt.patient_phone }}</td>
              <td>{{ appt.reason || 'N/A' }}</td>
              <td>
                <span :class="getStatusBadge(appt.status)">{{ appt.status }}</span>
              </td>
              <td>
                <button v-if="appt.status === 'Booked'" @click="openTreatmentModal(appt)" 
                        class="btn btn-success" style="padding: 5px 15px; font-size: 13px;">
                  Add Treatment
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="card">
        <h3>Upcoming Appointments</h3>
        <div v-if="upcomingAppointments.length === 0" style="text-align: center; padding: 20px; color: #666;">
          <p>No upcoming appointments</p>
        </div>
        <table v-else>
          <thead>
            <tr>
              <th>Date</th>
              <th>Time</th>
              <th>Patient Name</th>
              <th>Reason</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="appt in upcomingAppointments" :key="appt.id">
              <td>{{ appt.date }}</td>
              <td>{{ appt.time }}</td>
              <td>{{ appt.patient_name }}</td>
              <td>{{ appt.reason || 'N/A' }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Treatment Modal -->
      <div v-if="showTreatmentModal" style="position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000; overflow-y: auto; padding: 20px;">
        <div class="card" style="max-width: 600px; width: 100%; max-height: 90vh; overflow-y: auto;">
          <h3>Add Treatment History</h3>
          <p><strong>Patient:</strong> {{ selectedAppointment?.patient_name }}</p>
          <form @submit.prevent="submitTreatment">
            <div class="form-group">
              <label>Diagnosis</label>
              <textarea v-model="treatmentData.diagnosis" required rows="4"></textarea>
            </div>
            <div class="form-group">
              <label>Prescription</label>
              <textarea v-model="treatmentData.prescription" required rows="4"></textarea>
            </div>
            <div class="form-group">
              <label>Treatment Notes</label>
              <textarea v-model="treatmentData.treatment_notes" rows="4"></textarea>
            </div>
            <div class="form-group">
              <label>Next Visit Date (Optional)</label>
              <input type="date" v-model="treatmentData.next_visit_date" />
            </div>
            <div style="display: flex; gap: 10px;">
              <button type="submit" class="btn btn-success">Save & Complete Appointment</button>
              <button type="button" @click="showTreatmentModal = false" class="btn btn-danger">Cancel</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'DoctorDashboard',
  data() {
    return {
      userName: localStorage.getItem('user_name') || 'Doctor',
      todayAppointments: [],
      upcomingAppointments: [],
      showTreatmentModal: false,
      selectedAppointment: null,
      treatmentData: {
        diagnosis: '',
        prescription: '',
        treatment_notes: '',
        next_visit_date: ''
      },
      loading: true,
      message: '',
      messageClass: '',
      next7Days: []
    }
  },
  mounted() {
    this.fetchDashboardData();
    this.initializeNext7Days();
    this.loadAvailability();
  },
  methods: {
    initializeNext7Days() {
      const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
      this.next7Days = [];
      
      for (let i = 0; i < 7; i++) {
        const date = new Date();
        date.setDate(date.getDate() + i);
        
        this.next7Days.push({
          date: date.toISOString().split('T')[0],
          label: i === 0 ? 'Today' : i === 1 ? 'Tomorrow' : days[date.getDay()],
          enabled: false,
          start_time: '09:00',
          end_time: '17:00'
        });
      }
    },
    async loadAvailability() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('/api/doctor/availability', {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        const slots = response.data;
        
        // Map slots to next7Days
        this.next7Days.forEach(day => {
          const daySlot = slots.find(slot => slot.date === day.date);
          if (daySlot) {
            day.enabled = true;
            day.start_time = daySlot.start_time;
            day.end_time = daySlot.end_time;
          }
        });
      } catch (error) {
        console.error('Error loading availability:', error);
      }
    },
    async saveAvailability() {
      try {
        const token = localStorage.getItem('token');
        
        // Filter enabled days and prepare slots
        const slots = this.next7Days
          .filter(day => day.enabled)
          .map(day => ({
            date: day.date,
            start_time: day.start_time,
            end_time: day.end_time
          }));
        
        if (slots.length === 0) {
          this.message = 'Please enable at least one day';
          this.messageClass = 'alert alert-danger';
          setTimeout(() => { this.message = ''; }, 3000);
          return;
        }
        
        await axios.post('/api/doctor/availability', 
          { slots },
          { headers: { Authorization: `Bearer ${token}` } }
        );
        
        this.message = 'Availability saved successfully!';
        this.messageClass = 'alert alert-success';
        setTimeout(() => { this.message = ''; }, 3000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to save availability';
        this.messageClass = 'alert alert-danger';
        setTimeout(() => { this.message = ''; }, 3000);
      }
    },
    async fetchDashboardData() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('/api/doctor/dashboard', {
          headers: { Authorization: `Bearer ${token}` }
        });

        this.todayAppointments = response.data.today_appointments;
        this.upcomingAppointments = response.data.upcoming_appointments;
        this.loading = false;
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
        if (error.response?.status === 401 || error.response?.status === 403) {
          this.$router.push('/login');
        }
        this.loading = false;
      }
    },
    openTreatmentModal(appointment) {
      this.selectedAppointment = appointment;
      this.treatmentData = {
        diagnosis: '',
        prescription: '',
        treatment_notes: '',
        next_visit_date: ''
      };
      this.showTreatmentModal = true;
    },
    async submitTreatment() {
      try {
        const token = localStorage.getItem('token');
        await axios.post(
          `/api/doctor/appointments/${this.selectedAppointment.id}/treatment`,
          this.treatmentData,
          {
            headers: { Authorization: `Bearer ${token}` }
          }
        );

        alert('Treatment history saved successfully!');
        this.showTreatmentModal = false;
        this.fetchDashboardData();
      } catch (error) {
        alert(error.response?.data?.message || 'Failed to save treatment history');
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
