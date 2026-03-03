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
        <a href="#" @click="logout" style="color:orangered;">Logout</a>
      </div>
    </nav>

    <div class="container">
      <h1 style="margin: 30px 0;">Manage Departments</h1>

      <div v-if="message" :class="messageClass">{{ message }}</div>

      <div class="card">
        <h3>Add New Department</h3>
        <form @submit.prevent="addDepartment">
          <div class="form-group">
            <label>Department Name</label>
            <input type="text" v-model="newDepartment.name" required />
          </div>
          <div class="form-group">
            <label>Description</label>
            <textarea v-model="newDepartment.description"></textarea>
          </div>
          <button type="submit" class="btn btn-primary">Add Department</button>
        </form>
      </div>

      <div class="card">
        <h3>All Departments</h3>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Description</th>
              <th>Actions</th>

            </tr>
          </thead>
          <tbody>
            <tr v-for="dept in departments" :key="dept.id">
              <td>{{ dept.id }}</td>
              <td>{{ dept.name }}</td>
              <td>{{ dept.description }}</td>
              <td>
                <button @click="deleteDepartment(dept.id)" class="btn btn-danger">Delete</button>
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
  name: 'AdminDepartments',
  data() {
    return {
      departments: [],
      newDepartment: {
        name: '',
        description: ''
      },
      message: '',
      messageClass: ''
    }
  },
  mounted() {
    this.fetchDepartments();
  },
  methods: {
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
    async addDepartment() {
      try {
        const token = localStorage.getItem('token');
        await axios.post('/api/admin/departments', this.newDepartment, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.message = 'Department added successfully!';
        this.messageClass = 'alert alert-success';
        this.newDepartment = { name: '', description: '' };
        this.fetchDepartments();
        
        setTimeout(() => { this.message = ''; }, 3000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to add department';
        this.messageClass = 'alert alert-danger';
      }
    },

    async deleteDepartment(deptId) {
      if (!confirm('Are you sure you want to delete this department?')) return;

      try {
        const token = localStorage.getItem('token');
        await axios.delete(`/api/admin/departments/${deptId}`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        this.message = 'Department deleted successfully!';
        this.messageClass = 'alert alert-success';
        this.fetchDepartments();
        
        setTimeout(() => { this.message = ''; }, 3000);
      } catch (error) {
        this.message = error.response?.data?.message || 'Failed to delete department';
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
