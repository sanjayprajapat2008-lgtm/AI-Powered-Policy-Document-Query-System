# Supabase Integration Setup Guide for Abhaya

This guide will help you set up Supabase integration for your Abhaya Flask application.

## Prerequisites

1. A Supabase account (sign up at [supabase.com](https://supabase.com))
2. Python 3.7+ installed
3. pip package manager

## Step 1: Create a Supabase Project

1. Go to [supabase.com](https://supabase.com) and sign in
2. Click "New Project"
3. Choose your organization
4. Enter project details:
   - Name: `abhaya-app`
   - Database Password: (choose a strong password)
   - Region: Choose the closest region to your users
5. Click "Create new project"

## Step 2: Get Your Supabase Credentials

1. In your Supabase dashboard, go to **Settings** > **API**
2. Copy the following values:
   - **Project URL** (this is your `SUPABASE_URL`)
   - **anon public** key (this is your `SUPABASE_KEY`)

## Step 3: Set Up Database Schema

1. In your Supabase dashboard, go to **SQL Editor**
2. Click "New Query"
3. Copy the contents of `supabase_schema.sql` and paste it into the editor
4. Click "Run" to execute the schema creation

This will create all necessary tables:
- `users` - User accounts and profiles
- `forum` - Discussion threads
- `products` - Marketplace items
- `period_tracking` - Menstrual cycle data
- `safe_routes` - Safe route information
- `gynecologists` - Healthcare provider directory

## Step 4: Configure Environment Variables

1. Copy `env_example.txt` to `.env`
2. Update the `.env` file with your actual values:

```env
# Supabase Configuration
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-anon-key-here

# Flask Configuration
SECRET_KEY=your-secret-key-here

# Note: SMTP configuration has been temporarily removed
# Email verification is currently disabled for simplified setup
```

**Important:** Never commit your `.env` file to version control!

## Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 6: Test the Connection

1. Run your Flask application:
```bash
python app.py
```

2. Check the console output for any Supabase connection messages
3. If you see "Connected to Supabase successfully", you're good to go!

## Step 7: Authentication Status

**Email verification is currently disabled** for simplified setup:
- Users are automatically verified upon registration
- No email verification required
- Users are automatically logged in after successful registration

To re-enable email verification later:
1. Set up SMTP credentials in your environment
2. Uncomment email verification code in the registration route
3. Update the verification route to send emails

## Database Tables Overview

### Users Table
- Stores user profiles, verification status, and shop information
- Includes emergency contact and medical information

### Forum Table
- Stores discussion threads and replies
- Supports JSON-based reply structure

### Products Table
- Marketplace items with pricing and categorization
- Linked to user shops

### Period Tracking Table
- Private menstrual cycle data
- Includes symptoms and notes

### Safe Routes Table
- User-contributed safe route information
- Includes safety scores and route data

### Gynecologists Table
- Healthcare provider directory
- Includes ratings and availability

## Security Features

- **Row Level Security (RLS)** enabled on all tables
- **Policies** ensure users can only access their own data
- **Triggers** for automatic timestamp updates
- **Indexes** for optimal query performance

## Troubleshooting

### Common Issues

1. **"Database not configured" error**
   - Check that your `.env` file exists and has correct values
   - Verify `SUPABASE_URL` and `SUPABASE_KEY` are set

2. **Connection timeout**
   - Check your internet connection
   - Verify the Supabase URL is correct
   - Ensure your Supabase project is not paused

3. **Permission denied errors**
   - Check that RLS policies are properly configured
   - Verify user authentication is working

4. **Table not found errors**
   - Run the `supabase_schema.sql` file in your Supabase SQL editor
   - Check that all tables were created successfully

### Getting Help

- Check the [Supabase Documentation](https://supabase.com/docs)
- Visit the [Supabase Community](https://github.com/supabase/supabase/discussions)
- Review the Flask application logs for detailed error messages

## Next Steps

1. **Add Real Data**: Populate your tables with initial data
2. **Test Features**: Verify all application features work with Supabase
3. **Optimize**: Add more indexes or optimize queries as needed
4. **Monitor**: Use Supabase dashboard to monitor usage and performance
5. **Backup**: Set up automated backups in Supabase dashboard

## Production Considerations

- Use environment-specific Supabase projects
- Set up proper monitoring and alerting
- Configure automated backups
- Review and update RLS policies
- Consider using Supabase Edge Functions for complex logic
- Implement proper error handling and logging
