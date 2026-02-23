<template>
  <div style="min-height: 100vh; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
    <div style="padding: 40px; text-align: center; color: white;">
      <h1 style="font-size: 48px; margin-bottom: 20px;">Hospital Management System</h1>
      <p style="font-size: 20px; margin-bottom: 40px;">Complete Healthcare Management Solution</p>
      
      <div style="display: flex; gap: 20px; justify-content: center; flex-wrap: wrap;">
        <router-link to="/login" class="btn btn-primary" style="padding: 15px 40px; font-size: 18px; text-decoration: none;">
          Login
        </router-link>
        <router-link to="/register" class="btn btn-success" style="padding: 15px 40px; font-size: 18px; text-decoration: none;">
          Register
        </router-link>
      </div>

      <div class="container" style="margin-top: 60px;">
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 30px;">
          <div class="card">
            <h3 style="color: #667eea; margin-bottom: 10px;">For Patients</h3>
            <ul style="text-align: left; color: #555; line-height: 2;">
              <li>Book appointments online</li>
              <li>View treatment history</li>
              <li>Download medical records</li>
              <li>Get appointment reminders</li>
            </ul>
          </div>
          
          <div class="card">
            <h3 style="color: #667eea; margin-bottom: 10px;">For Doctors</h3>
            <ul style="text-align: left; color: #555; line-height: 2;">
              <li>Manage appointments</li>
              <li>Add treatment records</li>
              <li>View patient history</li>
              <li>Monthly activity reports</li>
            </ul>
          </div>
          
          <div class="card">
            <h3 style="color: #667eea; margin-bottom: 10px;">For Admins</h3>
            <ul style="text-align: left; color: #555; line-height: 2;">
              <li>Manage doctors & departments</li>
              <li>View all appointments</li>
              <li>Patient management</li>
              <li>System analytics</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Home'
}
</script>
