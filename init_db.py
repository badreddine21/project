"""
Initialize MySQL Database
Run this script once to set up the database and tables
"""

from database import init_database

if __name__ == '__main__':
    print("Initializing Smart Dashboard MySQL Database...")
    print("-" * 50)
    
    if init_database():
        print("-" * 50)
        print("✓ Database setup complete!")
        print("\nDefault users created:")
        print("  Boss: boss / boss123")
        print("  Sales: sales / sales123")
        print("  Marketing: marketing / marketing123")
        print("  Finance: finance / finance123")
        print("  HR: hr / hr123")
        print("\nYou can now run: python app.py")
    else:
        print("✗ Database setup failed!")
        print("\nPlease check:")
        print("  1. MySQL is installed and running")
        print("  2. MySQL credentials in database.py are correct")
        print("  3. You have permission to create databases")
