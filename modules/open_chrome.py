'''
Author:     Sarthak Dubey
LinkedIn:   https://www.linkedin.com/in/sarthak-dubey13/
Copyright (C) 2025 Sarthak Dubey
License:    GNU Affero General Public License
            https://www.gnu.org/licenses/agpl-3.0.en.html
GitHub:     https://github.com/sarthakdubeyy12/Auto_Pilot
version:    24.12.29.12.30
'''

import os
from modules.helpers import make_directories
from config.settings import run_in_background, stealth_mode, disable_extensions, safe_mode, file_name, failed_file_name, logs_folder_path, generated_resume_path
from config.questions import default_resume_path

if stealth_mode:
    import undetected_chromedriver as uc
else:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager

from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from modules.helpers import find_default_profile_directory, critical_error_log, print_lg

try:
    make_directories([
        file_name,
        failed_file_name,
        logs_folder_path + "/screenshots",
        default_resume_path,
        generated_resume_path + "/temp"
    ])

    # Configure Chrome Options
    options = uc.ChromeOptions() if stealth_mode else Options()
    if run_in_background:
        options.add_argument("--headless")  # comment this if you want visible window
    if disable_extensions:
        options.add_argument("--disable-extensions")

    # Always open visible unless user explicitly sets background
    if not run_in_background:
        options.add_argument("--start-maximized")

    print_lg("IF YOU HAVE MORE THAN 10 TABS OPENED, PLEASE CLOSE OR BOOKMARK THEM! Or it's highly likely that application will just open browser and not do anything!")
    if safe_mode:
        print_lg("SAFE MODE: Will login with a guest profile, browsing history will not be saved in the browser!")
    else:
        profile_dir = find_default_profile_directory()
        if profile_dir:
            options.add_argument(f"--user-data-dir={profile_dir}")
        else:
            print_lg("Default profile directory not found. Logging in with a guest profile, Web history will not be saved!")

    # Initialize Chrome
    if stealth_mode:
        print_lg("Downloading Chrome Driver... This may take some time. Undetected mode requires download every run!")
        driver = uc.Chrome(options=options)
    else:
        print_lg("Launching Chrome with local chromedriver...")
        # Use local chromedriver instead of webdriver-manager
        chromedriver_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'chromedriver')
        if os.path.exists(chromedriver_path):
            driver = webdriver.Chrome(service=Service(chromedriver_path), options=options)
        else:
            print_lg("Local chromedriver not found, falling back to webdriver-manager...")
            driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    driver.maximize_window()
    wait = WebDriverWait(driver, 5)
    actions = ActionChains(driver)

except Exception as e:
    msg = (
        "Seems like either... \n\n"
        "1. Chrome is already running. \nA. Close all Chrome windows and try again. \n\n"
        "2. Google Chrome or Chromedriver is outdated. \nA. Update browser and Chromedriver.\n\n"
        "3. If error occurred when using 'stealth_mode', try reinstalling undetected-chromedriver. \n\n"
        "If issue persists, try Safe Mode (set safe_mode = True in config.py)\n\n"
        "For help: https://github.com/sarthakdubeyy12/Auto_Pilot"
    )

    if isinstance(e, TimeoutError):
        msg = "Couldn't download Chrome-driver. Set stealth_mode = False in config!"

    print_lg(msg)
    critical_error_log("In Opening Chrome", e)

    # Handle pymsgbox alert safely (macOS may lack tkinter)
    try:
        from pymsgbox import alert
        alert(msg, "Error in opening chrome")
    except Exception:
        print("⚠️ Error popup could not be shown (missing tkinter).")

    try:
        driver.quit()
    except NameError:
        exit()