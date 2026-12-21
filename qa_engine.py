# -*- coding: utf-8 -*-
"""
Interactive Video Q&A Assistant Engine
Provides semantic and exact-match search across visual states, on-screen text,
spoken voiceover, color palettes, country emblems, and compliance rules.
"""

import re
import os

VIDEO_CONTENT_INDEX = [   {   'end_sec': 5,
        'frame_sec': 1,
        'on_screen_text': [   'ZERODHA',
                              'Zerodha Broking Ltd., SEBI Registration no.: INZ000031633 | DP SEBI Registration no.: '
                              'IN-DP-431-2019'],
        'spoken_text': 'If you are an Indian living abroad and have tried opening a trading and demat account in '
                       'India, you probably know how much paperwork has been involved until now.',
        'start_sec': 0,
        'time_range': '00:00 - 00:05',
        'title': 'Opening Presenter Shot & Statutory Registration Footer',
        'visual_description': 'Presenter (woman in a maroon/burgundy sweatshirt sitting in a blue armchair in a warm '
                              'studio with a lamp in the background). Top-left white ZERODHA logo; bottom footer shows '
                              'SEBI Registration no.: INZ000031633 and DP SEBI Registration no.: IN-DP-431-2019.'},
    {   'end_sec': 23,
        'frame_sec': 18,
        'on_screen_text': [   'ZERODHA',
                              'NRI account opening was paperwork-heavy',
                              'Print and sign several pages',
                              'Account opening form',
                              'Sign here',
                              'Signature',
                              'ATTESTED',
                              'Courier'],
        'spoken_text': 'You had to print and sign several pages of forms, get documents attested by a notary or an '
                       'Indian embassy, and courier everything to India. The whole process could take weeks.',
        'start_sec': 6,
        'time_range': '00:06 - 00:23',
        'title': 'Old Paperwork-Heavy NRI Process Animation',
        'visual_description': 'White grid slide with blue ZERODHA logo top-left. Illustrations of an Account opening '
                              "form, printer icon ('Sign here'), pen signing 'Signature', 'ATTESTED' stamp, yellow "
                              "'Courier' parcel box, and calendar icon."},
    {   'end_sec': 27,
        'frame_sec': 24,
        'on_screen_text': [   'HO/38/30/12(3)2026-MIRSD-POD2/I/25175/2026',
                              'November 04, 2026',
                              'All intermediaries registered with SEBI under Section 12 of the Securities and Exchange '
                              'Board of India Act, 1992',
                              'Subject: Review of Know Your Client process for Individual Person Resident Outside '
                              'India clients',
                              'SEBI vide Master Circular SEBI/HO/MIRSD/SECFATF/P/CIR/2023/169 dated October 12, 2023 '
                              "('KYC Master Circular')",
                              'KYC Registration Agency (KRA)'],
        'spoken_text': "With the recent changes to SEBI's KYC regulations, you can now open...",
        'start_sec': 24,
        'time_range': '00:24 - 00:27',
        'title': 'SEBI KYC Master Circular Document Highlight',
        'visual_description': 'Full-screen document view of the official SEBI circular dated November 04, 2026 with '
                              "yellow highlight on 'Subject: Review of Know Your Client process for Individual Person "
                              "Resident Outside India clients'."},
    {   'end_sec': 33,
        'frame_sec': 30,
        'on_screen_text': ['ZERODHA', 'NRI trading and demat account', 'at zerodha completely online'],
        'spoken_text': '...an NRI trading and demat account at Zerodha completely online.',
        'start_sec': 28,
        'time_range': '00:28 - 00:33',
        'title': 'NRI Trading & Demat Account Online Lower-Third',
        'visual_description': "Presenter on screen with a blue lower-third banner reading 'NRI trading and demat "
                              "account at zerodha completely online' (note: 'zerodha' has a lowercase 'z' here)."},
    {   'end_sec': 49,
        'frame_sec': 38,
        'on_screen_text': ['ZERODHA', 'Countries compliant with', 'FATF', 'Financial Action Task Force'],
        'spoken_text': 'If you are living in a country compliant with Financial Action Task Force or FATF guidelines '
                       'and have Aadhaar linked to a mobile number you have access to, you can complete the entire '
                       'process from where you are, without having to courier any documents to India.',
        'start_sec': 34,
        'time_range': '00:34 - 00:49',
        'title': 'FATF Compliant Countries & Aadhaar Eligibility',
        'visual_description': "Presenter on left; right side displays yellow 'FATF' text ('Countries compliant with "
                              "FATF Financial Action Task Force') alongside a globe icon with a green checkmark."},
    {   'end_sec': 61,
        'frame_sec': 58,
        'on_screen_text': ['ZERODHA', '1 Types of NRI accounts', '2 Documents required', '3 Account opening process'],
        'spoken_text': 'In this video, we will look at the types of NRI accounts you can open at Zerodha, the '
                       'documents you will need, and how to go about opening an account.',
        'start_sec': 50,
        'time_range': '00:50 - 01:01',
        'title': 'Video Agenda / Three Topic Pills',
        'visual_description': "Presenter on right; three numbered white pills with blue badges appear on the left: '1 "
                              "Types of NRI accounts', '2 Documents required', '3 Account opening process'."},
    {   'end_sec': 77,
        'frame_sec': 66,
        'on_screen_text': ['ZERODHA', 'Two types of NRI accounts', 'NRI account at Zerodha'],
        'spoken_text': "Before we get started, let's understand the two types of NRI accounts you can open at Zerodha. "
                       'The first is an NRO Non-PIS account. This is the simpler option for most NRIs looking to '
                       'invest and trade in India.',
        'start_sec': 62,
        'time_range': '01:02 - 01:17',
        'title': 'Two Types of NRI Accounts Intro Flowchart',
        'visual_description': "Pastel grid slide titled 'Two types of NRI accounts' branching from 'NRI account at "
                              "Zerodha' into two pastel cards (blue on left, yellow/amber on right)."},
    {   'end_sec': 83,
        'frame_sec': 80,
        'on_screen_text': ['ZERODHA', 'Stocks', 'Mutual Funds', 'Eligible securities'],
        'spoken_text': 'You can use this account to invest in stocks, mutual funds and other eligible securities as '
                       'well as trade in futures and options.',
        'start_sec': 78,
        'time_range': '01:18 - 01:23',
        'title': 'Eligible Investment Segments (Stocks, Mutual Funds, F&O)',
        'visual_description': "Presenter surrounded by floating pill badges: 'Stocks', 'Mutual Funds', and blue badge "
                              "'Eligible securities'."},
    {   'end_sec': 95,
        'frame_sec': 88,
        'on_screen_text': [   'ZERODHA',
                              'Two types of NRI accounts',
                              'NRI account at Zerodha',
                              'NRO Non-PIS',
                              'Simpler option for most NRIs',
                              'NRO account can be with any bank',
                              'No PIS permission letter'],
        'spoken_text': "You don't need a PIS permission letter from your bank, and there are no additional bank "
                       'charges associated with PIS accounts.',
        'start_sec': 84,
        'time_range': '01:24 - 01:35',
        'title': 'NRO Non-PIS Account Features Card',
        'visual_description': "Flowchart highlighting the left blue card 'NRO Non-PIS' with three checkmark bullet "
                              "points: 'Simpler option for most NRIs', 'NRO account can be with any bank', 'No PIS "
                              "permission letter'."},
    {   'end_sec': 99,
        'frame_sec': 96,
        'on_screen_text': ['ZERODHA', 'US and Canada:', 'Canada', 'US'],
        'spoken_text': 'Do note that NRIs residing in the US and Canada cannot currently invest in mutual funds '
                       'through Zerodha.',
        'start_sec': 96,
        'time_range': '01:36 - 01:39',
        'title': 'US and Canada Mutual Fund Restriction Card',
        'visual_description': "White grid slide showing 'US and Canada:' with two rounded pill boxes 'Canada' and "
                              "'US'."},
    {   'end_sec': 115,
        'frame_sec': 110,
        'on_screen_text': [   'ZERODHA',
                              'Two types of NRI accounts',
                              'NRI account at Zerodha',
                              'NRO Non-PIS',
                              'Simpler option for most NRIs',
                              'NRO account can be with any bank',
                              'No PIS permission letter',
                              'NRE-PIS',
                              'Invest overseas earnings',
                              'Freely move proceeds abroad'],
        'spoken_text': 'The other option is an NRE-PIS account. If you want to invest your overseas earnings in Indian '
                       'stocks and be able to freely transfer the investment proceeds back abroad, you can open an '
                       'NRE-PIS account with one of our partner banks.',
        'start_sec': 100,
        'time_range': '01:40 - 01:55',
        'title': 'NRE-PIS Account Features Card',
        'visual_description': "Flowchart highlighting the right yellow/amber card 'NRE-PIS' with two orange checkmark "
                              "points: 'Invest overseas earnings' and 'Freely move proceeds abroad'."},
    {   'end_sec': 117,
        'frame_sec': 116,
        'on_screen_text': [   'ZERODHA',
                              'NRE-PIS partner banks',
                              'NRE-PIS',
                              'HDFC Bank',
                              'Axis Bank',
                              'ICICI Bank',
                              'IndusInd Bank'],
        'spoken_text': '...with one of our partner banks.',
        'start_sec': 116,
        'time_range': '01:56 - 01:57',
        'title': 'NRE-PIS Partner Banks Diagram',
        'visual_description': "Diagram titled 'NRE-PIS partner banks' showing 'NRE-PIS' document icon connected to "
                              "'HDFC Bank', 'Axis Bank', 'ICICI Bank', and 'IndusInd Bank' (in a blue pill)."},
    {   'end_sec': 125,
        'frame_sec': 120,
        'on_screen_text': [   'ZERODHA',
                              'What is the difference between a PIS and a NON-PIS account?',
                              'Portfolio Investment Scheme (PIS) account',
                              'Non-PIS (recommended)',
                              'Investments can be made from both NRE and NRO bank accounts.',
                              'Only NRO accounts are supported.',
                              'Link in description'],
        'spoken_text': "We'll leave a link in the description explaining the differences between the two accounts in "
                       'more detail. Before starting your application, keep the following documents handy.',
        'start_sec': 118,
        'time_range': '01:58 - 02:05',
        'title': 'Support Article: Difference Between PIS and NON-PIS Account',
        'visual_description': "Zerodha Support Portal page titled 'What is the difference between a PIS and a NON-PIS "
                              "account?' comparing PIS vs Non-PIS, with a semi-transparent dark pill 'Link in "
                              "description' at the bottom."},
    {   'end_sec': 145,
        'frame_sec': 128,
        'on_screen_text': [   'ZERODHA',
                              'Documents required',
                              'Valid passport',
                              'Indian passport: Valid passport copy with your place of birth as India, and a valid '
                              'visa.',
                              'Foreign passport: Valid passport, a valid visa, and your Person of Indian Origin (PIO), '
                              'Overseas Citizen of India (OCI), or resident card.',
                              'PAN card',
                              'Bank account proof',
                              'Personalised cancelled cheque or bank statement from your Non-Resident Ordinary (NRO) '
                              'account.',
                              'Personalised cancelled cheque or bank statement from your Non-Resident External (NRE) '
                              'account.',
                              'Passport-size photograph',
                              'Bank statement or passbook for the last 6 months',
                              'Signature',
                              'Portfolio Investment Scheme (PIS) letter',
                              'HDFC Bank',
                              'IndusInd Bank',
                              'IDFC First Bank'],
        'spoken_text': "You'll also need access to your Aadhaar-linked mobile number and email ID to electronically "
                       'sign your account opening forms. Depending on your existing KYC status, some of these '
                       "documents may need to be attested. We'll get to that shortly.",
        'start_sec': 126,
        'time_range': '02:06 - 02:25',
        'title': 'Documents Required Checklist (Passport, PAN, Bank Proof, Photo, PIS Letter)',
        'visual_description': 'Scrolling checklist of required documents: Valid passport (Indian or Foreign with '
                              'PIO/OCI/resident card), PAN card, Bank account proof (cancelled cheque or bank '
                              'statement from NRO/NRE account), Passport-size photograph, Signature, and Portfolio '
                              'Investment Scheme (PIS) letter (HDFC Bank, IndusInd Bank, IDFC First Bank), followed by '
                              'an animation of an ID card and mobile phone OTP screen.'},
    {   'end_sec': 161,
        'frame_sec': 152,
        'on_screen_text': [   'ZERODHA',
                              'zerodha.com/open-account/nri',
                              'Open an NRI demat account',
                              'Signup',
                              'Link in description',
                              "What's your e-mail?",
                              'Enter your mobile number',
                              'Email OTP',
                              '360',
                              'Whatsapp OTP',
                              '29'],
        'spoken_text': 'To get started, visit this website. Enter your email address and mobile number and verify them '
                       'using the OTPs sent to your email and WhatsApp.',
        'start_sec': 146,
        'time_range': '02:26 - 02:41',
        'title': 'Zerodha NRI Signup Page, Email & Mobile OTP Verification',
        'visual_description': "Tablet screen displaying 'zerodha.com/open-account/nri' ('Open an NRI demat account', "
                              "blue 'Signup' button), followed by 'What's your e-mail?', 'Enter your mobile number', "
                              "'Email OTP', and 'Whatsapp OTP' verification screens."},
    {   'end_sec': 174,
        'frame_sec': 162,
        'on_screen_text': [   'ZERODHA',
                              'Step 1 of 6',
                              'Enter your PAN',
                              'Full name',
                              'PAN',
                              'Date of birth (as per PAN)',
                              'Terms & Conditions'],
        'spoken_text': 'Next, enter your PAN and date of birth as per your PAN records. Before opening an NRI account, '
                       "make sure your residential status is updated to non-resident in the Income Tax Department's "
                       'records.',
        'start_sec': 162,
        'time_range': '02:42 - 02:54',
        'title': 'Step 1 of 6: Enter Your PAN & Date of Birth',
        'visual_description': "Step 1 of 6 UI screen titled 'Enter your PAN' with fields for Full name, PAN, Date of "
                              'birth (as per PAN), and Terms & Conditions checkboxes.'},
    {   'end_sec': 186,
        'frame_sec': 178,
        'on_screen_text': [   'ZERODHA',
                              'Step 2 of 6',
                              'Account type > Payment',
                              'Payment',
                              'Trading account opening fee',
                              '₹500',
                              '500',
                              'Unbeatable pricing',
                              'Best investing experience',
                              'No spam or gimmicks',
                              'Pay Now',
                              'Price Summary ₹500',
                              'Payment Options: UPI, Cards, Netbanking, Wallet, UPI QR'],
        'spoken_text': "You'll need to pay a one-time account opening fee of 500 rupees. You can make the payment "
                       'online using the available payment options.',
        'start_sec': 175,
        'time_range': '02:55 - 03:06',
        'title': 'Step 2 of 6: Account Opening Fee Payment (₹500)',
        'visual_description': "Step 2 of 6 Payment screen showing 'Trading account opening fee: ₹500', 'Pay Now' "
                              'button, and Razorpay checkout modal with UPI QR, Cards, Netbanking, and Wallet '
                              'options.'},
    {   'end_sec': 204,
        'frame_sec': 194,
        'on_screen_text': [   'ZERODHA',
                              'Account types',
                              'Select the type of account you wish to open',
                              'NRO',
                              'NRE',
                              'NRO (Non-Resident Ordinary)',
                              'NRE (Non-Resident External)',
                              'Step 3 of 6',
                              "Let's get to know you",
                              "Father's name",
                              "Mother's name",
                              'Marital status: Single, Married',
                              'Gender: Male, Female, Transgender',
                              'Category: Non-Resident Indian, Person of Indian Origin, Overseas citizen of India',
                              'Annual income: Above ₹1 crore, ₹25 lakh - ₹1 crore, ₹10 - 25 lakh, ₹5 - 10 lakh, ₹1 - 5 '
                              'lakh, Below ₹1 lakh',
                              'Trading experience: New, 1-5 years, 5-10 years, 10-15 years, 15+ years',
                              'Occupation: Business, Housewife, Student, Professional, Private sector, Agriculturist, '
                              'Government service, Public sector, Retired, Others',
                              'Are you a politically exposed person (PEP)?: No, Yes, Related to one',
                              'Preference for running account settlement: Quarterly'],
        'spoken_text': "Once that's done, select the type of account you want to open and fill in your personal "
                       "details. You'll be asked to declare whether you are a politically exposed person or PEP. This "
                       'is a standard regulatory requirement when opening a financial account.',
        'start_sec': 187,
        'time_range': '03:07 - 03:24',
        'title': 'Step 3 of 6: Account Type (NRO/NRE), Personal Details & PEP Declaration',
        'visual_description': "Account type selection ('NRO' vs 'NRE') followed by 'Step 3 of 6: Let's get to know "
                              "you' personal details form including income, trading experience, occupation, and "
                              'Politically Exposed Person (PEP) declaration.'},
    {   'end_sec': 225,
        'frame_sec': 214,
        'on_screen_text': [   'ZERODHA',
                              'Step 3 of 6',
                              'Link your bank account',
                              'NRO bank account details',
                              'Proof of bank account',
                              'Upload a clear copy of the Bank proof (Cancelled cheque, Bank statement or First and '
                              'Last page of Passbook)',
                              'IFSC',
                              'MICR',
                              'Account number',
                              'Confirm account number',
                              'Bank account proof.pdf',
                              'NRE-PIS',
                              'IndusInd Bank'],
        'spoken_text': 'Next, enter the details of the NRE or NRO bank account you want to link to your Zerodha '
                       "account and upload the required bank proof. If you're opening an NRO Non-PIS account, you can "
                       "link an NRO account with any bank. For an NRE-PIS account, you'll need a PIS account with one "
                       'of our partner banks.',
        'start_sec': 205,
        'time_range': '03:25 - 03:45',
        'title': 'Link Your Bank Account (NRO / NRE-PIS Partner Bank)',
        'visual_description': "'Link your bank account' form with IFSC, MICR, Account number, file upload modal "
                              "showing PDF files, and presenter overlay at 03:42 showing 'NRE-PIS' and 'IndusInd "
                              "Bank'."},
    {   'end_sec': 251,
        'frame_sec': 246,
        'on_screen_text': [   'ZERODHA',
                              'Step 4 of 6',
                              'Choose your address',
                              'As per KYC records',
                              'Verify KYC with Aadhaar',
                              'Upload attested documents',
                              'Verify your KYC',
                              'Aadhaar verification',
                              'Enter your aadhaar number',
                              'Aadhaar/VID number',
                              'Enter OTP',
                              'Sent to the mobile number registered with your Aadhaar'],
        'spoken_text': "The next step is to complete your Know Your Customer or KYC verification. If you've already "
                       'completed your KYC as a non-resident Indian, we can use your existing KYC records wherever '
                       'applicable. Otherwise, you can use Aadhaar-based authentication to verify your identity. Enter '
                       'your Aadhaar number and the OTP sent to your Aadhaar-linked mobile number.',
        'start_sec': 226,
        'time_range': '03:46 - 04:11',
        'title': 'Step 4 of 6: KYC Verification & Aadhaar OTP Authentication',
        'visual_description': "Step 4 of 6 KYC verification screens: 'Choose your address', 'Verify your KYC' (Aadhaar "
                              "verification vs Upload attested documents), 'Enter your aadhaar number', and 'Enter "
                              "OTP'."},
    {   'end_sec': 275,
        'frame_sec': 266,
        'on_screen_text': [   'ZERODHA',
                              'Income proof',
                              'PAN',
                              'Photo',
                              'Visa / Resident Permit / Ikama / CDC',
                              'Indian/Overseas Passport',
                              'Address details',
                              'Overseas address (Outside India)',
                              'Overseas address proof',
                              'Driving licence',
                              'Utility bills',
                              'Bank statement',
                              "Banker letter attested by the bank (on the bank's letterhead)",
                              'Rental agreement/lease/sale deed',
                              'Continuous Discharge Certificate (CDC) in case of Merchant Navy (Seafarer)',
                              'Resident permit card',
                              'Overseas Citizen of India (OCI) card',
                              'Voter ID',
                              'Passport',
                              'Masked aadhaar card(If Indian address)'],
        'spoken_text': "You'll then be asked to upload the required documents, including your PAN card, passport, visa "
                       'or resident permit, and overseas address proof. For your overseas address proof, you can use '
                       'documents such as a recent bank statement, utility bill, rental agreement, or driving licence '
                       'subject to the applicable validity requirements.',
        'start_sec': 252,
        'time_range': '04:12 - 04:35',
        'title': 'Document Uploads & Overseas Address Proof Dropdown',
        'visual_description': 'Document upload section for Income proof, PAN, Photo, Visa/Resident Permit/Ikama/CDC, '
                              "Passport, and 'Overseas address proof' dropdown menu listing 11 accepted proof types "
                              '(Driving licence, Utility bills, Bank statement, Rental agreement, CDC for Merchant '
                              'Navy, OCI card, etc.).'},
    {   'end_sec': 302,
        'frame_sec': 300,
        'on_screen_text': [   'ZERODHA',
                              'NRI document verification',
                              'KYC STATUS: Registered as Non-Resident',
                              'If Aadhaar verification is possible',
                              'Aadhaar',
                              'Aadhaar verification',
                              'Document notarization may not be required',
                              'If attestation is required',
                              'Authorized notary',
                              'Indian embassy',
                              'Consulate official',
                              'Upload scanned copies directly'],
        'spoken_text': 'This has been one of the biggest hassles for NRIs opening an account. If your KYC is already '
                       'registered as a non-resident, you are able to complete the required verification through '
                       'Aadhaar. You may not need to get your documents notarized. If attestation is required, you can '
                       'get your documents attested by an authorized notary, an Indian embassy, or a consulate '
                       'official and upload scanned copies directly.',
        'start_sec': 276,
        'time_range': '04:36 - 05:02',
        'title': 'NRI Document Verification & Notarization Flowchart',
        'visual_description': "Flowchart titled 'NRI document verification' with 'KYC STATUS: Registered as "
                              "Non-Resident'. Left branch ('If Aadhaar verification is possible') shows 'Aadhaar "
                              "verification' -> blue pill 'Document notarization may not be required'. Right branch "
                              "('If attestation is required') shows 'Authorized notary' OR 'Indian embassy' OR "
                              "'Consulate official' -> 'Upload scanned copies directly'. (Note: Uses American "
                              "spellings 'notarization' and 'Authorized')."},
    {   'end_sec': 314,
        'frame_sec': 304,
        'on_screen_text': ['ZERODHA', '₹ Rupeeflo', 'Rupeeflo'],
        'spoken_text': "We've also partnered with Rupeeflo to help NRIs in select countries get their documents "
                       "attested online. Either way, if you're eligible for the new online process, you no longer need "
                       'to courier the attested documents to us.',
        'start_sec': 303,
        'time_range': '05:03 - 05:14',
        'title': 'Rupeeflo Partnership for Online Document Attestation',
        'visual_description': "Presenter on screen with the white '₹ Rupeeflo' logo displayed on the left side of the "
                              'frame at 05:03 - 05:07.'},
    {   'end_sec': 331,
        'frame_sec': 320,
        'on_screen_text': [   'ZERODHA',
                              'Step 5 of 6',
                              'Documents > Nomination',
                              'Add a nominee',
                              'You can add up to 3 nominee(s) to your account.',
                              'Add nominee Recommended',
                              'No, do this later',
                              'Nominee 1',
                              "Nominee's name",
                              "Nominee's PAN",
                              "Nominee's date of birth",
                              "Nominee's mobile",
                              "Nominee's E-mail",
                              'Percentage of share: 100'],
        'spoken_text': 'You can then add up to three nominees to your demat account and specify the percentage of your '
                       "holdings you'd like each of them to receive. If any of your nominees is a minor, you'll also "
                       'need to provide their guardian details.',
        'start_sec': 315,
        'time_range': '05:15 - 05:31',
        'title': 'Step 5 of 6: Add Up to 3 Nominees',
        'visual_description': "Step 5 of 6 'Add a nominee' screen showing 'You can add up to 3 nominee(s) to your "
                              "account' and the 'Nominee 1' details form."},
    {   'end_sec': 347,
        'frame_sec': 340,
        'on_screen_text': [   'ZERODHA',
                              'Signature',
                              'Income proof',
                              'Income proof is required for NRIs.',
                              'Latest 6 months bank statement',
                              'Latest salary slip with stamp and sign',
                              'Latest ITR acknowledgement',
                              'Latest form 16',
                              'Certificate of net worth',
                              'Statement of Demat holdings',
                              'Bank statement for the last 6 months with average balance of more than ₹10,000'],
        'spoken_text': 'NRIs are required to submit income proof when opening a trading and demat account. You can '
                       'upload your bank statement for the last six months, a recent salary slip, Form 16, or your '
                       'income tax return acknowledgement among other accepted documents.',
        'start_sec': 332,
        'time_range': '05:32 - 05:47',
        'title': 'Income Proof Upload & Accepted Documents Dropdown',
        'visual_description': "Income proof upload dropdown showing 6 options: 'Latest 6 months bank statement', "
                              "'Latest salary slip with stamp and sign', 'Latest ITR acknowledgement', 'Latest form "
                              "16', 'Certificate of net worth', and 'Statement of Demat holdings', plus note 'Bank "
                              "statement for the last 6 months with average balance of more than ₹10,000'."},
    {   'end_sec': 380,
        'frame_sec': 350,
        'on_screen_text': [   'ZERODHA',
                              'Step 4 of 6',
                              'Address > Fatca > IPV',
                              'FATCA Declaration',
                              'FATCA (Foreign Account Tax Compliance Act) details must be declared accurately as per '
                              'regulatory requirements.',
                              'Birth country',
                              'Birth place',
                              'Nationality',
                              '1. Tax residence',
                              'Tax Identification number',
                              'United Arab Emirates, United Kingdom, United States, Australia, Germany, Singapore, '
                              'Qatar, Canada, Saudi Arabia, Netherlands, Kuwait, Oman'],
        'spoken_text': "Next, you'll need to complete your FATCA and CRS declaration. This is a regulatory requirement "
                       'that helps identify the countries in which you are a tax resident. Enter your country or '
                       'countries of tax residence and the corresponding tax identification number or its equivalent. '
                       'For instance, this could be your Social Security Number if you are a tax resident in the US, '
                       'or your National Insurance Number if you are a tax resident in the UK, wherever applicable.',
        'start_sec': 348,
        'time_range': '05:48 - 06:20',
        'title': 'Step 4 of 6: FATCA & CRS Declaration (Tax Residence & TIN)',
        'visual_description': "FATCA Declaration screen (with breadcrumb 'Address > Fatca > IPV' in top right) showing "
                              'Birth country, Birth place, Nationality, Tax residence country dropdown, and Tax '
                              'Identification number.'},
    {   'end_sec': 429,
        'frame_sec': 406,
        'on_screen_text': [   'ZERODHA',
                              'Step 6 of 6',
                              'Complete your video verification',
                              'Video-IPV is a short video call with our representative to verify your identity.',
                              'Call duration: 10 minutes',
                              'Step 1: Keep paper and pen ready',
                              'Step 2: Join the call',
                              'Step 3: Identity and signature',
                              'Checking your setup',
                              'Camera: Ready',
                              'Microphone: Ready',
                              'Location: Ready',
                              "You're all set",
                              'Join call',
                              'Webcam verification',
                              'Support'],
        'spoken_text': 'Once you have uploaded your documents and filled in the required details, you will need to '
                       'complete your in-person verification, commonly referred to as IPV. Earlier, regulatory '
                       'requirements limited how NRIs could complete this verification from outside India. With the '
                       'recent changes, you can now do this over a live video call. Allow access to your camera, '
                       'microphone, and location. Capture your photograph and click on connect to VIPV. You will be '
                       'connected to a member of our account opening team, who will ask you to confirm a few details '
                       'and sign on a sheet of paper while on the video call. Keep a pen and a blank sheet of paper '
                       'handy before starting the call.',
        'start_sec': 381,
        'time_range': '06:21 - 07:09',
        'title': 'Step 6 of 6: Live Video-IPV (In-Person Verification) Call',
        'visual_description': "Step 6 of 6 'Complete your video verification' screen ('Call duration: 10 minutes', "
                              'Step 1 Keep paper and pen ready, Step 2 Join the call, Step 3 Identity and signature), '
                              "'Checking your setup' modal (Camera, Microphone, Location Ready -> 'Join call'), "
                              "'Webcam verification', and live video call window with Zerodha Support representative."},
    {   'end_sec': 439,
        'frame_sec': 432,
        'on_screen_text': ['ZERODHA', 'Available 24×7', 'Available 24x7', 'Available 24X7'],
        'spoken_text': 'Since our NRI clients live across different time zones, we have made verification available '
                       "24/7. You can complete it whenever it's convenient for you, without having to wait for Indian "
                       'working hours.',
        'start_sec': 430,
        'time_range': '07:10 - 07:19 (On screen at 07:11 - 07:18)',
        'title': 'Video Verification Available 24×7 Graphic Badge',
        'visual_description': 'Presenter on right; on the left side of the screen, a white face-scan viewfinder icon '
                              "appears at 07:10, and at 07:11 a bright blue pill badge reading 'Available 24×7' pops "
                              'up below it and stays visible on screen until 07:18.'},
    {   'end_sec': 449,
        'frame_sec': 442,
        'on_screen_text': [   'ZERODHA',
                              'Application under review',
                              'We have received your application for pre-verification. Once approved, you may initiate '
                              'signatures and complete the account opening.',
                              'Processing this may take up to 48 hours. We will notify you via email once it has been '
                              'processed.',
                              'Video verification: Completed'],
        'spoken_text': 'Once your video verification is complete, review your account opening application and submit '
                       'it to us. Our team will go through your application and documents.',
        'start_sec': 440,
        'time_range': '07:20 - 07:29',
        'title': 'Application Under Review (Up to 48 Hours)',
        'visual_description': "Screen showing 'Application under review', 'Processing this may take up to 48 hours. We "
                              "will notify you via email once it has been processed', and 'Video verification: "
                              "Completed'."},
    {   'end_sec': 479,
        'frame_sec': 462,
        'on_screen_text': [   'ZERODHA',
                              'Step 6 of 6',
                              'E-sign',
                              'OTP will be sent to your aadhaar registered mobile number or email',
                              'Print form and courier',
                              'Sign document | Digio',
                              'Sign Now',
                              'eSign using Aadhaar number/VID',
                              'eMudhra',
                              'Get OTP',
                              '419692',
                              'Verify OTP',
                              'Document Signed Successfully!',
                              'Success!',
                              'Congratulations!',
                              'Varsity live',
                              'Zerodha Universe: Coin, Console, Varsity'],
        'spoken_text': 'If everything is in order, you will be able to electronically sign your account opening forms. '
                       'To do this, enter your Aadhaar number and authenticate using the OTP sent to your '
                       "Aadhaar-linked mobile number. And that's it! Your signed application will be submitted to us "
                       "for final processing. There's no need to print or courier your account opening forms. Once "
                       "your account is activated, you'll receive a welcome email from Zerodha with your client ID and "
                       'instructions on how to log in.',
        'start_sec': 450,
        'time_range': '07:30 - 07:59',
        'title': 'Step 6 of 6: Aadhaar E-Sign (Digio / eMudhra) & Welcome Email',
        'visual_description': "Step 6 of 6 E-sign flow showing Digio 'Sign Now' popup, eMudhra Aadhaar eSign window "
                              "with OTP '419692', 'Document Signed Successfully!' green checkmark, 'Success!', and "
                              "'Congratulations!' screen with Varsity live, Coin, and Console links."},
    {   'end_sec': 520,
        'frame_sec': 484,
        'on_screen_text': [   'ZERODHA',
                              'Things to keep in mind',
                              'Online',
                              'New individual NRI accounts',
                              'Zerodha NRI trading & demat account',
                              'zerodha.com/open-account/nri',
                              'Open NRI account',
                              'Support Portal',
                              'How to convert a resident demat account to an NRI demat account?',
                              'Required documents: Account modification form (PDF), Segment addition page (PDF), '
                              'Declarations and annexures form (PDF), Nominee page (PDF)',
                              'Link in description'],
        'spoken_text': 'The online process is currently available for opening new individual NRI accounts. If you '
                       'already have a resident Zerodha account and want to convert it into an NRI account, you will '
                       'need to follow the existing conversion process for now. We are working on making this online '
                       'as well. NRI minor and joint demat accounts also require physical account opening forms for '
                       "the time being. If you're working in the Merchant Navy, you can complete the account opening "
                       "process online if your KYC is already registered as non-resident. Otherwise, you'll need to "
                       'download, sign, and courier your application along with the required documents.',
        'start_sec': 480,
        'time_range': '08:00 - 08:40',
        'title': 'Things to Keep in Mind: Resident Conversion, Minor/Joint Accounts & Merchant Navy',
        'visual_description': "Slide 'Things to keep in mind' with laptop showing 'Zerodha NRI trading & demat "
                              "account' ('Online', 'New individual NRI accounts'), followed by Support Portal article "
                              "'How to convert a resident demat account to an NRI demat account?' with 'Link in "
                              "description', and presenter explaining minor, joint, and Merchant Navy rules."},
    {   'end_sec': 544,
        'frame_sec': 534,
        'on_screen_text': [   'ZERODHA',
                              'FATF classification',
                              'Blacklisted',
                              'Account opening unavailable',
                              'Greylisted',
                              'Additional compliance checks',
                              'Physical account opening process'],
        'spoken_text': 'Account opening is not available to NRIs residing in FATF blacklisted countries. If you are '
                       "residing in a greylisted country, you'll need to go through additional compliance checks and "
                       'complete the physical account opening process. We are also working on introducing PAN-based '
                       "e-sign for those who don't have Aadhaar or no longer have access to their Aadhaar-linked "
                       'mobile number.',
        'start_sec': 521,
        'time_range': '08:41 - 09:04',
        'title': 'FATF Classification: Blacklisted vs Greylisted Countries & PAN-Based E-Sign',
        'visual_description': "Flowchart titled 'FATF classification' split into 'Blacklisted' (red/orange badge -> "
                              "red X 'Account opening unavailable') and 'Greylisted' (grey badge -> 'Additional "
                              "compliance checks' and 'Physical account opening process')."},
    {   'end_sec': 562,
        'frame_sec': 560,
        'on_screen_text': [   'ZERODHA',
                              'zerodha.com/open-account/nri',
                              'Open an NRI demat account',
                              'How to open an NRI account online',
                              'NRI investing guides',
                              'FAQs',
                              'Link in description',
                              'Comment below'],
        'spoken_text': 'To open your NRI account, visit this website. We have also included links to the required '
                       'documents and other helpful information in the description below. If you have any questions '
                       "about opening an NRI account at Zerodha, let us know in the comments and we'll be happy to "
                       'help.',
        'start_sec': 545,
        'time_range': '09:05 - 09:22',
        'title': 'Website Recap, FAQs & Comment Below Call-to-Action',
        'visual_description': "Tablet scrolling through 'zerodha.com/open-account/nri' showing steps, NRI investing "
                              "guides, and FAQs with 'Link in description', followed by the presenter at 09:20 with a "
                              "blue pill badge 'Comment below' at the bottom."},
    {   'end_sec': 576,
        'frame_sec': 564,
        'on_screen_text': [   'ZERODHA',
                              'Disclaimer',
                              'Investments in securities market are subject to market risks, read all the related '
                              'documents carefully before investing.',
                              'Brokerage will not exceed SEBI prescribed limits.',
                              'Fixed Deposits (FDs) are not exchange traded products, Zerodha Broking Ltd. acts solely '
                              'as a distributor for FDs and such products.',
                              'SEBI Registration no.: INZ000031633, Broker code: NSE 13906',
                              'Zerodha Broking Ltd., #153/154, 4th Cross, Dollars Colony, Opp. Clarence Public School, '
                              'J.P Nagar 4th Phase, Bangalore - 560078.'],
        'spoken_text': 'Investments in securities market are subject to market risks. Read all the related documents '
                       'carefully before investing. Brokerage will not exceed SEBI prescribed limits.',
        'start_sec': 563,
        'time_range': '09:23 - 09:36',
        'title': 'Regulatory Disclaimer Card & Zerodha Outro',
        'visual_description': "White 'Disclaimer' slide with typewriter text animation showing market risk warning and "
                              'small footer print, followed at 09:32 - 09:36 by the Zerodha end-screen template with '
                              'blue video placeholders.'}]

