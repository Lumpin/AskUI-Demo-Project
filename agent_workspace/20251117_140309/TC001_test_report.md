# Test Case: TC001 - Submit Contact Request via DB Website

## Test Case Description
Submit Contact Request via DB Website

## Pre-conditions
- Browser (Chrome) is available and functional
- Internet connection is available
- DB website is accessible

## Test Steps

### Step 1: Open URL "https://www.bahn.de/bahnbusiness/hilfe/kontakt-firmenkunden/kontaktformular-bahnbusiness"
**Action:** Clicked on Chrome address bar at coordinates (812, 72), selected all text with Cmd+A, typed the URL "https://www.bahn.de/bahnbusiness/hilfe/kontakt-firmenkunden/kontaktformular-bahnbusiness" and pressed Enter to navigate.
**Expected Result:** Contact page loads successfully
**Actual Result:** The contact page loaded successfully. The DB (Deutsche Bahn) website displayed a contact form with the title "Kontaktformular für Anliegen zu Ihrer Geschäftsreise" (Contact form for inquiries about your business trip). The form contains multiple input fields including salutation dropdown, first name, last name, company, customer number, email, phone number, and topic selection dropdown.
**Evidence:** 
- Initial state screenshot: ![Initial State](./1_TC001_images/00_initial_state.png)
- Contact page loaded screenshot: ![Contact Page Loaded](./1_TC001_images/01_bahn_contact_page_loaded.png)
**Status:** ✅ PASS
**Notes:** Page loaded completely with all form elements visible. The form appears to be fully functional with proper German language display.


## Overall Test Result
**Status:** ✅ PASS
**Execution Time:** [13:03:20 UTC] - [13:03:50 UTC]
**Issues Encountered:** None
**Notes:** 
- Test case executed successfully
- Contact form page loaded properly with all expected elements
- Form contains appropriate fields for business customer inquiries:
  - Salutation dropdown (Anrede)
  - First name field (Vorname)
  - Last name field (Nachname) 
  - Company field (Firma)
  - Customer number field (BM15 Kundennummer)
  - Email field (E-Mail)
  - Phone number field (Telefonnummer)
  - Topic selection dropdown (Worum geht es?)
- All text is displayed in German as expected for the German DB website
- Page layout is professional and user-friendly
- No errors or broken elements observed

## Coordinate Cache Report
The following UI element coordinates were cached for future test optimization:
- Chrome address bar: (812, 72) - Successfully cached for both click and type actions

## Technical Details
- Browser: Chrome on macOS
- Screen Resolution: 1280x800
- Page Load Time: Approximately 3 seconds
- Network Status: Successful connection to bahn.de
