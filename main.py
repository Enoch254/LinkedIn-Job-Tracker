from src.auth import authenticate
from src.gmail_client import get_gmail_service, search_messages, get_message_content
from src.parser import parse_email
from src.sheets_client import get_sheets_client, find_job_row_index, update_job_status, log_job, format_sheet

def main():
    print("--- DEBUG: Starting Main Script ---")
    
    # 1. Authentication
    print("--- DEBUG: Calling authenticate() ---")
    try:
        creds = authenticate()
        print("--- DEBUG: authenticate() returned ---")
    except Exception as e:
        print(f"Authentication failed: {e}")
        return

    # 2. Connect to Services
    print("--- DEBUG: Connecting to Gmail Service ---")
    gmail_service = get_gmail_service(creds)
    print("--- DEBUG: Gmail Service Connected ---")
    
    print("--- DEBUG: Connecting to Sheets Service ---")
    gc, worksheet = get_sheets_client(creds)
    
    # Force format every time to fix "messy" sheets
    format_sheet(worksheet)
    
    print("--- DEBUG: Sheets Service Connected ---")
    
    print("Connected to Gmail and Google Sheets.")
    
    # 3. Search Emails
    print("--- DEBUG: Starting Search ---")
    messages = search_messages(gmail_service)
    print(f"--- DEBUG: Search Complete. Found matches: {len(messages)} ---")
    print(f"Found {len(messages)} matching emails.")
    
    processed_count = 0
    updated_count = 0
    new_count = 0
    
    # Reverse to add oldest first
    messages.reverse()
    
    print("Processing messages...")
    for msg in messages:
        try:
            content = get_message_content(gmail_service, msg['id'])
            if not content:
                continue
            
            job_data = parse_email(content)
            
            # Skip if Company is Unknown (parsing failed)
            if job_data['Company'] == "Unknown" and job_data['Job Title'] == "Unknown":
                continue

            # Check if job exists
            row_index = find_job_row_index(worksheet, job_data['Job Title'], job_data['Company'])
            
            if row_index:
                # Job exists! Check simple logic:
                if job_data['Status'] != "Applied" and job_data['Status'] != "New":
                     update_job_status(worksheet, row_index, job_data['Status'])
                     updated_count += 1
                else:
                    # print(f"Skipping duplicate: {job_data['Job Title']} at {job_data['Company']}")
                    pass
            else:
                log_job(worksheet, job_data)
                new_count += 1
                
            processed_count += 1
            if processed_count % 10 == 0:
                print(f"Processed {processed_count}/{len(messages)} emails...")
                
        except Exception as e:
            print(f"Error processing message {msg['id']}: {e}")
            
    print(f"Process complete. Added {new_count} new entries. Updated {updated_count} status entries.")

if __name__ == "__main__":
    main()
