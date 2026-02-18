#!/usr/bin/env python3
"""
Example: Form filling automation
Demonstrates automatic form filling and submission.
"""

from ganoderma.browser.web_browser import WebBrowser
from ganoderma.automation.page_operator import PageOperator
from selenium.webdriver.common.by import By


def main():
    print("Ganoderma-Setaria Example: Form Filling")
    print("=" * 50)
    
    # Initialize browser
    browser = WebBrowser(headless=False)
    operator = PageOperator(browser)
    
    try:
        # Navigate to a form page (example)
        print("\n1. Navigating to form page...")
        browser.navigate("https://httpbin.org/forms/post")
        
        import time
        time.sleep(2)
        
        # Fill form
        print("2. Filling form...")
        form_data = {
            'input[name="custname"]': 'John Doe',
            'input[name="custtel"]': '1234567890',
            'input[name="custemail"]': 'john@example.com',
            'textarea[name="comments"]': 'This is an automated test.'
        }
        
        operator.fill_form(form_data, submit=False)
        
        # Take screenshot
        print("3. Taking screenshot...")
        browser.take_screenshot("screenshots/filled_form.png")
        print("   Screenshot saved to: screenshots/filled_form.png")
        
        time.sleep(2)
        
        print("\n✓ Form filling example completed!")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        browser.close()
        print("\nDone!")


if __name__ == '__main__':
    main()
