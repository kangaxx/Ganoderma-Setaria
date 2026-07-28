#!/usr/bin/env python3
"""
Example: Basic web automation
Demonstrates basic web page navigation and interaction.
"""

from ganoderma.browser.web_browser import WebBrowser
from ganoderma.automation.controller import AutomationController
from ganoderma.automation.page_operator import PageOperator


def main():
    print("Ganoderma-Setaria Example: Basic Web Automation")
    print("=" * 50)
    
    # Initialize browser
    print("\n1. Initializing web browser...")
    browser = WebBrowser(headless=False)
    
    # Initialize automation controller
    print("2. Initializing automation controller...")
    automation = AutomationController()
    
    # Create page operator
    print("3. Creating page operator...")
    operator = PageOperator(browser, automation)
    
    try:
        # Navigate to example website
        print("\n4. Navigating to example.com...")
        browser.navigate("https://www.example.com")
        
        # Take screenshot
        print("5. Taking screenshot...")
        browser.take_screenshot("screenshots/example.png")
        print("   Screenshot saved to: screenshots/example.png")
        
        # Get page info
        print("\n6. Getting page information...")
        print(f"   Current URL: {browser.get_current_url()}")
        print(f"   Page title: {browser.driver.title}")
        
        # Wait a bit
        import time
        time.sleep(2)
        
        print("\n✓ Example completed successfully!")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
    
    finally:
        # Cleanup
        print("\n7. Closing browser...")
        browser.close()
        print("\nDone!")


if __name__ == '__main__':
    main()
