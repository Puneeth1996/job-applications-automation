"""
Naukri Job Application Automation Script

This script uses Selenium to automate job applications on Naukri.
WARNING: Automating job applications may violate the terms of service of Naukri.
Use at your own risk. Ensure you comply with their policies.

Requirements:
- Python 3.x
- Selenium
- WebDriver Manager
- python-dotenv

Install dependencies: pip install -r requirements.txt

Usage:
1. Update credentials and search parameters in .env file.
2. Run the script: python naukri_automation.py

Note: This is a basic script and may need adjustments based on website changes.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import os
from dotenv import load_dotenv
from openpyxl import Workbook, load_workbook
from datetime import datetime

class NaukriAutomator:
    def __init__(self, email, password):
        self.email = email
        self.password = password
        self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
        self.driver.maximize_window()
        # Initialize Excel workbook
        self.excel_file = 'logs/naukri_applications.xlsx'
        try:
            self.wb = load_workbook(self.excel_file)
            self.ws = self.wb.active
        except FileNotFoundError:
            self.wb = Workbook()
            self.ws = self.wb.active
            self.ws.append(['Job Title', 'Company Name', 'Job Description', 'Application Type', 'Date Applied'])

    def login(self):
        self.driver.get("https://www.naukri.com/nlogin/login")
        time.sleep(2)
        email_field = self.driver.find_element(By.ID, "usernameField")
        email_field.send_keys(self.email)
        password_field = self.driver.find_element(By.ID, "passwordField")
        password_field.send_keys(self.password)
        # Updated selector for submit button
        submit_button = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))
        )
        submit_button.click()
        time.sleep(5)

    def search_jobs(self, keywords, location):
        self.driver.get(f"https://www.naukri.com/{keywords}-jobs-in-{location}")
        time.sleep(3)

    def apply_jobs(self, max_applications=5):
        jobs = self.driver.find_elements(By.CLASS_NAME, "jobTuple")
        applied = 0
        for job in jobs[:max_applications]:
            try:
                # Scrape job details
                try:
                    job_title = job.find_element(By.CLASS_NAME, "title").text
                except:
                    job_title = "N/A"
                try:
                    company_name = job.find_element(By.CLASS_NAME, "subTitle").text
                except:
                    company_name = "N/A"
                try:
                    job_description = job.find_element(By.CLASS_NAME, "job-description").text
                except:
                    job_description = "N/A"
                
                application_type = "Direct Apply"
                date_applied = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                apply_button = job.find_element(By.CLASS_NAME, "apply-button")
                apply_button.click()
                time.sleep(2)
                
                # Check if modal or form is open
                modal_present = len(self.driver.find_elements(By.CLASS_NAME, "modal")) > 0 or len(self.driver.find_elements(By.ID, "apply-modal")) > 0  # Adjust selectors as needed
                
                if modal_present:
                    # Try to auto-fill common fields
                    self.auto_fill_form()
                    
                    # Try to submit
                    try:
                        submit_button = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((By.ID, "submitBtn"))  # Adjust selector
                        )
                        submit_button.click()
                        time.sleep(2)
                        applied += 1
                        print(f"Applied to job {applied}: {job_title} (auto-filled)")
                    except:
                        # If auto-submit fails, wait for user
                        print(f"Please complete the application form for '{job_title}' and submit. The script will continue once done.")
                        try:
                            WebDriverWait(self.driver, 300).until(
                                lambda driver: len(driver.find_elements(By.CLASS_NAME, "modal")) == 0  # Wait for modal to close
                            )
                            applied += 1
                            print(f"Application submitted for job {applied}: {job_title}")
                        except:
                            print(f"Timeout or error for job: {job_title}. Skipping.")
                            continue
                else:
                    # No modal, assume applied
                    applied += 1
                    print(f"Applied to job {applied}: {job_title}")

                # Write to Excel
                self.ws.append([job_title, company_name, job_description, application_type, date_applied])
                self.wb.save(self.excel_file)
            except Exception as e:
                print(f"Error applying: {e}")
                continue

    def auto_fill_form(self):
        # Load common data
        full_name = os.getenv('FULL_NAME')
        email = os.getenv('EMAIL')
        phone = os.getenv('PHONE')
        location = os.getenv('LOCATION')
        experience = os.getenv('EXPERIENCE')
        salary = os.getenv('SALARY_EXPECTATION')
        notice = os.getenv('NOTICE_PERIOD')
        
        # Try to fill common fields (selectors are examples, adjust based on actual form)
        try:
            name_field = self.driver.find_element(By.ID, "name")
            name_field.send_keys(full_name)
        except:
            pass
        try:
            email_field = self.driver.find_element(By.ID, "email")
            email_field.send_keys(email)
        except:
            pass
        try:
            phone_field = self.driver.find_element(By.ID, "phone")
            phone_field.send_keys(phone)
        except:
            pass
        # Add more fields as needed
        # For file upload: resume_path = os.getenv('RESUME_PATH')
        # try:
        #     upload = self.driver.find_element(By.ID, "resume-upload")
        #     upload.send_keys(resume_path)
        # except:
        #     pass

    def run(self, keywords, location, max_applications=5):
        self.login()
        self.search_jobs(keywords, location)
        self.apply_jobs(max_applications)
        self.driver.quit()

if __name__ == "__main__":
    load_dotenv()
    EMAIL = os.getenv('NAUKRI_EMAIL')
    PASSWORD = os.getenv('NAUKRI_PASSWORD')
    KEYWORDS = os.getenv('NAUKRI_KEYWORDS')
    LOCATION = os.getenv('NAUKRI_LOCATION')

    automator = NaukriAutomator(EMAIL, PASSWORD)
    automator.run(KEYWORDS, LOCATION, 3)