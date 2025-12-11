"""
Migration script to clear old model preferences
Run this once to reset model preferences after updating to new model configuration
"""
import sqlite3
import os

# Database path
DB_PATH = "app/backend/DB/vegaAIagent.db"

def migrate_model_preferences():
    """Clear old model preferences from database"""
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
        return False
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check current preferences
        cursor.execute("SELECT user_id, enabled_models FROM model_preferences")
        old_prefs = cursor.fetchall()
        
        if old_prefs:
            print(f"📊 Found {len(old_prefs)} old preference record(s)")
            for user_id, models in old_prefs:
                print(f"   User: {user_id}, Models: {len(eval(models)) if models else 0}")
        else:
            print("ℹ️  No existing preferences found")
            conn.close()
            return True
        
        # Clear all model preferences
        cursor.execute("DELETE FROM model_preferences")
        conn.commit()
        
        print("✅ Successfully cleared old model preferences")
        print("ℹ️  Users will need to re-select their preferred models from the new list")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Model Preferences Migration Script")
    print("=" * 60)
    print()
    print("This script will clear all saved model preferences.")
    print("Users will need to re-select their models from the new list.")
    print()
    
    response = input("Do you want to continue? (yes/no): ").strip().lower()
    
    if response == "yes":
        print()
        if migrate_model_preferences():
            print()
            print("=" * 60)
            print("Migration completed successfully!")
            print("=" * 60)
            print()
            print("Next steps:")
            print("1. Restart the backend server (if running)")
            print("2. Hard reload the frontend (Ctrl+Shift+R)")
            print("3. Go to Models page and select your preferred models")
        else:
            print()
            print("Migration failed. Please check the error above.")
    else:
        print("Migration cancelled.")
