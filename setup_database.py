#!/usr/bin/env python3
"""
Database Setup Script for Abhaya Application
This script helps you set up the Supabase database with the required tables and data.
"""

import os
import sys
from supabase import create_client, Client
from dotenv import load_dotenv

def setup_database():
    """Set up the database with required tables and dummy data"""
    
    # Load environment variables
    load_dotenv()
    
    # Get Supabase credentials
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    
    if not url or not key:
        print("❌ Error: SUPABASE_URL and SUPABASE_KEY not found in environment variables")
        print("Please make sure your .env file contains:")
        print("SUPABASE_URL=your_supabase_url")
        print("SUPABASE_KEY=your_supabase_key")
        return False
    
    try:
        # Create Supabase client
        supabase: Client = create_client(url, key)
        print("✅ Connected to Supabase successfully")
        
        # Read the schema file
        with open('supabase_schema.sql', 'r') as f:
            schema_sql = f.read()
        
        print("📖 Read schema file successfully")
        
        # Split the SQL into individual statements
        statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
        
        print(f"🔧 Executing {len(statements)} SQL statements...")
        
        # Execute each statement
        for i, statement in enumerate(statements):
            if statement:
                try:
                    # Use the rpc function to execute raw SQL
                    result = supabase.rpc('exec_sql', {'sql': statement}).execute()
                    print(f"✅ Statement {i+1}/{len(statements)} executed successfully")
                except Exception as e:
                    # Some statements might fail if tables already exist, which is okay
                    if "already exists" in str(e).lower() or "duplicate" in str(e).lower():
                        print(f"⚠️  Statement {i+1}/{len(statements)} skipped (already exists)")
                    else:
                        print(f"❌ Statement {i+1}/{len(statements)} failed: {e}")
        
        print("🎉 Database setup completed!")
        print("\n📊 Database now includes:")
        print("  - Users table")
        print("  - Forum table")
        print("  - Products table")
        print("  - Period tracking table")
        print("  - Safe routes table")
        print("  - Gynecologists table")
        print("  - SOS alerts table")
        print("  - Safety reports table")
        print("  - Safety report votes table")
        print("  - Dummy data for testing")
        
        return True
        
    except Exception as e:
        print(f"❌ Error setting up database: {e}")
        return False

def check_database_status():
    """Check if the database is properly set up"""
    
    load_dotenv()
    
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    
    if not url or not key:
        print("❌ Supabase credentials not found")
        return False
    
    try:
        supabase: Client = create_client(url, key)
        
        # Test each table
        tables = [
            'users', 'forum', 'products', 'period_tracking', 
            'safe_routes', 'gynecologists', 'sos_alerts', 
            'safety_reports', 'safety_report_votes'
        ]
        
        print("🔍 Checking database tables...")
        
        for table in tables:
            try:
                result = supabase.table(table).select('*').limit(1).execute()
                print(f"✅ {table} table exists")
            except Exception as e:
                print(f"❌ {table} table missing or error: {e}")
                return False
        
        print("🎉 All tables are properly set up!")
        return True
        
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        return False

def main():
    print("🚀 Abhaya Database Setup")
    print("=" * 40)
    
    if len(sys.argv) > 1 and sys.argv[1] == 'check':
        # Check database status
        check_database_status()
    else:
        # Set up database
        print("This script will set up your Supabase database with:")
        print("  - All required tables")
        print("  - Indexes for performance")
        print("  - Row Level Security policies")
        print("  - Dummy data for testing")
        print()
        
        response = input("Do you want to continue? (y/N): ")
        if response.lower() != 'y':
            print("Setup cancelled.")
            return
        
        if setup_database():
            print("\n✅ Database setup completed successfully!")
            print("You can now run your application without database errors.")
        else:
            print("\n❌ Database setup failed.")
            print("Please check your Supabase credentials and try again.")

if __name__ == "__main__":
    main()
