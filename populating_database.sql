-- Ensure you are using the correct database
USE online_streaming_platform;

-- --------------------------------------------------------
-- Populate the `Genres` table
-- --------------------------------------------------------
INSERT INTO Genres (genre_name) VALUES
('Action'),
('Comedy'),
('Drama'),
('Sci-Fi'),
('Thriller'),
('Animation'),
('Documentary');

-- --------------------------------------------------------
-- Populate the `Videos` table
-- --------------------------------------------------------
INSERT INTO Videos (video_title, video_desc, video_duration, video_release) VALUES
('Inception', 'A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea into the mind of a C.E.O.', '02:28:00', '2010-07-16'),
('The Dark Knight', 'When the menace known as the Joker wreaks havoc on Gotham, Batman must accept one of the greatest tests of his ability to fight injustice.', '02:32:00', '2008-07-18'),
('Forrest Gump', 'The presidencies of Kennedy and Johnson, the Vietnam War, and other historical events unfold from the perspective of an Alabama man with an IQ of 75.', '02:22:00', '1994-07-06'),
('Pulp Fiction', 'The lives of two mob hitmen, a boxer, a gangster and his wife, and a pair of diner bandits intertwine in four tales of violence and redemption.', '02:34:00', '1994-10-14');

-- --------------------------------------------------------
-- Link Videos to their Genres using the `Video_Genres` junction table
-- (Remember, the database uses IDs. `video_id` 1 is 'Inception', `genre_id` 1 is 'Action', etc.)
-- --------------------------------------------------------
-- Inception (video_id 1) -> Action, Sci-Fi, Thriller
INSERT INTO Video_Genres (video_id, genre_id) VALUES (1, 1), (1, 4), (1, 5);
-- The Dark Knight (video_id 2) -> Action, Drama, Thriller
INSERT INTO Video_Genres (video_id, genre_id) VALUES (2, 1), (2, 3), (2, 5);
-- Forrest Gump (video_id 3) -> Drama, Comedy
INSERT INTO Video_Genres (video_id, genre_id) VALUES (3, 3), (3, 2);
-- Pulp Fiction (video_id 4) -> Drama, Thriller
INSERT INTO Video_Genres (video_id, genre_id) VALUES (4, 3), (4, 5);

-- --------------------------------------------------------
-- Populate the `Users` table
-- --------------------------------------------------------
INSERT INTO Users (user_name, user_email, user_password, user_age) VALUES
('Rahul Thushar', 'rahul.t@example.com', 'hashed_pass_1', 20),
('Rakesh R K', 'rakesh.rk@example.com', 'hashed_pass_2', 21),
('Sita Sharma', 'sita.s@example.com', 'hashed_pass_3', 25);

-- --------------------------------------------------------
-- Populate the `Subscriptions` table
-- --------------------------------------------------------
-- Rahul (user_id 1) has a Premium plan for one year
INSERT INTO Subscriptions (user_id, plan, start_date, end_date) VALUES (1, 'Premium', '2025-10-01', '2026-10-01');
-- Sita (user_id 3) has a Basic plan for one year
INSERT INTO Subscriptions (user_id, plan, start_date, end_date) VALUES (3, 'Basic', '2025-09-15', '2026-09-15');
-- Note: Rakesh (user_id 2) has no subscription in this sample data.

-- --------------------------------------------------------
-- Populate the `PlaybackHistory` table
-- --------------------------------------------------------
INSERT INTO PlaybackHistory (user_id, video_id) VALUES
(1, 1), -- Rahul watched Inception
(2, 2), -- Rakesh watched The Dark Knight
(1, 4); -- Rahul also watched Pulp Fiction

-- --------------------------------------------------------
-- Populate the `Interactions` table
-- --------------------------------------------------------
-- Rahul liked Inception
INSERT INTO Interactions (user_id, video_id, liked) VALUES (1, 1, TRUE);
-- Rakesh liked and commented on The Dark Knight
INSERT INTO Interactions (user_id, video_id, liked, comment) VALUES (2, 2, TRUE, 'An absolute masterpiece!');
-- Sita commented on Forrest Gump
INSERT INTO Interactions (user_id, video_id, comment) VALUES (3, 3, 'Such a heartwarming story.');

-- --------------------------------------------------------
-- Populate the `Payments` table
-- --------------------------------------------------------
INSERT INTO Payments (user_id, amount, payment_info, payment_date) VALUES
(1, 799.00, 'Paid with UPI', '2025-10-01'),
(3, 199.00, 'Paid with Credit Card', '2025-09-15');