#!/usr/bin/env python3
"""
Fetch existing leads from Meta/Facebook Lead Ads forms

To get a User Access Token:
1. Go to: https://developers.facebook.com/tools/explorer
2. Select your app from dropdown
3. Click "Generate Access Token"
4. Select permissions: pages_manage_metadata, pages_read_engagement, leads_retrieval
5. Copy the generated token and paste when prompted
"""
import os
import requests
from dotenv import load_dotenv
import json
from datetime import datetime, timedelta, timezone

# Load environment variables
load_dotenv()

APP_ID = os.getenv('META_APP_ID')
APP_SECRET = os.getenv('META_APP_SECRET')

def get_access_token():
    """Get user access token from input or environment"""
    user_token = os.getenv('META_USER_ACCESS_TOKEN')
    if user_token:
        return user_token
    
    print("\n" + "="*70)
    print("USER ACCESS TOKEN REQUIRED")
    print("="*70)
    print("\nTo fetch leads, you need a User Access Token with these permissions:")
    print("  - pages_manage_metadata")
    print("  - pages_read_engagement")
    print("  - leads_retrieval")
    print("\nSteps:")
    print("  1. Go to: https://developers.facebook.com/tools/explorer")
    print("  2. Select your app from the dropdown")
    print("  3. Click 'Generate Access Token'")
    print("  4. Grant the required permissions")
    print("  5. Copy the token")
    print("="*70 + "\n")
    
    token = input("Paste your User Access Token here: ").strip()
    return token

def get_user_pages(user_token):
    """Get list of pages the user manages"""
    url = "https://graph.facebook.com/v24.0/me/accounts"
    params = {
        'access_token': user_token
    }
    
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json().get('data', [])

def get_page_access_token(user_token, page_id):
    """Exchange user token for page access token"""
    url = f"https://graph.facebook.com/v24.0/{page_id}"
    params = {
        'fields': 'access_token',
        'access_token': user_token
    }
    
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()['access_token']

def get_page_forms(page_id, access_token):
    """Get all lead forms for a page"""
    url = f"https://graph.facebook.com/v24.0/{page_id}/leadgen_forms"
    params = {
        'access_token': access_token,
        'fields': 'id,name,status,leads_count,created_time'
    }
    
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()

def get_form_leads(form_id, access_token, limit=100, since_ts=None, until_ts=None, fields=None):
    """Get leads from a specific form, optionally filtered by time range.

    since_ts/until_ts: UNIX timestamps (int) or None
    fields: comma-separated fields to return; if None, request full lead fields including field_data
    """
    url = f"https://graph.facebook.com/v24.0/{form_id}/leads"
    if not fields:
        fields = 'id,created_time,ad_id,ad_name,adset_id,adset_name,campaign_id,campaign_name,form_id,field_data,is_organic'
    params = {
        'access_token': access_token,
        'limit': limit,
        'fields': fields,
    }
    if since_ts:
        params['since'] = int(since_ts)
    if until_ts:
        params['until'] = int(until_ts)

    all_leads = []

    while url:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        all_leads.extend(data.get('data', []))

        # Check for pagination
        url = data.get('paging', {}).get('next')
        params = {}  # Next URL already has all params in next URL

    return all_leads

def get_lead_details(lead_id, access_token):
    """Get detailed information for a specific lead"""
    url = f"https://graph.facebook.com/v24.0/{lead_id}"
    params = {
        'access_token': access_token,
        'fields': 'id,created_time,ad_id,ad_name,adset_id,adset_name,campaign_id,campaign_name,form_id,field_data,is_organic'
    }
    
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()

