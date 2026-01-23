CREATE TABLE users (
  userID INT AUTO_INCREMENT PRIMARY KEY,
  userEmail VARCHAR(255) NOT NULL UNIQUE,
  userName VARCHAR(255) NOT NULL,
  userPassword VARCHAR(255),
  userCreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  userUpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

INSERT INTO users (userEmail, userName, userPassword) VALUES
('john@example.com', 'John Doe', 'hashed_password_1'),
('jane@example.com', 'Jane Smith', 'hashed_password_2'),
('bob@gmail.com', 'Bob Johnson', 'hashed_password_3'),
('alice@example.com', 'Alice Williams', 'hashed_password_4'),
('charlie@gmail.com', 'Charlie Brown', 'hashed_password_5');

-- Verify the data
SELECT * FROM users;