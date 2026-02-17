-- Supabase Database Schema for Abhaya Application
-- This file contains the SQL commands to create the necessary tables in Supabase

-- Users table for storing user information
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    pass VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    blood_group VARCHAR(5),
    age INTEGER,
    emergency_con VARCHAR(255),
    verification_code VARCHAR(255),
    verified BOOLEAN DEFAULT FALSE,
    shop JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Forum table for storing discussion threads
CREATE TABLE IF NOT EXISTS forum (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    replies JSONB DEFAULT '[]'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Products table for marketplace items
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10,2),
    shop_id VARCHAR(255),
    owner_email VARCHAR(255) NOT NULL,
    image_url VARCHAR(500),
    category VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Period tracking data
CREATE TABLE IF NOT EXISTS period_tracking (
    id SERIAL PRIMARY KEY,
    user_email VARCHAR(255) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    cycle_length INTEGER,
    notes TEXT,
    symptoms JSONB DEFAULT '[]'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Safe routes data
CREATE TABLE IF NOT EXISTS safe_routes (
    id SERIAL PRIMARY KEY,
    start_location VARCHAR(255) NOT NULL,
    end_location VARCHAR(255) NOT NULL,
    route_data JSONB NOT NULL,
    safety_score INTEGER,
    user_email VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Gynecologist finder data
CREATE TABLE IF NOT EXISTS gynecologists (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    specialization VARCHAR(255),
    location VARCHAR(255) NOT NULL,
    contact_number VARCHAR(20),
    email VARCHAR(255),
    rating DECIMAL(3,2),
    availability JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- SOS alerts table
CREATE TABLE IF NOT EXISTS sos_alerts (
    id SERIAL PRIMARY KEY,
    user_email VARCHAR(255) NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status VARCHAR(50) DEFAULT 'active',
    resolved BOOLEAN DEFAULT FALSE,
    emergency_contacts_notified BOOLEAN DEFAULT FALSE,
    authorities_notified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Safety reports table
CREATE TABLE IF NOT EXISTS safety_reports (
    id SERIAL PRIMARY KEY,
    user_email VARCHAR(255) NOT NULL,
    location VARCHAR(255) NOT NULL,
    issue_type VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    priority VARCHAR(20) DEFAULT 'medium',
    status VARCHAR(50) DEFAULT 'active',
    upvotes INTEGER DEFAULT 0,
    downvotes INTEGER DEFAULT 0,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Safety report votes table
CREATE TABLE IF NOT EXISTS safety_report_votes (
    id SERIAL PRIMARY KEY,
    user_email VARCHAR(255) NOT NULL,
    report_id INTEGER NOT NULL REFERENCES safety_reports(id) ON DELETE CASCADE,
    vote_type VARCHAR(10) NOT NULL CHECK (vote_type IN ('up', 'down')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_email, report_id)
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_verification_code ON users(verification_code);
CREATE INDEX IF NOT EXISTS idx_forum_email ON forum(email);
CREATE INDEX IF NOT EXISTS idx_products_owner_email ON products(owner_email);
CREATE INDEX IF NOT EXISTS idx_products_shop_id ON products(shop_id);
CREATE INDEX IF NOT EXISTS idx_period_tracking_user_email ON period_tracking(user_email);
CREATE INDEX IF NOT EXISTS idx_safe_routes_user_email ON safe_routes(user_email);
CREATE INDEX IF NOT EXISTS idx_gynecologists_location ON gynecologists(location);
CREATE INDEX IF NOT EXISTS idx_sos_alerts_user_email ON sos_alerts(user_email);
CREATE INDEX IF NOT EXISTS idx_sos_alerts_status ON sos_alerts(status);
CREATE INDEX IF NOT EXISTS idx_safety_reports_location ON safety_reports(location);
CREATE INDEX IF NOT EXISTS idx_safety_reports_user_email ON safety_reports(user_email);
CREATE INDEX IF NOT EXISTS idx_safety_reports_priority ON safety_reports(priority);
CREATE INDEX IF NOT EXISTS idx_safety_report_votes_report_id ON safety_report_votes(report_id);
CREATE INDEX IF NOT EXISTS idx_safety_report_votes_user_email ON safety_report_votes(user_email);

-- Enable Row Level Security (RLS) for better security
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE forum ENABLE ROW LEVEL SECURITY;
ALTER TABLE products ENABLE ROW LEVEL SECURITY;
ALTER TABLE period_tracking ENABLE ROW LEVEL SECURITY;
ALTER TABLE safe_routes ENABLE ROW LEVEL SECURITY;
ALTER TABLE sos_alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE safety_reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE safety_report_votes ENABLE ROW LEVEL SECURITY;

-- Create policies for RLS
-- Users can only access their own data
CREATE POLICY "Users can view own data" ON users FOR SELECT USING (auth.email() = email);
CREATE POLICY "Users can update own data" ON users FOR UPDATE USING (auth.email() = email);

-- Forum posts are public for reading, but only authenticated users can create
CREATE POLICY "Anyone can view forum posts" ON forum FOR SELECT USING (true);
CREATE POLICY "Authenticated users can create forum posts" ON forum FOR INSERT WITH CHECK (auth.email() = email);

-- Products are public for reading, but only owners can modify
CREATE POLICY "Anyone can view products" ON products FOR SELECT USING (true);
CREATE POLICY "Owners can manage their products" ON products FOR ALL USING (auth.email() = owner_email);

-- Period tracking is private to users
CREATE POLICY "Users can manage own period data" ON period_tracking FOR ALL USING (auth.email() = user_email);

-- Safe routes are private to users
CREATE POLICY "Users can manage own routes" ON safe_routes FOR ALL USING (auth.email() = user_email);

-- Gynecologist data is public
CREATE POLICY "Anyone can view gynecologist data" ON gynecologists FOR SELECT USING (true);

-- SOS alerts are private to users
CREATE POLICY "Users can manage own SOS alerts" ON sos_alerts FOR ALL USING (auth.email() = user_email);

-- Safety reports are public for reading, but only authenticated users can create
CREATE POLICY "Anyone can view safety reports" ON safety_reports FOR SELECT USING (true);
CREATE POLICY "Authenticated users can create safety reports" ON safety_reports FOR INSERT WITH CHECK (auth.email() = user_email);
CREATE POLICY "Users can update own safety reports" ON safety_reports FOR UPDATE USING (auth.email() = user_email);

-- Safety report votes are private to users
CREATE POLICY "Users can manage own votes" ON safety_report_votes FOR ALL USING (auth.email() = user_email);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_forum_updated_at BEFORE UPDATE ON forum FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_safety_reports_updated_at BEFORE UPDATE ON safety_reports FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_safety_report_votes_updated_at BEFORE UPDATE ON safety_report_votes FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert dummy data for testing
INSERT INTO safety_reports (user_email, location, issue_type, description, priority, upvotes, downvotes, created_at) VALUES
('test@example.com', 'Malviya Nagar, Jaipur', 'lighting', 'No street lights on the main road near Malviya Nagar market. Very unsafe for women walking alone at night.', 'high', 12, 2, NOW() - INTERVAL '2 hours'),
('test@example.com', 'Bapu Nagar, Jaipur', 'suspicious', 'Group of men loitering near the park entrance. Avoid this area during evening hours.', 'medium', 8, 1, NOW() - INTERVAL '5 hours'),
('test@example.com', 'Vaishali Nagar, Jaipur', 'lighting', 'Multiple street lights are not working on the main road. Reported to authorities but no action taken yet.', 'high', 15, 0, NOW() - INTERVAL '1 day'),
('test@example.com', 'C-Scheme, Jaipur', 'harassment', 'Eve-teasing reported near the shopping complex. Please be cautious.', 'high', 20, 3, NOW() - INTERVAL '3 hours'),
('test@example.com', 'Pink City, Jaipur', 'infrastructure', 'Broken footpath near the main market area. Difficult to walk safely.', 'medium', 6, 1, NOW() - INTERVAL '6 hours'),
('test@example.com', 'Civil Lines, Jaipur', 'lighting', 'Street lights not working properly in the residential area.', 'medium', 9, 2, NOW() - INTERVAL '4 hours')
ON CONFLICT DO NOTHING;

-- Insert dummy gynecologist data
INSERT INTO gynecologists (name, specialization, location, contact_number, email, rating, availability) VALUES
('Dr. Priya Sharma', 'Gynecology & Obstetrics', 'Malviya Nagar, Jaipur', '+91-9876543210', 'drpriya@example.com', 4.8, '{"monday": "9:00-17:00", "tuesday": "9:00-17:00", "wednesday": "9:00-17:00", "thursday": "9:00-17:00", "friday": "9:00-17:00"}'),
('Dr. Sunita Mehta', 'Reproductive Health', 'Bapu Nagar, Jaipur', '+91-9876543211', 'drsunita@example.com', 4.6, '{"monday": "10:00-18:00", "tuesday": "10:00-18:00", "wednesday": "10:00-18:00", "thursday": "10:00-18:00", "friday": "10:00-18:00"}'),
('Dr. Kavita Jain', 'Maternal Health', 'Vaishali Nagar, Jaipur', '+91-9876543212', 'drkavita@example.com', 4.9, '{"monday": "8:00-16:00", "tuesday": "8:00-16:00", "wednesday": "8:00-16:00", "thursday": "8:00-16:00", "friday": "8:00-16:00"}'),
('Dr. Meera Singh', 'Family Planning', 'C-Scheme, Jaipur', '+91-9876543213', 'drmeera@example.com', 4.7, '{"monday": "9:00-17:00", "tuesday": "9:00-17:00", "wednesday": "9:00-17:00", "thursday": "9:00-17:00", "friday": "9:00-17:00"}'),
('Dr. Anjali Gupta', 'Adolescent Health', 'Civil Lines, Jaipur', '+91-9876543214', 'dranjali@example.com', 4.5, '{"monday": "10:00-18:00", "tuesday": "10:00-18:00", "wednesday": "10:00-18:00", "thursday": "10:00-18:00", "friday": "10:00-18:00"}')
ON CONFLICT DO NOTHING;
