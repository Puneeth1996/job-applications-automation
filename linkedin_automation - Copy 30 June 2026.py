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
from openpyxl import Workbook
from datetime import datetime
import random

class LinkedInAutomator:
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
        self.excel_file = f'logs/job_applications_linkedIn_{timestamp}.xlsx'
        self.wb = Workbook()
        self.ws = self.wb.active
        self.ws.append(['Job Title', 'Company Name', 'Job Description', 'Application Type', 'Date Applied'])
        
        # Track session start time
        self.session_start = datetime.now()
        
        print(f"Created new Excel file: {self.excel_file}")

    def login(self):
        self.driver.get("https://www.linkedin.com/login")
        time.sleep(2)
        
        email_field = self.driver.find_element(By.ID, "username")
        email_field.send_keys(self.email)
        
        password_field = self.driver.find_element(By.ID, "password")
        password_field.send_keys(self.password)
        
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        
        print("Please complete any security checks manually (CAPTCHA, 2FA, etc.)")
        input("Press Enter once you're logged in and on the LinkedIn homepage...")
        time.sleep(2)

    def search_jobs(self, keywords, location):
        url = f"https://www.linkedin.com/jobs/search/?f_AL=true&f_E=3%2C4%2C5&f_T=25201%2C9%2C25170%2C3172%2C39&f_WT=2%2C3&keywords={keywords}&sortBy=R"
        self.driver.get(url)
        time.sleep(random.randint(2, 5))

    def apply_jobs_manual_modal(self, max_applications=5, max_pages=3):
        total_applied = 0
        for page in range(max_pages):
            if total_applied >= max_applications:
                break
            jobs = self.driver.find_elements(By.CLASS_NAME, "job-card-container")
            for job in jobs:
                if total_applied >= max_applications:
                    break
                try:
                    # Check if job is already applied
                    if self._is_job_already_applied(job):
                        print("Skipping already applied job")
                        continue
                    
                    job.click()
                    time.sleep(random.randint(3, 6))  # Human-like delay after clicking job
                    easy_apply_button = self.driver.find_element(By.CLASS_NAME, "jobs-apply-button")
                    if "Easy Apply" in easy_apply_button.text:
                        time.sleep(random.randint(1, 3))  # Brief pause before clicking Easy Apply
                        easy_apply_button.click()
                        time.sleep(random.randint(2, 4))  # Wait for modal to load
                        
                        # Check for daily limit message
                        if self._check_daily_limit():
                            print("\nDaily application limit reached. Ending session.")
                            self._log_session_summary(total_applied)
                            return
                        
                        job_title = self._get_job_title()
                        print(f"\nEasy Apply modal opened for: {job_title}")
                        
                        # Auto-click through Next/Review/Submit buttons
                        print("Auto-clicking through modal buttons...")
                        success = self._auto_click_buttons()
                        
                        if success:
                            print("Application may have been submitted automatically.")
                            # Click Done button in confirmation modal
                            self._click_done_button()
                            
                            # Auto-proceed after 5 seconds for successful applications
                            print("Waiting 5 seconds before proceeding to next application...")
                            print("Type 'stop' and press Enter to end session, or just wait...")
                            
                            import msvcrt
                            start_time = time.time()
                            user_input = ""
                            while time.time() - start_time < 5:
                                if msvcrt.kbhit():
                                    char = msvcrt.getch().decode('utf-8')
                                    if char == '\r':  # Enter key
                                        break
                                    user_input += char
                                    print(char, end='', flush=True)
                                time.sleep(0.1)
                            
                            if user_input.lower() == 'stop':
                                print("\nStopping session as requested...")
                                self._log_session_summary(total_applied)
                                return
                            
                            print("\nProceeding to next application...")
                        else:
                            print("Please complete the application manually in the modal.")
                            input_response = input("Press Enter to continue, or type 'stop' to end session: ")
                            if input_response.lower() == 'stop':
                                print("Stopping session as requested...")
                                self._log_session_summary(total_applied)
                                return
                        
                        total_applied += 1
                        self.ws.append([job_title, self._get_company_name(), self._get_job_description(), "Easy Apply", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                        self.wb.save(self.excel_file)
                        print(f"Logged application {total_applied}: {job_title}")
                        
                except Exception as e:
                    print(f"Error: {e}")
                    continue
            self._go_to_next_page()
        
        # Log session summary
        self._log_session_summary(total_applied)

    def _is_job_already_applied(self, job_element):
        """Check if job card contains 'Applied' text indicating already applied."""
        try:
            applied_text = job_element.find_elements(By.XPATH, ".//*[contains(text(), 'Applied')]") 
            return len(applied_text) > 0
        except:
            return False

    def _get_job_title(self):
        try:
            return self.driver.find_element(By.CLASS_NAME, "job-details-jobs-unified-top-card__job-title").text
        except:
            return "N/A"

    def _get_company_name(self):
        try:
            return self.driver.find_element(By.CLASS_NAME, "job-details-jobs-unified-top-card__company-name").text
        except:
            return "N/A"

    def _auto_click_buttons(self):
        """Auto-click Next/Review/Submit buttons with JavaScript."""
        max_steps = 10
        for step in range(max_steps):
            time.sleep(random.randint(2, 4))  # Human-like delay between steps
            
            # Find buttons in modal
            buttons = self.driver.execute_script("""
                const modal = document.querySelector('.artdeco-modal-overlay');
                if (!modal) return [];
                const buttons = modal.querySelectorAll('button');
                return Array.from(buttons).map(btn => ({
                    text: btn.textContent.trim(),
                    enabled: !btn.disabled && btn.offsetParent !== null
                }));
            """)
            
            # Find Next/Review/Continue buttons first
            clicked = False
            for btn_info in buttons:
                if btn_info['enabled'] and any(word in btn_info['text'].lower() for word in ['next', 'review', 'continue']):
                    print(f"Step {step + 1}: Clicking '{btn_info['text']}'")
                    self.driver.execute_script("""
                        const modal = document.querySelector('.artdeco-modal-overlay');
                        const buttons = modal.querySelectorAll('button');
                        for (let btn of buttons) {
                            if (btn.textContent.trim() === arguments[0] && !btn.disabled) {
                                btn.click();
                                break;
                            }
                        }
                    """, btn_info['text'])
                    time.sleep(random.randint(3, 5))  # Human-like delay after clicking
                    clicked = True
                    break
            
            if clicked:
                continue
                
            # Look for Submit buttons if no Next buttons found
            for btn_info in buttons:
                if btn_info['enabled'] and any(word in btn_info['text'].lower() for word in ['submit', 'apply']):
                    print(f"🎯 About to submit - checking for Follow checkbox...")
                    # Uncheck Follow company checkbox before submitting
                    self._uncheck_follow_checkbox()
                    
                    print(f"Step {step + 1}: Clicking '{btn_info['text']}'")
                    self.driver.execute_script("""
                        const modal = document.querySelector('.artdeco-modal-overlay');
                        const buttons = modal.querySelectorAll('button');
                        for (let btn of buttons) {
                            if (btn.textContent.trim() === arguments[0] && !btn.disabled) {
                                btn.click();
                                break;
                            }
                        }
                    """, btn_info['text'])
                    time.sleep(random.randint(4, 6))  # Longer delay after submit
                    return True
            
            print(f"Step {step + 1}: No clickable buttons found")
            return False
        
        return False

    def _uncheck_follow_checkbox(self):
        """Uncheck Follow company checkbox before submission with detailed debugging."""
        try:
            result = self.driver.execute_script("""
                console.log('🔍 CHECKBOX DEBUG - Starting search...');
                const modal = document.querySelector('.artdeco-modal-overlay');
                if (!modal) {
                    console.log('❌ No modal found');
                    return {success: false, reason: 'No modal found'};
                }
                
                console.log('✅ Modal found');
                
                // Debug all checkboxes in modal
                const allCheckboxes = modal.querySelectorAll('input[type="checkbox"]');
                console.log(`📋 Found ${allCheckboxes.length} checkboxes in modal:`);
                
                allCheckboxes.forEach((cb, i) => {
                    const parent = cb.parentElement;
                    const label = cb.closest('label') || parent.querySelector('label');
                    console.log(`  Checkbox ${i}:`, {
                        checked: cb.checked,
                        parentText: parent.textContent.trim(),
                        labelText: label ? label.textContent.trim() : 'No label',
                        selector: cb.outerHTML.substring(0, 100)
                    });
                });
                
                // Debug all labels
                const allLabels = modal.querySelectorAll('label');
                console.log(`🏷️ Found ${allLabels.length} labels in modal:`);
                
                allLabels.forEach((label, i) => {
                    const checkbox = label.querySelector('input[type="checkbox"]');
                    console.log(`  Label ${i}:`, {
                        text: label.textContent.trim(),
                        hasCheckbox: !!checkbox,
                        checkboxChecked: checkbox ? checkbox.checked : 'N/A'
                    });
                });
                
                // Try to find and uncheck Follow checkbox
                let unchecked = false;
                
                // Method 1: Look for checkboxes with Follow in parent text
                for (let cb of allCheckboxes) {
                    const parentText = cb.parentElement.textContent;
                    if (parentText.includes('Follow') && parentText.includes('to stay up to date')) {
                        console.log('🎯 Found Follow checkbox via parent text:', parentText.trim());
                        if (cb.checked) {
                            cb.click();
                            console.log('✅ Unchecked Follow checkbox');
                            unchecked = true;
                            break;
                        } else {
                            console.log('ℹ️ Follow checkbox already unchecked');
                        }
                    }
                }
                
                // Method 2: Look in labels if Method 1 failed
                if (!unchecked) {
                    for (let label of allLabels) {
                        if (label.textContent.includes('Follow') && label.textContent.includes('to stay up to date')) {
                            const checkbox = label.querySelector('input[type="checkbox"]');
                            if (checkbox && checkbox.checked) {
                                console.log('🎯 Found Follow checkbox via label:', label.textContent.trim());
                                checkbox.click();
                                console.log('✅ Unchecked Follow checkbox');
                                unchecked = true;
                                break;
                            }
                        }
                    }
                }
                
                return {success: unchecked, reason: unchecked ? 'Unchecked' : 'No Follow checkbox found or already unchecked'};
            """)
            
            print(f"🔍 Checkbox debug result: {result['reason']}")
            if result['success']:
                print("✅ Successfully unchecked Follow company checkbox")
            else:
                print("ℹ️ No Follow checkbox to uncheck")
                
        except Exception as e:
            print(f"❌ Could not uncheck Follow checkbox: {e}")

    def _click_done_button(self):
        """Click Done or Dismiss button in confirmation modal after submission."""
        print("Waiting for Done button...")
        for attempt in range(10):  # Wait up to 20 seconds
            time.sleep(random.randint(2, 3))  # Human-like delay between attempts
            try:
                # Try Done button first
                done_clicked = self.driver.execute_script("""
                    const buttons = document.querySelectorAll('button');
                    for (let btn of buttons) {
                        if (btn.textContent.trim().toLowerCase() === 'done' && !btn.disabled) {
                            btn.click();
                            return true;
                        }
                    }
                    return false;
                """)
                if done_clicked:
                    print("Clicked Done button")
                    time.sleep(random.randint(2, 4))
                    return True
                
                # Try Dismiss button (the X button)
                dismiss_clicked = self.driver.execute_script("""
                    const dismissBtn = document.querySelector('button[aria-label="Dismiss"], .artdeco-modal__dismiss');
                    if (dismissBtn && dismissBtn.offsetParent !== null) {
                        dismissBtn.click();
                        return true;
                    }
                    return false;
                """)
                if dismiss_clicked:
                    print("Clicked Dismiss button")
                    time.sleep(random.randint(2, 4))
                    return True
                    
            except:
                continue
        
        # Manual fallback
        print("Done/Dismiss button not found. Please close the modal manually.")
        input("Press Enter after closing the modal...")
        return True

    def _get_job_description(self):
        selectors = [
            "jobs-description-content__text",
            "jobs-box__html-content"
        ]
        for selector in selectors:
            try:
                return self.driver.find_element(By.CLASS_NAME, selector).text
            except:
                continue
        return "N/A"

    def _log_session_summary(self, total_applications):
        """Log session summary at the bottom of the main sheet."""
        session_end = datetime.now()
        duration = session_end - self.session_start
        duration_minutes = round(duration.total_seconds() / 60, 2)
        
        # Add 6 empty rows and session summary at bottom
        for _ in range(6):
            self.ws.append([])
        self.ws.append(['SESSION SUMMARY', '', '', '', ''])
        self.ws.append(['Session Start', 'Session End', 'Total Applications', 'Duration (minutes)', ''])
        self.ws.append([
            self.session_start.strftime("%Y-%m-%d %H:%M:%S"),
            session_end.strftime("%Y-%m-%d %H:%M:%S"),
            total_applications,
            duration_minutes,
            ''
        ])
        self.wb.save(self.excel_file)
        
        print(f"\nSession Summary:")
        print(f"Start: {self.session_start.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"End: {session_end.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Applications: {total_applications}")
        print(f"Duration: {duration_minutes} minutes")

    def _check_daily_limit(self):
        """Check if daily application limit message is displayed."""
        try:
            limit_messages = [
                "We limit daily submissions",
                "Save this job and apply tomorrow",
                "daily application limit",
                "prevent bots"
            ]
            page_text = self.driver.page_source.lower()
            for message in limit_messages:
                if message.lower() in page_text:
                    return True
            return False
        except:
            return False

    def _go_to_next_page(self):
        try:
            next_button = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(@aria-label, 'next') or contains(@class, 'next')]"))
            )
            next_button.click()
            time.sleep(random.randint(3, 6))
        except:
            print("No more pages or next button not found.")

    def run(self, keywords, location, max_applications=5, max_pages=3):
        self.login()
        self.search_jobs(keywords, location)
        self.apply_jobs_manual_modal(max_applications, max_pages)
        self.driver.quit()

if __name__ == "__main__":
    load_dotenv()
    EMAIL = os.getenv('LINKEDIN_EMAIL')
    PASSWORD = os.getenv('LINKEDIN_PASSWORD')
    KEYWORDS = os.getenv('LINKEDIN_KEYWORDS')
    LOCATION = os.getenv('LINKEDIN_LOCATION')

    automator = LinkedInAutomator(EMAIL, PASSWORD)
    automator.run("reactjs", LOCATION, 100, 10)  # Increased limits