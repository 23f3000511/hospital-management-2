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
      <h1 style="margin: 30px 0;">Manage Patients</h1>

      <div v-if="message" :class="messageClass">{{ message }}</div>

      <div class="card">
        <h3>Search Patients</h3>
        <input 
          type="text" 
          v-model="searchQuery" 
          @input="searchPatients" 
          placeholder="Search by name, email, phone, or ID..."
          style="width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px;"
        />
      </div>

      <div class="card">
        <h3>All Patients</h3>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Gender</th>
              <th>Age</th>
              <th>Email</th>
              <th>Phone</th>
              <th>Address</th>
              <th>Registered</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="patient in displayPatients" :key="patient.id">
              <td>{{ patient.id }}</td>
              <td>{{ patient.name }}</td>
              <td>{{ patient.gender || 'N/A' }}</td>
              <td>{{ patient.age || 'N/A' }}</td>
              <td>{{ patient.email }}</td>
              <td>{{ patient.phone }}</td>
              <td>{{ patient.address }}</td>
              <td>{{ patient.created_at }}</td>
              <td>
                <button @click="editPatient(patient)" class="btn btn-primary" style="padding: 5px 10px; font-size: 12px;">
                  Edit
                </button>
                <button @click="deletePatient(patient.id)" class="btn btn-danger" style="padding: 5px 10px; font-size: 12px; margin-left: 5px;">
                  Delete
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Edit Patient Modal -->
      <div v-if="showEditModal" style="position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000;">
        <div class="card" style="max-width: 500px; width: 90%; max-height: 90vh; overflow-y: auto;">
          <h3>Edit Patient Details</h3>
          <form @submit.prevent="updatePatient">
            <div class="form-group">
              <label>Full Name</label>
              <input type="text" v-model="editingPatient.name" required />
            </div>
            <div class="form-group">
            <div class="form-group">
              <label>Gender</label>
              <select v-model="editingPatient.gender" required>
                <option value="">Select Gender</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
              </select>
            </div>
            <div class="form-group">
              <label>Age</label>
              <input type="number" v-model="editingPatient.age" required />
            </div>
              <label>Phone</label>
              <input type="tel" v-model="editingPatient.phone" required />
            </div>
            <div class="form-group">
              <label>Address</label>
              <textarea v-model="editingPatient.address"></textarea>
            </div>
            <div style="display: flex; gap: 10px;">
              <button type="submit" class="btn btn-success">Save Changes</button>
              <button type="button" @click="showEditModal = false" class="btn btn-danger">Cancel</button>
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
  name: 'AdminPatients',
  data() {
    return {
      patients: [],
      searchResults: [],
      searchQuery: '',
      showEditModal: false,
      editingPatient: {},
      message: '',
      messageClass: ''
    }
  },
  computed: {
    displayPatients() {
      return this.searchQuery ? this.searchResults : this.patients;
    }
  },
  mounted() {
    this.fetchPatients();
  },
  methods: {
    async fetchPatients() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get(`/api/admin/patients?_=${Date.now()}`, {
          headers: { 
            Authorization: `Bearer ${token}`,
            'Cache-Control': 'no-cache, no-store, must-revalidate',
            'Pragma': 'no-cache'
          }
        });
        this.patients = response.data;
      } catch (error) {
        console.error('Error fetching patients:', error);
      }
    },
    async searchPatients() {
      if (!this.searchQuery) {
        this.searchResults = [];
        return;
      }

      try {
        const token = localStorage.getItem('token');
        const response = await axios.get(`/api/admin/patients/search?query=${this.searchQuery}`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.searchResults = response.data;
      } catch (error) {
        console.error('Error searching patients:', error);
      }
    },
    editPatient(patient) {
      this.editingPatient = { ...patient, full_name: patient.name };
      this.showEditModal = true;
    },
    async updatePatient() {
      try {
        const token = localStorage.getItem('token');
        await axios.put(`/api/admin/patients/${this.editingPatient.id}`, {
          full_name: this.editingPatient.name,
          gender: this.editingPatient.gender,
          age: this.editingPatient.age,
          phone: this.editingPatient.phone,
          address: this.editingPatient.address
        }, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.message = 'Patient updated successfully!';
        this.messageClass = 'alert alert-success';
        this.showEditModal = false;
        this.fetchPatients();
        
        setTimeout(() => { this.message = ''; }, 3000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to update patient';
        this.messageClass = 'alert alert-danger';
      }
    },
    async deletePatient(patientId) {
      if (!confirm('Are you sure you want to permanently delete this patient? This will remove them and all their appointments/treatment history from the database. This action cannot be undone.')) {
        return;
      }

      try {
        const token = localStorage.getItem('token');
        const response = await axios.delete(`/api/admin/patients/${patientId}`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.message = response.data.message || 'Patient deleted successfully!';
        this.messageClass = 'alert alert-success';
        this.fetchPatients();
        
        setTimeout(() => { this.message = ''; }, 3000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to delete patient';
        this.messageClass = 'alert alert-danger';
      }
    },
    logout() {
      localStorage.clear();
      this.$router.push('/login');
    }
  }
}
</script>
