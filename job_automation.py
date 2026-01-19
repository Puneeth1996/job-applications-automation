"""
Job Application Automation Script for Naukri and LinkedIn

This script uses Selenium to automate job applications on Naukri and LinkedIn.
WARNING: Automating job applications may violate the terms of service of these platforms.
Use at your own risk. Ensure you comply with their policies.

Requirements:
- Python 3.x
- Selenium
- WebDriver Manager

Install dependencies: pip install -r requirements.txt

Usage:
1. Update the credentials and search parameters in the script.
2. Run the script: python job_automation.py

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
import threading

class JobAutomator:
    def __init__(self, linkedin_email, linkedin_password, naukri_email, naukri_password):
        self.linkedin_email = linkedin_email
        self.linkedin_password = linkedin_password
        self.naukri_email = naukri_email
        self.naukri_password = naukri_password
        self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
        self.driver.maximize_window()  # Maximize the browser window

    def login_linkedin(self):
        self.driver.get("https://www.linkedin.com/login")
        time.sleep(2)
        email_field = self.driver.find_element(By.ID, "username")
        email_field.send_keys(self.linkedin_email)
        password_field = self.driver.find_element(By.ID, "password")
        password_field.send_keys(self.linkedin_password)
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        time.sleep(5)  # Wait for login

    def search_jobs_linkedin(self, keywords, location):
        self.driver.get(f"https://www.linkedin.com/jobs/search/?keywords={keywords}&location={location}")
        time.sleep(3)

    def apply_jobs_linkedin(self, max_applications=5):
        jobs = self.driver.find_elements(By.CLASS_NAME, "job-card-container")
        applied = 0
        for job in jobs[:max_applications]:
            try:
                job.click()
                time.sleep(2)
                easy_apply_button = self.driver.find_element(By.CLASS_NAME, "jobs-apply-button")
                if "Easy Apply" in easy_apply_button.text:
                    easy_apply_button.click()
                    time.sleep(2)
                    # Handle the application form - this is simplified and may need customization
                    submit_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.CLASS_NAME, "artdeco-button--primary"))
                    )
                    submit_button.click()
                    time.sleep(2)
                    applied += 1
                    print(f"Applied to job {applied}")
                else:
                    print("Not easy apply")
            except Exception as e:
                print(f"Error applying: {e}")
                continue

    def login_naukri(self):
        self.driver.get("https://www.naukri.com/nlogin/login")
        time.sleep(2)
        email_field = self.driver.find_element(By.ID, "usernameField")
        email_field.send_keys(self.naukri_email)
        password_field = self.driver.find_element(By.ID, "passwordField")
        password_field.send_keys(self.naukri_password)
        # Updated selector for submit button
        submit_button = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))
        )
        submit_button.click()
        time.sleep(5)

    def search_jobs_naukri(self, keywords, location):
        self.driver.get(f"https://www.naukri.com/{keywords}-jobs-in-{location}")
        time.sleep(3)

    def apply_jobs_naukri(self, max_applications=5):
        jobs = self.driver.find_elements(By.CLASS_NAME, "jobTuple")
        applied = 0
        for job in jobs[:max_applications]:
            try:
                apply_button = job.find_element(By.CLASS_NAME, "apply-button")
                apply_button.click()
                time.sleep(2)
                applied += 1
                print(f"Applied to job {applied}")
            except Exception as e:
                print(f"Error applying: {e}")
                continue

    def run(self, platform, keywords, location, max_applications=5):
        if platform == "linkedin":
            self.login_linkedin()
            self.search_jobs_linkedin(keywords, location)
            self.apply_jobs_linkedin(max_applications)
        elif platform == "naukri":
            self.login_naukri()
            self.search_jobs_naukri(keywords, location)
            self.apply_jobs_naukri(max_applications)
        self.driver.quit()

if __name__ == "__main__":
    load_dotenv()
    # Load credentials from .env file
    LINKEDIN_EMAIL = os.getenv('LINKEDIN_EMAIL')
    LINKEDIN_PASSWORD = os.getenv('LINKEDIN_PASSWORD')
    NAUKRI_EMAIL = os.getenv('NAUKRI_EMAIL')
    NAUKRI_PASSWORD = os.getenv('NAUKRI_PASSWORD')
    LINKEDIN_KEYWORDS = os.getenv('LINKEDIN_KEYWORDS')
    LINKEDIN_LOCATION = os.getenv('LINKEDIN_LOCATION')
    NAUKRI_KEYWORDS = os.getenv('NAUKRI_KEYWORDS')
    NAUKRI_LOCATION = os.getenv('NAUKRI_LOCATION')

    # Create separate automators for parallel execution
    linkedin_automator = JobAutomator(LINKEDIN_EMAIL, LINKEDIN_PASSWORD, None, None)
    naukri_automator = JobAutomator(None, None, NAUKRI_EMAIL, NAUKRI_PASSWORD)

    # Function to run LinkedIn automation
    def run_linkedin():
        linkedin_automator.run("linkedin", LINKEDIN_KEYWORDS, LINKEDIN_LOCATION, 3)

    # Function to run Naukri automation
    def run_naukri():
        naukri_automator.run("naukri", NAUKRI_KEYWORDS, NAUKRI_LOCATION, 3)

    # Create threads
    linkedin_thread = threading.Thread(target=run_linkedin)
    naukri_thread = threading.Thread(target=run_naukri)

    # Start threads
    linkedin_thread.start()
    naukri_thread.start()

    # Wait for threads to complete
    linkedin_thread.join()
    naukri_thread.join()

    print("All automations completed.")