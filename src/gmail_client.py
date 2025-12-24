from googleapiclient.discovery import build
import base64
from email.utils import parsedate_to_datetime

def get_gmail_service(creds):
    """Builds and returns the Gmail service."""
    return build('gmail', 'v1', credentials=creds)

def search_messages(service, query="from:linkedin.com subject:(Application OR applied)"):
    """Searches for messages matching the query, handling pagination to get ALL results."""
    messages = []
    try:
        print(f"Searching Gmail with query: {query}")
        print("--- DEBUG: Starting pagination loop... ---")
        
        request = service.users().messages().list(userId='me', q=query)
        
        while request is not None:
            response = request.execute()
            batch = response.get('messages', [])
            messages.extend(batch)
            print(f"--- DEBUG: Fetched batch of {len(batch)} messages. Total so far: {len(messages)} ---")
            
            request = service.users().messages().list_next(request, response)
            
        print(f"Found {len(messages)} total matching messages.")
        return messages
    except Exception as e:
        print(f"An error occurred during search: {e}")
        import traceback
        traceback.print_exc()
        return messages

def get_message_content(service, msg_id):
    """Retrieves the content of a specific message."""
    try:
        message = service.users().messages().get(userId='me', id=msg_id, format='full').execute()
        payload = message.get('payload', {})
        headers = payload.get('headers', [])
        
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), "No Subject")
        date_str = next((h['value'] for h in headers if h['name'] == 'Date'), None)
        date = parsedate_to_datetime(date_str) if date_str else None
        
        body = ""
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data')
                    if data:
                        body += base64.urlsafe_b64decode(data).decode('utf-8')
        elif 'body' in payload:
            data = payload['body'].get('data')
            if data:
                body = base64.urlsafe_b64decode(data).decode('utf-8')
                
        return {
            "id": msg_id,
            "subject": subject,
            "date": date,
            "body": body
        }
    except Exception as e:
        print(f"An error occurred getting message content: {e}")
        return None
