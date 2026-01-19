# Job Application Automation

This project contains separate Python scripts to automate job applications on Naukri and LinkedIn using Selenium.

## Warning

Automating job applications may violate the terms of service of Naukri and LinkedIn. Use this script responsibly and at your own risk. Ensure compliance with their policies.

## Setup

1. Install Python 3.x.
2. Install dependencies: `pip install -r requirements.txt`
3. Update credentials and job search parameters in `.env` file (do not commit this file to version control).

## Usage

Run the scripts separately or in parallel:

- For LinkedIn: `python linkedin_automation.py`
- For Naukri: `python naukri_automation.py`

To run both in parallel (e.g., in separate terminals or using a batch script):

- Open two terminals and run each script simultaneously.

## Notes

- This is a basic implementation; website changes may break it.
- For LinkedIn Easy Apply, the script attempts auto-submission for all jobs. If a form requires manual input, it skips and continues to the next job.
- Credentials and parameters are loaded from `.env` for security.
- The LinkedIn script searches only for Easy Apply jobs (f_AL=true) to maximize automation efficiency.
- The Naukri script tracks applied jobs in `naukri_applications.xlsx` with similar details.
- The LinkedIn script includes random delays to avoid detection and blocking. Application logic is now active for modal automation.
