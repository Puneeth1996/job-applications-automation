from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import os
from dotenv import load_dotenv
from openpyxl import Workbook
from datetime import datetime
import random

class NaukriQuickApply:
    def __init__(self, email, password):
        self.email = email
        self.password = password
        
        # Set up stealth Chrome options
        options = webdriver.ChromeOptions()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument("--disable-extensions")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        
        # Execute script to hide automation indicators
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        self.driver.maximize_window()
        
        # Create new Excel file with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.excel_file = f'job_applications_naukri_{timestamp}.xlsx'
        self.wb = Workbook()
        self.ws = self.wb.active
        self.ws.append(['Job Title', 'Company Name', 'Location', 'Experience', 'Application Type', 'Date Applied'])
        
        # Track session start time
        self.session_start = datetime.now()
        
        print(f"Created new Excel file: {self.excel_file}")

    def login(self):
        self.driver.get("https://www.naukri.com/nlogin/login")
        time.sleep(2)
        
        email_field = self.driver.find_element(By.ID, "usernameField")
        email_field.send_keys(self.email)
        
        password_field = self.driver.find_element(By.ID, "passwordField")
        password_field.send_keys(self.password)
        
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        print("Please complete any security checks manually (CAPTCHA, etc.)")
        input("Press Enter once you're logged in and on the Naukri homepage...")
        time.sleep(2)

    def search_jobs(self, keywords, location):
        keywords_formatted = keywords.replace(' ', '-').replace('.', '-dot-')
        url = f"https://www.naukri.com/{keywords_formatted}-jobs?k={keywords}&nignbevent_src=jobsearchDeskGNB&experience=6&wfhType=2&wfhType=3&jobPostType=1&jobAge=30"
        self.driver.get(url)
        time.sleep(random.randint(2, 5))

    def apply_quick_jobs(self, max_applications=10, max_pages=3):
        total_applied = 0
        
        for page in range(max_pages):
            if total_applied >= max_applications:
                break
                
            # Wait for job listings to load
            time.sleep(random.randint(3, 5))
            
            # Find all job cards
            jobs = self.driver.find_elements(By.CSS_SELECTOR, ".jobTuple")
            
            for job in jobs:
                if total_applied >= max_applications:
                    break
                    
                try:
                    # Check if job has Quick Apply button
                    quick_apply_buttons = job.find_elements(By.CSS_SELECTOR, ".apply-button, .btn-apply")
                    
                    if not quick_apply_buttons:
                        continue
                    
                    apply_button = quick_apply_buttons[0]
                    
                    # Skip if not Quick Apply
                    if "quick apply" not in apply_button.text.lower() and "apply" not in apply_button.text.lower():
                        continue
                    
                    # Get job details before clicking
                    job_title = self._get_job_title(job)
                    company_name = self._get_company_name(job)
                    location = self._get_location(job)
                    experience = self._get_experience(job)
                    
                    print(f"\nFound Quick Apply job: {job_title} at {company_name}")
                    
                    # Scroll to job and click
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", job)
                    time.sleep(random.randint(1, 2))
                    
                    apply_button.click()
                    time.sleep(random.randint(2, 4))
                    
                    # Check if modal or confirmation appears
                    if self._handle_application_modal():
                        print("Application submitted successfully!")
                        total_applied += 1
                        
                        # Log to Excel
                        self.ws.append([job_title, company_name, location, experience, "Quick Apply", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                        self.wb.save(self.excel_file)
                        print(f"Logged application {total_applied}: {job_title}")
                    else:
                        print("Application may need manual completion.")
                    
                    # Ask user to continue or stop
                    input_response = input("Press Enter to continue, or type 'stop' to end session: ")
                    if input_response.lower() == 'stop':
                        print("Stopping session as requested...")
                        self._log_session_summary(total_applied)
                        return
                    
                    # Human-like delay between applications
                    time.sleep(random.randint(3, 7))
                    
                except Exception as e:
                    print(f"Error processing job: {e}")
                    continue
            
            # Go to next page
            if not self._go_to_next_page():
                break
        
        # Log session summary
        self._log_session_summary(total_applied)

    def _get_job_title(self, job_element):
        try:
            return job_element.find_element(By.CSS_SELECTOR, ".title a, .jobTitle a").text.strip()
        except:
            return "N/A"

    def _get_company_name(self, job_element):
        try:
            return job_element.find_element(By.CSS_SELECTOR, ".subTitle a, .companyName a").text.strip()
        except:
            return "N/A"

    def _get_location(self, job_element):
        try:
            return job_element.find_element(By.CSS_SELECTOR, ".locationsContainer .location").text.strip()
        except:
            return "N/A"

    def _get_experience(self, job_element):
        try:
            return job_element.find_element(By.CSS_SELECTOR, ".expwdth").text.strip()
        except:
            return "N/A"

    def _handle_application_modal(self):
        """Handle application modal/confirmation."""
        try:
            # Wait for modal or success message
            time.sleep(2)
            
            # Check for success message
            success_selectors = [
                ".success-message",
                ".applied-message", 
                "[data-qa='success-message']"
            ]
            
            for selector in success_selectors:
                if self.driver.find_elements(By.CSS_SELECTOR, selector):
                    return True
            
            # Check for modal that needs interaction
            modal_selectors = [
                ".modal",
                ".popup",
                ".overlay"
            ]
            
            for selector in modal_selectors:
                modals = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if modals:
                    print("Modal detected - may need manual completion")
                    # Try to find and click submit/apply button in modal
                    try:
                        submit_btn = modals[0].find_element(By.CSS_SELECTOR, "button[type='submit'], .btn-submit, .apply-btn")
                        submit_btn.click()
                        time.sleep(2)
                        return True
                    except:
                        return False
            
            # If no modal, assume application went through
            return True
            
        except Exception as e:
            print(f"Error handling modal: {e}")
            return False

    def _go_to_next_page(self):
        """Navigate to next page of job results."""
        try:
            # Look for next page button
            next_selectors = [
                ".fright a[title='Next']",
                ".pagination .next",
                "a[aria-label='Next']"
            ]
            
            for selector in next_selectors:
                next_buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if next_buttons and next_buttons[0].is_enabled():
                    next_buttons[0].click()
                    time.sleep(random.randint(3, 6))
                    return True
            
            print("No more pages available")
            return False
            
        except Exception as e:
            print(f"Error navigating to next page: {e}")
            return False

    def _log_session_summary(self, total_applications):
        """Log session summary at the bottom of the main sheet."""
        session_end = datetime.now()
        duration = session_end - self.session_start
        duration_minutes = round(duration.total_seconds() / 60, 2)
        
        # Add 6 empty rows and session summary at bottom
        for _ in range(6):
            self.ws.append([])
        self.ws.append(['SESSION SUMMARY', '', '', '', '', ''])
        self.ws.append(['Session Start', 'Session End', 'Total Applications', 'Duration (minutes)', '', ''])
        self.ws.append([
            self.session_start.strftime("%Y-%m-%d %H:%M:%S"),
            session_end.strftime("%Y-%m-%d %H:%M:%S"),
            total_applications,
            duration_minutes,
            '',
            ''
        ])
        self.wb.save(self.excel_file)
        
        print(f"\nSession Summary:")
        print(f"Start: {self.session_start.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"End: {session_end.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Applications: {total_applications}")
        print(f"Duration: {duration_minutes} minutes")

    def run(self, keywords, location, max_applications=10, max_pages=3):
        self.login()
        self.search_jobs(keywords, location)
        self.apply_quick_jobs(max_applications, max_pages)
        self.driver.quit()

if __name__ == "__main__":
    load_dotenv()
    EMAIL = os.getenv('NAUKRI_EMAIL')
    PASSWORD = os.getenv('NAUKRI_PASSWORD')
    KEYWORDS = os.getenv('NAUKRI_KEYWORDS', 'python developer')
    LOCATION = os.getenv('NAUKRI_LOCATION', 'bangalore')

    automator = NaukriQuickApply(EMAIL, PASSWORD)
    automator.run(KEYWORDS, LOCATION, 10, 3)  # Conservative: 10 applications max