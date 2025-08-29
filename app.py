import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI
from datetime import datetime
import base64
import logging
import sys
import uuid

# App title and configuration MUST be first Streamlit command
st.set_page_config(
    page_title="Zolvit - Legal Notice Generator",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app_log.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("LegalNoticeGenerator")

# Generate a session ID for tracking
if 'session_id' not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
    logger.info(f"New session started: {st.session_state.session_id}")

# Load environment variables
load_dotenv()
logger.info("Environment variables loaded")

# Try different ways to get the API key
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    # Try reading directly from .env file as backup
    try:
        with open('.env', 'r') as f:
            for line in f.readlines():
                if line.startswith('OPENAI_API_KEY='):
                    api_key = line.split('=')[1].strip()
                    break
        logger.info("API key read directly from .env file")
    except Exception as e:
        logger.error(f"Error reading .env file: {str(e)}")

# Initialize OpenAI client
if api_key:
    client = OpenAI(api_key=api_key)
    logger.info("OpenAI client initialized successfully")
else:
    logger.error("Failed to load OpenAI API key")
    st.error("⚠️ OpenAI API key not found. Please check your .env file.")
    # For development/testing only - use a dummy client
    client = None

# Custom CSS
def local_css():
    st.markdown("""
    <style>
        .main-header {
            font-size: 3rem !important;
            font-weight: 700 !important;
            color: white !important;
            margin-bottom: 0 !important;
        }
        .sub-header {
            font-size: 1.2rem !important;
            color: #f0f2f6 !important;
            margin-bottom: 2rem !important;
        }
        .step-header {
            font-size: 2.5rem !important;
            font-weight: 600 !important;
            margin-bottom: 1rem !important;
        }
        .step-subheader {
            font-size: 1.2rem !important;
            color: #4d4d4d !important;
            margin-bottom: 2rem !important;
        }
        .big-button {
            font-size: 1.2rem !important;
            padding: 0.8rem 1.5rem !important;
            border-radius: 10px !important;
            margin: 1rem 0 !important;
            width: 100% !important;
        }
        .yellow-button {
            background-color: #FFD43B !important;
            color: black !important;
        }
        .blue-button {
            background-color: #1E88E5 !important;
            color: white !important;
        }
        .notice-option {
            padding: 1.5rem !important;
            border: 1px solid #e0e0e0 !important;
            border-radius: 10px !important;
            margin: 0.5rem 0 !important;
            text-align: center !important;
            cursor: pointer !important;
        }
        .notice-option:hover {
            background-color: #f5f5f5 !important;
        }
        .chat-message {
            padding: 1rem !important;
            border-radius: 10px !important;
            margin-bottom: 1rem !important;
        }
        .user-message {
            background-color: #E3F2FD !important;
        }
        .bot-message {
            background-color: #F5F5F5 !important;
        }
        .stButton > button {
            width: 100% !important;
        }
        .numbered-circle {
            background-color: #1E88E5;
            color: white;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            margin: 0 auto 1rem auto;
        }
        .logo-text {
            font-size: 2rem;
            font-weight: bold;
            display: inline-block;
        }
        .logo-text span.yellow {
            color: #FFD43B;
        }
        .logo-text span.blue {
            color: #1E88E5;
        }
        .speak-lawyer-btn {
            background-color: #E3F2FD !important;
            color: #1E88E5 !important;
            padding: 0.5rem 1rem !important;
            border-radius: 5px !important;
            font-weight: bold !important;
            border: none !important;
            cursor: pointer !important;
        }
        .dark-bg {
            background-color: #13294B;
            padding: 3rem 1rem;
            border-radius: 0;
            text-align: center;
        }
        .white-bg {
            background-color: white;
            padding: 3rem 1rem;
            border-radius: 0;
            text-align: center;
        }
        .suggestion-bullet {
            margin-bottom: 0.5rem;
        }
        /* Header area with absolute positioning for fixed elements */
        .header-container {
            position: relative;
            width: 100%;
            height: 80px;
            background-color: #13294B;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        /* Centered logo */
        .centered-logo {
            position: absolute;
            left: 50%;
            transform: translateX(-50%);
        }
        /* Top navigation buttons */
        .top-nav-button {
            position: absolute;
            right: 20px;
        }
    </style>
    """, unsafe_allow_html=True)
    logger.info("Applied custom CSS")

# Initialize session state
def init_session_state():
    logger.info("Initializing session state")
    if 'page' not in st.session_state:
        st.session_state.page = 'home'
        logger.info("Set initial page to 'home'")
    if 'notice_type' not in st.session_state:
        st.session_state.notice_type = None
    if 'sender_type' not in st.session_state:
        st.session_state.sender_type = None
    if 'generated_notice' not in st.session_state:
        st.session_state.generated_notice = None
    if 'notice_updated' not in st.session_state:
        st.session_state.notice_updated = False
    logger.info("Session state initialization complete")

# Logo
def display_logo():
    # Use a more balanced column layout for proper centering
    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        # Center the logo text with CSS
        st.markdown('''
        <div style="display: flex; justify-content: center; width: 100%;">
            <div class="logo-text"><span class="yellow">Z</span><span class="blue">olvit</span></div>
        </div>
        ''', unsafe_allow_html=True)
    
    # Move the "Speak to a Lawyer" button to the right side
    # Place this in the header area, not within columns
    st.markdown('''
    <div style="position: absolute; top: 20px; right: 20px;">
        <button class="speak-lawyer-btn">Speak to a Lawyer</button>
    </div>
    ''', unsafe_allow_html=True)


# Sample templates for demonstration when API is unavailable
SAMPLE_TEMPLATES = {
    'Recovery of Money': {
        'Individual': """
LEGAL NOTICE

Date: [DATE]
Reference: [REFERENCE NUMBER]

From:
[SENDER NAME]
[SENDER ADDRESS]
[CONTACT INFO]

To:
[RECIPIENT NAME]
[RECIPIENT ADDRESS]

Subject: Legal Notice for Recovery of Money

Dear Sir/Madam,

This notice is being sent on behalf of [SENDER NAME] regarding the outstanding payment of [AMOUNT] which was due on [DATE].

Despite multiple reminders, you have failed to repay the borrowed amount as agreed upon. The details of the transaction are as follows:

1. Amount borrowed: [AMOUNT]
2. Date of borrowing: [DATE]
3. Agreed repayment date: [DATE]
4. [SPECIFIC DETAILS]

You are hereby called upon to repay the entire outstanding amount of [AMOUNT] within 30 days from the receipt of this notice, failing which my client will be constrained to initiate appropriate legal proceedings against you for the recovery of the said amount along with interest and legal costs.

This notice is being sent to you to provide an opportunity to settle this matter amicably before legal action is taken.

Yours sincerely,

[SENDER NAME]
        """,
        'Company': """
LEGAL NOTICE

Date: [DATE]
Reference: [REFERENCE NUMBER]

From:
[SENDER NAME]
[SENDER ADDRESS]
[CONTACT INFO]

To:
[RECIPIENT NAME]
[RECIPIENT ADDRESS]

Subject: Legal Notice for Recovery of Outstanding Payment

Dear Sir/Madam,

This notice is being sent on behalf of [SENDER NAME] regarding the outstanding payment of [AMOUNT] which was due on [DATE] against Invoice No. [SPECIFIC DETAILS].

Despite multiple reminders and the expiry of the credit period, you have failed to clear the outstanding amount. The details of the transaction are as follows:

1. Invoice Number: [SPECIFIC DETAILS]
2. Invoice Date: [DATE]
3. Amount Due: [AMOUNT]
4. Due Date: [DATE]
5. Services/Goods Provided: [SPECIFIC DETAILS]

You are hereby called upon to clear the entire outstanding amount of [AMOUNT] within 15 days from the receipt of this notice, failing which our client will be constrained to initiate appropriate legal proceedings against you for the recovery of the said amount along with interest at the rate of 18% per annum and legal costs.

This notice is being sent to you to provide an opportunity to settle this matter amicably before legal action is taken.

Yours sincerely,

[SENDER NAME]
        """
    }
}

# Generate basic notice template
def generate_basic_notice(notice_type, sender_type):
    logger.info(f"Generating basic notice template for type: {notice_type}, sender: {sender_type}")
    
    # If client is not available, use sample templates
    if client is None:
        logger.warning("Using sample template as OpenAI client is not available")
        # Default to Recovery of Money if the requested type is not in samples
        notice_type_key = notice_type if notice_type in SAMPLE_TEMPLATES else 'Recovery of Money'
        sender_type_key = sender_type if sender_type in SAMPLE_TEMPLATES[notice_type_key] else 'Individual'
        return SAMPLE_TEMPLATES[notice_type_key][sender_type_key]
    
    # Basic case details based on notice type
    basic_case_details = {
        'Recovery of Money': "The sender is owed money which has not been repaid despite multiple reminders.",
        'Property / Tenancy': "The property agreement has been violated and requires immediate attention.",
        'Cheque Bounce': "A cheque issued by the recipient has been dishonored by the bank.",
        'Family Matter': "This pertains to a family dispute that requires legal intervention."
    }.get(notice_type, "A legal matter requiring formal notice.")
    
    # Create prompt for a basic template
    prompt = f"""
    Generate a basic professional legal notice template with the following details:
    
    Type of Notice: {notice_type}
    Sender Type: {sender_type}
    
    Basic Case: {basic_case_details}
    
    Create a general template that can be customized further. Include common elements for this type of notice.
    Format with proper headers, date, reference numbers, and all legally required elements.
    Include appropriate legal language, time frames for response, and potential consequences of non-compliance.
    Make it formal and professionally worded.
    Use [SENDER NAME] and [RECIPIENT NAME] as placeholders for actual names.
    Use [SENDER ADDRESS] and [RECIPIENT ADDRESS] as placeholders for actual addresses.
    Use [CONTACT INFO] as a placeholder for contact information.
    Include [SPECIFIC DETAILS] placeholders where case-specific information would be added.
    Include [AMOUNT] placeholders for any monetary values.
    Include [DATE] placeholders for relevant dates.
    """
    
    try:
        logger.info("Making API call to OpenAI for basic notice generation")
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a legal assistant specializing in drafting formal legal notices. Create professional, accurate and legally sound notice templates. Use placeholders for names and specific information."},
                {"role": "user", "content": prompt}
            ]
        )
        notice = response.choices[0].message.content
        logger.info("Successfully generated basic notice template")
        return notice
    except Exception as e:
        logger.error(f"Error generating basic notice: {str(e)}", exc_info=True)
        # Fall back to sample template if API call fails
        logger.warning("Falling back to sample template due to API error")
        notice_type_key = notice_type if notice_type in SAMPLE_TEMPLATES else 'Recovery of Money'
        sender_type_key = sender_type if sender_type in SAMPLE_TEMPLATES[notice_type_key] else 'Individual'
        return SAMPLE_TEMPLATES[notice_type_key][sender_type_key]

