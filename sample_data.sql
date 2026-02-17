-- Sample data for Abhaya application
-- Run this after setting up the main schema

-- Insert sample gynecologists
INSERT INTO gynecologists (name, specialization, location, contact_number, email, rating, availability) VALUES
('Dr. Sarah Johnson', 'General Gynecology', 'Downtown Medical Center, New York', '+1-555-0101', 'dr.johnson@medical.com', 4.8, '{"monday": "9:00-17:00", "tuesday": "9:00-17:00", "wednesday": "9:00-17:00", "thursday": "9:00-17:00", "friday": "9:00-15:00"}'),
('Dr. Maria Rodriguez', 'Pregnancy & Maternity', 'Women''s Health Clinic, Los Angeles', '+1-555-0102', 'dr.rodriguez@womenshealth.com', 4.9, '{"monday": "8:00-16:00", "tuesday": "8:00-16:00", "wednesday": "8:00-16:00", "thursday": "8:00-16:00", "friday": "8:00-12:00"}'),
('Dr. Emily Chen', 'Fertility Specialist', 'Fertility Center, San Francisco', '+1-555-0103', 'dr.chen@fertility.com', 4.7, '{"monday": "10:00-18:00", "tuesday": "10:00-18:00", "wednesday": "10:00-18:00", "thursday": "10:00-18:00", "friday": "10:00-16:00"}'),
('Dr. Lisa Thompson', 'Adolescent Gynecology', 'Teen Health Center, Chicago', '+1-555-0104', 'dr.thompson@teenhealth.com', 4.6, '{"monday": "9:00-17:00", "tuesday": "9:00-17:00", "wednesday": "9:00-17:00", "thursday": "9:00-17:00", "friday": "9:00-15:00"}'),
('Dr. Jennifer Lee', 'Menopause Specialist', 'Senior Women''s Clinic, Miami', '+1-555-0105', 'dr.lee@seniorwomens.com', 4.8, '{"monday": "8:30-16:30", "tuesday": "8:30-16:30", "wednesday": "8:30-16:30", "thursday": "8:30-16:30", "friday": "8:30-14:30"}');

-- Insert sample forum posts
INSERT INTO forum (title, description, name, email) VALUES
('Welcome to the Community!', 'This is a safe space for women to share experiences, ask questions, and support each other. Feel free to introduce yourself!', 'Admin', 'admin@abhaya.com'),
('Period Tracking Tips', 'What are your favorite period tracking methods? I''ve been using the app for 3 months now and it''s been really helpful.', 'Sarah M.', 'sarah@example.com'),
('Safe Route Recommendations', 'Does anyone know safe routes around downtown area? I work late shifts and want to find the safest way home.', 'Priya K.', 'priya@example.com'),
('Gynecologist Recommendations', 'Looking for a good gynecologist in the area. Any recommendations would be greatly appreciated!', 'Maria S.', 'maria@example.com'),
('Mental Health Support', 'Sometimes dealing with hormonal changes can be overwhelming. How do you all manage stress and anxiety?', 'Emma L.', 'emma@example.com');

-- Insert sample products (these would typically be added by users through the marketplace)
INSERT INTO products (name, description, price, shop_id, owner_email, category) VALUES
('Organic Cotton Pads', 'Comfortable and eco-friendly menstrual pads made from organic cotton', 15.99, 'shop001', 'vendor@example.com', 'Hygiene'),
('Herbal Tea for PMS', 'Natural blend of herbs to help with PMS symptoms and cramps', 12.50, 'shop002', 'herbal@example.com', 'Wellness'),
('Pregnancy Vitamin Set', 'Complete prenatal vitamin set for expecting mothers', 45.00, 'shop003', 'health@example.com', 'Supplements'),
('Comfortable Bras', 'Wire-free bras designed for comfort during pregnancy and nursing', 28.99, 'shop004', 'lingerie@example.com', 'Clothing'),
('Meditation App Subscription', 'Guided meditation sessions for stress relief and mindfulness', 9.99, 'shop005', 'wellness@example.com', 'Digital');

-- Insert sample safe routes (these would typically be user-contributed)
INSERT INTO safe_routes (start_location, end_location, route_data, safety_score, user_email) VALUES
('Central Park', 'Times Square', '{"route": ["Central Park", "5th Ave", "42nd St", "Times Square"], "distance": "2.3 miles", "estimated_time": "45 minutes", "well_lit": true, "crowded_areas": true, "security_cameras": true}', 9, 'user1@example.com'),
('Brooklyn Bridge', 'Financial District', '{"route": ["Brooklyn Bridge", "Water St", "Wall St"], "distance": "1.8 miles", "estimated_time": "35 minutes", "well_lit": true, "crowded_areas": true, "security_cameras": true}', 8, 'user2@example.com'),
('Union Square', 'Washington Square Park', '{"route": ["Union Square", "University Pl", "Washington Square Park"], "distance": "1.2 miles", "estimated_time": "25 minutes", "well_lit": true, "crowded_areas": true, "security_cameras": true}', 9, 'user3@example.com');

-- Update the forum posts with some replies
UPDATE forum SET replies = '[
    {"reply": "Welcome everyone! This is such a great initiative.", "name": "Priya K."},
    {"reply": "Thanks for creating this space for us!", "name": "Maria S."},
    {"reply": "Looking forward to connecting with everyone here.", "name": "Emma L."}
]'::jsonb WHERE title = 'Welcome to the Community!';

UPDATE forum SET replies = '[
    {"reply": "I use a combination of the app and a physical calendar. It helps me track patterns better.", "name": "Maria S."},
    {"reply": "The symptom tracking feature has been really helpful for me to understand my cycle better.", "name": "Emma L."}
]'::jsonb WHERE title = 'Period Tracking Tips';
