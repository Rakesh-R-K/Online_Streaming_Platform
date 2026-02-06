-- --------------------------------------------------------
-- Prerequisite 1: Add 'average_rating' column to Videos
-- This column will be updated by a trigger.
-- --------------------------------------------------------
ALTER TABLE Videos
ADD COLUMN average_rating DECIMAL(3, 1) DEFAULT 0.0;

-- --------------------------------------------------------
-- Prerequisite 2: Add 'rating' column to Interactions
-- This column will store the 1-5 star rating from users.
-- --------------------------------------------------------
ALTER TABLE Interactions
ADD COLUMN rating INT; -- Can be NULL if user only likes/comments

-- --------------------------------------------------------
-- Prerequisite 3: Create the PaymentLog table
-- This table will be populated by a trigger.
-- --------------------------------------------------------
CREATE TABLE PaymentLog (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    payment_amount DECIMAL(10, 2),
    log_message VARCHAR(255),
    log_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE SET NULL
);

-----------------------------------------------------------
-- Populating the Ratings
-- ------------------------

-- Add sample ratings to your existing Interactions data
-- We'll base them on the comments.

-- "An absolute masterpiece!"
UPDATE Interactions SET rating = 5 WHERE interaction_id = 2;

-- "Such a heartwarming story."
UPDATE Interactions SET rating = 4 WHERE interaction_id = 3;

-- "Best animated movie ever!"
UPDATE Interactions SET rating = 5 WHERE interaction_id = 4;

-- "Mind-bending sci-fi. A must watch!"
UPDATE Interactions SET rating = 5 WHERE interaction_id = 7;

-- "Classic gangster film."
UPDATE Interactions SET rating = 4 WHERE interaction_id = 8;