# Function to update notice with user details
def update_notice_with_details(query, notice):
    logger.info(f"Processing modification request: {query[:30]}...")
    
    # If client is not available, return notice with simple modifications
    if client is None:
        logger.warning("Using simple modification as OpenAI client is not available")
        # Add the query as a comment at the top of the notice
        modified_notice = f"/* Modification requested: {query} */\n\n{notice}"
        return modified_notice
    
    try:
        logger.info("Making API call to OpenAI for notice modification")
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a legal assistant helping to customize a legal notice template. When the user provides specific details, directly replace the corresponding placeholders in the notice with their information. Make the requested changes with precision and maintain legal accuracy."},
                {"role": "user", "content": f"Original notice template:\n\n{notice}\n\nThe user has provided these details: {query}\n\nPlease update the notice by replacing relevant placeholders with the user's information. If the user specifies amounts, dates, names, or other details that match placeholders like [AMOUNT], [DATE], etc., replace those placeholders with the actual values."}
            ]
        )
        modified_notice = response.choices[0].message.content
        logger.info("Successfully modified notice template")
        return modified_notice
    except Exception as e:
        logger.error(f"Error modifying notice: {str(e)}", exc_info=True)
        st.error(f"Error modifying notice: {e}")
        # Return original notice if modification fails
        return notice

