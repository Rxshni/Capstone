#!/usr/bin/env python3
"""
Database initialization script
Run this script to create the users table in your database
"""
from app import init_db
import sys

if __name__ == '__main__':
    print("=" * 50)
    print("Database Initialization Script")
    print("=" * 50)
    
    if init_db():
        print("\n✓ SUCCESS: Database table 'users' has been created!")
        print("You can now use the signup functionality.")
        sys.exit(0)
    else:
        print("\n✗ ERROR: Failed to create database table!")
        print("\nPlease check:")
        print("1. Your .env file exists and has DATABASE_URL set")
        print("2. Your DATABASE_URL is in the correct format")
        print("3. Your database is accessible")
        print("\nExample DATABASE_URL format:")
        print("postgresql://username:password@host:port/database")
        sys.exit(1)

