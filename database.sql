CREATE DATABASE if not exists todoapp;
USE todoapp;

CREATE TABLE if not exists tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    content TEXT NOT NULL,
    created_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
