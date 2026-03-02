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

      <div class="card" style="background: white; color: black;">
        <h2>Today's Appointments: {{ todayAppointments.length }}</h2>
      </div>

      <div class="card">
        <h3>Create New Appointment Slot</h3>
        <div v-if="message" :class="messageClass" style="margin-bottom: 15px;">{{ message }}</div>
        
        <p style="margin-bottom: 15px; color: #666;">
          Create appointment slots one at a time. Patients can only book from slots you create.
        </p>
        
        <form @submit.prevent="createAppointmentSlot" style="max-width: 500px;">
          <div class="form-group">
            <label>Appointment Date</label>
            <input type="date" v-model="newSlot.date" required :min="minDate" />
          </div>
          
          <div class="form-group">
            <label>Appointment Time</label>
            <input type="time" v-model="newSlot.time" required />
          </div>
          
          <button type="submit" class="btn btn-primary">Create Slot</button>
        </form>
      </div>

      <div class="card">
        <h3>My Available Slots</h3>
        <div v-if="loadingSlots" class="loading">Loading...</div>
        <div v-else-if="mySlots.length === 0" style="text-align: center; padding: 20px; color: #666;">
          <p>No appointment slots created yet</p>
        </div>
        <table v-else>
          <thead>
            <tr>
              <th>Date</th>
              <th>Time</th>
              <th>Status</th>
              <th>Patient</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="slot in mySlots" :key="slot.id">
              <td>{{ slot.date }}</td>
              <td>{{ slot.time }}</td>
              <td>
                <span :class="getStatusBadge(slot.status)">{{ slot.status }}</span>
              </td>
              <td>{{ slot.patient_name || 'N/A' }}</td>
            </tr>
          </tbody>
        </table>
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
      loadingSlots: false,
      message: '',
      messageClass: '',
      newSlot: {
        date: '',
        time: ''
      },
      mySlots: []
    }
  },
  computed: {
    minDate() {
      const today = new Date();
      return today.toISOString().split('T')[0];
    }
  },
  mounted() {
    this.fetchDashboardData();
    this.fetchMySlots();
  },
  methods: {
    async createAppointmentSlot() {
      try {
        const token = localStorage.getItem('token');
        
        await axios.post('/api/doctor/appointment-slots', {
          appointment_date: this.newSlot.date,
          appointment_time: this.newSlot.time
        }, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.message = 'Appointment slot created successfully!';
        this.messageClass = 'alert alert-success';
        
        // Reset form
        this.newSlot.date = '';
        this.newSlot.time = '';
        
        // Refresh slots list
        this.fetchMySlots();
        
        setTimeout(() => { this.message = ''; }, 3000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to create slot';
        this.messageClass = 'alert alert-danger';
        setTimeout(() => { this.message = ''; }, 3000);
      }
    },
    async fetchMySlots() {
      try {
        this.loadingSlots = true;
        const token = localStorage.getItem('token');
        const response = await axios.get('/api/doctor/appointment-slots', {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.mySlots = response.data;
        this.loadingSlots = false;
      } catch (error) {
        console.error('Error fetching slots:', error);
        this.loadingSlots = false;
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
