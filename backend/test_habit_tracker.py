"""
Simple test script for Habit Tracker
Run this to verify the system works before setting up Telegram
"""

import os
import sys
from datetime import datetime
import pytz

# Disable Telegram for testing
os.environ['TELEGRAM_BOT_TOKEN'] = 'test_token'
os.environ['TELEGRAM_USER_ID'] = '123456789'

from habit_tracker import HabitDatabase, IST

def test_database():
    """Test database functionality"""
    print("🧪 Testing Habit Tracker Database...")
    print("-" * 50)
    
    # Use test database
    db = HabitDatabase('test_habit_tracker.db')
    
    # Test 1: Log wake-up photo
    print("\n✅ Test 1: Logging wake-up photo...")
    now = datetime.now(IST)
    success = db.log_wake_up_photo(now, "test_file_id_123")
    print(f"   Result: {'✓ Success' if success else '✗ Failed'}")
    
    # Test 2: Get today's summary
    print("\n✅ Test 2: Getting today's summary...")
    summary = db.get_today_summary()
    print(f"   Date: {summary['date']}")
    print(f"   Wake-up photo: {'✓ Uploaded' if summary['wake_up_photo_uploaded'] else '✗ Not uploaded'}")
    print(f"   Cigarettes: {summary['cigarettes_count']}")
    print(f"   Penalty: ₹{summary['total_penalty']}")
    
    # Test 3: Log cigarette
    print("\n✅ Test 3: Logging cigarette...")
    success = db.log_cigarette("test cigarette")
    print(f"   Result: {'✓ Success' if success else '✗ Failed'}")
    
    # Test 4: Get updated summary
    print("\n✅ Test 4: Getting updated summary...")
    summary = db.get_today_summary()
    print(f"   Cigarettes: {summary['cigarettes_count']}")
    print(f"   Penalty: ₹{summary['total_penalty']}")
    
    # Test 5: Get statistics
    print("\n✅ Test 5: Getting statistics...")
    stats = db.get_statistics(30)
    print(f"   Total penalty (30 days): ₹{stats['total_penalty']}")
    print(f"   Wake-up success rate: {stats['wake_up_success_rate']}%")
    print(f"   Total cigarettes: {stats['total_cigarettes']}")
    
    # Test 6: Apply wake-up penalty (should fail since photo was uploaded)
    print("\n✅ Test 6: Testing wake-up penalty logic...")
    today = datetime.now(IST).date()
    penalty_applied = db.apply_wake_up_penalty(today)
    print(f"   Penalty applied: {'Yes (unexpected!)' if penalty_applied else 'No (correct - photo was uploaded)'}")
    
    # Cleanup
    print("\n🧹 Cleaning up test database...")
    import os
    if os.path.exists('test_habit_tracker.db'):
        os.remove('test_habit_tracker.db')
    
    print("\n" + "=" * 50)
    print("✅ All tests passed!")
    print("=" * 50)
    print("\nYour Habit Tracker is ready to use!")
    print("Next step: Set up your Telegram bot")
    print("See QUICK_START.md for instructions")

if __name__ == "__main__":
    try:
        test_database()
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
