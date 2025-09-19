#!/usr/bin/env python3
"""
Setup script for College Bus Tracking System
This script helps initialize the system with sample data
"""

import os
import sys
from datetime import datetime
from werkzeug.security import generate_password_hash

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User, Bus, Student

def create_sample_data():
    """Create sample data for testing"""
    with app.app_context():
        # Create tables
        db.create_all()
        
        # Check if data already exists
        if User.query.first():
            print("Sample data already exists. Skipping...")
            return
        
        print("Creating sample data...")
        
        # Create admin user
        admin = User(
            username='admin',
            email='admin@college.edu',
            password_hash=generate_password_hash('admin123'),
            user_type='admin'
        )
        db.session.add(admin)
        
        # Create parent user
        parent = User(
            username='parent1',
            email='parent1@email.com',
            password_hash=generate_password_hash('parent123'),
            user_type='parent'
        )
        db.session.add(parent)
        
        # Create driver user
        driver = User(
            username='driver1',
            email='driver1@college.edu',
            password_hash=generate_password_hash('driver123'),
            user_type='driver'
        )
        db.session.add(driver)
        
        # Create additional driver for testing
        driver2 = User(
            username='driver2',
            email='driver2@college.edu',
            password_hash=generate_password_hash('driver123'),
            user_type='driver'
        )
        db.session.add(driver2)
        
        # Create sample buses
        bus1 = Bus(
            bus_number='BUS-001',
            driver_name='driver1',
            route_name='Route A - Downtown',
            capacity=50,
            current_latitude=12.9716,
            current_longitude=77.5946,
            is_active=True
        )
        db.session.add(bus1)
        
        bus2 = Bus(
            bus_number='BUS-002',
            driver_name='',  # No driver assigned yet
            route_name='Route B - Suburbs',
            capacity=45,
            current_latitude=12.9816,
            current_longitude=77.6046,
            is_active=True
        )
        db.session.add(bus2)
        
        # Create sample student
        student = Student(
            student_id='STU-001',
            name='John Doe',
            grade='10th Grade',
            parent_id=parent.id,
            bus_id=bus1.id
        )
        db.session.add(student)
        
        # Commit all changes
        db.session.commit()
        
        print("Sample data created successfully!")
        print("\nSample Login Credentials:")
        print("Admin: username='admin', password='admin123'")
        print("Parent: username='parent1', password='parent123'")
        print("Driver 1: username='driver1', password='driver123'")
        print("Driver 2: username='driver2', password='driver123'")
        print("\nSample Data:")
        print("- BUS-001: Assigned to driver1")
        print("- BUS-002: No driver assigned (available for assignment)")
        print("- STU-001: Assigned to BUS-001")

def main():
    """Main setup function"""
    print("College Bus Tracking System Setup")
    print("=" * 40)
    
    try:
        create_sample_data()
        print("\nSetup completed successfully!")
        print("You can now run the application with: python app.py")
        
    except Exception as e:
        print(f"Error during setup: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
