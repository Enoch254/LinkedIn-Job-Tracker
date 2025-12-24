import gspread

SHEET_NAME = "Job Application Log" # Default name, user might need to create this or we create it

def get_sheets_client(creds):
    """Returns a tuple of (gspread_client, sheet_object)."""
    gc = gspread.authorize(creds)
    
    try:
        # Try to open existing sheet
        sh = gc.open(SHEET_NAME)
        print(f"Spreadsheet '{SHEET_NAME}' opened successfully.")
        print(f"Sheet URL: {sh.url}")
        
        # Ensure we have Sheet1
        try:
            ws = sh.worksheet("Sheet1")
        except gspread.exceptions.WorksheetNotFound:
            # If Sheet1 doesn't exist (renamed?), create or use first
            ws = sh.sheet1
            
        return gc, ws
    except gspread.exceptions.SpreadsheetNotFound:
        print(f"Spreadsheet '{SHEET_NAME}' not found. Creating a new one...")
        sh = gc.create(SHEET_NAME)
        # sh.share() removed - user owns it by default
        print(f"Spreadsheet created successfully.")
        print(f"Sheet URL: {sh.url}") 
        
        # Initialize headers
        ws = sh.sheet1
        ws.update_title("Sheet1")
        ws.append_row(["Job Title", "Company", "Date Applied", "Job URL", "Status", "Notes"])
        format_sheet(ws)
        return gc, ws

def format_sheet(worksheet):
    """Formats the sheet for better visibility."""
    try:
        # 1. Bold Headers (Row 1)
        worksheet.format('A1:F1', {'textFormat': {'bold': True}})
        
        # 2. Freeze Header
        worksheet.freeze(rows=1)
        
        # 3. Set Column Widths (Approximate pixels)
        worksheet.set_column_width(0, 300) # A: Job Title
        worksheet.set_column_width(1, 200) # B: Company
        worksheet.set_column_width(2, 120) # C: Date Applied
        worksheet.set_column_width(3, 100) # D: URL (Keep compact)
        worksheet.set_column_width(4, 100) # E: Status
        worksheet.set_column_width(5, 200) # F: Notes
        
        # 4. Sort by Date Applied (Column C / Index 3) -> Descending (Newest first)
        # Note: 'range' argument implies sorting that range. We sort full sheet starting row 2.
        # But gspread sort() applies to entire sheet usually.
        # Range A2:F1000 to avoid sorting headers? 
        # worksheet.sort((3, 'des'), range='A2:G1000') might be safer if gspread supports it.
        # simpler: basic sort implies headers are rows if not frozen/specified.
        # Since we froze row 1, let's try standard sort starting from row 2
        
        # Fetch all values to determine range height? No, just sort widely.
        # GSpread sort specs: specs=[(col_index, 'asc'|'des')]
        # range='A2:F'
        try:
            worksheet.sort((3, 'des'), range='A2:F5000') # Sorting up to 5000 rows
        except Exception:
            # Fallback if range sort fails (older gspread versions)
            pass

        # 5. Add Filter
        worksheet.set_basic_filter('A1:F5000')
        
        print("Sheet sorted and formatted successfully.")
    except Exception as e:
        print(f"Warning: Could not format sheet: {e}")

def find_job_row_index(worksheet, job_title, company):
    """Finds the row index (1-based) of an existing job application. Returns None if not found."""
    try:
        rows = worksheet.get_all_values()
        if not rows:
            return None
            
        # Skip header row (index 0)
        for i in range(1, len(rows)):
            row = rows[i]
            # Ensure row has enough columns
            if len(row) < 2:
                continue
                
            existing_title = row[0]
            existing_company = row[1]
            
            # Simple Exact Match (Case sensitive? maybe lower() is safer)
            if existing_title.lower() == job_title.lower() and existing_company.lower() == company.lower():
                return i + 1  # Return 1-based index for gspread
                
        return None
    except Exception as e:
        print(f"Warning: Error finding job row: {e}")
        return None

def update_job_status(worksheet, row_index, new_status):
    """Updates the status column (Column E / 5) for a specific row."""
    try:
        # Check current status first to avoid overwriting "Rejected" with "Viewed" if logic requires
        # For now, we trust the latest email is the source of truth
        
        # Column 5 is Status
        worksheet.update_cell(row_index, 5, new_status)
        print(f"Updated row {row_index} status to: {new_status}")
    except Exception as e:
        print(f"Error updating status: {e}")

def log_job(worksheet, job_data):
    """Appends job data to the sheet."""
    row = [
        job_data["Job Title"],
        job_data["Company"],
        job_data["Date Applied"],
        job_data["Job URL"],
        job_data["Status"],
        job_data["Notes"]
    ]
    worksheet.append_row(row)
    print(f"Logged: {job_data['Job Title']} at {job_data['Company']} ({job_data['Status']})")
