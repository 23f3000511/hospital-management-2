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
      <h1 style="margin: 30px 0;">My Appointments</h1>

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
        <h3>All Appointments</h3>
        <div v-if="loading" class="loading">Loading...</div>
        <table v-else>
          <thead>
            <tr>
              <th>Date</th>
              <th>Time</th>
              <th>Patient Name</th>
              <th>Phone</th>
              <th>Reason</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="appt in filteredAppointments" :key="appt.id">
              <td>{{ appt.date }}</td>
              <td>{{ appt.time }}</td>
              <td>{{ appt.patient_name }}</td>
              <td>{{ appt.patient_phone }}</td>
              <td>{{ appt.reason || 'N/A' }}</td>
              <td>
                <span :class="getStatusBadge(appt.status)">{{ appt.status }}</span>
              </td>
              <td>
                <button v-if="appt.status === 'Booked'" @click="openTreatmentModal(appt)" 
                        class="btn btn-success" style="padding: 5px 15px; font-size: 13px; margin-right: 5px;">
                  Add Treatment
                </button>
                <button v-if="appt.status === 'Booked'" @click="cancelAppointment(appt.id)" 
                        class="btn btn-danger" style="padding: 5px 15px; font-size: 13px; margin-right: 5px;">
                  Cancel
                </button>
                <button @click="viewPatientHistory(appt.patient_id)" 
                        class="btn btn-primary" style="padding: 5px 15px; font-size: 13px;">
                  View History
                </button>
              </td>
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
              <button type="submit" class="btn btn-success">Save & Complete</button>
              <button type="button" @click="showTreatmentModal = false" class="btn btn-danger">Cancel</button>
            </div>
          </form>
        </div>
      </div>

      <!-- Patient History Modal -->
      <div v-if="showHistoryModal" style="position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000; overflow-y: auto; padding: 20px;">
        <div class="card" style="max-width: 800px; width: 100%; max-height: 90vh; overflow-y: auto;">
          <h3>Patient Treatment History</h3>
          <p><strong>Patient:</strong> {{ patientHistory.patient_name }}</p>
          <p><strong>Phone:</strong> {{ patientHistory.patient_phone }}</p>
          
          <div v-if="patientHistory.history.length === 0" style="text-align: center; padding: 20px; color: #666;">
            <p>No treatment history available</p>
          </div>
          
          <div v-else style="margin-top: 20px;">
            <div v-for="record in patientHistory.history" :key="record.appointment_id" 
                 style="border: 1px solid #ddd; padding: 15px; margin-bottom: 15px; border-radius: 5px;">
              <p><strong>Date:</strong> {{ record.date }}</p>
              <p><strong>Doctor:</strong> {{ record.doctor_name }} ({{ record.specialization }})</p>
              <p><strong>Diagnosis:</strong> {{ record.diagnosis }}</p>
              <p><strong>Prescription:</strong> {{ record.prescription }}</p>
              <p v-if="record.treatment_notes"><strong>Notes:</strong> {{ record.treatment_notes }}</p>
              <p v-if="record.next_visit_date"><strong>Next Visit:</strong> {{ record.next_visit_date }}</p>
            </div>
          </div>
          
          <button @click="showHistoryModal = false" class="btn btn-primary" style="margin-top: 15px;">Close</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'DoctorAppointments',
  data() {
    return {
      userName: localStorage.getItem('user_name') || 'Doctor',
      appointments: [],
      filterStatus: '',
      showTreatmentModal: false,
      showHistoryModal: false,
      selectedAppointment: null,
      patientHistory: {
        patient_name: '',
        patient_phone: '',
        history: []
      },
      treatmentData: {
        diagnosis: '',
        prescription: '',
        treatment_notes: '',
        next_visit_date: ''
      },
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
        const response = await axios.get('/api/doctor/appointments', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.appointments = response.data;
        this.loading = false;
      } catch (error) {
        console.error('Error fetching appointments:', error);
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
        this.fetchAppointments();
      } catch (error) {
        alert(error.response?.data?.message || 'Failed to save treatment history');
      }
    },
    async cancelAppointment(appointmentId) {
      if (!confirm('Are you sure you want to cancel this appointment?')) {
        return;
      }

      try {
        const token = localStorage.getItem('token');
        await axios.put(
          `/api/doctor/appointments/${appointmentId}/cancel`,
          {},
          {
            headers: { Authorization: `Bearer ${token}` }
          }
        );

        alert('Appointment cancelled successfully!');
        this.fetchAppointments();
      } catch (error) {
        alert(error.response?.data?.message || 'Failed to cancel appointment');
      }
    },
    async viewPatientHistory(patientId) {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get(`/api/doctor/patients/${patientId}/history`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.patientHistory = response.data;
        this.showHistoryModal = true;
      } catch (error) {
        alert('Failed to load patient history');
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
