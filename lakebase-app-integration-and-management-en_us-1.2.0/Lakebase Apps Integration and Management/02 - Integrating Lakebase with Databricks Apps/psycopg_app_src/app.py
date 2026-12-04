import streamlit as st
from datetime import datetime
import os
from validation  import is_valid_email, format_phone, is_valid_phone
from database_lakebase import append_record

INDUSTRY_OPTIONS = [
    "Technology", 
    "Finance", 
    "Healthcare", 
    "Retail", 
    "Education", 
    "Manufacturing", 
    "Other"
]

STATE_OPTIONS = [
    "Alabama","Alaska","Arizona","Arkansas","California","Colorado","Connecticut",
    "Delaware","Florida","Georgia","Hawaii","Idaho","Illinois","Indiana","Iowa",
    "Kansas","Kentucky","Louisiana","Maine","Maryland","Massachusetts","Michigan",
    "Minnesota","Mississippi","Missouri","Montana","Nebraska","Nevada",
    "New Hampshire","New Jersey","New Mexico","New York","North Carolina",
    "North Dakota","Ohio","Oklahoma","Oregon","Pennsylvania","Rhode Island",
    "South Carolina","South Dakota","Tennessee","Texas","Utah","Vermont",
    "Virginia","Washington","West Virginia","Wisconsin","Wyoming"
]

LEAD_QUALITY_OPTIONS = [
    "Hot", 
    "Warm", 
    "Cold"
]

# ---------------------------------
# Set paths
# ---------------------------------

## Images + Icons
ICON_CUSTOMER_APP = "app_images/customer_app_icon.png"
ICON_VIEW_LEADS = "app_images/view_leads.png"
IMAGE_DB_ACADEMY_PATH = "app_images/db-academy.png"




# ---------------------------------
# Page config and page header setup
# ---------------------------------

# Set page config
st.set_page_config(
    page_title="Customer Leads App", 
    page_icon=str(ICON_CUSTOMER_APP), 
    layout="wide", 
    initial_sidebar_state="collapsed"
)


# Top header container
with st.container():
    headerCol1, headerCol2 = st.columns([6, 1])  # left column is wider than right

    with headerCol1:
        st.markdown("# Customer Leads App")
        st.write("Enter new leads.")

    with headerCol2:
        st.image(
            str(IMAGE_DB_ACADEMY_PATH),
            width=250,
            caption="Content provided by Databricks Academy"
        )


# --- Navigation buttons ---
# Add the New Lead + View Leads buttons on the header to navigate between the two.
headerButtonCol1, headerButtonCol2, _ = st.columns([3, 3, 3])
with headerButtonCol1:
    if st.button("➕ New Lead", use_container_width=True):
        st.session_state.page = "new"
with headerButtonCol2:
    if st.button("View and Update Leads?", use_container_width=True):
        st.session_state.page = "view"

st.divider()



# -------------------------------
# Session state
# -------------------------------
if 'clear_form' not in st.session_state:
    st.session_state.clear_form = False
if 'pending_toast' not in st.session_state:
    st.session_state.pending_toast = None
if 'page' not in st.session_state:
    st.session_state.page = 'new'  # 'new' or 'view'

# Show any queued toast from the previous run
if st.session_state.pending_toast:
    st.toast(st.session_state.pending_toast, icon='🎉')
    st.session_state.pending_toast = None



# ---------------------------------
# NEW LEADS PAGE
# ---------------------------------
if st.session_state.page == 'new':

    # If previous run asked to clear, reset widget values BEFORE creating widgets
    if st.session_state.clear_form:
        st.session_state.clear_form = False
        st.session_state.first_name = ''
        st.session_state.last_name = ''
        st.session_state.email = ''
        st.session_state.phone = ''
        st.session_state.company = ''
        st.session_state.industry = None
        st.session_state.state = None
        st.session_state.lead_quality = None
        st.session_state.notes = ''

    ## Center align the form on the New Lead page
    newLeadsLeft, newLeadsCenter, newLeadsRight = st.columns([1, 3, 1])
    with newLeadsCenter:
        st.title('Enter New Customer Lead Form')
        st.caption('Enter a new customer record, demo only.')

        with st.form('customer_form', clear_on_submit=False):

            ## First and Last Name
            c1a, c1b = st.columns(2)
            first_name = c1a.text_input('First Name', key='first_name')
            last_name = c1b.text_input('Last Name', key='last_name')

            ## Email and Phone Number
            c2a, c2b = st.columns([2, 1])
            email = c2a.text_input(
                'Email', 
                placeholder='e.g., name@example.com', 
                key='email'
            )
            phone = c2b.text_input(
                'Phone Number', 
                placeholder='Example, 919-555-1234', 
                key='phone'
            )

            ## Company and Industry
            c3a, c3b = st.columns(2)
            company = c3a.text_input('Company / Organization', key='company')
            industry = c3b.selectbox(
                'Industry', 
                INDUSTRY_OPTIONS, 
                key='industry',
                placeholder='Select an industry...',
                index=None
            )

            ## State and Lead Quality
            c4a, c4b = st.columns(2)
            state = c4a.selectbox(
                'State', 
                STATE_OPTIONS, 
                key='state',
                placeholder='Select a state...',
                index=None
            )
            lead_quality = c4b.selectbox(
                'Lead Quality', 
                LEAD_QUALITY_OPTIONS, 
                key='lead_quality',
                placeholder='Select a lead quality...',
                index=None
            )

            notes = st.text_area('Notes, optional', key='notes')

            submitted = st.form_submit_button('Submit Customer')

        # Validation and save
        if submitted:
            if not first_name.strip() or not last_name.strip():
                st.error('Please provide both first and last name.')
            elif not email.strip():
                st.error('Please provide an email address.')
            elif not is_valid_email(email.strip()):
                st.error('Please enter a valid email address, e.g., name@example.com.')
            elif not phone.strip():
                st.error('Please provide a phone number.')
            elif not is_valid_phone(phone.strip()):
                st.error('Please enter a valid 10 digit phone number, e.g., 919-555-1234.')
            elif not company.strip():
                st.error('Please provide a company name.')
            elif industry is None:
                st.error('Please select an industry.')
            elif state is None:
                st.error('Please select a state.')
            elif lead_quality is None:
                st.error('Please select a lead quality.')
            else:
                submitted_date = datetime.now().isoformat(timespec='seconds')

                row_to_append_from_form = {
                    'first_name': first_name.strip(),
                    'last_name': last_name.strip(),
                    'email': email.strip(),
                    'phone_number': format_phone(phone),
                    'company': company.strip(),
                    'industry': industry,
                    'state': state,
                    'lead_quality': lead_quality,
                    'notes': notes.strip(),
                    'submitted_date': submitted_date,
                }
                FIELDNAMES = list(row_to_append_from_form.keys())
                ROWS_TO_APPEND = list(row_to_append_from_form.values())

                append_record(
                    row = ROWS_TO_APPEND,
                    fieldnames=FIELDNAMES,
                    client=st.context.headers.get('X-Forwarded-Email')
                )

                
                st.session_state.pending_toast = (
                    f'Added {first_name} {last_name} - {lead_quality} lead ({industry}) on {submitted_date}'
                )
                st.session_state.clear_form = True
                st.rerun()

# ---------------------------------
# VIEW LEADS PAGE
# ---------------------------------
elif st.session_state.page == "view":
    # Simple placeholder page
    st.markdown("### 📊 View Leads")
   
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Leads", 'x')
    col2.metric("Hot Leads", 'x')
    col3.metric("States Covered", 'x')

    st.info("Coming soon — this page will display saved leads.")