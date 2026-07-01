#!/usr/bin/env python
"""
Admin User Management Script
Provides easy commands to create, update, or reset admin users.
"""

import sys
import os

# Add parent directory to path to import website package
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from website import create_app, db
from website.models import User


def list_admins():
    """List all admin users in the database."""
    print("\n📋 Admin Users:")
    print("-" * 50)
    
    admins = User.query.filter_by(is_admin=True).all()
    
    if not admins:
        print("No admin users found.")
        return
    
    for admin in admins:
        print(f"  • {admin.username} ({admin.email})")
        print(f"    Created: {admin.date_created.strftime('%Y-%m-%d %H:%M:%S')}")
    
    print(f"\nTotal admins: {len(admins)}\n")


def create_admin(email, username, password):
    """Create a new admin user."""
    print(f"\n🔑 Creating admin user: {username}...")
    
    # Check if user already exists
    existing = User.query.filter_by(email=email).first()
    if existing:
        print(f"✗ Error: User with email '{email}' already exists!")
        return False
    
    existing = User.query.filter_by(username=username).first()
    if existing:
        print(f"✗ Error: Username '{username}' already taken!")
        return False
    
    # Create admin user
    admin = User()
    admin.email = email
    admin.username = username
    admin.password = password
    admin.is_admin = True
    
    try:
        db.session.add(admin)
        db.session.commit()
        print(f"✓ Admin user created successfully!")
        print(f"  Email: {email}")
        print(f"  Username: {username}")
        print(f"  ⚠️  IMPORTANT: Change the password after first login!\n")
        return True
    except Exception as e:
        db.session.rollback()
        print(f"✗ Error creating admin: {e}\n")
        return False


def reset_admin_password(username, new_password):
    """Reset admin user password."""
    print(f"\n🔐 Resetting password for: {username}...")
    
    user = User.query.filter_by(username=username).first()
    
    if not user:
        print(f"✗ Error: User '{username}' not found!")
        return False
    
    if not user.is_admin:
        print(f"✗ Error: User '{username}' is not an admin!")
        return False
    
    user.password = new_password
    
    try:
        db.session.commit()
        print(f"✓ Password reset successfully for {username}!\n")
        return True
    except Exception as e:
        db.session.rollback()
        print(f"✗ Error resetting password: {e}\n")
        return False


def delete_admin(username):
    """Delete an admin user."""
    print(f"\n🗑️  Deleting admin user: {username}...")
    
    user = User.query.filter_by(username=username).first()
    
    if not user:
        print(f"✗ Error: User '{username}' not found!")
        return False
    
    if not user.is_admin:
        print(f"✗ Error: User '{username}' is not an admin!")
        return False
    
    try:
        db.session.delete(user)
        db.session.commit()
        print(f"✓ Admin user deleted successfully!\n")
        return True
    except Exception as e:
        db.session.rollback()
        print(f"✗ Error deleting admin: {e}\n")
        return False


def interactive_mode():
    """Run interactive menu for admin management."""
    app = create_app()
    
    with app.app_context():
        while True:
            print("\n" + "=" * 50)
            print("   Admin User Management")
            print("=" * 50)
            print("1. List all admin users")
            print("2. Create new admin user")
            print("3. Reset admin password")
            print("4. Delete admin user")
            print("5. Create default admin")
            print("6. Exit")
            print("-" * 50)
            
            choice = input("Select option (1-6): ").strip()
            
            if choice == '1':
                list_admins()
            
            elif choice == '2':
                email = input("Enter email: ").strip()
                username = input("Enter username: ").strip()
                password = input("Enter password: ").strip()
                create_admin(email, username, password)
            
            elif choice == '3':
                username = input("Enter admin username: ").strip()
                new_password = input("Enter new password: ").strip()
                reset_admin_password(username, new_password)
            
            elif choice == '4':
                username = input("Enter admin username: ").strip()
                confirm = input(f"Are you sure you want to delete '{username}'? (yes/no): ").strip().lower()
                if confirm == 'yes':
                    delete_admin(username)
            
            elif choice == '5':
                from website import create_default_admin
                create_default_admin()
            
            elif choice == '6':
                print("\nGoodbye!\n")
                break
            
            else:
                print("✗ Invalid option. Please try again.")


if __name__ == '__main__':
    app = create_app()
    
    with app.app_context():
        if len(sys.argv) > 1:
            command = sys.argv[1].lower()
            
            if command == 'list':
                list_admins()
            
            elif command == 'create':
                if len(sys.argv) < 5:
                    print("Usage: python manage_admin.py create <email> <username> <password>")
                    sys.exit(1)
                email = sys.argv[2]
                username = sys.argv[3]
                password = sys.argv[4]
                create_admin(email, username, password)
            
            elif command == 'reset':
                if len(sys.argv) < 4:
                    print("Usage: python manage_admin.py reset <username> <new_password>")
                    sys.exit(1)
                username = sys.argv[2]
                password = sys.argv[3]
                reset_admin_password(username, password)
            
            elif command == 'delete':
                if len(sys.argv) < 3:
                    print("Usage: python manage_admin.py delete <username>")
                    sys.exit(1)
                username = sys.argv[2]
                delete_admin(username)
            
            elif command == 'default':
                from website import create_default_admin
                create_default_admin()
            
            else:
                print(f"Unknown command: {command}")
                print("\nAvailable commands:")
                print("  list              - List all admin users")
                print("  create            - Create a new admin user")
                print("  reset             - Reset admin password")
                print("  delete            - Delete an admin user")
                print("  default           - Create default admin")
                print("\nOr run without arguments for interactive mode.")
                sys.exit(1)
        else:
            # Interactive mode
            interactive_mode()