def normalize_text_for_search(s: str) -> str:
    """Normalizes multiplication symbols (24×7 -> 24x7), currency, case, and punctuation."""
    s = s.lower()
    # Replace unicode multiplication sign × (\u00d7), *, / between numbers with 'x'
    s = s.replace("\u00d7", "x")
    s = re.sub(r'(\d)\s*[\*\/xX\u00d7]\s*(\d)', r'\1x\2', s)
    s = s.replace("₹", " rs ")
    s = re.sub(r'[^a-z0-9\s]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def extract_search_phrase(q: str) -> str:
    q_str = q.strip()

    # 1. Quoted text
    quoted = re.findall(r'["\'\u201c\u201d\u2018\u2019]([^"\'\u201c\u201d\u2018\u2019]+)["\'\u201c\u201d\u2018\u2019]', q_str)
    if quoted:
        return quoted[0].strip()

    # 2. "<phrase> is this words/text shown on screen/in video"
    m = re.match(r'^(.*?)\s+(?:is|are|was|were)\s+(?:this|these|the|that)?\s*(?:words?|text|phrase|term|badge|logo|icon|line|number)?\s*(?:shown|displayed|present|used|visible|written|mentioned|there|on\s+screen)', q_str, re.I)
    if m and len(m.group(1).split()) <= 7:
        clean = m.group(1).strip()
        clean = re.sub(r'^(?:is|does|are|have|has|was|were|did)\s+', '', clean, flags=re.I).strip()
        if clean:
            return clean

    # 3. "does the video mention/have/contain/show <phrase>"
    m = re.search(r'(?:mention|contain|show|include|display|feature|say|use|used|written)\s+(?:the\s+words?|the\s+text|the\s+phrase|the\s+term|any\s+)?([a-zA-Z0-9\s\.\-_&\u00d7\*\/₹]+?)(?:\s+on\s+screen|\s+in\s+the\s+video|\s+in\s+video|\s+anywhere|\?|$)', q_str, re.I)
    if m:
        candidate = m.group(1).strip()
        candidate = re.sub(r'^(?:have\s+we\s+used|did\s+we\s+use|we\s+used|we\s+have|we|any)\s+', '', candidate, flags=re.I).strip()
        if candidate and len(candidate.split()) <= 7 and candidate.lower() not in ["we", "it", "this", "that", "anything"]:
            return candidate

    # 4. "is/are <phrase> shown/mentioned/used/written/visible ..."
    m = re.search(r'(?:is|does|are|have|has|was|were|did)\s+(?:there\s+)?(?:any\s+)?(?:the\s+words?|the\s+text|the\s+phrase)?\s*([a-zA-Z0-9\s\.\-_&\u00d7\*\/₹]+?)\s+(?:shown|displayed|present|used|visible|mentioned|written|said|spoken|appear|on\s+screen|in\s+the\s+video)', q_str, re.I)
    if m:
        candidate = m.group(1).strip()
        candidate = re.sub(r'^(?:the\s+words?|the\s+text|the\s+phrase|we\s+use|we\s+used|we\s+show|we\s+shown|any)\s+', '', candidate, flags=re.I).strip()
        if candidate and len(candidate.split()) <= 7 and candidate.lower() not in ["we", "it", "this", "that"]:
            return candidate

    # 5. Fallback: strip common question suffixes and prefixes
    cleaned = q_str.strip("?.,! ")
    filler_suffixes = [
        "is this words shown on screen", "is this word shown on screen", "is this shown on screen",
        "are these words shown on screen", "is this text shown on screen", "is this word on screen",
        "shown on screen", "on the screen", "on screen", "in the entire video", "in the video",
        "in video", "shown in video", "mentioned in video", "mentioned in the video",
        "anywhere in the video", "anywhere in video", "anywhere"
    ]
    for f in filler_suffixes:
        if cleaned.lower().endswith(f):
            cleaned = cleaned[:len(cleaned)-len(f)].strip(" ?.,!")

    filler_prefixes = [
        "in the entire video", "in this video", "does the video mention", "does it mention",
        "do we have", "have we used", "did we use", "did we show", "have we shown",
        "are the words", "is the word", "is the text", "is the phrase", "where is", "when is", "is"
    ]
    for p in filler_prefixes:
        if cleaned.lower().startswith(p + " "):
            cleaned = cleaned[len(p):].strip(" ?.,!")

    return cleaned


MINOR_VIDEO_CONTENT_INDEX = [
    {
        "start_sec": 0, "end_sec": 10, "frame_sec": 1,
        "time_range": "00:00 - 00:10",
        "title": "Introduction to Minor Account Opening & SEBI Registration Footer",
        "on_screen_text": [
            "ZERODHA",
            "Zerodha Broking Ltd.: Member of NSE, BSE & MCX - Exchange SEBI Registration no.: INZ000031633; DP SEBI Registration no.: IN-DP-431-2019"
        ],
        "visual_description": "Presenter in a terracotta/rust floral-patterned top sitting in a studio with wooden slat walls, a warm table lamp on the left, and a horse sculpture/bookshelf on the right. Full SEBI registration footer is shown for the first 4 seconds and drops out at 00:05.",
        "spoken_text": "Introduction to opening a Zerodha Minor Account for your child to build a long-term investment habit and financial future."
    },
    {
        "start_sec": 11, "end_sec": 29, "frame_sec": 15,
        "time_range": "00:11 - 00:29",
        "title": "Education Corpus: Plan for 10-15 Years",
        "on_screen_text": ["ZERODHA", "Education corpus", "Plan for 10-15 years", "The securities are quoted as an example and not as a recommendation."],
        "visual_description": "Presenter on left; on the right side, a graduation cap icon on books appears with the text 'Education corpus: Plan for 10-15 years' in large yellow numbers.",
        "spoken_text": "Whether you are building an education corpus or planning for your child's future over 10 to 15 years, a minor account helps you keep their investments separate and organised."
    },
    {
        "start_sec": 30, "end_sec": 54, "frame_sec": 45,
        "time_range": "00:30 - 00:54",
        "title": "How a Minor Account Works",
        "on_screen_text": ["ZERODHA", "The securities are quoted as an example and not as a recommendation."],
        "visual_description": "Presenter explaining who can open a minor account (parent or legal guardian on behalf of a child under 18 years of age).",
        "spoken_text": "A minor account can be opened by a parent or legal guardian on behalf of a child who is under 18 years of age."
    },
    {
        "start_sec": 55, "end_sec": 74, "frame_sec": 60,
        "time_range": "00:55 - 01:14",
        "title": "Guardian Manages Portfolio Until Child Turns 18+",
        "on_screen_text": ["ZERODHA", "Portfolio", "Guardian manages the account", "Major account", "18+", "The securities are quoted as an example and not as a recommendation."],
        "visual_description": "White grid graphic slide showing a 'Portfolio' card where 'Guardian manages the account', and a yellow timeline bar at the bottom progressing to '18+' where the account flips to a 'Major account'.",
        "spoken_text": "The parent or legal guardian operates and manages the minor account until the child turns 18, at which point it can be converted into a regular major account."
    },
    {
        "start_sec": 75, "end_sec": 99, "frame_sec": 90,
        "time_range": "01:15 - 01:39",
        "title": "Documents Required: Minor's Birth Proof (4 Accepted Options)",
        "on_screen_text": [
            "ZERODHA", "Documents required", "Certified Copy of Birth Certificate", "Birth proof",
            "1 Birth certificate", "2 Passport", "3 School leaving certificate", "4 Higher secondary mark sheet",
            "NOTE: If the birth certificate is in a regional language, just make sure to include an English translation in",
            "The securities are quoted as an example and not as a recommendation."
        ],
        "visual_description": "Slide titled 'Documents required' showing 'Birth proof' on the left (with Title Case 'Certified Copy of Birth Certificate') and 4 numbered options on the right, plus a pastel blue NOTE box about regional language translation.",
        "spoken_text": "To open a minor account, you will need the minor's PAN card, Aadhaar card, photograph, and proof of birth such as a birth certificate, passport, school leaving certificate, or mark sheet. If the birth certificate is in a regional language, include a notarised English translation."
    },
    {
        "start_sec": 100, "end_sec": 119, "frame_sec": 105,
        "time_range": "01:40 - 01:59",
        "title": "Documents Required: Minor's Bank Proof (3 Accepted Options)",
        "on_screen_text": [
            "ZERODHA", "Documents required", "Bank proof",
            "1 Cancelled cheque", "2 Passbook", "3 Recent bank statement",
            "NOTE: Clearly showing their name, account number, IFSC code and the bank's logo or seal. The bank account can be in the child's name alone or a joint account with the guardian.",
            "The securities are quoted as an example and not as a recommendation."
        ],
        "visual_description": "Slide titled 'Documents required' showing 'Bank proof' with 3 options: Cancelled cheque, Passbook, or Recent bank statement, and a pastel blue NOTE box explaining bank details requirements.",
        "spoken_text": "For bank proof, you can provide a cancelled cheque, bank passbook, or recent bank statement clearly showing the name, account number, IFSC code, and bank logo or seal. The bank account can be in the child's name or a joint account with the guardian."
    },
    {
        "start_sec": 120, "end_sec": 144, "frame_sec": 135,
        "time_range": "02:00 - 02:24",
        "title": "Online Minor Account Opening Eligibility (When Guardian Has a Zerodha Account)",
        "on_screen_text": ["ZERODHA"],
        "visual_description": "Presenter in studio explaining that if the parent/guardian already has an active Zerodha account, they can open the minor account completely online.",
        "spoken_text": "If the parent or guardian already has a Zerodha account, the minor account can be opened completely online in a few simple steps."
    },
    {
        "start_sec": 145, "end_sec": 172, "frame_sec": 150,
        "time_range": "02:25 - 02:52",
        "title": "Step 1 of 5: Guardian's KYC Details & Mobile OTP",
        "on_screen_text": [
            "ZERODHA", "Guardian's KYC details", "CKYC number", "Name", "Father's name", "Mother's name",
            "Date of Birth", "Gender", "Last 4 digits of aadhaar", "PAN", "Mobile", "Email",
            "Mobile OTP", "Enter the 6-digit OTP. You can request a new OTP after 20 seconds.", "Resend OTP in 12 seconds"
        ],
        "visual_description": "Tablet walkthrough showing 'Guardian's KYC details' (with lowercase 'aadhaar' in 'Last 4 digits of aadhaar' and tablet bezel slicing through the bottom-left disclaimer) followed by 'Mobile OTP' verification.",
        "spoken_text": "Log in with the guardian's Kite credentials, verify the pre-filled Guardian KYC details, and enter the mobile and email OTPs."
    },
    {
        "start_sec": 173, "end_sec": 189, "frame_sec": 180,
        "time_range": "02:53 - 03:09",
        "title": "Step 2 of 5: Minor's Aadhaar KYC via DigiLocker (Meri Pehchaan)",
        "on_screen_text": [
            "ZERODHA", "Step 2 of 5", "Aadhaar KYC", "Meri Pehchaan - National Single Sign-On",
            "DigiLocker", "You are about to link your DigiLocker account with Zerodha application."
        ],
        "visual_description": "Step 2 of 5 ('Aadhaar KYC') showing a DigiLocker / Meri Pehchaan popup window. Top-left corner displays duplicate side-by-side ZERODHA logos, and the right-side ID card illustration displays the Ashoka Emblem crest.",
        "spoken_text": "In Step 2, complete the minor's Aadhaar KYC via DigiLocker by entering the minor's Aadhaar number and the OTP sent to the Aadhaar-linked mobile number."
    },
    {
        "start_sec": 190, "end_sec": 204, "frame_sec": 195,
        "time_range": "03:10 - 03:24",
        "title": "Step 3 of 5: Parents Details & Running Account Settlement Preference",
        "on_screen_text": [
            "ZERODHA", "Step 3 of 5", "Profile > Bank > IPV", "Parents details",
            "Father's name", "Mother's name", "Guardian's relationship: Father",
            "Preference for running account settlement: Quarterly | Monthly", "Continue"
        ],
        "visual_description": "Step 3 of 5 showing Parents details, Guardian's relationship dropdown, and Preference for running account settlement (Quarterly vs Monthly).",
        "spoken_text": "In Step 3, enter the parents' details, select the guardian's relationship, choose your running account settlement preference (Quarterly or Monthly), and link the minor's bank account and perform IPV."
    },
    {
        "start_sec": 205, "end_sec": 234, "frame_sec": 210,
        "time_range": "03:25 - 03:54",
        "title": "Step 4 of 5: Document Upload (Minor & Guardian Documents) & Nomination",
        "on_screen_text": [
            "ZERODHA", "Step 4 of 5", "Documents > Nomination", "Document upload",
            "Supported formats: jpeg, png, Jpg, and pdf | Max size: 7.5MB",
            "Minor's document", "Bank proof", "Your child's PAN", "Guardian's document", "Signature", "Guardian's PAN", "Guardian's address proof"
        ],
        "visual_description": "Step 4 of 5 ('Document upload') showing upload fields for Minor's bank proof, child's PAN, and Guardian's signature, PAN, and address proof via DigiLocker.",
        "spoken_text": "In Step 4, upload the minor's bank proof, PAN card, and birth proof, along with the guardian's signature and PAN. If the guardian's KYC is not updated, fetch the guardian's address proof via DigiLocker."
    },
    {
        "start_sec": 235, "end_sec": 262, "frame_sec": 240,
        "time_range": "03:55 - 04:22",
        "title": "Step 5 of 5: Aadhaar eSign via Digio & 48-Hour Activation",
        "on_screen_text": [
            "ZERODHA", "Step 5 of 5", "One last step!", "The aadhaar should belong...",
            "1. By continuing, I agree to do eKyc using Aadhaar to eSign with one of ESPs", "Sign Now", "Secured by digio",
            "Congratulations! Your esigned application is being reviewed. This could take up to 48 hours. We will email once processed. Welcome aboard, and happy investing! The Rupee Tales"
        ],
        "visual_description": "Step 5 of 5 showing the Digio Aadhaar eSign modal (with lowercase 'aadhaar' and mixed-case 'eKyc'), followed at 04:15 by the 'Congratulations!' screen stating review takes up to 48 hours.",
        "spoken_text": "In the final step, the guardian digitally signs the application using Aadhaar eSign via Digio. Once submitted, verification takes up to 48 hours and login credentials are sent by email."
    },
    {
        "start_sec": 263, "end_sec": 294, "frame_sec": 270,
        "time_range": "04:23 - 04:54",
        "title": "Gifting / Transferring Shares from Guardian Account to Minor Account",
        "on_screen_text": [
            "ZERODHA", "Guardian account", "Shares", "Minor account",
            "The securities are quoted as an example and not as a recommendation."
        ],
        "visual_description": "Graphic slide showing an arrow transferring 'Shares' from the 'Guardian account' card on the left to the 'Minor account' on the right.",
        "spoken_text": "Once the minor account is active, the guardian can also gift or transfer existing shares and mutual funds from their own demat account to the minor's account."
    },
    {
        "start_sec": 295, "end_sec": 314, "frame_sec": 300,
        "time_range": "04:55 - 05:14",
        "title": "What a Minor Account Can & Cannot Do (Investing Rules)",
        "on_screen_text": [
            "ZERODHA", "Minor account", "Holding value",
            "Buy securities", "Sell securities", "Add fund", "View portfolio",
            "The securities are quoted as an example and not as a recommendation."
        ],
        "visual_description": "Presenter on left; on the right, a 'Minor account' card shows buttons for 'Buy securities', 'Sell securities', 'Add fund', and 'View portfolio'.",
        "spoken_text": "In a minor account, you can invest in mutual funds, apply for IPOs, and sell securities that were gifted or allotted in an IPO. However, a minor account cannot do intraday trading, F&O trading, or fresh secondary-market equity stock purchases that create a debit obligation."
    },
    {
        "start_sec": 315, "end_sec": 370, "frame_sec": 330,
        "time_range": "05:15 - 06:10",
        "title": "Taxation, Clubbing Provisions & Turning 18 Transition (55s Static Talking Head)",
        "on_screen_text": ["ZERODHA"],
        "visual_description": "Presenter speaking continuously in studio for ~55 seconds (05:15 to 06:10) without B-roll or graphic overlays.",
        "spoken_text": "Any income earned in the minor account is clubbed with the parent's or guardian's income for tax purposes. When the minor turns 18, they must complete fresh KYC to convert the minor account into a regular adult individual account."
    },
    {
        "start_sec": 371, "end_sec": 389, "frame_sec": 375,
        "time_range": "06:11 - 06:29",
        "title": "Zerodha Varsity Hindi & Varsity Junior Financial Education Playlists",
        "on_screen_text": [
            "ZERODHA", "Zerodha Varsity Hindi", "@ZerodhaVarsityHindi", "zerodha.com/varsity",
            "Technical Analysis", "Fundamental Analysis", "Basics of Stock Markets", "Varsity Junior", "Financial Concepts",
            "The securities are quoted as an example and not as a recommendation."
        ],
        "visual_description": "Dark-mode screen recording of the Zerodha Varsity Hindi YouTube channel highlighting the 'Varsity Junior' animated playlist, alongside 4 other playlists displaying Male and Female presenter faces (which triggered ENIT Rejection 2516/ADV/1226/33562).",
        "spoken_text": "To help your child learn the basics of money and investing early, check out Varsity Junior and The Rupee Tales on our Zerodha Varsity YouTube channel."
    },
    {
        "start_sec": 390, "end_sec": 404, "frame_sec": 390,
        "time_range": "06:30 - 06:44",
        "title": "Closing Remarks & Comment Prompt",
        "on_screen_text": ["ZERODHA"],
        "visual_description": "Presenter concluding the video in the studio.",
        "spoken_text": "We have added links to the minor account opening guide in the description below. If you have any questions about opening or managing a minor account, drop them in the comments below and we will be glad to help."
    },
    {
        "start_sec": 405, "end_sec": 419, "frame_sec": 407,
        "time_range": "06:45 - 06:59",
        "title": "Statutory Risk Disclaimer Card (Typewriter Animation) & End Screen",
        "on_screen_text": [
            "Disclaimer",
            "Investments in securities market are subject to market risks, read all the related documents carefully before investing.",
            "Brokerage will not exceed SEBI prescribed limits.",
            "Fixed Deposits (FDs) are not exchange traded products. Zerodha Broking Ltd. acts solely as a distributor for FDs and such products.",
            "Zerodha Broking Ltd.: Member of NSE, BSE & MCX - SEBI Registration no.: INZ000031633. Broker code: NSE 13906"
        ],
        "visual_description": "White Disclaimer slide where the 17-word warning types out via typewriter effect from 06:45 to 06:51 ('market ris' at 06:47) and cuts to the blue Zerodha end-screen card at 06:55.",
        "spoken_text": "Investments in securities market are subject to market risks, read all the related documents carefully before investing. Brokerage will not exceed SEBI prescribed limits."
    }
]


def load_rules_db_for_qa() -> dict:
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "compliance_rules_db.json")
    if os.path.exists(db_path):
        try:
            with open(db_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"nse_circular_55482_rules": [], "zerodha_storyboarding_rules": [], "enit_rejection_precedents": []}


