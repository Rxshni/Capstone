#!/usr/bin/env python3
"""
Fix DATABASE_URL in .env file by removing 'psql' command wrapper
"""
import re
import os

env_file = '.env'

if not os.path.exists(env_file):
    print(f"❌ Error: {env_file} file not found!")
    exit(1)

# Read the .env file
with open(env_file, 'r') as f:
    content = f.read()

# Find DATABASE_URL line
lines = content.split('\n')
new_lines = []
found = False

for line in lines:
    if line.startswith('DATABASE_URL='):
        found = True
        # Extract the connection string
        # Handle formats like: DATABASE_URL=psql 'postgresql://...'
        # or: DATABASE_URL="psql 'postgresql://...'"
        
        # Remove quotes and psql command
        value = line.split('=', 1)[1].strip()
        
        # Remove outer quotes if present
        if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
            value = value[1:-1]
        
        # Remove 'psql ' prefix if present
        if value.startswith("psql "):
            value = value[5:]  # Remove 'psql '
        
        # Remove quotes around the connection string
        if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
            value = value[1:-1]
        
        # Clean up the connection string
        value = value.strip()
        
        new_line = f"DATABASE_URL={value}"
        new_lines.append(new_line)
        print(f"✓ Fixed DATABASE_URL:")
        print(f"  Old: {line[:80]}...")
        print(f"  New: {new_line[:80]}...")
    else:
        new_lines.append(line)

if not found:
    print("❌ DATABASE_URL not found in .env file")
    exit(1)

# Write back to .env file
with open(env_file, 'w') as f:
    f.write('\n'.join(new_lines))

print(f"\n✅ Fixed {env_file} file!")
print("\nNow run: python3 test_db_connection.py")

