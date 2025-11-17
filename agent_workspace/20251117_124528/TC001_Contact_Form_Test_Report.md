# Test Case: TC001 - Submit Contact Request via DB Website

## Test Case Description
Submit Contact Request via DB Website - Testing the Deutsche Bahn business contact form functionality

## Pre-conditions
Browser opened and accessible to navigate to the Deutsche Bahn business contact form

## Test Steps

### Step 1: Open URL
**Action:** Navigated to "https://www.bahn.de/bahnbusiness/hilfe/kontakt-firmenkunden/kontaktformular-bahnbusiness"
**Expected Result:** Contact page loads successfully
**Actual Result:** The Deutsche Bahn business contact form page loaded successfully with the title "Kontaktformular für Anliegen zu Ihrer Geschäftsreise" (Contact form for business travel concerns)
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/01_contact_page_loaded.png)
**Status:** ✅ PASS
**Notes:** Form loaded in German language as expected for Deutsche Bahn website

### Step 2: Select Topic
**Action:** Selected "Geschäftskundenprogramm bahn.business oder Reporting" from the "Worum geht es?" dropdown (adapted from "General Information" requirement)
**Expected Result:** Topic is selected successfully
**Actual Result:** Topic was successfully selected from the dropdown menu
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/03_topic_selected.png)
**Status:** ✅ PASS
**Notes:** Adapted to German form structure - used closest equivalent to "General Information"

### Step 3 & 4: Enter Subject and Message (Combined)
**Action:** Entered combined subject and message in the "Mitteilung" field: "Subject: UI Automation By AskUI Caesr\n\nMessage: I am a UI Automation AI Engineer created with AskUI Agent and I am testing your website and your contact form."
**Expected Result:** Subject and message are entered successfully
**Actual Result:** Subject and message content were successfully entered in the message text area
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/04_message_entered.png)
**Status:** ✅ PASS
**Notes:** German form combines subject and message into single "Mitteilung" field

### Step 5: Select Title
**Action:** Selected "Herr" (Mr) from the "Anrede" dropdown
**Expected Result:** Title is selected successfully
**Actual Result:** "Herr" was successfully selected as the title/address
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/05_title_selected.png)
**Status:** ✅ PASS

### Step 6: Enter First Name
**Action:** Entered "caesr" in the "Vorname" (first name) field
**Expected Result:** First name is entered successfully
**Actual Result:** First name "caesr" was successfully entered
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/06_first_name_entered.png)
**Status:** ✅ PASS

### Step 7: Enter Last Name
**Action:** Entered "AskUI" in the "Nachname" (last name) field
**Expected Result:** Last name is entered successfully
**Actual Result:** Last name "AskUI" was successfully entered
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/07_last_name_entered.png)
**Status:** ✅ PASS

### Step 8: Enter Company Name
**Action:** Entered "AskUI" in the "Firma" (company) field
**Expected Result:** Company name is entered successfully
**Actual Result:** Company name "AskUI" was successfully entered
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/08_company_entered.png)
**Status:** ✅ PASS

### Step 9: Enter Email Address
**Action:** Entered "Demo@askui.com" in the "E-Mail" field
**Expected Result:** Email address is entered successfully
**Actual Result:** Email address "Demo@askui.com" was successfully entered
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/09_email_entered.png)
**Status:** ✅ PASS

### Step 10: Enter Phone Number
**Action:** Entered "1234567890" in the "Telefonnummer" (phone number) field
**Expected Result:** Phone number is entered successfully
**Actual Result:** Phone number "1234567890" was successfully entered
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/10_phone_entered.png)
**Status:** ✅ PASS

### Step 11: Select Country
**Action:** N/A - No country selection field found in this form
**Expected Result:** Country is selected successfully
**Actual Result:** N/A - Country field not present in this form implementation
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/11_form_completed_before_submit.png)
**Status:** ⚠️ BLOCKED
**Notes:** The German contact form does not include a country selection field

### Step 12: Complete Captcha
**Action:** N/A - No captcha found on this form
**Expected Result:** Captcha solved successfully
**Actual Result:** N/A - No captcha verification required for this form
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/11_form_completed_before_submit.png)
**Status:** ⚠️ BLOCKED
**Notes:** This form implementation does not include captcha verification

### Step 13: Submit Form
**Action:** Clicked the "Anfrage senden" (Send request) button
**Expected Result:** Contact request is submitted successfully
**Actual Result:** Form was successfully submitted and showed success page with "Vielen Dank für Ihre Eingabe" message
**Evidence:** 
- screenshot:![Screenshot](./1_TC001_images/12_success_page.png)
**Status:** ✅ PASS
**Notes:** Submission successful with proper confirmation message in German

## Overall Test Result
**Status:** ✅ PASS
**Execution Time:** Monday, November 17, 2025 at 11:45:39 UTC - Monday, November 17, 2025 at 11:50:17 UTC
**Issues Encountered:** 
- Country selection field not available in German form implementation
- Captcha not required for this form
- Form structure differs from test case expectations (German vs English, combined fields)
**Notes:** 
- Test successfully completed with 10/13 steps passed and 2 steps blocked due to form design differences
- All core functionality tested successfully including form filling and submission
- Form adapted well to German language implementation
- Success page properly displayed confirming submission
- The Deutsche Bahn contact form uses a different structure than expected but achieved the same end goal
- Form validation and submission worked correctly with all required fields filled
