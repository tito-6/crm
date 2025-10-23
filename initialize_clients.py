#!/usr/bin/env python3
"""
Initializes Google Ads and Meta (Facebook) API clients using credentials from .env file
"""

import os
import sys
from dotenv import load_dotenv
from google.ads.googleads.client import GoogleAdsClient
from facebook_business.api import FacebookAdsApi

def initialize_clients():
    """Load credentials and initialize API clients for Google Ads and Meta Ads"""
    
    # Load environment variables from .env file
    load_dotenv()
    
    # Check if all required environment variables are set
    required_vars = [
        'GOOGLE_DEVELOPER_TOKEN', 
        'GOOGLE_CLIENT_ID', 
        'GOOGLE_CLIENT_SECRET',
        'META_APP_ID',
        'META_APP_SECRET'
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"Error: Missing required environment variables: {', '.join(missing_vars)}")
        print("Please check your .env file")
        sys.exit(1)
    
    # Initialize Google Ads Client
    try:
        # Configure credentials for GoogleAdsClient
        google_credentials = {
            "developer_token": os.getenv("GOOGLE_DEVELOPER_TOKEN"),
            "client_id": os.getenv("GOOGLE_CLIENT_ID"),
            "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
            "use_proto_plus": True  # Use Proto Plus for better type safety
        }
        
        # Note: In production, you'll need to add:
        # - refresh_token or login_customer_id
        # - linked_customer_id if using manager account
        
        # Create the Google Ads client
        google_client = GoogleAdsClient.load_from_dict(google_credentials)
        print("✅ Google Ads client initialized successfully")
        
    except Exception as e:
        print(f"❌ Google Ads client initialization failed: {e}")
        google_client = None
    
    # Initialize Meta (Facebook) Ads API
    try:
        meta_app_id = os.getenv("META_APP_ID")
        meta_app_secret = os.getenv("META_APP_SECRET")
        
        # Note: For production usage, you'll need to add:
        # - access_token from Meta Business Manager
        
        # Initialize the Facebook Ads API
        FacebookAdsApi.init(meta_app_id, meta_app_secret)
        print("✅ Meta (Facebook) Ads API initialized successfully")
        
    except Exception as e:
        print(f"❌ Meta Ads API initialization failed: {e}")
    
    return google_client

if __name__ == "__main__":
    print("Initializing advertising API clients...")
    initialize_clients()
    print("Client initialization complete")