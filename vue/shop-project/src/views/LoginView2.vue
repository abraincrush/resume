<template>
    <div class="login-container">
      <div class="login-box">
        <div class="logo">
          <img src="../assets/logo.png" alt="Logo">
        </div>
        <h2>Login</h2>
        <form>
          <input type="text" placeholder="Username" required>
          <input type="password" placeholder="Password" required>
          <div class="button-group">
            <button type="submit">Login</button>
            <button type="button" class="register-button">Register</button>
          </div>
        </form>
      </div>
    </div>
  </template>
  
  <script setup>
  
  </script>
  
  <style scoped>
  
  .login-container {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
    background: linear-gradient(120deg, #f6f3e1, #d5f7e1); 
    font-family: 'Arial', sans-serif;
  }
  
  
  .login-box {
    background-color: white;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    text-align: center;
    width: 450px;
  }
  
  
  .logo img {
    width: 80px;
    margin-bottom: 20px;
  }
  
  h2 {
    margin-bottom: 20px;
    font-size: 24px;
    color: #333;
  }
  
  input[type="text"],
  input[type="password"] {
    width: 90%;
    padding: 10px;
    margin: 10px 0;
    border: 1px solid #ccc;
    border-radius: 5px;
    font-size: 16px;
    box-sizing: border-box; 
  }
  
  input[type="text"]:focus,
  input[type="password"]:focus {
    border-color: #ccc; 
    outline: none; 
    box-shadow: 0 0 5px rgba(179, 209, 161, 0.5);
  }
  
  /* Button group */
  .button-group {
    padding: 10px 22.5px 20px 22.5px;
  
    width: 100%;
    display: flex;
    justify-content: space-between;
    box-sizing: border-box;
  }
  
  .button-group button {
    width: 100%;
    padding: 10px;
    background-color: #ba5e29; 
    border-radius: 5px;
    color: white;
    font-size: 18px;
    cursor: pointer;
    transition: background-color 0.3s ease, box-shadow 0.3s ease;
    border: 1px solid transparent;
    flex: 1;
    margin-right: 10px;
  }
  
  .button-group button:last-child {
    margin-right: 0;
  }
  
  .button-group button:hover {
    background-color: #d07034; 
    box-shadow: 0 0 8px rgba(208, 112, 52, 0.3); 
  }
  </style>