def main():
    print("Meta Lead Ads - Fetch Existing Leads")
    print("=" * 50)
    
    user_token = get_access_token()
    print(f"Using access token: {user_token[:20]}...")
    
    # Get user's pages
    print("\nFetching your pages...")
    pages = get_user_pages(user_token)
    
    if not pages:
        print("No pages found. Make sure you have admin access to a Facebook Page.")
        return
    
    print(f"\nFound {len(pages)} page(s):")
    for i, page in enumerate(pages, 1):
        print(f"{i}. {page['name']} (ID: {page['id']})")

    # Select pages
    choice = input("\nEnter page numbers (e.g. 1,3) or 'all': ").strip().lower()
    if choice == 'all':
        selected_pages = pages
    else:
        try:
            indices = [int(x.strip()) - 1 for x in choice.split(',') if x.strip()]
            selected_pages = [pages[i] for i in indices]
        except Exception:
            print("Invalid selection")
            return

    # Time range selection
    time_choice = input("\nFetch only the last 10 days? (Y/n): ").strip().lower()
    if time_choice in ('', 'y', 'yes'):
        until_dt = datetime.now(timezone.utc)
        since_dt = until_dt - timedelta(days=10)
        since_ts = int(since_dt.timestamp())
        until_ts = int(until_dt.timestamp())
        print(f"Filtering leads from {since_dt.isoformat()} to {until_dt.isoformat()} (UTC)")
    else:
        since_ts = None
        until_ts = None

    combined_leads = []
    
    for selected_page in selected_pages:
        page_id = selected_page['id']
        page_name = selected_page['name']

        # Get page access token
        print(f"\nGetting Page Access Token for {page_name}...")
        page_token = get_page_access_token(user_token, page_id)
        print(f"Got page token: {page_token[:20]}...")

        print(f"\nFetching forms for page {page_name}...")

        try:
            # Get all forms
            forms_data = get_page_forms(page_id, page_token)
            forms = forms_data.get('data', [])

            if not forms:
                print(f"No lead forms found for page {page_name}.")
                continue

            print(f"Found {len(forms)} lead form(s) on {page_name}:")
            for i, form in enumerate(forms, 1):
                print(f"  {i}. {form['name']} (ID: {form['id']}) Leads: {form.get('leads_count', 0)}")

            # Fetch leads from all forms
            page_leads = []
            for form in forms:
                print(f"\nFetching leads from form: {form['name']}")
                form_leads = get_form_leads(
                    form['id'], page_token, since_ts=since_ts, until_ts=until_ts
                )
                print(f"Found {len(form_leads)} lead(s) in form '{form['name']}'")

                # Ensure full details (use lead as-is if field_data present, else fetch details)
                for lead_item in form_leads:
                    if 'field_data' in lead_item:
                        lead_details = lead_item
                    else:
                        lead_id = lead_item['id']
                        lead_details = get_lead_details(lead_id, page_token)

                    lead_details['__page_id'] = page_id
                    lead_details['__page_name'] = page_name
                    lead_details['__form_id'] = form['id']
                    lead_details['__form_name'] = form['name']
                    page_leads.append(lead_details)

            # Display per-page summary
            print(f"\n{'-'*40}")
            print(f"Page '{page_name}' total leads: {len(page_leads)}")
            print(f"{'-'*40}")

            # Save per-page file
            if page_leads:
                filename = f"meta_leads_{page_id}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(page_leads, f, indent=2, ensure_ascii=False)
                print(f"Saved {len(page_leads)} leads to {filename}")

            combined_leads.extend(page_leads)

        except requests.exceptions.HTTPError as e:
            print(f"\nError on page {page_name}: {e}")
            print(f"Response: {e.response.text}")
        except Exception as e:
            print(f"\nError on page {page_name}: {e}")

    # Combined output
    print(f"\n{'='*50}")
    print(f"Combined total leads across {len(selected_pages)} page(s): {len(combined_leads)}")
    print(f"{'='*50}")

    if combined_leads:
        save = input("\nSave combined leads to JSON file? (y/n): ").strip().lower()
        if save == 'y':
            filename = "meta_leads_combined.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(combined_leads, f, indent=2, ensure_ascii=False)
            print(f"Saved combined leads to {filename}")

if __name__ == '__main__':
    main()
