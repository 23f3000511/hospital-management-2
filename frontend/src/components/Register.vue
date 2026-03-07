<template>
  <div style="min-height: 100vh;">
    <div class="card" style="max-width: 600px; margin: 0 auto;">
      <h2 style="text-align: center; color: #333; margin-bottom: 30px;">Register New Account</h2>
      
      <div v-if="error" class="alert alert-danger">{{ error }}</div>
      <div v-if="success" class="alert alert-success">{{ success }}</div>

      <form @submit.prevent="handleRegister">
        <div class="form-group">
          <label>Full Name</label>
          <input type="text" v-model="formData.full_name" required placeholder="Enter your full name" />
        </div>

        <div class="form-group">
          <label>Gender</label>
          <select v-model="formData.gender" required>
            <option value="">Select Gender</option>
            <option value="male">Male</option>
            <option value="female">Female</option>
            <option value="other">Other</option>
          </select>
        </div>
        
        <div class="form-group">
          <label>Age</label>
          <input type="number" v-model="formData.age" required placeholder="Enter your age" />
        </div>

        <div class="form-group">
          <label>Email</label>
          <input type="email" v-model="formData.email" required placeholder="Enter your email" />
        </div>

        <div class="form-group">
          <label>Phone</label>
          <input type="tel" v-model="formData.phone" required placeholder="Enter your phone number" />
        </div>

        <div class="form-group">
          <label>Address</label>
          <textarea v-model="formData.address" placeholder="Enter your address"></textarea>
        </div>

        <div class="form-group">
          <label>Password</label>
          <input type="password" v-model="formData.password" required placeholder="Create a password" />
        </div>

        <div class="form-group">
          <label>Confirm Password</label>
          <input type="password" v-model="confirmPassword" required placeholder="Confirm your password" />
        </div>

        <input type="hidden" v-model="formData.role" />

        <button type="submit" class="btn btn-success" style="width: 100%; margin-top: 10px;">
          Register
        </button>
      </form>

      <div style="text-align: center; margin-top: 20px;">
        <p>Already have an account? <router-link to="/login" style="color: #667eea;">Login here</router-link></p>
        <p style="margin-top: 10px;"><router-link to="/" style="color: #666;">← Back to Home</router-link></p>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'Register',
  data() {
    return {
      formData: {
        full_name: '',
        gender: '',
        age: '',
        email: '',
        phone: '',
        address: '',
        password: '',
        role: 'patient'
      },
      confirmPassword: '',
      error: '',
      success: ''
    }
  },
  methods: {
    async handleRegister() {
      this.error = '';
      this.success = '';

      // Validate passwords match
      if (this.formData.password !== this.confirmPassword) {
        this.error = 'Passwords do not match!';
        return;
      }

      try {
        await axios.post('/api/register', this.formData);
        
        this.success = 'Registration successful! Redirecting to login...';
        
        setTimeout(() => {
          this.$router.push('/login');
        }, 2000);

      } catch (error) {
        this.error = error.response?.data?.message || 'Registration failed. Please try again.';
      }
    }
  }
}
</script>
