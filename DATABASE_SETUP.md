# Database Setup Guide

## Quick Fix for Supabase Connection Error

The error `Could not find the table 'public.users' in the schema cache` means your Supabase database doesn't have the required tables yet.

## Option 1: Manual Setup (Recommended)

1. **Go to your Supabase Dashboard**
   - Visit https://supabase.com/dashboard
   - Select your project

2. **Open SQL Editor**
   - Click on "SQL Editor" in the left sidebar
   - Click "New Query"

3. **Copy and Paste the Schema**
   - Open the `supabase_schema.sql` file in this project
   - Copy all the content
   - Paste it into the SQL Editor
   - Click "Run" to execute

4. **Verify Setup**
   - Go to "Table Editor" in the left sidebar
   - You should see these tables:
     - `users`
     - `forum`
     - `products`
     - `period_tracking`
     - `safe_routes`
     - `gynecologists`
     - `sos_alerts`
     - `safety_reports`
     - `safety_report_votes`

## Option 2: Automatic Setup (If you have Python)

Run this command in your terminal:
```bash
python setup_database.py
```

## What Gets Created

### Tables Created:
- **users** - User accounts and profiles
- **forum** - Discussion threads and replies
- **products** - Marketplace items
- **period_tracking** - Menstrual cycle data
- **safe_routes** - Safe route information
- **gynecologists** - Healthcare provider data
- **sos_alerts** - Emergency alert records
- **safety_reports** - Community safety reports
- **safety_report_votes** - Voting on safety reports

### Dummy Data Included:
- **6 Safety Reports** for Jaipur locations
- **5 Gynecologist** profiles with ratings
- **Sample forum posts** and replies

### Security Features:
- **Row Level Security (RLS)** enabled
- **User-specific data access** policies
- **Public read access** for safety reports
- **Private data protection** for personal information

## After Setup

Once the database is set up:

1. **Restart your application**:
   ```bash
   python start_server.py
   ```

2. **Test the features**:
   - Login with `vikas.24` / `123`
   - Check safety reports on Safe Route page
   - Test SOS functionality
   - View gynecologist data

3. **Verify no more errors**:
   - The Supabase connection error should be gone
   - All features should work with real database

## Troubleshooting

### If you get permission errors:
- Make sure you're using the correct Supabase project
- Check that your API key has the right permissions
- Verify the project URL is correct

### If tables already exist:
- The schema uses `CREATE TABLE IF NOT EXISTS`
- It's safe to run multiple times
- Duplicate data will be skipped

### If you need to start over:
- Go to Supabase Dashboard → Settings → Database
- Click "Reset Database" (⚠️ This will delete all data)

## Need Help?

If you're still having issues:
1. Check your `.env` file has correct Supabase credentials
2. Verify your Supabase project is active
3. Make sure you have the right permissions
4. Try the manual setup method first

The application will work without the database (using dummy data), but setting up the database enables all features and data persistence.
