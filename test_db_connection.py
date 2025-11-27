#!/usr/bin/env python3
"""
Test database connection and diagnose issues
"""
from dotenv import load_dotenv
import os
import psycopg2

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL')

print("=" * 60)
print("Database Connection Test")
print("=" * 60)

# Check if DATABASE_URL exists
if not DATABASE_URL:
    print("❌ ERROR: DATABASE_URL is not set in .env file!")
    print("\nPlease add this to your .env file:")
    print("DATABASE_URL=postgresql://username:password@host:port/database")
    exit(1)

print(f"✓ DATABASE_URL found (length: {len(DATABASE_URL)})")
print(f"First 50 characters: {DATABASE_URL[:50]}...")

# Check if it starts with 'psql' (common mistake)
if DATABASE_URL.startswith("psql"):
    print("\n⚠️  WARNING: DATABASE_URL appears to include 'psql' command")
    print("The DATABASE_URL should ONLY contain the connection string.")
    print("\nExample of WRONG format:")
    print("  DATABASE_URL=psql 'postgresql://user:pass@host/db'")
    print("\nExample of CORRECT format:")
    print("  DATABASE_URL=postgresql://user:pass@host/db")
    print("\nPlease fix your .env file and try again.")
    exit(1)

# Try to connect
print("\nAttempting to connect to database...")
try:
    conn = psycopg2.connect(DATABASE_URL)
    print("✓ SUCCESS: Connected to database!")
    
    # Try to create table
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            name VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    print("✓ SUCCESS: 'users' table created/verified!")
    
    # Check if table exists and show structure
    cur.execute("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = 'users'
        ORDER BY ordinal_position
    """)
    columns = cur.fetchall()
    if columns:
        print("\nTable 'users' structure:")
        for col in columns:
            print(f"  - {col[0]}: {col[1]}")
    
    cur.close()
    conn.close()
    print("\n✅ Database is working correctly!")
    
except psycopg2.OperationalError as e:
    print(f"\n❌ Connection Error: {e}")
    print("\nCommon issues:")
    print("1. Check if your DATABASE_URL is correct")
    print("2. Verify your database is accessible")
    print("3. Check if SSL mode is required (add ?sslmode=require)")
    print("\nExample Neon DATABASE_URL format:")
    print("postgresql://user:password@ep-xxx-xxx.region.aws.neon.tech/dbname?sslmode=require")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    print(f"Error type: {type(e).__name__}")

print("=" * 60)

