"""
LinkedIn Job Application Automation Script

This script uses Selenium to automate job applications on LinkedIn.
WARNING: Automating job applications may violate the terms of service of LinkedIn.
Use at your own risk. Ensure you comply with their policies.

Requirements:
- Python 3.x
- Selenium
- WebDriver Manager
- python-dotenv

Install dependencies: pip install -r requirements.txt

Usage:
1. Update credentials and search parameters in .env file.
2. Run the script: python linkedin_automation.py

Note: This is a basic script and may need adjustments based on website changes.
"""

# Import necessary libraries
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.keys import Keys
import time
import os
from dotenv import load_dotenv
from openpyxl import Workbook, load_workbook
from datetime import datetime
import random

class LinkedInAutomator:
    """
    Class to automate LinkedIn job applications.
    Handles login, job search, application submission, and Excel logging.
    """

    def __init__(self, email, password):
        """
        Initialize the LinkedIn Automator.

        Args:
            email (str): LinkedIn login email.
            password (str): LinkedIn login password.
        """
        self.email = email
        self.password = password
        # Set up Chrome WebDriver with maximized window
        self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
        self.driver.maximize_window()
        # Initialize Excel workbook for logging applications
        self.excel_file = 'job_applications.xlsx'
        try:
            self.wb = load_workbook(self.excel_file)
            self.ws = self.wb.active
        except FileNotFoundError:
            self.wb = Workbook()
            self.ws = self.wb.active
            self.ws.append(['Job Title', 'Company Name', 'Job Description', 'Application Type', 'Date Applied'])

    def login(self):
        """Log in to LinkedIn with provided credentials."""
        self.driver.get("https://www.linkedin.com/login")
        time.sleep(2)
        # Enter email
        email_field = self.driver.find_element(By.ID, "username")
        email_field.send_keys(self.email)
        # Enter password
        password_field = self.driver.find_element(By.ID, "password")
        password_field.send_keys(self.password)
        # Click login button
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        # Random delay to mimic human behavior
        time.sleep(random.randint(3, 7))

    def search_jobs(self, keywords, location):
        """
        Search for jobs on LinkedIn with Easy Apply filter.

        Args:
            keywords (str): Job search keywords.
            location (str): Job location.
        """
        url = f"https://www.linkedin.com/jobs/search/?keywords={keywords}&location={location}&f_AL=true"
        self.driver.get(url)
        # Random delay after search
        time.sleep(random.randint(2, 5))

    def apply_jobs(self, max_applications=5, max_pages=3):
        """
        Apply to jobs across multiple pages.

        Args:
            max_applications (int): Maximum number of applications.
            max_pages (int): Maximum number of pages to search.
        """
        total_applied = 0
        # Loop through pages
        for page in range(max_pages):
            if total_applied >= max_applications:
                break
            # Find all job cards on the page
            jobs = self.driver.find_elements(By.CLASS_NAME, "job-card-container")
            # Loop through jobs on the page
            for job in jobs:
                if total_applied >= max_applications:
                    break
                try:
                    # Click on job card
                    job.click()
                    time.sleep(random.randint(1, 3))
                    # Check for Easy Apply button
                    easy_apply_button = self.driver.find_element(By.CLASS_NAME, "jobs-apply-button")
                    if "Easy Apply" in easy_apply_button.text:
                        # Click Easy Apply
                        easy_apply_button.click()
                        time.sleep(random.randint(1, 3))

                        # Scrape job details
                        job_title = self._get_job_title()
                        company_name = self._get_company_name()
                        job_description = self._get_job_description()

                        application_type = "Easy Apply"
                        date_applied = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                        # Check if application modal is open
                        modal_present = len(self.driver.find_elements(By.CLASS_NAME, "artdeco-modal-overlay")) > 0

                        if modal_present:
                            print(f"Modal opened for job: {job_title}")
                            # Scan for any new fields that couldn't be filled
                            self.scan_new_fields()
                            # Check if all required fields are filled
                            if self._all_required_fields_filled():
                                # Attempt auto-submission
                                success = self._try_auto_submit()
                                if success:
                                    total_applied += 1
                                    print(f"Applied to job {total_applied}: {job_title} (auto-submitted)")
                                    # Log to Excel
                                    self.ws.append([job_title, company_name, job_description, application_type, date_applied])
                                    self.wb.save(self.excel_file)
                                else:
                                    print(f"Skipping job '{job_title}' - submission failed.")
                            else:
                                print(f"Skipping job '{job_title}' - required fields not filled.")
                        else:
                            # No modal, assume successful auto-application
                            total_applied += 1
                            print(f"Applied to job {total_applied}: {job_title} (auto-submitted)")
                            # Log to Excel
                            self.ws.append([job_title, company_name, job_description, application_type, date_applied])
                            self.wb.save(self.excel_file)

                        # Ensure modal is closed before proceeding to next job
                        self._close_modal()
                    else:
                        print("Not easy apply")
                except Exception as e:
                    print(f"Error applying: {e}")
                    continue

            # Attempt to go to next page
            self._go_to_next_page()

    def _get_job_title(self):
        """Scrape job title from the page."""
        try:
            return self.driver.find_element(By.CLASS_NAME, "job-details-jobs-unified-top-card__job-title").text
        except:
            return "N/A"

    def _get_company_name(self):
        """Scrape company name from the page."""
        try:
            return self.driver.find_element(By.CLASS_NAME, "job-details-jobs-unified-top-card__company-name").text
        except:
            return "N/A"

    def _get_job_description(self):
        """Scrape job description from the page."""
        selectors = [
            "jobs-description-content__text",
            "jobs-box__html-content",
            "//div[contains(@class, 'jobs-description')]",
            "//h2[contains(text(), 'About') or contains(text(), 'Description')]/following-sibling::*"
        ]
        for selector in selectors:
            try:
                if selector.startswith("//"):
                    return self.driver.find_element(By.XPATH, selector).text
                else:
                    return self.driver.find_element(By.CLASS_NAME, selector).text
            except:
                continue
        return "N/A"

    def _try_auto_submit(self):
        """Attempt to submit the application form, handling multi-step forms."""
        try:
            max_steps = 10  # Prevent infinite loops, allow more steps
            for step in range(max_steps):
                print(f"Step {step + 1}: Checking required fields...")
                # Debug: print available buttons
                all_buttons = self.driver.find_elements(By.XPATH, "//button")
                button_texts = [b.text.strip() for b in all_buttons if b.text.strip()]
                print(f"Available buttons: {button_texts}")
                # Also check for other clickable elements
                all_clickables = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Next') or contains(text(), 'Continue') or contains(text(), 'Review') or contains(text(), 'Proceed') or contains(text(), 'Go to') or contains(text(), 'Step')]")
                clickable_texts = [c.text.strip() for c in all_clickables if c.text.strip()]
                print(f"Available clickable elements: {clickable_texts}")
                # Check if all required fields are filled at this step
                if not self._all_required_fields_filled():
                    print("Required fields not filled. Please fill them manually.")
                    input("Press Enter once you've filled the required fields to continue...")
                print(f"Step {step + 1}: Proceeding...")
                # Check for Next/Continue button
                next_buttons = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Next') or contains(text(), 'Continue') or contains(text(), 'Review') or contains(text(), 'Proceed') or contains(text(), 'Go to') or contains(text(), 'Step')]")
                if next_buttons:
                    print(f"Step {step + 1}: Clicking Next/Continue...")
                    next_buttons[0].click()
                    time.sleep(2)
                    continue
                # No Next button, look for Submit
                print(f"Step {step + 1}: No Next button, looking for Submit...")
                # Try multiple ways to find submit button
                submit_buttons = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Submit') or contains(text(), 'Apply') or contains(@class, 'artdeco-button--primary')]")
                if submit_buttons:
                    print(f"Step {step + 1}: Clicking Submit...")
                    submit_buttons[0].click()
                    time.sleep(2)
                    # Check if modal is still open
                    if len(self.driver.find_elements(By.CLASS_NAME, "artdeco-modal-overlay")) > 0:
                        print("Modal still open after submit, submission failed. Please resolve manually.")
                        input("Press Enter once you've cleared the modal to continue...")
                        return False  # Submission failed
                    print("Submission successful.")
                    return True  # Success
                else:
                    print("No submit button found, cannot proceed.")
                    return False
            return False  # Too many steps
        except Exception as e:
            print(f"Error during submission: {e}")
            return False

    def _close_modal(self):
        """Attempt to close the application modal."""
        try:
            # Try dismiss button first
            dismiss_button = self.driver.find_element(By.CLASS_NAME, "artdeco-modal__dismiss")
            dismiss_button.click()
            time.sleep(2)
            # Check if a discard confirmation modal appears
            discard_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Discard') or contains(text(), 'Cancel') or contains(text(), 'Close')]")
            if discard_buttons:
                discard_buttons[0].click()
                time.sleep(2)
        except:
            try:
                # Fallback: send ESC key
                self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                time.sleep(2)
            except:
                pass

    def _go_to_next_page(self):
        """Navigate to the next page of job results."""
        try:
            next_button = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(@aria-label, 'next') or contains(@class, 'next')]"))
            )
            next_button.click()
            time.sleep(random.randint(3, 6))
        except:
            print("No more pages or next button not found.")

    def test_modal(self):
        """
        Test mode: Assumes the user has manually navigated to a job page and opened the Easy Apply modal.
        Tests if the modal can proceed (fields pre-filled from LinkedIn profile) and submit.
        """
        print("Test mode: Waiting for modal to open. Please manually navigate to a LinkedIn job and click 'Easy Apply'.")
        input("Press Enter once the modal is open to start testing...")

        # Check if modal is open
        modal_present = len(self.driver.find_elements(By.CLASS_NAME, "artdeco-modal-overlay")) > 0
        if not modal_present:
            print("No modal detected. Please open the Easy Apply modal and try again.")
            return

        print("Modal detected. Checking if Next/Submit can be clicked...")

        # Scrape job details (may not work if not on job page, but try)
        job_title = self._get_job_title()
        company_name = self._get_company_name()
        job_description = self._get_job_description()

        # Scan for any fields (to see what's there, even if pre-filled)
        self.scan_new_fields()
        # Check if all required fields are filled (should be from profile)
        if self._all_required_fields_filled():
            print("All required fields appear to be filled. Attempting submission...")
            success = self._try_auto_submit()
            if success:
                print(f"Test successful: Application submitted for '{job_title}'")
            else:
                print("Test failed: Submission unsuccessful.")
        else:
            print("Test failed: Some required fields are not filled.")

        # Close modal
        self._close_modal()
        print("Test completed. Modal closed.")

    def run(self, keywords, location, max_applications=5, max_pages=3, test_mode=False):
        """
        Run the full automation process or test mode.

        Args:
            keywords (str): Job search keywords.
            location (str): Job location.
            max_applications (int): Max applications.
            max_pages (int): Max pages.
            test_mode (bool): If True, run in test mode for modal testing.
        """
        if test_mode:
            self.test_modal()
        else:
            self.login()
            self.search_jobs(keywords, location)
            self.apply_jobs(max_applications, max_pages)
        self.driver.quit()

    def _fill_modal_fields(self):
        """Fill input fields in the modal with values from environment variables."""
        try:
            modal = self.driver.find_element(By.CLASS_NAME, "artdeco-modal-overlay")
            inputs = modal.find_elements(By.TAG_NAME, "input")
            for inp in inputs:
                field_name = inp.get_attribute("name") or inp.get_attribute("id") or inp.get_attribute("placeholder")
                if field_name and field_name in os.environ:
                    value = os.environ[field_name]
                    if not inp.get_attribute("value"):  # Only fill if empty
                        inp.clear()
                        inp.send_keys(value)
                        time.sleep(0.5)  # Small delay between fills
        except Exception as e:
            print(f"Error filling modal fields: {e}")

    def _all_required_fields_filled(self):
        """Check if all required input fields in the modal are filled."""
        try:
            modal = self.driver.find_element(By.CLASS_NAME, "artdeco-modal-overlay")
            inputs = modal.find_elements(By.TAG_NAME, "input")
            for inp in inputs:
                # Check if field is required
                required = inp.get_attribute("required") or inp.get_attribute("aria-required") == "true"
                if required and not inp.get_attribute("value"):
                    return False
            return True
        except Exception as e:
            print(f"Error checking required fields: {e}")
            return False

    def scan_new_fields(self):
        """Scan for new input fields in the modal and print them."""
        try:
            modal = self.driver.find_element(By.CLASS_NAME, "artdeco-modal-overlay")
            inputs = modal.find_elements(By.TAG_NAME, "input")
            new_fields = []
            for inp in inputs:
                field_name = inp.get_attribute("name") or inp.get_attribute("id") or inp.get_attribute("placeholder")
                if field_name and field_name not in os.environ and not field_name.startswith("jobs") and not field_name.startswith("ember"):
                    new_fields.append(field_name)
            if new_fields:
                print(f"New fields detected in modal: {', '.join(new_fields)}. Consider adding them to .env with appropriate values.")
        except:
            print("Error scanning fields.")

if __name__ == "__main__":
    # Load environment variables
    load_dotenv()
    EMAIL = os.getenv('LINKEDIN_EMAIL')
    PASSWORD = os.getenv('LINKEDIN_PASSWORD')
    KEYWORDS = os.getenv('LINKEDIN_KEYWORDS')
    LOCATION = os.getenv('LINKEDIN_LOCATION')

    # Check for test mode
    import sys
    test_mode = len(sys.argv) > 1 and sys.argv[1] == 'test'

    # Create automator
    automator = LinkedInAutomator(EMAIL, PASSWORD)
    if test_mode:
        automator.run(None, None, test_mode=True)
    else:
        automator.run(KEYWORDS, LOCATION, 3, 2)  # 3 applications, 2 pages