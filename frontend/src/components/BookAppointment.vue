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
      <h1 style="margin: 30px 0;">Book Appointment</h1>

      <div v-if="message" :class="messageClass">{{ message }}</div>

      <div class="card">
        <h3>Search Doctors</h3>
        <input 
          type="text" 
          v-model="searchQuery" 
          @input="searchDoctors" 
          placeholder="Search by doctor name or specialization..."
          style="width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px;"
        />
      </div>

      <div class="card">
        <h3>Available Doctors</h3>
        <div v-if="loading" class="loading">Loading...</div>
        <div v-else-if="displayDoctors.length === 0" style="text-align: center; padding: 20px; color: #666;">
          <p>No doctors found</p>
        </div>
        <div v-else style="display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px;">
          <div v-for="doctor in displayDoctors" :key="doctor.id" 
               style="border: 1px solid #ddd; padding: 20px; border-radius: 8px; background: white;">
            <h4 style="color: #667eea; margin-bottom: 10px;">Dr. {{ doctor.name }}</h4>
            <p><strong>Specialization:</strong> {{ doctor.specialization }}</p>
            <p><strong>Department:</strong> {{ doctor.department }}</p>
            <p><strong>Experience:</strong> {{ doctor.experience_years }} years</p>
            <p><strong>Consultation Fee:</strong> INR{{ doctor.consultation_fee }}</p>
            <button @click="selectDoctor(doctor)" class="btn btn-primary" style="margin-top: 10px; width: 100%;">
              Book Appointment
            </button>
          </div>
        </div>
      </div>

      <!-- Booking the appointement linked to patient.py-->
      <div v-if="showBookingModal" style="position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000;">
        <div class="card" style="max-width: 500px; width: 90%;">
          <h3>Book Appointment</h3>
          <p><strong>Doctor:</strong> Dr. {{ selectedDoctor?.name }}</p>
          <p><strong>Specialization:</strong> {{ selectedDoctor?.specialization }}</p>
          
          <form @submit.prevent="submitBooking">
            <div class="form-group">
              <label>Select Available Slot</label>
              <div v-if="loadingSlots" style="padding: 10px; color: #666;">Loading available slots...</div>
              <div v-else-if="availableSlots.length === 0" style="padding: 10px; color: #dc3545; background: #ffe6e6; border-radius: 5px;">
                No available slots for this doctor. Please select another doctor.
              </div>
              <select v-else v-model="bookingData.slot_id" required>
                <option value="">-- Select a time slot --</option>
                <option v-for="slot in availableSlots" :key="slot.id" :value="slot.id">
                  {{ slot.display }}
                </option>
              </select>
            </div>
            
            <div class="form-group">
              <label>Reason for Visit</label>
              <textarea v-model="bookingData.reason" rows="3" placeholder="Describe your symptoms or reason for consultation"></textarea>
            </div>
            
            <div style="display: flex; gap: 10px;">
              <button type="submit" class="btn btn-success" :disabled="availableSlots.length === 0">Confirm Booking</button>
              <button type="button" @click="closeBookingModal" class="btn btn-danger">Cancel</button>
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
  name: 'BookAppointment',
  data() {
    return {
      userName: localStorage.getItem('user_name') || 'Patient',
      doctors: [],
      searchResults: [],
      searchQuery: '',
      showBookingModal: false,
      selectedDoctor: null,
      availableSlots: [],
      loadingSlots: false,
      bookingData: {
        slot_id: '',
        reason: ''
      },
      message: '',
      messageClass: '',
      loading: true
    }
  },
  computed: {
    displayDoctors() {
      return this.searchQuery ? this.searchResults : this.doctors;
    }
  },
  mounted() {
    this.fetchDoctors();
  },
  methods: {
    async fetchDoctors() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('/api/admin/doctors', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.doctors = response.data;
        this.loading = false;
      } catch (error) {
        console.error('Error fetching doctors:', error);
        this.loading = false;
      }
    },
    async searchDoctors() {
      if (!this.searchQuery) {
        this.searchResults = [];
        return;
      }

      try {
        const token = localStorage.getItem('token');
        const response = await axios.get(`/api/admin/doctors/search?query=${this.searchQuery}`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.searchResults = response.data;
      } catch (error) {
        console.error('Error searching doctors:', error);
      }
    },
    selectDoctor(doctor) {
      this.selectedDoctor = doctor;
      this.bookingData = {
        slot_id: '',
        reason: ''
      };
      this.showBookingModal = true;
      this.fetchAvailableSlots(doctor.id);
    },
    async fetchAvailableSlots(doctorId) {
      try {
        this.loadingSlots = true;
        const token = localStorage.getItem('token');
        const response = await axios.get(`/api/doctors/${doctorId}/available-slots`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.availableSlots = response.data;
        this.loadingSlots = false;
      } catch (error) {
        console.error('Error fetching available slots:', error);
        this.availableSlots = [];
        this.loadingSlots = false;
      }
    },
    async submitBooking() {
      try {
        const token = localStorage.getItem('token');
        await axios.post('/api/patient/appointments', {
          slot_id: this.bookingData.slot_id,
          reason: this.bookingData.reason
        }, {
          headers: { Authorization: `Bearer ${token}` }
        });

        this.message = 'Appointment booked successfully! You will receive a reminder via email.';
        this.messageClass = 'alert alert-success';
        this.showBookingModal = false;
        
        setTimeout(() => {
          this.message = '';
          this.$router.push('/patient/appointments');
        }, 2000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to book appointment';
        this.messageClass = 'alert alert-danger';
        this.showBookingModal = false;
      }
    },
    closeBookingModal() {
      this.showBookingModal = false;
      this.availableSlots = [];
    },
    logout() {
      localStorage.clear();
      this.$router.push('/login');
    }
  }
}
</script>
