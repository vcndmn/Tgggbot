#!/usr/bin/env python3
"""
Simple Telegram Auto-Forwarder Bot

A simplified version of the Telegram forwarding bot for local hosting.
Created by: HP (Owner)
Support: @volcanosupport

Features:
- Basic message forwarding between chats
- Simple keyword filtering
- Single user support
- Easy configuration

Setup:
1. Install requirements: pip install -r requirements.txt
2. Create .env file with your credentials
3. Run: python simple_forwarder.py

Environment Variables:
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_API_ID=your_api_id
TELEGRAM_API_HASH=your_api_hash
ALLOWED_USER_ID=your_telegram_user_id

For support, contact: @volcanosupport
"""

import os
import asyncio
import logging
import json
from datetime import datetime
from typing import Optional, List

from dotenv import load_dotenv
from telethon import TelegramClient, events
from telethon.errors import SessionPasswordNeededError, FloodWaitError

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("simple-forwarder")

# Configuration
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API_ID = int(os.getenv("TELEGRAM_API_ID") or 0)
API_HASH = os.getenv("TELEGRAM_API_HASH")
ALLOWED_USER_ID = int(os.getenv("ALLOWED_USER_ID") or 0)
SESSION_NAME = os.getenv("SESSION_NAME", "simple_forwarder")

# Simple configuration file
CONFIG_FILE = "forwarder_config.json"

class SimpleForwarder:
    def __init__(self):
        self.client = None
        self.forwarding_rules = []
        self.is_running = False
        
    def load_config(self):
        """Load forwarding rules from config file"""
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.forwarding_rules = data.get('rules', [])
                    log.info(f"Loaded {len(self.forwarding_rules)} forwarding rules")
            else:
                # Create default config
                self.create_default_config()
        except Exception as e:
            log.error(f"Error loading config: {e}")
            self.create_default_config()
    
    def create_default_config(self):
        """Create a default configuration file"""
        default_config = {
            "rules": [
                {
                    "name": "Example Rule",
                    "source_chat": "@source_channel",
                    "destination_chat": "@destination_channel",
                    "keywords": ["keyword1", "keyword2"],
                    "enabled": True
                }
            ]
        }
        
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
        
        log.info(f"Created default config file: {CONFIG_FILE}")
        log.info("Please edit the config file with your chat IDs and keywords")
    
    def save_config(self):
        """Save current configuration to file"""
        try:
            config = {"rules": self.forwarding_rules}
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            log.info("Configuration saved")
        except Exception as e:
            log.error(f"Error saving config: {e}")
    
    async def setup_client(self):
        """Setup and authenticate the Telegram client"""
        if not API_ID or not API_HASH:
            raise ValueError("TELEGRAM_API_ID and TELEGRAM_API_HASH are required")
        
        self.client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
        
        try:
            await self.client.start()
            log.info("Telegram client started successfully")
            
            # Check if we need to authenticate
            if not await self.client.is_user_authorized():
                log.info("Client not authorized. Please check your phone for verification code.")
                phone = input("Enter your phone number (with country code): ")
                await self.client.send_code_request(phone)
                
                code = input("Enter the verification code: ")
                try:
                    await self.client.sign_in(phone, code)
                except SessionPasswordNeededError:
                    password = input("Enter your 2FA password: ")
                    await self.client.sign_in(password=password)
                
                log.info("Successfully authenticated!")
            
            me = await self.client.get_me()
            log.info(f"Logged in as: {me.first_name} (@{me.username})")
            
        except Exception as e:
            log.error(f"Error setting up client: {e}")
            raise
    
    def should_forward_message(self, message_text: str, rule: dict) -> bool:
        """Check if message should be forwarded based on keywords"""
        if not rule.get('enabled', True):
            return False
        
        keywords = rule.get('keywords', [])
        if not keywords:
            return True  # No keywords means forward all
        
        message_text_lower = message_text.lower()
        return any(keyword.lower() in message_text_lower for keyword in keywords)
    
    async def forward_message(self, event, rule: dict):
        """Forward a message to destination chat"""
        try:
            destination = rule['destination_chat']
            
            # Forward the message
            await self.client.forward_messages(destination, event.message)
            log.info(f"Forwarded message from {event.chat_id} to {destination}")
            
        except FloodWaitError as e:
            log.warning(f"Rate limited. Waiting {e.seconds} seconds...")
            await asyncio.sleep(e.seconds)
        except Exception as e:
            log.error(f"Error forwarding message: {e}")
    
    async def message_handler(self, event):
        """Handle incoming messages"""
        if not self.is_running:
            return
        
        # Check if user is authorized
        if ALLOWED_USER_ID and event.sender_id != ALLOWED_USER_ID:
            return
        
        message_text = event.message.text or ""
        chat_id = event.chat_id
        
        # Check each forwarding rule
        for rule in self.forwarding_rules:
            if not rule.get('enabled', True):
                continue
            
            source_chat = rule.get('source_chat')
            
            # Check if this message is from a source we're monitoring
            if source_chat and str(chat_id) != str(source_chat):
                continue
            
            # Check keywords
            if self.should_forward_message(message_text, rule):
                await self.forward_message(event, rule)
    
    async def start_forwarding(self):
        """Start the forwarding service"""
        if not self.client:
            await self.setup_client()
        
        self.load_config()
        
        if not self.forwarding_rules:
            log.warning("No forwarding rules configured. Please edit the config file.")
            return
        
        self.is_running = True
        
        # Register event handler
        self.client.add_event_handler(
            self.message_handler,
            events.NewMessage
        )
        
        log.info("🚀 Simple Forwarder started!")
        log.info("👨‍💻 Owner: HP")
        log.info("🆘 Support: @volcanosupport")
        log.info(f"📋 Monitoring {len(self.forwarding_rules)} forwarding rules")
        log.info("📱 Ready to forward messages...")
        log.info("Press Ctrl+C to stop")
        
        # Keep the client running
        await self.client.run_until_disconnected()
    
    async def stop(self):
        """Stop the forwarding service"""
        self.is_running = False
        if self.client:
            await self.client.disconnect()
        log.info("Forwarder stopped")

async def main():
    """Main function"""
    if not BOT_TOKEN or not API_ID or not API_HASH:
        print("❌ Missing required environment variables!")
        print("Please set:")
        print("- TELEGRAM_BOT_TOKEN")
        print("- TELEGRAM_API_ID") 
        print("- TELEGRAM_API_HASH")
        print("- ALLOWED_USER_ID (optional)")
        return
    
    forwarder = SimpleForwarder()
    
    try:
        await forwarder.start_forwarding()
    except KeyboardInterrupt:
        log.info("Received interrupt signal")
    except Exception as e:
        log.error(f"Error: {e}")
    finally:
        await forwarder.stop()

if __name__ == "__main__":
    asyncio.run(main())
