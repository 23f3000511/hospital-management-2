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
      <h1 style="margin: 30px 0;">Manage Doctors</h1>

      <div v-if="message" :class="messageClass">{{ message }}</div>

      <div class="card">
        <h3>Add New Doctor</h3>
        <form @submit.prevent="addDoctor">
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
            <div class="form-group">
              <label>Full Name</label>
              <input type="text" v-model="newDoctor.full_name" required />
            </div>
            <div class="form-group">
              <label>Email</label>
              <input type="email" v-model="newDoctor.email" required />
            </div>
            <div class="form-group">
              <label>Phone</label>
              <input type="tel" v-model="newDoctor.phone" required />
            </div>
            <div class="form-group">
              <label>Password</label>
              <input type="password" v-model="newDoctor.password" required />
            </div>
            <div class="form-group">
              <label>Department</label>
              <select v-model="newDoctor.department_id" required>
                <option value="">Select Department</option>
                <option v-for="dept in departments" :key="dept.id" :value="dept.id">
                  {{ dept.name }}
                </option>
              </select>
            </div>
            <div class="form-group">
              <label>Specialization</label>
              <input type="text" v-model="newDoctor.specialization" required />
            </div>
            <div class="form-group">
              <label>Qualification</label>
              <input type="text" v-model="newDoctor.qualification" />
            </div>
            <div class="form-group">
              <label>Experience (years)</label>
              <input type="number" v-model="newDoctor.experience_years" min="0" />
            </div>
            <div class="form-group">
              <label>Consultation Fee</label>
              <input type="number" v-model="newDoctor.consultation_fee" step="0.01" min="0" />
            </div>
          </div>
          <button type="submit" class="btn btn-primary" style="margin-top: 15px;">Add Doctor</button>
        </form>
      </div>

      <div class="card">
        <h3>Search Doctors</h3>
        <input 
          type="text" 
          v-model="searchQuery" 
          @input="searchDoctors" 
          placeholder="Search by name or specialization..."
          style="width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px;"
        />
      </div>

      <div class="card">
        <h3>All Doctors</h3>
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Phone</th>
              <th>Department</th>
              <th>Specialization</th>
              <th>Experience</th>
              <th>Fee</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="doctor in displayDoctors" :key="doctor.id">
              <td>{{ doctor.name }}</td>
              <td>{{ doctor.email }}</td>
              <td>{{ doctor.phone }}</td>
              <td>{{ doctor.department }}</td>
              <td>{{ doctor.specialization }}</td>
              <td>{{ doctor.experience_years }} years</td>
              <td>INR{{ doctor.consultation_fee }}</td>
              <td>
                <button @click="editDoctor(doctor)" class="btn btn-primary" style="padding: 5px 10px; font-size: 12px;">
                  Edit
                </button>
                <button @click="deleteDoctor(doctor.id)" class="btn btn-danger" style="padding: 5px 10px; font-size: 12px;">
                  Delete
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    <!-- Edit Doctor Modal -->
      <div v-if="showEditModal" style="position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000;">
        <div class="card" style="max-width: 500px; width: 90%; max-height: 90vh; overflow-y: auto;">
          <h3>Edit Doctor Details</h3>
          <form @submit.prevent="updateDoctor">
            <div class="form-group">
              <label>Full Name</label>
              <input type="text" v-model="editingDoctor.name" required />
            </div>
            <div class="form-group">
              <label>Phone</label>
              <input type="tel" v-model="editingDoctor.phone" required />
            </div>
             <div class="form-group">
              <label>Department</label>
              <select v-model="editingDoctor.department_id" required>
                <option value="">Select Department</option>
                <option v-for="dept in departments" :value="dept.id" :key="dept.id">{{ dept.name }}</option>
              </select>
            </div>
               <div class="form-group">
              <label>Specialization</label>
              <input type="text" v-model="editingDoctor.specialization" required />
            </div>
            <div class="form-group">
              <label>Qualification</label>
              <input type="text" v-model="editingDoctor.qualification" />
            </div>
            <div class="form-group">
              <label>Experience (years)</label>
              <input type="number" v-model="editingDoctor.experience_years" min="0" />
            </div>
            <div style="display: flex; gap: 10px; margin-top: 15px;">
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
  name: 'AdminDoctors',
  data() {
    return {
      doctors: [],
      searchResults: [],
      departments: [],
      searchQuery: '',
      newDoctor: {
        full_name: '',
        email: '',
        phone: '',
        password: '',
        department_id: '',
        specialization: '',
        qualification: '',
        experience_years: 0,
        consultation_fee: 0
      },
      showEditModal: false,
      editingDoctor: {
        id: null,
        name: '',
        phone: '',
        department_id: '',
        specialization: '',
        qualification: '',
        experience_years: 0,
        consultation_fee: 0
      },
      message: '',
      messageClass: ''
    }
  },
  computed: {
    displayDoctors() {
      return this.searchQuery ? this.searchResults : this.doctors;
    }
  },
  mounted() {
    this.fetchDoctors();
    this.fetchDepartments();
  },
  methods: {
    async fetchDoctors() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get(`/api/admin/doctors?_=${Date.now()}`, {
          headers: { 
            Authorization: `Bearer ${token}`,
            'Cache-Control': 'no-cache, no-store, must-revalidate',
            'Pragma': 'no-cache'
          }
        });
        this.doctors = response.data;
      } catch (error) {
        console.error('Error fetching doctors:', error);
      }
    },
    async fetchDepartments() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('/api/admin/departments', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.departments = response.data;
      } catch (error) {
        console.error('Error fetching departments:', error);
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
    async addDoctor() {
      try {
        const token = localStorage.getItem('token');
        await axios.post('/api/admin/doctors', this.newDoctor, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.message = 'Doctor added successfully!';
        this.messageClass = 'alert alert-success';
        this.newDoctor = {
          full_name: '',
          email: '',
          phone: '',
          password: '',
          department_id: '',
          specialization: '',
          qualification: '',
          experience_years: 0,
          consultation_fee: 0
        };
        this.fetchDoctors();
        
        setTimeout(() => { this.message = ''; }, 3000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to add doctor';
        this.messageClass = 'alert alert-danger';
      }
    },
    editDoctor(doctor) {
      this.editingDoctor = {
        id: doctor.id,
        name: doctor.name,
        phone: doctor.phone,
        department_id: doctor.department_id,
        specialization: doctor.specialization,
        qualification: doctor.qualification || '',
        experience_years: doctor.experience_years || 0,
        consultation_fee: doctor.consultation_fee || 0
      };
      this.showEditModal = true;
    },
    async updateDoctor() {
      try {
        const token = localStorage.getItem('token');
        const updateData = {
          phone: this.editingDoctor.phone,
          department_id: this.editingDoctor.department_id,
          specialization: this.editingDoctor.specialization,
          qualification: this.editingDoctor.qualification,
          experience_years: this.editingDoctor.experience_years,
          consultation_fee: this.editingDoctor.consultation_fee
        };
       
        
        await axios.put(`/api/admin/doctors/${this.editingDoctor.id}`, updateData, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.message = 'Doctor updated successfully!';
        this.messageClass = 'alert alert-success';
        this.showEditModal = false;
        this.fetchDoctors();
        
        setTimeout(() => { this.message = ''; }, 3000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to update doctor';
        this.messageClass = 'alert alert-danger';
      }
    },
    async deleteDoctor(doctorId) {
      if (!confirm('Are you sure you want to permanently delete this doctor? This will remove them and all their appointments/treatment history from the database. This action cannot be undone.')) {
        return;
      }

      try {
        const token = localStorage.getItem('token');
        const response = await axios.delete(`/api/admin/doctors/${doctorId}`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.message = response.data.message || 'Doctor deleted successfully!';
        this.messageClass = 'alert alert-success';
        this.fetchDoctors();
        
        setTimeout(() => { this.message = ''; }, 3000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to delete doctor';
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
