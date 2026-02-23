<template>
  <div style="min-height: 100vh;  display: flex; align-items: center; justify-content: center; padding: 20px;">
    <div class="card" style="max-width: 450px; width: 100%;">
      <h2 style="text-align: center; color: #333; margin-bottom: 30px;">Login to Hospital System</h2>
      
      <div v-if="error" class="alert alert-danger">{{ error }}</div>
      <div v-if="success" class="alert alert-success">{{ success }}</div>

      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label>Email</label>
          <input type="email" v-model="email" required placeholder="Enter your email" />
        </div>

        <div class="form-group">
          <label>Password</label>
          <input type="password" v-model="password" required placeholder="Enter your password" />
        </div>

        <button type="submit" class="btn btn-primary" style="width: 100%; margin-top: 10px;">
          Login
        </button>
      </form>

      <div style="text-align: center; margin-top: 20px;">
        <p>Don't have an account? <router-link to="/register" style="color: #667eea;">Register here</router-link></p>
        <p style="margin-top: 10px;"><router-link to="/" style="color: #666;">← Back to Home</router-link></p>
      </div>

      <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee;">
        <p style="text-align: center; color: #999; font-size: 12px;">© 2024 Hospital Management System. All rights reserved.</p>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'Login',
  data() {
    return {
      email: '',
      password: '',
      error: '',
      success: ''
    }
  },
  methods: {
    async handleLogin() {
      this.error = '';
      this.success = '';

      try {
        const response = await axios.post('/api/login', {
          email: this.email,
          password: this.password
        });

        // Store token and user info
        localStorage.setItem('token', response.data.access_token);
        localStorage.setItem('user_role', response.data.user_role);
        localStorage.setItem('user_id', response.data.user_id);
        localStorage.setItem('user_name', response.data.user_name);

        this.success = 'Login successful! Redirecting...';

        // Redirect based on role
        setTimeout(() => {
          if (response.data.user_role === 'admin') {
            this.$router.push('/admin/dashboard');
          } else if (response.data.user_role === 'doctor') {
            this.$router.push('/doctor/dashboard');
          } else {
            this.$router.push('/patient/dashboard');
          }
        }, 1000);

      } catch (error) {
        this.error = error.response?.data?.message || 'Login failed. Please try again.';
      }
    }
  }
}
</script>
