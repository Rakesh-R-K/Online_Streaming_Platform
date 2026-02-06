-- First, we create the database itself. This is a container for all our tables.
CREATE DATABASE IF NOT EXISTS online_streaming_platform;

-- Now, we tell MySQL that we want to work inside this new database.
USE online_streaming_platform;

-- --------------------------------------------------------
-- Table structure for table `Genres`
-- --------------------------------------------------------
CREATE TABLE Genres (
    genre_id INT PRIMARY KEY AUTO_INCREMENT,
    genre_name VARCHAR(50) NOT NULL UNIQUE
);

-- --------------------------------------------------------
-- Table structure for table `Videos`
-- --------------------------------------------------------
CREATE TABLE Videos (
    video_id INT PRIMARY KEY AUTO_INCREMENT,
    video_title VARCHAR(255) NOT NULL,
    video_desc TEXT,
    video_duration TIME,
    video_release DATE
);

-- --------------------------------------------------------
-- Table structure for table `Video_Genres` (Junction Table)
-- --------------------------------------------------------
CREATE TABLE Video_Genres (
    video_id INT,
    genre_id INT,
    PRIMARY KEY (video_id, genre_id),
    FOREIGN KEY (video_id) REFERENCES Videos(video_id) ON DELETE CASCADE,
    FOREIGN KEY (genre_id) REFERENCES Genres(genre_id) ON DELETE CASCADE
);

-- --------------------------------------------------------
-- Table structure for table `Users`
-- --------------------------------------------------------
CREATE TABLE Users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    user_name VARCHAR(255) NOT NULL,
    user_email VARCHAR(255) NOT NULL UNIQUE,
    user_password VARCHAR(255) NOT NULL,
    user_age INT
);

-- --------------------------------------------------------
-- Table structure for table `Subscriptions`
-- --------------------------------------------------------
CREATE TABLE Subscriptions (
    subscription_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE,
    plan VARCHAR(50) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

-- --------------------------------------------------------
-- Table structure for table `PlaybackHistory`
-- --------------------------------------------------------
CREATE TABLE PlaybackHistory (
    history_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    video_id INT,
    playback_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (video_id) REFERENCES Videos(video_id) ON DELETE CASCADE
);

-- --------------------------------------------------------
-- Table structure for table `Interactions`
-- --------------------------------------------------------
CREATE TABLE Interactions (
    interaction_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    video_id INT,
    liked BOOLEAN DEFAULT FALSE,
    comment TEXT,
    interaction_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (video_id) REFERENCES Videos(video_id) ON DELETE CASCADE
);

-- --------------------------------------------------------
-- Table structure for table `Payments`
-- --------------------------------------------------------
CREATE TABLE Payments (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    amount DECIMAL(10, 2) NOT NULL,
    payment_info TEXT,
    payment_date DATE NOT NULL,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);