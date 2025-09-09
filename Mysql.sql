-- SQL Schema for Senior Caretaker Project

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) UNIQUE NOT NULL,
  password VARCHAR(255) NOT NULL,
  role VARCHAR(20) NOT NULL,
  name VARCHAR(100) NOT NULL,
  location VARCHAR(100),
  contact VARCHAR(50),
  skills TEXT,
  age INT
);

CREATE TABLE allocations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  caretaker VARCHAR(50) NOT NULL,
  caregiver VARCHAR(50) NOT NULL,
  duration VARCHAR(20) NOT NULL,
  status VARCHAR(20) NOT NULL,
  joining_date DATE NOT NULL,
  ending_date DATE NOT NULL
);

CREATE TABLE assigned_tasks (
  id INT AUTO_INCREMENT PRIMARY KEY,
  caretaker VARCHAR(50) NOT NULL,
  caregiver VARCHAR(50) NOT NULL,
  task VARCHAR(255) NOT NULL,
  skill VARCHAR(100) NOT NULL,
  time VARCHAR(20) NOT NULL,
  status VARCHAR(20) DEFAULT 'Pending',
  reason TEXT,
  created_at DATETIME NOT NULL
);

CREATE TABLE chat (
  id INT AUTO_INCREMENT PRIMARY KEY,
  from_user VARCHAR(50) NOT NULL,
  to_user VARCHAR(50) NOT NULL,
  message TEXT NOT NULL,
  timestamp DATETIME NOT NULL
);

CREATE TABLE caregiver_payments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  caretaker VARCHAR(50) NOT NULL,
  caregiver VARCHAR(50) NOT NULL,
  caregiver_name VARCHAR(100) NOT NULL,
  skills TEXT NOT NULL,
  start_date DATE NOT NULL,
  end_date DATE NOT NULL,
  total_days INT NOT NULL,
  daily_fee FLOAT NOT NULL,
  total_fee FLOAT NOT NULL,
  timestamp DATETIME NOT NULL
);