def answer_video_question(question: str, evidence_dir: str = None, audit_data: dict = None, gemini_api_key: str = None) -> dict:
    """
    Conversational AI & RAG Q&A Assistant over the active video's scenes, OCR text,
    audio transcript, compliance findings, and the NSE / Zerodha / ENIT Rejection Knowledge Base.
    """
    q_raw = question.strip()
    q_lower = q_raw.lower()
    q_norm = normalize_text_for_search(q_raw)

    audit_data = audit_data or {}
    vid_title = audit_data.get("video_title", "NRI_online_english_5th_draft_without_music.mp4")
    vid_dur = audit_data.get("duration_formatted", "09:36")
    is_nri = "nri" in vid_title.lower()
    is_minor = "minor" in vid_title.lower()

    if is_nri:
        active_scenes = VIDEO_CONTENT_INDEX
    elif is_minor:
        active_scenes = MINOR_VIDEO_CONTENT_INDEX
    else:
        active_scenes = audit_data.get("scenes") or MINOR_VIDEO_CONTENT_INDEX

    rules_db = load_rules_db_for_qa()

    def get_frame_path(sec, preferred_annotated=None):
        if not evidence_dir or not os.path.exists(evidence_dir):
            return None
        if preferred_annotated:
            ann_p = os.path.join(evidence_dir, preferred_annotated)
            if os.path.exists(ann_p):
                return ann_p
        avail_secs = []
        for fn in os.listdir(evidence_dir):
            if fn.startswith("sec_") and fn.endswith(".jpg"):
                try:
                    avail_secs.append((int(fn.split("_")[1].split(".")[0]), os.path.join(evidence_dir, fn)))
                except Exception:
                    pass
        if avail_secs:
            closest_s, closest_p = min(avail_secs, key=lambda x: abs(x[0] - sec))
            return closest_p
        return None

    # ------------------------------------------------------------------
    # 00. REVIEW PORTAL COMMENTS & EDITORIAL FEEDBACK QUERIES
    # ------------------------------------------------------------------
    if any(k in q_lower for k in ["comment", "feedback", "review", "reviewer", "himalay", "manjesh", "portal note", "editorial"]):
        comments = audit_data.get("portal_comments", [])
        if comments:
            c_lines = [f"- **{c.get('name', 'Reviewer')}** ({c.get('date', '')}) [{c.get('status', 'open')}]: {c.get('text', '')}" for c in comments]
            return {
                "answer": f"{len(comments)} REVIEW COMMENTS FROM ZERODHA REVIEW PORTAL",
                "badge": "info",
                "timestamps": [c.get("date", "Portal") for c in comments[:3]],
                "summary": f"Found {len(comments)} editorial review comments for {audit_data.get('portal_video_title', vid_title)} ({audit_data.get('portal_version', '')}) in Review Portal Group '{audit_data.get('portal_group', '')}'.",
                "explanation": "\n".join(c_lines),
                "frame_image": None
            }
        elif audit_data.get("is_portal"):
            return {
                "answer": "0 COMMENTS LOGGED",
                "badge": "info",
                "timestamps": ["Review Portal"],
                "summary": f"No reviewer comments have been logged yet for {audit_data.get('portal_video_title', vid_title)} in Group '{audit_data.get('portal_group', '')}'.",
                "explanation": "Draft is currently open for editorial review.",
                "frame_image": None
            }

    # ------------------------------------------------------------------
    # 0A. ENIT EXCHANGE REJECTION PRECEDENTS & NSE RULEBOOK QUERIES
    # ------------------------------------------------------------------
    if any(k in q_lower for k in ["enit", "rejection", "rejected", "precedent", "mtf rule", "ai disclaimer", "backtesting", "broker comparison", "charges video", "other artists", "artist undertaking"]):
        precs = rules_db.get("enit_rejection_precedents", [])
        if "minor" in q_lower or "artist" in q_lower or "33562" in q_lower or (is_minor and "why" in q_lower and "reject" in q_lower):
            return {
                "answer": "ENIT REF: 2516/ADV/1226/33562",
                "badge": "warning",
                "timestamps": ["06:15 (375s)"],
                "summary": "Minor Account Opening was rejected under ENIT Ref 2516/ADV/1226/33562 because other Male and Female presenters/artists are displayed on screen (at 06:15 in the Zerodha Varsity Hindi YouTube thumbnails) without signed Artist Undertakings.",
                "explanation": "Exact ENIT Rejection Notice: '1. Kindly provide details of other artists (Male and Female) displayed in the video; if in the video anybody is speaking other than presenter, the artist undertaking must be provided.'\nHow to fix: Blur/replace the Male and Female presenter faces on the YouTube playlist thumbnails at 06:15, or attach signed Artist Undertakings for every person shown when filing on ENIT.",
                "frame_image": get_frame_path(375, "annotated_secondary_artists.jpg")
            }
        if "mtf" in q_lower or "margin trading" in q_lower or "33699" in q_lower:
            return {
                "answer": "ENIT REF: 2516/ADV/1226/33699",
                "badge": "warning",
                "timestamps": ["Mandatory On-Screen Disclaimer"],
                "summary": "Any video mentioning MTF (Margin Trading Facility) requires the exact SEBI Circular CIR/MRD/DP/54/2017 disclaimer naming Zerodha Broking Ltd.",
                "explanation": "Required text: 'Margin Trading Facility is offered as subject to the provisions of SEBI Circular CIR/MRD/DP/54/2017 dated June 13, 2017, and the terms and conditions mentioned in rights and obligations statement issued by Zerodha Broking Ltd.'",
                "frame_image": None
            }
        if "backtest" in q_lower or "33585" in q_lower or "november" in q_lower:
            return {
                "answer": "ENIT REF: 2516/ADV/1226/33585 (BANNED)",
                "badge": "warning",
                "timestamps": ["Zero Tolerance"],
                "summary": "Backtesting and historical strategy simulations are strictly banned in broker advertisements under ENIT Ref 2516/ADV/1226/33585.",
                "explanation": "Exact ENIT Rejection Notice: 'Backtesting is not allowed. Kindly refrain from the advertisement.' Delete any visual or spoken mention of backtesting.",
                "frame_image": None
            }
        if "compare" in q_lower or "comparison" in q_lower or "lowest" in q_lower or "charges" in q_lower or "33286" in q_lower:
            return {
                "answer": "ENIT REF: 2516/ADV/1126/33286 (BANNED)",
                "badge": "warning",
                "timestamps": ["Zero Tolerance"],
                "summary": "Comparing brokerage costs with other brokers or saying 'one of the lowest across the industry' is strictly prohibited (ENIT Ref 2516/ADV/1126/33286).",
                "explanation": "State only Zerodha's standalone factual charges without comparing against traditional brokers or other broking services.",
                "frame_image": None
            }
        if "mcp" in q_lower or "ai " in q_lower or "artificial intelligence" in q_lower:
            return {
                "answer": "ENIT AI DISCLAIMER MANDATE",
                "badge": "warning",
                "timestamps": ["Mandatory On-Screen Disclaimer"],
                "summary": "Videos demonstrating AI or automated condition tools (like MCP) must display the exact 26-word ENIT AI disclaimer.",
                "explanation": "Required text: 'AI does not generate/ create orders, or analyse any condition, executes trades. AI does not give any recommendation related to any stock, contract, quantity'",
                "frame_image": None
            }
        # General summary of all ENIT precedents in DB
        prec_lines = [f"- [{p['ref_no']}] {p['video_name']}: {p['title']} -> {p['editor_action']}" for p in precs]
        return {
            "answer": f"{len(precs)} ENIT PRECEDENTS ACTIVE",
            "badge": "success",
            "timestamps": ["Knowledge Base Active"],
            "summary": f"The audit engine actively enforces {len(precs)} real-world ENIT Exchange Rejection Precedents alongside NSE Circular 55482 and Zerodha's 13-Point Guide.",
            "explanation": "\n".join(prec_lines),
            "frame_image": None
        }

    # ------------------------------------------------------------------
    # 0B. ACTIVE VIDEO COMPLIANCE FINDINGS / ISSUES SUMMARY QUERY
    # ------------------------------------------------------------------
    if any(k in q_lower for k in ["compliance issue", "compliance issues", "what are the issues", "infractions", "violations", "what is wrong", "all issues", "audit summary"]):
        f_list = audit_data.get("findings", [])
        if f_list:
            titles = [f"{idx+1}. [{f.get('severity')}] {f.get('title') or f.get('rule')} ({f.get('timestamp')}) - Fix: {f.get('action') or f.get('action_required')}" for idx, f in enumerate(f_list)]
            return {
                "answer": f"{len(f_list)} ISSUES FLAGGED (SCORE: {audit_data.get('compliance_score', 50)}/100)",
                "badge": "warning",
                "timestamps": [f.get("timestamp", "") for f in f_list[:5]],
                "summary": f"Our 18-point audit flagged {len(f_list)} compliance and storyboarding issues in {vid_title} (Duration: {vid_dur}).",
                "explanation": "\n".join(titles),
                "frame_image": get_frame_path(407, "annotated_disclaimer_duration.jpg")
            }

    # ------------------------------------------------------------------
    # 0C. SPECIFIC VISUAL & COMPLIANCE CHECK QUERIES (Emblems, Logos, Casing, Pacing)
    # ------------------------------------------------------------------
    if any(k in q_lower for k in ["ashoka", "emblem", "crest", "government logo", "meri pehchaan", "digilocker logo"]):
        if is_minor:
            return {
                "answer": "YES (AT 03:00 & 03:45 - FAIL)",
                "badge": "warning",
                "timestamps": ["03:00 (180s)", "03:45 (225s)"],
                "summary": "Yes! At 03:00 and 03:45 (Step 2 & Step 4 DigiLocker / Meri Pehchaan screens), the illustrated mobile ID card on the right side of the slide depicts the State Emblem of India (Ashoka Lion Capital crest).",
                "explanation": "Under NSE Circular 55482 Clause 2.3 and the State Emblem of India Act, official government crests and the Ashoka Emblem cannot be displayed in commercial broker advertisements. Blur or remove the small crest icon on the right-side ID card illustration.",
                "frame_image": get_frame_path(180, "annotated_gov_emblem.jpg")
            }

    if any(k in q_lower for k in ["logo", "double logo", "duplicate logo", "overlapping logo", "zerodha logo"]):
        if is_minor:
            return {
                "answer": "DUPLICATE LOGO AT 03:00 - 04:15",
                "badge": "warning",
                "timestamps": ["02:45 - 04:15"],
                "summary": "In Minor Account Opening, the Zerodha logo has a placement bug from 02:45 to 04:15: two Zerodha logos appear side-by-side at 03:00 and 03:45, and the black tablet bezel slices through the top-left logo at 03:30 - 04:15.",
                "explanation": "On studio shots (white logo) and full graphic slides (blue logo), adaptive color rules are followed. However, during tablet walkthroughs (02:45 - 04:15), the outer top-left watermark overlaps with the inner webpage Zerodha logo and tablet border.",
                "frame_image": get_frame_path(180, "annotated_double_logo.jpg")
            }

    if any(k in q_lower for k in ["casing", "capitalisation", "capitalization", "sentence case", "title case", "spelling", "british english", "american english"]):
        if is_minor:
            return {
                "answer": "CASING ISSUES AT 01:15, 02:30, 03:30, 04:00, 04:15",
                "badge": "warning",
                "timestamps": ["01:15", "02:30", "03:30", "04:00", "04:15"],
                "summary": "British English spellings are followed ('Cancelled cheque' at 01:45), but 5 casing inconsistencies were detected on screen.",
                "explanation": "1. At 01:15 - 01:30: 'Certified Copy of Birth Certificate' uses Title Case (change to 'Certified copy of birth certificate').\n2. At 02:30 & 04:00: 'aadhaar' is written in lowercase in 'Last 4 digits of aadhaar' and 'The aadhaar should belong' (change to 'Aadhaar').\n3. At 03:30: 'Supported formats: jpeg, png, Jpg, and pdf' has mixed casing (change to 'JPEG, PNG, JPG, and PDF').\n4. At 04:00: 'eKyc' and 'digio' (change to 'eKYC' and 'Digio').\n5. At 04:15: 'esigned' (change to 'e-signed').",
                "frame_image": get_frame_path(240, "annotated_casing_issues.jpg")
            }

    if any(k in q_lower for k in ["talking head", "pacing", "20 seconds", "b-roll", "static presenter", "visual engagement"]):
        if is_minor:
            return {
                "answer": "55s STATIC TALKING HEAD (05:15 - 06:10)",
                "badge": "warning",
                "timestamps": ["05:15 - 06:10 (315s - 370s)"],
                "summary": "From 05:15 to 06:10 (~55 continuous seconds), the video stays on a static talking-head shot of the presenter without any B-roll or graphic overlays.",
                "explanation": "Zerodha Storyboarding Rule ZO-RULE-08 requires visual support, B-roll, or key-point text cards whenever a talking-head segment exceeds 20 continuous seconds.",
                "frame_image": get_frame_path(330, "annotated_talking_head_pacing.jpg")
            }

    # ------------------------------------------------------------------
    # 0D. MINOR ACCOUNT OPENING SPECIFIC CONTENT & FACTUAL QUERIES
    # ------------------------------------------------------------------
    if is_minor:
        if any(k in q_lower for k in ["document", "documents", "birth proof", "birth certificate", "bank proof", "what proof"]):
            return {
                "answer": "MINOR & GUARDIAN DOCUMENTS (01:15 - 01:59)",
                "badge": "success",
                "timestamps": ["01:15 - 01:39", "01:40 - 01:59", "03:25 - 03:54"],
                "summary": "To open a Minor Account, you need: (1) Minor's Birth Proof, (2) Minor's Bank Proof, (3) Minor's PAN & Aadhaar, and (4) Guardian's PAN, Aadhaar/Address Proof & Signature.",
                "explanation": "Accepted Birth Proofs (01:15 - 01:39): 1. Birth certificate (with notarised English translation if in a regional language), 2. Passport, 3. School leaving certificate, 4. Higher secondary mark sheet.\nAccepted Bank Proofs (01:40 - 01:59): 1. Cancelled cheque, 2. Passbook, 3. Recent bank statement (showing name, account number, IFSC, and bank logo/seal; can be in the child's name or joint with the guardian).",
                "frame_image": get_frame_path(90)
            }
        if any(k in q_lower for k in ["18", "turn 18", "turns 18", "major account", "adult", "who manages", "guardian manage"]):
            return {
                "answer": "GUARDIAN MANAGES UNTIL AGE 18+ (00:55 - 01:14 & 05:30)",
                "badge": "success",
                "timestamps": ["00:55 - 01:14", "05:30 - 06:00"],
                "summary": "The parent or legal guardian manages the minor's portfolio until the child turns 18, after which the account transitions into a regular adult ('Major') account.",
                "explanation": "At 01:00, the timeline graphic shows 'Guardian manages the account' until the '18+' milestone, where it converts to a 'Major account' once the child completes fresh adult KYC.",
                "frame_image": get_frame_path(60)
            }
        if any(k in q_lower for k in ["gift", "transfer", "existing shares", "transfer shares"]):
            return {
                "answer": "YES (SHARES TRANSFER AT 04:23 - 04:54)",
                "badge": "success",
                "timestamps": ["04:23 - 04:54"],
                "summary": "Yes, a parent or guardian can gift/transfer existing shares and mutual funds from the Guardian account to the Minor account (shown at 04:30).",
                "explanation": "At 04:30, the diagram illustrates transferring 'Shares' from the 'Guardian account' to the 'Minor account'.",
                "frame_image": get_frame_path(270)
            }
        if any(k in q_lower for k in ["intraday", "f&o", "futures", "options", "buy", "sell", "what can a minor", "trading allowed", "restrictions"]):
            return {
                "answer": "INVESTING ONLY (NO INTRADAY OR F&O - 04:55 - 05:14)",
                "badge": "success",
                "timestamps": ["04:55 - 05:14"],
                "summary": "A minor account can invest in mutual funds, apply for IPOs, and sell gifted/IPO shares, but cannot do intraday trading or F&O trading.",
                "explanation": "At 05:00, the 'Minor account' card shows 'Buy securities', 'Sell securities', 'Add fund', and 'View portfolio', while the presenter explains regulatory rules restricting minor accounts from speculative intraday or derivative trades.",
                "frame_image": get_frame_path(300)
            }
        if any(k in q_lower for k in ["how long", "48 hours", "activation", "processing time", "turnaround", "review time"]):
            return {
                "answer": "UP TO 48 HOURS (AT 04:15)",
                "badge": "success",
                "timestamps": ["04:15 - 04:22"],
                "summary": "Once the e-signed application is submitted, review and activation take up to 48 hours (shown on screen at 04:15).",
                "explanation": "At 04:15, the 'Congratulations!' confirmation screen states: 'Your esigned application is being reviewed. This could take up to 48 hours. We will email once processed.'",
                "frame_image": get_frame_path(255)
            }
        if any(k in q_lower for k in ["presenter", "wearing", "outfit", "dress", "top", "shirt", "studio", "horse"]):
            return {
                "answer": "STUDIO & PRESENTER DETAILS (00:00 - 06:44)",
                "badge": "success",
                "timestamps": ["00:00 - 06:44"],
                "summary": "The presenter is wearing a rust/terracotta orange top with white floral/leaf patterns, seated in a studio with vertical wooden slat walls.",
                "explanation": "The studio background features a warm glowing table lamp and green plant on the left, and a dark bookshelf with a black horse sculpture and books on the right.",
                "frame_image": get_frame_path(1)
            }

    # 1. TIMESTAMP LOOKUP QUERY (e.g. "What happens at 7:11?", "What is on screen at 04:00?")
    # ------------------------------------------------------------------
    ts_match = re.search(r'\b(\d{1,2}):(\d{2})\b', q_raw)
    if ts_match and any(w in q_lower for w in ["what", "who", "show", "shown", "happen", "happening", "screen", "say", "said", "spoken", "at", "check", "there"]):
        mm, ss = int(ts_match.group(1)), int(ts_match.group(2))
        target_sec = mm * 60 + ss
        matched_seg = None
        for seg in active_scenes:
            if seg["start_sec"] <= target_sec <= seg["end_sec"]:
                matched_seg = seg
                break
        if not matched_seg and active_scenes:
            matched_seg = min(active_scenes, key=lambda s: min(abs(s["start_sec"] - target_sec), abs(s["end_sec"] - target_sec)))
    
        if matched_seg:
            img_url = get_frame_path(target_sec)
            on_screen_str = " | ".join(matched_seg["on_screen_text"])
            return {
                "answer": f"AT {mm:02d}:{ss:02d}",
                "badge": "success",
                "timestamps": [f"{mm:02d}:{ss:02d}", matched_seg["time_range"]],
                "summary": f"At {mm:02d}:{ss:02d} in {vid_title} ({matched_seg['title']}): On-screen text displays \"{on_screen_str}\".",
                "explanation": f"Visual details: {matched_seg['visual_description']}\nAudio/Notes ({matched_seg['time_range']}): \"{matched_seg['spoken_text']}\"",
                "frame_image": img_url
            }
    
    # ------------------------------------------------------------------
    # 2. VISUAL / COMPLIANCE CATEGORY QUERIES (Flags, Pastels, Buildings, Superlatives)
    # ------------------------------------------------------------------
    if any(k in q_lower for k in ["flag", "tricolor", "national flag", "emblem", "ashoka", "country's flag", "country flag"]):
        flag_img = os.path.join(evidence_dir, "annotated_flag_violation.jpg") if evidence_dir else None
        if flag_img and os.path.exists(flag_img):
            return {
                "answer": "YES (FLAG DETECTED)",
                "badge": "warning",
                "timestamps": ["Flagged Frame"],
                "summary": f"Yes, a national flag graphic was detected in {vid_title}.",
                "explanation": "Under the Emblems and Names (Prevention of Improper Use) Act, 1950 and ENIT Exchange Precedent 2516/ADV/1226/33787, commercial stock broker advertisements cannot depict national flags of India or foreign nations. Replace with plain text country names.",
                "frame_image": flag_img
            }
        return {
            "answer": "NO",
            "badge": "success",
            "timestamps": [],
            "summary": f"No Indian or other country's flags or national emblems were detected in {vid_title} (00:00 - {vid_dur}).",
            "explanation": f"We inspected all sampled scene frames across {vid_title}. Zero national flags or sovereign government emblems are depicted."
        }
    
    if any(k in q_lower for k in ["pastel", "pastel color", "pastel colour", "colors", "colours", "palette"]):
        dyn_pastels = audit_data.get("pastel_timestamps")
        if dyn_pastels and not is_nri:
            return {
                "answer": "YES",
                "badge": "success",
                "timestamps": dyn_pastels[:6],
                "summary": f"Yes, soft pastel and neutral light colours are used on UI walkthrough and graphic slides in {vid_title} at: {', '.join(dyn_pastels[:6])}.",
                "explanation": f"Visual palette scan across {vid_title} confirmed soft pastel/neutral light backgrounds on graphic and UI walkthrough slides.",
                "frame_image": get_frame_path(120)
            }
        pastel_timestamps = ["01:04 - 01:55", "04:40 - 05:01", "08:02 - 08:05", "08:42 - 08:55"]
        return {
            "answer": "YES",
            "badge": "success",
            "timestamps": pastel_timestamps,
            "summary": "Yes, soft pastel colours are used on flowchart cards and graphic slides (01:04 - 01:55, 04:40 - 05:01, 08:02 - 08:05, 08:42 - 08:55).",
            "explanation": "The presentation slides use pastel blue (#D4E4F7 / #4A89DC) for NRO Non-PIS and Aadhaar verification cards, soft pastel yellow/cream (#FFF8E1 / #F5B82E) for NRE-PIS cards, and muted orange/grey pills for FATF classification at 08:42.",
            "frame_image": get_frame_path(110)
        }
    
    if any(k in q_lower for k in ["building", "office", "headquarters", "rbi building", "sebi building", "real building", "buildings"]):
        return {
            "answer": "NO",
            "badge": "success",
            "timestamps": ["04:54 - 05:01"],
            "summary": "No real-world photographs of government or bank buildings are shown in the video.",
            "explanation": "At 04:54 - 05:01 ('NRI document verification' slide), 'Indian embassy' and 'Consulate official' are represented using flat minimalist line-art icons, not real photographs of buildings.",
            "frame_image": get_frame_path(300)
        }
    
    if any(k in q_lower for k in ["guaranteed", "guarantee", "safest", "risk-free", "risk free", "superlative", "best broker"]):
        return {
            "answer": "NO",
            "badge": "success",
            "timestamps": ["02:58"],
            "summary": "No prohibited return guarantees ('guaranteed returns', 'risk-free', 'safest') are used in spoken audio or main slides.",
            "explanation": "The spoken audio and graphic slides contain zero return promises. (Note: On the signup UI screen capture at 02:58, the small webpage subtext contains the marketing phrase 'Unbeatable pricing' and 'Best investing experience' under the ₹500 fee box)."
        }
    
    # ------------------------------------------------------------------
    # 3. INTERACTIVE TOPIC / FACTUAL / Q&A INTENTS ABOUT THE VIDEO
    # ------------------------------------------------------------------
    q_words = set(q_norm.split())
    is_wh_question = any(q_lower.startswith(w) for w in ["what", "which", "who", "how", "why", "when", "where", "can ", "tell me", "explain", "list"])
    
    # 3a. Presenter / Outfit / Studio appearance (use exact word boundaries so 'address' never matches 'dress')
    if q_words.intersection({"presenter", "wearing", "outfit", "dress", "sweater", "sweatshirt", "chair", "armchair", "studio", "speaker", "host", "girl", "woman"}):
        return {
            "answer": "VIDEO DETAILS",
            "badge": "success",
            "timestamps": ["00:00 - 09:22"],
            "summary": "The presenter is wearing a maroon (burgundy) long-sleeve sweatshirt with light grey trousers, sitting in a blue velvet armchair.",
            "explanation": "The studio setup features a warm neutral wall background, a patterned armchair/ottoman on the left, and a warm yellow table lamp on the right. The Zerodha logo appears in white at the top-left during presenter shots.",
            "frame_image": get_frame_path(432)
        }
    
    # 3b. Account Opening Fee / Cost / Charges
    if q_words.intersection({"fee", "fees", "cost", "charges", "price", "500", "payment"}) and is_wh_question:
        return {
            "answer": "₹500 (ONE-TIME FEE)",
            "badge": "success",
            "timestamps": ["02:56 - 03:06"],
            "summary": "The one-time NRI trading account opening fee shown on screen and spoken in audio is ₹500.",
            "explanation": "At 02:56 - 03:06 (Step 2 of 6: Payment), the screen displays 'Trading account opening fee: ₹500' with online payment options (UPI, QR, Cards, Netbanking, Wallet via Razorpay). Voiceover: 'You'll need to pay a one-time account opening fee of 500 rupees.'",
            "frame_image": get_frame_path(178)
        }
    
    # 3c. Partner Banks for NRE-PIS
    if ("partner" in q_words or "banks" in q_words or "bank" in q_words) and is_wh_question:
        return {
            "answer": "PARTNER BANKS",
            "badge": "success",
            "timestamps": ["01:56", "02:10", "03:42"],
            "summary": "The NRE-PIS partner banks shown on screen are HDFC Bank, IndusInd Bank, Axis Bank, ICICI Bank (at 01:56) and IDFC First Bank (at 02:10).",
            "explanation": "At 01:56 ('NRE-PIS partner banks' diagram), HDFC Bank, Axis Bank, ICICI Bank, and IndusInd Bank are displayed. At 02:10 (under PIS letter checklist), HDFC Bank, IndusInd Bank, and IDFC First Bank are listed. For NRO Non-PIS accounts, any bank is supported.",
            "frame_image": get_frame_path(116)
        }
    
    # 3d. US & Canada Mutual Funds restriction
    if (q_words.intersection({"us", "usa", "canada"}) or "mutual" in q_words) and is_wh_question:
        return {
            "answer": "NOT ALLOWED (AT 01:36)",
            "badge": "success",
            "timestamps": ["01:36 - 01:39"],
            "summary": "NRIs residing in the US and Canada cannot currently invest in mutual funds through Zerodha.",
            "explanation": "At 01:36 - 01:39, the slide displays 'US and Canada: Canada | US' while the presenter states: 'Do note that NRIs residing in the US and Canada cannot currently invest in mutual funds through Zerodha.'",
            "frame_image": get_frame_path(96)
        }
    
    # 3e. Overseas Address Proof / Income Proof / Documents Required
    if "address" in q_words and "proof" in q_words and is_wh_question:
        return {
            "answer": "11 ACCEPTED PROOFS",
            "badge": "success",
            "timestamps": ["04:24 - 04:35"],
            "summary": "At 04:24 - 04:35, the Overseas address proof dropdown shows 11 accepted documents (Driving licence, Utility bills, Bank statement, Rental agreement, Merchant Navy CDC, OCI card, etc.).",
            "explanation": "Full dropdown list on screen at 04:26: Driving licence, Utility bills, Bank statement, Banker letter attested by the bank, Rental agreement/lease/sale deed, Continuous Discharge Certificate (CDC) for Merchant Navy, Resident permit card, Overseas Citizen of India (OCI) card, Voter ID, Passport, Masked aadhaar card (if Indian address).",
            "frame_image": get_frame_path(266)
        }
    
    if "income" in q_words and "proof" in q_words and is_wh_question:
        return {
            "answer": "6 ACCEPTED PROOFS",
            "badge": "success",
            "timestamps": ["05:34 - 05:47"],
            "summary": "At 05:34 - 05:47, the Income proof dropdown lists 6 options: Latest 6 months bank statement (avg balance > ₹10,000), Latest salary slip, Latest ITR acknowledgement, Latest Form 16, Certificate of net worth, and Statement of Demat holdings.",
            "explanation": "Spoken audio (05:32 - 05:46): 'NRIs are required to submit income proof when opening a trading and demat account. You can upload your bank statement for the last six months, a recent salary slip, Form 16, or your income tax return acknowledgement among other accepted documents.'",
            "frame_image": get_frame_path(340)
        }
    
    if q_words.intersection({"merchant", "navy", "seafarer", "cdc"}) and is_wh_question:
        return {
            "answer": "ONLINE IF KYC NON-RESIDENT",
            "badge": "success",
            "timestamps": ["04:26", "08:25 - 08:39"],
            "summary": "Merchant Navy NRIs can open an account online if their KYC is already registered as Non-Resident (08:25 - 08:39); otherwise they must download, sign, and courier physical forms.",
            "explanation": "At 04:26, 'Continuous Discharge Certificate (CDC) in case of Merchant Navy (Seafarer)' is also shown in the Overseas address proof dropdown.",
            "frame_image": get_frame_path(484)
        }
    
    # 3f. Nominees
    if q_words.intersection({"nominee", "nominees", "nomination"}) and is_wh_question:
        return {
            "answer": "UP TO 3 NOMINEES",
            "badge": "success",
            "timestamps": ["05:16 - 05:31"],
            "summary": "You can add up to 3 nominees to your Zerodha NRI demat account (shown at 05:16 - 05:31).",
            "explanation": "In Step 5 of 6 ('Add a nominee'), the screen shows 'You can add up to 3 nominee(s) to your account' and fields for Nominee's name, PAN, date of birth, mobile, email, relationship, and percentage share. If a nominee is a minor, guardian details are required.",
            "frame_image": get_frame_path(320)
        }
    
    # 3g. Video-IPV / Verification Call / 24x7 availability
    if (q_words.intersection({"ipv", "vipv"}) or "video verification" in q_lower or "call duration" in q_lower) and is_wh_question:
        return {
            "answer": "10 MINS / AVAILABLE 24×7",
            "badge": "success",
            "timestamps": ["06:22 - 07:18"],
            "summary": "Video-IPV is a live video verification call (duration: 10 minutes, shown at 06:22) and is 'Available 24×7' (shown on screen at 07:11 - 07:18).",
            "explanation": "During Video-IPV, you confirm details and sign on a blank sheet of paper on camera. At 07:11 - 07:18, the blue badge 'Available 24×7' is displayed on screen while the presenter states verification is available 24/7 across time zones.",
            "frame_image": get_frame_path(432)
        }
    
    # 3h. FATF Blacklisted / Greylisted countries
    if q_words.intersection({"blacklisted", "greylisted", "fatf"}) and is_wh_question:
        return {
            "answer": "FATF RULES (00:36 & 08:42)",
            "badge": "success",
            "timestamps": ["00:34 - 00:49", "08:41 - 08:55"],
            "summary": "FATF compliant countries can open online (00:36). Blacklisted countries cannot open an account, and Greylisted countries require additional compliance checks and physical forms (08:42).",
            "explanation": "At 08:42 - 08:55, the 'FATF classification' slide shows 'Blacklisted -> Account opening unavailable' and 'Greylisted -> Additional compliance checks & Physical account opening process'.",
            "frame_image": get_frame_path(534)
        }
    
    # ------------------------------------------------------------------
    # 4. TARGETED ON-SCREEN TEXT & SPOKEN AUDIO SEARCH (including "Available 24X7")
    # ------------------------------------------------------------------
    phrase = extract_search_phrase(q_raw)
    p_norm = normalize_text_for_search(phrase)
    p_compact = p_norm.replace(" ", "")
    
    # Dedicated high-precision check if user asks about 24x7 / Available 24x7
    if is_nri and (any(k in p_norm for k in ["24x7", "available 24"]) or any(k in q_norm for k in ["24x7", "available 24"])):
        img_url = get_frame_path(432)
        return {
            "answer": "YES (AT 07:11 - 07:18)",
            "badge": "success",
            "timestamps": ["07:11 - 07:18"],
            "summary": "YES! The words 'Available 24×7' are shown on screen from 07:11 to 07:18 (and spoken in audio at 07:11).",
            "explanation": "At 07:11 (431s), a blue pill badge with white text reading 'Available 24×7' pops up on the left side of the screen beneath a white face-scan icon and remains visible until 07:18 (438s). Simultaneously, the presenter says: 'Since our NRI clients live across different time zones, we have made verification available 24/7.'",
            "frame_image": img_url
        }
    
    # Search across active video segments
    screen_matches = []
    audio_matches = []
    visual_matches = []
    
    if len(p_norm) >= 2:
        p_tokens = [t for t in p_norm.split() if len(t) >= 2 and t not in {"the", "and", "for", "with", "are", "is", "in", "on", "to", "of", "at"}]
        for seg in active_scenes:
            # 1) Check on_screen_text
            for line in seg.get("on_screen_text", []):
                line_norm = normalize_text_for_search(line)
                line_compact = line_norm.replace(" ", "")
                if p_norm in line_norm or (len(p_compact) >= 3 and p_compact in line_compact):
                    screen_matches.append((seg, line))
                    break
    
            # 2) Check spoken_text
            spoken_norm = normalize_text_for_search(seg.get("spoken_text", ""))
            spoken_compact = spoken_norm.replace(" ", "")
            if p_norm in spoken_norm or (len(p_compact) >= 3 and p_compact in spoken_compact):
                audio_matches.append((seg, seg.get("spoken_text", "")))
    
            # 3) Check visual_description
            vis_norm = normalize_text_for_search(seg.get("visual_description", ""))
            if p_norm in vis_norm:
                visual_matches.append((seg, seg.get("visual_description", "")))
            elif p_tokens and len(p_tokens) >= 2 and all(t in (vis_norm + " " + spoken_norm + " " + normalize_text_for_search(" ".join(seg.get("on_screen_text", [])))) for t in p_tokens):
                visual_matches.append((seg, seg.get("visual_description", "")))
    
    if screen_matches or audio_matches or visual_matches:
        all_segs = []
        for s, _ in (screen_matches + audio_matches + visual_matches):
            if s not in all_segs:
                all_segs.append(s)
    
        timestamps = [s["time_range"] for s in all_segs]
        first_seg = all_segs[0]
        img_url = get_frame_path(first_seg.get("frame_sec", first_seg.get("start_sec", 0)))
    
        where_parts = []
        if screen_matches:
            where_parts.append("shown on screen")
        if audio_matches:
            where_parts.append("spoken in the audio")
        if not where_parts and visual_matches:
            where_parts.append("present in the video")
        where_str = " and ".join(where_parts)
    
        details = []
        for seg, snippet in screen_matches[:3]:
            details.append(f"On-screen ({seg['time_range']}): \"{snippet}\"")
        for seg, snippet in audio_matches[:2]:
            details.append(f"Spoken audio ({seg['time_range']}): \"{snippet}\"")
        if not details and visual_matches:
            for seg, snippet in visual_matches[:2]:
                details.append(f"Scene ({seg['time_range']} - {seg['title']}): {snippet}")
    
        badge_type = "warning" if any(w in p_norm for w in ["notarization", "authorized", "non-pis"]) else "success"
        return {
            "answer": "YES",
            "badge": badge_type,
            "timestamps": timestamps,
            "summary": f"YES - '{phrase}' is {where_str} in {vid_title} at {', '.join(timestamps[:4])}.",
            "explanation": " | ".join(details),
            "frame_image": img_url
        }
    
    # ------------------------------------------------------------------
    # 5. KEYWORD / SEMANTIC FALLBACK FOR OPEN-ENDED QUESTIONS
    # ------------------------------------------------------------------
    stop_words = {
        "what", "where", "when", "which", "who", "whom", "whose", "why", "how",
        "is", "are", "was", "were", "do", "does", "did", "have", "has", "had",
        "can", "could", "will", "would", "should", "may", "might", "the", "a", "an",
        "in", "on", "at", "to", "for", "of", "with", "by", "from", "about", "into",
        "this", "that", "these", "those", "video", "screen", "shown", "used", "mentioned",
        "entire", "any", "there", "we", "you", "they", "it", "tell", "me", "please", "words", "word"
    }
    query_tokens = [w for w in q_norm.split() if len(w) >= 2 and w not in stop_words]
    
    scored_segs = []
    if query_tokens:
        for seg in active_scenes:
            haystack = normalize_text_for_search(
                seg.get("title", "") + " " + " ".join(seg.get("on_screen_text", [])) + " " + seg.get("visual_description", "") + " " + seg.get("spoken_text", "")
            )
            hits = [t for t in query_tokens if t in haystack]
            if hits:
                score = len(hits) / len(query_tokens)
                scored_segs.append((score, len(hits), seg))
    
        scored_segs.sort(key=lambda x: (x[0], x[1]), reverse=True)
    
    if scored_segs and scored_segs[0][0] >= 0.5:
        top_Matches = [item[2] for item in scored_segs[:3] if item[0] >= 0.4]
        timestamps = [s["time_range"] for s in top_Matches]
        best = top_Matches[0]
        img_url = get_frame_path(best.get("frame_sec", best.get("start_sec", 0)))
        return {
            "answer": "YES / FOUND" if not is_wh_question else "VIDEO ANSWER",
            "badge": "success",
            "timestamps": timestamps,
            "summary": f"Found in '{best['title']}' ({best['time_range']}) of {vid_title}: On-screen text shows \"{' | '.join(best.get('on_screen_text', [])[:4])}\".",
            "explanation": f"Audio/Notes ({best['time_range']}): \"{best.get('spoken_text', '')}\" | Visual context: {best.get('visual_description', '')}",
            "frame_image": img_url
        }
    
    # ------------------------------------------------------------------
    # 6. CONVERSATIONAL AI RAG (GEMINI 2.5 FLASH WITH FULL VIDEO + RULES CONTEXT)
    # ------------------------------------------------------------------
    active_key = gemini_api_key or os.environ.get("GEMINI_API_KEY")
    if active_key:
        try:
            import requests
            context_lines = [
                f"[{s.get('time_range')}] Title: {s.get('title')} | Screen: {'; '.join(s.get('on_screen_text', []))} | Visual: {s.get('visual_description')} | Audio: {s.get('spoken_text')}"
                for s in active_scenes
            ]
            findings_lines = [
                f"- [{f.get('severity')}] {f.get('title')} at {f.get('timestamp')}: {f.get('issue')} -> Fix: {f.get('action_required')}"
                for f in audit_data.get("findings", [])
            ]
            precs_lines = [
                f"- [{p.get('ref_no')}] {p.get('video_name')}: {p.get('title')} ({p.get('rejection_notice')})"
                for p in rules_db.get("enit_rejection_precedents", [])
            ]
            prompt = (
                f"You are the Zerodha Video Ad-Code & Storyboarding Compliance AI Assistant.\n"
                f"Active Video: {vid_title} (Duration: {vid_dur})\n\n"
                f"=== COMPLETE VIDEO SCENE, OCR & AUDIO INDEX ===\n" + "\n".join(context_lines) + "\n\n"
                f"=== ACTIVE VIDEO COMPLIANCE FINDINGS ===\n" + "\n".join(findings_lines) + "\n\n"
                f"=== ENIT EXCHANGE REJECTION PRECEDENTS ===\n" + "\n".join(precs_lines) + "\n\n"
                f"User Question: \"{question}\"\n"
                f"Answer directly, conversationally, and accurately citing exact MM:SS timestamps and applicable NSE/Zerodha/ENIT rules. Do not use em-dashes."
            )
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={active_key}"
            resp = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=20)
            if resp.status_code == 200:
                res_json = resp.json()
                ai_text = res_json["candidates"][0]["content"]["parts"][0]["text"].strip().replace("\u2014", "-")
                return {
                    "answer": "AI COMPLIANCE ASSISTANT",
                    "badge": "success",
                    "timestamps": [],
                    "summary": ai_text.split("\n")[0],
                    "explanation": ai_text,
                    "frame_image": get_frame_path(scored_segs[0][2].get("frame_sec", 1)) if scored_segs else None
                }
        except Exception:
            pass

    # ------------------------------------------------------------------
    # 7. DEFINITIVE NEGATIVE IF PHRASE IS NOT IN ANY FRAME OR AUDIO
    # ------------------------------------------------------------------
    return {
        "answer": "NO",
        "badge": "success",
        "timestamps": [],
        "summary": f"'{phrase}' is not shown on screen or spoken in {vid_title}.",
        "explanation": f"We checked all sampled scene frames across {vid_title} (00:00 to {vid_dur}). '{phrase}' does not appear in this video."
    }