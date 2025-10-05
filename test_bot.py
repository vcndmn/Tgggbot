#!/usr/bin/env python3
"""
Simple test script to verify Auto-Forwarder Pro Bot is working
"""

import asyncio
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def test_bot():
    """Test if the bot can start properly"""
    try:
        print("🧪 Testing Auto-Forwarder Pro Bot...")
        
        # Import the main bot module
        from tgot import main_async
        
        print("✅ Bot module imported successfully")
        print("🚀 Starting bot test...")
        
        # Start the bot (this will run until interrupted)
        await main_async()
        
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🔧 Auto-Forwarder Pro Bot Test")
    print("=" * 40)
    
    # Check environment variables
    required_vars = ['TELEGRAM_BOT_TOKEN', 'TELEGRAM_API_ID', 'TELEGRAM_API_HASH']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("Please set these in your .env file or environment")
        sys.exit(1)
    
    print("✅ Environment variables found")
    print("🚀 Starting bot test...")
    print("Press Ctrl+C to stop the test")
    
    try:
        asyncio.run(test_bot())
    except KeyboardInterrupt:
        print("\n🛑 Test stopped")
    except Exception as e:
        print(f"❌ Test error: {e}")
        import traceback
        traceback.print_exc()