# Function to download text as a file
def get_download_link(text, filename="Legal_Notice.txt", link_text="Download Legal Notice"):
    b64 = base64.b64encode(text.encode()).decode()
    href = f'<a href="data:file/txt;base64,{b64}" download="{filename}">{link_text}</a>'
    return href

# Home page
def home_page():
    logger.info("Displaying home page")
    
    # Create a custom header with better positioning
    st.markdown('''
    <div class="header-container">
        <div class="centered-logo">
            <div class="logo-text"><span class="yellow">Z</span><span class="blue">olvit</span></div>
        </div>
        <div class="top-nav-button">
            <button class="speak-lawyer-btn">Speak to a Lawyer</button>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    # Main content
    st.markdown('<div class="dark-bg">', unsafe_allow_html=True)
    st.markdown('<h1 class="main-header">Create Your Legal Notice<br>with Confidence</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Generate an accurate, professionally-worded legal notice in minutes with our<br>AI-powered tool, backed by legal experts.</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        # Define a callback function for the button
        def on_generate_click():
            logger.info("User clicked 'Generate Notice with AI' button")
            st.session_state.page = 'select_notice_type'
            
        st.button('Generate Notice with AI', key='generate_btn', 
                 help='Start creating your legal notice', 
                 type='primary',
                 on_click=on_generate_click)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Features section
    st.markdown('<div class="white-bg">', unsafe_allow_html=True)
    st.markdown('<h2 class="step-header">Simple, Fast, and Legally Sound</h2>', unsafe_allow_html=True)
    st.markdown('<p class="step-subheader">Our guided process makes creating a legal notice effortless.</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="numbered-circle">1</div>', unsafe_allow_html=True)
        st.markdown('<h3>Select Notice Type</h3>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="numbered-circle">2</div>', unsafe_allow_html=True)
        st.markdown('<h3>Provide Details</h3>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="numbered-circle">3</div>', unsafe_allow_html=True)
        st.markdown('<h3>Download & Send</h3>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # API Key status
    if client is None:
        st.warning("⚠️ OpenAI API key not found. The app will run in demo mode with sample templates.")
    
    # Privacy notice
    st.markdown("""
    ### Privacy Notice
    This tool generates legal notice templates only. We do not collect, store, or process any personal information. 
    When using this tool, please:
    - Do not enter real names, addresses, or contact information
    - Use only case-specific details necessary for creating an appropriate template
    - Replace all placeholders with actual information only after downloading the template
    """)
    logger.info("Home page display complete")

# Select notice type page
def select_notice_type_page():
    logger.info("Displaying notice type selection page")
    st.markdown('<h2 class="step-header">What is this notice about?</h2>', unsafe_allow_html=True)
    st.markdown('<p class="step-subheader">Select the category that best fits your situation.</p>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        def on_money_click():
            logger.info("User selected notice type: Recovery of Money")
            st.session_state.notice_type = 'Recovery of Money'
            st.session_state.page = 'select_sender_type'
            
        st.button('Recovery of Money', key='money_btn', 
                 help='For recovering unpaid debts or loans', 
                 use_container_width=True, 
                 type='secondary',
                 on_click=on_money_click)
    
    with col2:
        def on_property_click():
            logger.info("User selected notice type: Property / Tenancy")
            st.session_state.notice_type = 'Property / Tenancy'
            st.session_state.page = 'select_sender_type'
            
        st.button('Property / Tenancy', key='property_btn', 
                 help='For property or rental disputes', 
                 use_container_width=True, 
                 type='secondary',
                 on_click=on_property_click)
    
    col3, col4 = st.columns(2)
    
    with col3:
        def on_cheque_click():
            logger.info("User selected notice type: Cheque Bounce")
            st.session_state.notice_type = 'Cheque Bounce'
            st.session_state.page = 'select_sender_type'
            
        st.button('Cheque Bounce', key='cheque_btn', 
                 help='For dishonored cheques', 
                 use_container_width=True, 
                 type='secondary',
                 on_click=on_cheque_click)
    
    with col4:
        def on_family_click():
            logger.info("User selected notice type: Family Matter")
            st.session_state.notice_type = 'Family Matter'
            st.session_state.page = 'select_sender_type'
            
        st.button('Family Matter', key='family_btn', 
                 help='For family-related legal issues', 
                 use_container_width=True, 
                 type='secondary',
                 on_click=on_family_click)
    
    logger.info("Notice type selection page display complete")

# Select sender type page
def select_sender_type_page():
    logger.info("Displaying sender type selection page")
    st.markdown('<h2 class="step-header">Who is sending this notice?</h2>', unsafe_allow_html=True)
    st.markdown('<p class="step-subheader">This helps us correctly format the sender\'s details.</p>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        def on_individual_click():
            logger.info("User selected sender type: Individual")
            st.session_state.sender_type = 'Individual'
            
            # Generate a basic notice template immediately
            with st.spinner("Generating your legal notice template..."):
                generated_notice = generate_basic_notice(
                    st.session_state.notice_type,
                    'Individual'
                )
                if generated_notice:
                    logger.info("Basic notice template generated successfully")
                    st.session_state.generated_notice = generated_notice
                    st.session_state.page = 'display_notice'
                else:
                    logger.error("Failed to generate basic notice template")
                    st.error("Error generating notice template. Please try again.")
        
        st.button('An Individual', key='individual_btn', 
                 help='If you are sending this notice as an individual', 
                 use_container_width=True, 
                 type='secondary',
                 on_click=on_individual_click)
    
    with col2:
        def on_company_click():
            logger.info("User selected sender type: Company")
            st.session_state.sender_type = 'Company'
            
            # Generate a basic notice template immediately
            with st.spinner("Generating your legal notice template..."):
                generated_notice = generate_basic_notice(
                    st.session_state.notice_type,
                    'Company'
                )
                if generated_notice:
                    logger.info("Basic notice template generated successfully")
                    st.session_state.generated_notice = generated_notice
                    st.session_state.page = 'display_notice'
                else:
                    logger.error("Failed to generate basic notice template")
                    st.error("Error generating notice template. Please try again.")
        
        st.button('A Company', key='company_btn', 
                 help='If you are sending this notice on behalf of a company', 
                 use_container_width=True, 
                 type='secondary',
                 on_click=on_company_click)
    
    logger.info("Sender type selection page display complete")

# Display notice page
def display_notice_page():
    logger.info("Displaying notice template page")
    st.markdown('<h2 class="step-header">Your Legal Notice Template</h2>', unsafe_allow_html=True)
    
    # Privacy reminder
    st.markdown("""
    ### Privacy Reminder
    This is a template only. Please replace all placeholders with actual information after downloading.
    """)
    
    # Check if notice was just updated
    if 'notice_updated' in st.session_state and st.session_state.notice_updated:
        st.success("✅ Here is the updated template with your changes")
        # Reset the flag
        st.session_state.notice_updated = False
    
    # Display the notice
    st.markdown("### Generated Legal Notice Template")
    notice_text_area = st.text_area("", st.session_state.generated_notice, height=400, key="notice_display")
    
    # Add case details section
    st.markdown("### Add Your Details")
    st.markdown("Provide specific information to replace placeholders in the template.")
    
    case_details = st.text_area(
        "",
        height=200,
        placeholder="Describe your case details here...",
        key="case_details_input"
    )
    
    # Suggestion bullets for different notice types
    with st.expander("Examples of details you can add"):
        if st.session_state.notice_type == 'Recovery of Money':
            st.markdown("""
            Try adding details like:
            
            ```
            The amount owed is ₹25,000 which was lent on January 15, 2024.
            The due date for repayment was March 15, 2024.
            Interest rate is 12% per annum.
            I sent a reminder via WhatsApp on April 10, 2024.
            The money was borrowed for business purposes.
            ```
            """)
        elif st.session_state.notice_type == 'Property / Tenancy':
            st.markdown("""
            Try adding details like:
            
            ```
            The property is located at 123 Main Street, Apartment 4B, Mumbai.
            The monthly rent is ₹18,000.
            The lease period is from May 1, 2023 to April 30, 2024.
            Rent has not been paid for March and April 2024, totaling ₹36,000.
            I sent email reminders on March 10 and April 5, 2024.
            ```
            """)
        elif st.session_state.notice_type == 'Cheque Bounce':
            st.markdown("""
            Try adding details like:
            
            ```
            Cheque number 123456 for ₹45,000 dated February 28, 2024.
            The cheque was drawn on HDFC Bank, Koramangala Branch.
            It was presented to the bank on March 3, 2024.
            The reason for dishonor was "insufficient funds."
            The cheque was for payment of invoice #INV-2024-105.
            ```
            """)
        elif st.session_state.notice_type == 'Family Matter':
            st.markdown("""
            Try adding details like:
            
            ```
            The issue relates to non-payment of monthly maintenance of ₹15,000.
            Maintenance has not been paid since January 2024.
            Previous discussions were held on February 10 and March 15, 2024.
            The maintenance amount was set by court order dated December 5, 2023.
            The court case number is FMA-2023-789.
            ```
            """)
        else:
            st.markdown("""
            Try adding specific details like:
            
            ```
            Specific dates: "January 15, 2024", "within 15 days of this notice"
            Amounts: "₹25,000", "18% interest per annum"
            Details of prior communication: "email sent on March 10, 2024"
            Specific requests: "vacate the property within 30 days"
            ```
            """)
    
    # Update button
    def on_update_click():
        if case_details:
            logger.info("User clicked 'Update Notice' button")
            with st.spinner("Updating your notice template..."):
                modified_notice = update_notice_with_details(case_details, st.session_state.generated_notice)
                if modified_notice:
                    logger.info("Successfully updated notice with case details")
                    st.session_state.generated_notice = modified_notice
                    # Set flag to show success message
                    st.session_state.notice_updated = True
                else:
                    logger.error("Failed to update notice")
                    st.error("Error updating notice. Please try again.")
        else:
            st.warning("Please enter details to update the notice")
    
    st.button("Update Template with These Details", 
             type="primary",
             on_click=on_update_click)
    
    # Common modification buttons
    st.markdown("### Quick Modifications")
    mod_col1, mod_col2, mod_col3 = st.columns(3)
    
    with mod_col1:
        def on_15day_click():
            logger.info("User clicked '15-day notice' modification button")
            with st.spinner("Updating notice template..."):
                modified_notice = update_notice_with_details(
                    "Change the notice period to 15 days", 
                    st.session_state.generated_notice
                )
                if modified_notice:
                    logger.info("Successfully modified notice to 15-day period")
                    st.session_state.generated_notice = modified_notice
                    st.session_state.notice_updated = True
        
        st.button("Change to 15-day notice", on_click=on_15day_click)
    
    with mod_col2:
        def on_interest_click():
            logger.info("User clicked 'Add interest claim' modification button")
            with st.spinner("Updating notice template..."):
                modified_notice = update_notice_with_details(
                    "Add a clause for claiming interest at 18% per annum on the amount due", 
                    st.session_state.generated_notice
                )
                if modified_notice:
                    logger.info("Successfully added interest claim clause")
                    st.session_state.generated_notice = modified_notice
                    st.session_state.notice_updated = True
        
        st.button("Add interest claim", on_click=on_interest_click)
    
    with mod_col3:
        def on_formal_click():
            logger.info("User clicked 'Make language more formal' modification button")
            with st.spinner("Updating notice template..."):
                modified_notice = update_notice_with_details(
                    "Make the language more formal, authoritative and legally precise", 
                    st.session_state.generated_notice
                )
                if modified_notice:
                    logger.info("Successfully made language more formal")
                    st.session_state.generated_notice = modified_notice
                    st.session_state.notice_updated = True
        
        st.button("Make language more formal", on_click=on_formal_click)
    
    # Download button
    st.markdown("### Download Your Notice Template")
    filename = f"Legal_Notice_Template_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    download_link = get_download_link(st.session_state.generated_notice, filename, "Download Template")
    st.markdown(download_link, unsafe_allow_html=True)
    logger.info("Download link generated for notice template")
    
    # Start over
    def on_new_notice_click():
        logger.info("User clicked to create a new notice")
        # Reset session state
        st.session_state.page = 'home'
        st.session_state.notice_type = None
        st.session_state.sender_type = None
        st.session_state.generated_notice = None
        if 'notice_updated' in st.session_state:
            del st.session_state.notice_updated
        logger.info("Session state reset for new notice")
    
    st.button("Create a New Notice", 
             type="secondary",
             on_click=on_new_notice_click)
    
    logger.info("Notice template display page complete")

# Main app logic
def main():
    try:
        # Initialize session state
        init_session_state()
        
        # Apply custom CSS
        local_css()
        
        # Log page navigation
        logger.info(f"Current page: {st.session_state.page}")
        
        # Page routing
        if st.session_state.page == 'home':
            home_page()
        elif st.session_state.page == 'select_notice_type':
            # Add the header to other pages as well
            st.markdown('''
            <div class="header-container">
                <div class="centered-logo">
                    <div class="logo-text"><span class="yellow">Z</span><span class="blue">olvit</span></div>
                </div>
                <div class="top-nav-button">
                    <button class="speak-lawyer-btn">Speak to a Lawyer</button>
                </div>
            </div>
            ''', unsafe_allow_html=True)
            select_notice_type_page()
        elif st.session_state.page == 'select_sender_type':
            # Add the header to other pages as well
            st.markdown('''
            <div class="header-container">
                <div class="centered-logo">
                    <div class="logo-text"><span class="yellow">Z</span><span class="blue">olvit</span></div>
                </div>
                <div class="top-nav-button">
                    <button class="speak-lawyer-btn">Speak to a Lawyer</button>
                </div>
            </div>
            ''', unsafe_allow_html=True)
            select_sender_type_page()
        elif st.session_state.page == 'display_notice':
            # Add the header to other pages as well
            st.markdown('''
            <div class="header-container">
                <div class="centered-logo">
                    <div class="logo-text"><span class="yellow">Z</span><span class="blue">olvit</span></div>
                </div>
                <div class="top-nav-button">
                    <button class="speak-lawyer-btn">Speak to a Lawyer</button>
                </div>
            </div>
            ''', unsafe_allow_html=True)
            display_notice_page()
        else:
            logger.error(f"Unknown page: {st.session_state.page}")
            st.error("An error occurred. Please refresh the page.")
            st.session_state.page = 'home'
    
    except Exception as e:
        logger.critical(f"Unexpected error in main app: {str(e)}", exc_info=True)
        st.error(f"An unexpected error occurred: {str(e)}")
        # Include a hidden technical error message that can be expanded
        with st.expander("Technical Error Details (for debugging)"):
            st.code(f"Error: {str(e)}\n\nIf this persists, please contact support with this information.")

if __name__ == "__main__":
    try:
        logger.info("="*50)
        logger.info(f"Application starting. Session ID: {st.session_state.get('session_id', 'Not yet assigned')}")
        main()
        logger.info("Application rendered successfully")
    except Exception as e:
        logger.critical(f"Fatal application error: {str(e)}", exc_info=True)
        st.error(f"A critical error occurred: {str(e)}")