/**
 * Smart FarmMgmt — Full-Project English / Tamil (தமிழ்) Translation Engine
 * Synced with Django's LocaleMiddleware via <html data-lang="en|ta">.
 */
(function () {
  "use strict";

  const TA_EXACT = {
    // ------------------------------------------------------------------
    // 1. NAVBAR, BRAND, FOOTER & NAVIGATION
    // ------------------------------------------------------------------
    "Dashboard": "முகப்பு",
    "Farm Ops": "பண்ணை",
    "My Farms": "என் பண்ணைகள்",
    "Crop Cycles": "பயிர் சுழற்சிகள்",
    "Irrigation Schedules": "பாசன அட்டவணை",
    "Labor & Equipment": "தொழிலாளர்கள் & இயந்திரம்",
    "Smart Agri": "வேளாண் AI",
    "AI Disease Scan": "AI நோய் கண்டறிதல்",
    "Crop Recommendation": "பயிர் பரிந்துரை",
    "Soil Health & NPK": "மண் வளம் & NPK",
    "Weather Forecast": "வானிலை முன்னறிவிப்பு",
    "Business Hub": "வணிகம்",
    "Market Intelligence": "சந்தை நிலவரம்",
    "Harvest Marketplace": "நேரடி அறுவடை சந்தை",
    "Sales & Invoices": "விற்பனை & பில்கள்",
    "Inventory & Supplies": "சரக்கு & பொருட்கள்",
    "Govt Schemes & Subsidies": "அரசு திட்டங்கள் & மானியங்கள்",
    "Analytics & Reports": "அறிக்கைகள்",
    "Farm Analytics": "பண்ணை பகுப்பாய்வு",
    "Export Reports": "அறிக்கை பதிவிறக்கம்",
    "User & Farmer Directory": "பயனர் & விவசாயி பட்டியல்",
    "Audit Activity Logs": "செயல்பாட்டு பதிவுகள்",
    "Live API & Integrations": "நேரலை API நிலை",
    "Alerts": "அலர்ட்",
    "Admin": "நிர்வாகம்",
    "Install App": "ஆப் நிறுவு",
    "My Profile": "என் சுயவிவரம்",
    "Sign Out": "வெளியேறு",
    "Login": "உள்நுழைக",
    "Register": "பதிவு செய்க",
    "Home": "முகப்பு",
    "Crops": "பயிர்கள்",
    "Scan": "ஸ்கேன்",
    "Market": "சந்தை",
    "Progressive Web App • Offline Field Ready": "ஆப் வசதி • இணையம் இல்லாமலும் இயங்கும்",
    "Smart Agriculture Management System • FarmMgmt": "நவீன வேளாண்மை மேலாண்மை தளம் • FarmMgmt",
    "Administrator": "நிர்வாகி",
    "Agriculture Officer": "வேளாண் அலுவலர்",
    "Farmer": "விவசாயி",

    // ------------------------------------------------------------------
    // 2. AUTH, PROFILE & ADMIN USER MANAGEMENT
    // ------------------------------------------------------------------
    "Farmer Sign In": "விவசாயி உள்நுழைவு",
    "Access your farm management portal": "உங்கள் பண்ணை மேலாண்மை தளத்தை அணுகவும்",
    "Sign In to Account": "கணக்கில் உள்நுழையவும்",
    "New to FarmMgmt?": "FarmMgmt-க்கு புதியவரா?",
    "Create an account": "புதிய கணக்கு உருவாக்கவும்",
    "Farmer Account Registration": "விவசாயி கணக்கு பதிவு",
    "Join the Smart Agriculture network to manage farms, crops, sales, and advisory.": "பண்ணைகள், பயிர்கள், விற்பனை மற்றும் ஆலோசனைகளை நிர்வகிக்க இணையுங்கள்.",
    "Username": "பயனர்பெயர்",
    "First Name": "முதல் பெயர்",
    "Last Name": "கடைசி பெயர்",
    "Email Address": "மின்னஞ்சல் முகவரி",
    "Mobile Number": "கைபேசி எண்",
    "Phone Number": "தொலைபேசி எண்",
    "Phone / Mobile": "கைபேசி / தொலைபேசி",
    "State": "மாநிலம்",
    "District": "மாவட்டம்",
    "Village": "கிராமம் / ஊர்",
    "Address": "முகவரி",
    "Pincode": "அஞ்சல் குறியீடு",
    "Date of birth": "பிறந்த தேதி",
    "Aadhaar number": "ஆதார் எண்",
    "Profile photo": "சுயவிவரப் படம்",
    "Password": "கடவுச்சொல்",
    "Confirm Password": "கடவுச்சொல்லை உறுதி செய்க",
    "Password confirmation": "கடவுச்சொல் உறுதிப்படுத்தல்",
    "Password Security Requirements:": "கடவுச்சொல் பாதுகாப்பு விதிகள்:",
    "Must contain at least 8 characters.": "குறைந்தது 8 எழுத்துகள் இருக்க வேண்டும்.",
    "Cannot be entirely numeric or commonly used.": "முழுவதும் எண்களாகவோ எளிய சொல்லாகவோ இருக்கக் கூடாது.",
    "Cannot be overly similar to your personal information.": "உங்கள் தனிப்பட்ட தகவலுக்கு மிகவும் ஒத்திருக்கக் கூடாது.",
    "Create Farmer Account": "விவசாயி கணக்கை உருவாக்கவும்",
    "Create Account": "கணக்கை உருவாக்கு",
    "Already registered?": "ஏற்கனவே பதிவு செய்துள்ளீர்களா?",
    "Sign in here": "இங்கே உள்நுழையவும்",
    "-- Select District --": "-- மாவட்டத்தைத் தேர்ந்தெடுக்கவும் --",
    "Edit Profile": "சுயவிவரத்தைத் திருத்து",
    "Save Changes": "மாற்றங்களைச் சேமி",
    "User & Farmer Directory": "பயனர் & விவசாயி மேலாண்மை",
    "Manage Users & Roles": "பயனர் மேலாண்மை",
    "Add User": "புதிய பயனர்",
    "Add User / Officer": "புதிய பயனர் சேர்",
    "Total Accounts": "மொத்த பயனர்கள்",
    "Farmers": "விவசாயிகள்",
    "Officers": "அலுவலர்கள்",
    "Admins": "நிர்வாகிகள்",
    "Active": "செயலில்",
    "Inactive": "முடக்கப்பட்டது",
    "Disable": "முடக்கு",
    "Enable": "செயல்படுத்து",
    "Role": "பங்கு",
    "All Roles": "அனைத்து பங்குகளும்",
    "Joined": "சேர்ந்த தேதி",
    "Admin Controls": "நிர்வாக செயல்கள்",
    "Current session": "தற்போதைய அமர்வு",
    "Security & Activity Audit Ledger": "பாதுகாப்பு & செயல்பாட்டு தணிக்கை பதிவுகள்",
    "System Activity Audit Log": "கணினி செயல்பாட்டு பதிவுகள்",
    "All Action Types": "அனைத்து செயல் வகைகளும்",
    "Timestamp": "நேரம்",
    "Entity": "பொருள்",
    "IP Address": "IP முகவரி",

    // ------------------------------------------------------------------
    // 3. FARMER & ADMIN DASHBOARDS
    // ------------------------------------------------------------------
    "Overview of your farms, active cycles, financial performance, and pending tasks.": "உங்கள் பண்ணைகள், நடப்பு பயிர்கள், நிதி நிலை மற்றும் நிலுவை பணிகளின் சுருக்கம்.",
    "Record Sale": "விற்பனை பதிவு",
    "Log Expense": "செலவு பதிவு",
    "Scan Crop": "பயிர் ஸ்கேன்",
    "Add Farm": "பண்ணை சேர்",
    "View Weather": "வானிலை காண்க",
    "Land & Cultivation": "நிலம் & சாகுபடி",
    "Active Crops": "நடப்பு பயிர்கள்",
    "Total Revenue": "மொத்த வருவாய்",
    "Pending Action": "நிலுவை பணிகள்",
    "Monthly Financial Performance (Last 6 Months)": "மாதாந்திர நிதி செயல்பாடு (கடந்த 6 மாதங்கள்)",
    "₹ Sales vs Expenses": "₹ விற்பனை vs செலவுகள்",
    "No sales or expense transactions recorded in the last 6 months yet.": "கடந்த 6 மாதங்களில் விற்பனை அல்லது செலவு பதிவுகள் இல்லை.",
    "Crop Distribution": "பயிர் பரப்பளவு பங்கீடு",
    "Acres": "ஏக்கர்",
    "No crop acreage recorded": "பயிர் பரப்பளவு இன்னும் பதிவாகவில்லை",
    "Add a crop cycle to see distribution breakdown.": "பயிர் சுழற்சியைச் சேர்த்தால் விவரம் இங்கே தெரியும்.",
    "Pending Tasks & Upcoming Schedule": "நிலுவை பணிகள் & வரவிருக்கும் அட்டவணை",
    "All caught up!": "எல்லாம் முடிந்துவிட்டது!",
    "No pending irrigation, upcoming harvests, or overdue payments right now.": "தற்போது நிலுவையில் பாசனம், அறுவடை அல்லது கட்டணங்கள் இல்லை.",
    "Recent Farm Activity": "சமீபத்திய பண்ணை செயல்பாடுகள்",
    "Live Feed": "நேரலை",
    "No recent activities": "சமீபத்திய செயல்பாடுகள் இல்லை",
    "Start logging crop cycles, sales, or disease scans to track progress.": "பயிர் சுழற்சி, விற்பனை அல்லது நோய் ஸ்கேன் பதிவு செய்யத் தொடங்குங்கள்.",
    "Active Crop Cycles": "நடப்பு பயிர் சுழற்சிகள்",
    "View All Cycles →": "அனைத்து சுழற்சிகளையும் காண்க →",
    "Plant a new crop": "புதிய பயிர் நடு",
    "🛠️ System Administration & Agro-Analytics": "🛠️ கணினி நிர்வாகம் & வேளாண் பகுப்பாய்வு",
    "Platform-wide operations, active acreage, financial volume, and farmer activity.": "தளத்தின் ஒட்டுமொத்த செயல்பாடுகள், சாகுபடி பரப்பு, வருவாய் மற்றும் விவசாயி விவரங்கள்.",
    "Open Django Admin →": "Django நிர்வாகத்தைத் திற →",
    "Admin Overview": "நிர்வாக மேலோட்டம்",
    "Total Farmers": "மொத்த விவசாயிகள்",
    "Active accounts": "செயலில் உள்ள கணக்குகள்",
    "Total Farms": "மொத்த பண்ணைகள்",
    "Platform Sales": "மொத்த விற்பனைகள்",
    "Completed deals": "நிறைவடைந்த விற்பனைகள்",
    "Gross Revenue": "மொத்த வருமானம்",
    "Health Scans": "நோய் பரிசோதனைகள்",
    "Platform Monthly Sales & Expenses (Last 6 Months)": "மாதாந்திர விற்பனை & செலவுகள் (கடந்த 6 மாதங்கள்)",
    "System-wide": "முழு தளம்",
    "Crop Cultivation Share": "பயிர் சாகுபடி பங்கீடு",
    "No crop acreage recorded on platform.": "தளத்தில் பயிர் பரப்பளவு இன்னும் பதிவாகவில்லை.",
    "Top Producers by Revenue": "அதிக வருவாய் ஈட்டிய விவசாயிகள்",
    "Leaderboard": "முன்னணிப் பட்டியல்",
    "No sales transactions logged yet.": "விற்பனைப் பதிவுகள் இன்னும் இல்லை.",
    "Crop Cycles by Status": "நிலை வாரியான பயிர் சுழற்சிகள்",
    "Platform Total": "தள மொத்தம்",
    "Cycle Count": "சுழற்சி எண்ணிக்கை",
    "No crop cycles active.": "நடப்பு பயிர் சுழற்சிகள் இல்லை.",
    "System Integrations & Live API Status": "நேரலை API & கணினி இணைப்புகள்",
    "Database Engine": "தரவுத்தள இயந்திரம்",
    "Runtime Mode": "இயக்க முறை",

    // ------------------------------------------------------------------
    // 4. FARMS, CROPS, ROTATION, TASKS & IRRIGATION
    // ------------------------------------------------------------------
    "Farm Land Profile": "பண்ணை நில விவரங்கள்",
    "Farm Details": "பண்ணை விவரம்",
    "Area in acres": "பரப்பளவு (ஏக்கர்)",
    "Soil type": "மண் வகை",
    "Survey number": "சர்வே எண்",
    "Is irrigated": "பாசன வசதி உள்ளதா",
    "Latitude": "அட்சரேகை (Latitude)",
    "Longitude": "தீர்க்கரேகை (Longitude)",
    "Save Farm": "பண்ணையைச் சேமி",
    "No farms added yet.": "இன்னும் பண்ணைகள் எதுவும் சேர்க்கப்படவில்லை.",
    "Crop Catalog": "பயிர் பட்டியல்",
    "🌱 My Crop Cycles & Lifecycle": "🌱 என் பயிர் சுழற்சிகள் & வளர்ச்சி நிலை",
    "Plan New Crop Cycle": "புதிய பயிர் சுழற்சி திட்டமிடு",
    "Plan a Crop Cycle": "பயிர் சுழற்சி திட்டமிடு",
    "Farm Location": "பண்ணை இடம்",
    "Crop": "பயிர்",
    "Crop Variety": "பயிர் வகை",
    "Planted Area": "பயிரிடப்பட்ட பரப்பு",
    "Planted Area (Acres)": "பயிரிடப்பட்ட பரப்பு (ஏக்கர்)",
    "Area planted acres": "பயிரிடப்பட்ட பரப்பு (ஏக்கர்)",
    "Sown Date": "விதைத்த தேதி",
    "Planned Sowing Date": "திட்டமிட்ட விதைப்பு தேதி",
    "Planned sowing date": "திட்டமிட்ட விதைப்பு தேதி",
    "Actual sowing date": "உண்மையான விதைப்பு தேதி",
    "Expected harvest date": "எதிர்பார்க்கும் அறுவடை தேதி",
    "Actual harvest date": "உண்மையான அறுவடை தேதி",
    "Est. Harvest": "எதிர்பார்க்கும் அறுவடை",
    "Expected Harvest": "எதிர்பார்க்கும் அறுவடை",
    "Final Yield": "இறுதி மகசூல்",
    "Yield quantity kg": "மகசூல் அளவு (கிலோ)",
    "Cultivation Tasks": "சாகுபடி பணிகள்",
    "Cultivation Tasks & Reminders": "சாகுபடி பணிகள் & நினைவூட்டல்கள்",
    "📋 Cultivation Tasks & Upcoming Reminders": "📋 சாகுபடி பணிகள் & நினைவூட்டல்கள்",
    "New Cultivation Task": "புதிய சாகுபடி பணி",
    "Add Task": "பணி சேர்",
    "Save Task": "பணியைச் சேமி",
    "Mark Done": "முடிந்தது எனக் குறி",
    "Reopen": "மீண்டும் திற",
    "Farm Rotation": "பயிர் சுழற்சி வரலாறு",
    "Agronomic Rotation Analysis": "பயிர் சுழற்சி பகுப்பாய்வு",
    "💧 Irrigation Schedules & Water Usage": "💧 பாசன அட்டவணை & நீர் பயன்பாடு",
    "Create Schedule": "அட்டவணை உருவாக்கு",
    "Irrigation Method": "பாசன முறை",
    "Water Usage History": "நீர் பயன்பாட்டு வரலாறு",
    "📊 Water Usage Records & Irrigation Log History": "📊 நீர் பயன்பாட்டு பதிவுகள்",
    "Log Completed Irrigation Event": "முடிந்த பாசனத்தைப் பதிவு செய்",
    "Water Used (Liters)": "பயன்படுத்திய நீர் (லிட்டர்)",
    "Duration (Minutes)": "நேரம் (நிமிடங்கள்)",
    "Irrigated On": "பாசனம் செய்த தேதி",
    "Frequency days": "இடைவெளி (நாட்கள்)",
    "Water required liters per acre": "ஏக்கருக்கு தேவைப்படும் நீர் (லிட்டர்)",
    "Next scheduled date": "அடுத்த பாசன தேதி",

    // ------------------------------------------------------------------
    // 5. WEATHER, DISEASE, RECOMMENDATION & ASSISTANT
    // ------------------------------------------------------------------
    "Weather & Agro-Climate Advisory": "வானிலை & பாசன ஆலோசனை",
    "Refresh Live Weather": "நேரலை வானிலை புதுப்பி",
    "Check Live": "நேரலை பார்",
    "Manage Irrigation Schedules": "பாசன அட்டவணை நிர்வகி",
    "Historical Weather Observations Log": "கடந்த கால வானிலை பதிவுகள்",
    "Location 5-Day Forecast": "5-நாள் வானிலை முன்னறிவிப்பு",
    "Temperature": "வெப்பநிலை",
    "Humidity": "ஈரப்பதம்",
    "Humidity:": "ஈரப்பதம்:",
    "Rainfall": "மழைப்பொழிவு",
    "Wind Speed": "காற்றின் வேகம்",
    "Wind:": "காற்று:",
    "Feels like:": "உணரப்படும் வெப்பம்:",
    "Condition": "வானிலை நிலை",
    "Crop Leaf Disease Scan": "பயிர் இலை நோய் ஸ்கேன்",
    "Upload Leaf Scan": "இலை புகைப்படம் பதிவேற்று",
    "Submit Scan for Analysis": "ஆய்வுக்கு அனுப்பு",
    "Scan History": "ஸ்கேன் வரலாறு",
    "New Scan": "புதிய ஸ்கேன்",
    "New Leaf Scan": "புதிய இலை ஸ்கேன்",
    "Disease Library": "நோய் தகவல் நூலகம்",
    "Crop Disease Knowledge Library": "பயிர் நோய் அறிவு நூலகம்",
    "Known Symptoms": "தெரியும் அறிகுறிகள்",
    "Treatment Advisory": "சிகிச்சை ஆலோசனை",
    "Preventive Measures": "தடுப்பு நடவடிக்கைகள்",
    "🌱 AI Crop Recommendation": "🌱 AI பயிர் பரிந்துரை",
    "Get Recommendations": "பரிந்துரை பெறுக",
    "Top Matches": "சிறந்த பொருத்தமான பயிர்கள்",
    "🤖 AI Farmer Assistant": "🤖 AI வேளாண் ஆலோசகர்",
    "AI Farmer Assistant": "AI வேளாண் ஆலோசகர்",
    "Past Conversations": "முந்தைய உரையாடல்கள்",
    "Ask": "கேள்",
    "Send": "அனுப்பு",

    // ------------------------------------------------------------------
    // 6. MARKET, MARKETPLACE, SALES, INVENTORY, ANALYTICS & REPORTS
    // ------------------------------------------------------------------
    "Mandi Market Price Bulletin": "மண்டி சந்தை விலை நிலவரம்",
    "Compare Mandis": "மண்டிகளை ஒப்பிடு",
    "Cross-Mandi Price Comparison": "மண்டிகளுக்கு இடையிலான விலை ஒப்பீடு",
    "Price Trends": "விலை போக்குகள்",
    "Historical Price Trends & Analytics": "வரலாற்று விலை போக்குகள்",
    "Price Alerts": "விலை எச்சரிக்கைகள்",
    "My Mandi Price Alerts": "என் மண்டி விலை எச்சரிக்கைகள்",
    "New Price Alert": "புதிய விலை எச்சரிக்கை",
    "Save Price Alert": "விலை எச்சரிக்கை சேமி",
    "Modal Price": "சராசரி விலை",
    "Min Price": "குறைந்தபட்ச விலை",
    "Max Price": "அதிகபட்ச விலை",
    "Best Price": "சிறந்த விலை",
    "Top Mandi to Sell": "விற்க சிறந்த மண்டி",
    "Direct Harvest Marketplace": "நேரடி அறுவடை சந்தை",
    "Available Harvest Batches": "விற்பனைக்கு உள்ள அறுவடைகள்",
    "Post Harvest for Sale": "அறுவடை விற்பனைக்கு சேர்",
    "Publish Harvest Batch for Sale": "அறுவடை விற்பனைப் பதிவு",
    "Publish Listing": "சந்தையில் வெளியிடு",
    "Place Direct Order": "ஆர்டர் செய்",
    "Submit Direct Order": "ஆர்டர் உறுதி செய்",
    "Incoming Buyer Orders (Your Listings)": "வந்த ஆர்டர்கள் (விற்பனையாளர்)",
    "Orders You Placed": "நீங்கள் செய்த ஆர்டர்கள்",
    "Harvest Sales & Customer Invoicing": "அறுவடை விற்பனை & பில்கள்",
    "Record Harvest Crop Sale": "அறுவடை விற்பனை பதிவு",
    "Save Sale & Generate Tax Invoice": "விற்பனை சேமி & பில் உருவாக்கு",
    "Download PDF Invoice": "PDF பில் பதிவிறக்கம்",
    "Customers": "வாடிக்கையாளர்கள்",
    "Customers & Merchant Directory": "வாடிக்கையாளர் & வியாபாரி பட்டியல்",
    "Add Customer": "வாடிக்கையாளர் சேர்",
    "Save Customer Details": "வாடிக்கையாளர் விவரம் சேமி",
    "Expenses": "செலவுகள்",
    "Farm Business Expenses Log": "பண்ணை செலவுப் பதிவுகள்",
    "Record Farm Expense": "பண்ணை செலவு பதிவு",
    "Save Expense Record": "செலவைச் சேமி",
    "P&L Financials": "லாப நட்ட கணக்கு",
    "Profit & Loss Statement": "லாப நட்ட அறிக்கை",
    "Farm Business Profit & Loss Statement": "பண்ணை லாப நட்ட அறிக்கை",
    "Download PDF Statement": "PDF அறிக்கை பதிவிறக்கம்",
    "Gross Profit": "மொத்த லாபம்",
    "Net Profit": "நிகர லாபம்",
    "Total Expenses": "மொத்த செலவுகள்",
    "Outstanding Receivables": "வரவேண்டிய நிலுவை",
    "Farm Inventory & Supplies": "பண்ணை சரக்கு & பொருட்கள்",
    "Inventory Catalog": "சரக்கு பட்டியல்",
    "Add Item": "பொருள் சேர்",
    "Save Inventory Item": "பொருளைச் சேமி",
    "Procure Stock": "சரக்கு கொள்முதல்",
    "Issue Stock": "பயன்பாட்டுக்கு வழங்கு",
    "Low Stock Alerts": "குறைந்த சரக்கு எச்சரிக்கைகள்",
    "Expiry Tracking": "காலாவதி கண்காணிப்பு",
    "Suppliers": "சப்ளையர்கள்",
    "Add Supplier": "சப்ளையர் சேர்",
    "Save Supplier": "சப்ளையரைச் சேமி",
    "Stock Movement Ledger": "சரக்கு நகர்வு பதிவேடு",
    "Reports & Intelligence Hub": "அறிக்கைகள் & தரவு மையம்",
    "Reports Center": "அறிக்கை மையம்",
    "Operations Master PDF": "முழு செயல்பாட்டு PDF",
    "P&L PDF": "லாப நட்ட PDF",
    "P&L Excel": "லாப நட்ட Excel",
    "Export CSV": "CSV பதிவிறக்கம்",
    "In-App Notifications & Alerts": "அறிவிப்புகள் & எச்சரிக்கைகள்",
    "Mark All as Read": "அனைத்தையும் படித்ததாகக் குறி",
    "Mark Read": "படித்ததாகக் குறி",

    // ------------------------------------------------------------------
    // 7. SCHEMES, SOIL & OPERATIONS
    // ------------------------------------------------------------------
    "Government Schemes & Subsidies": "அரசு திட்டங்கள் & மானியங்கள்",
    "Available Schemes": "செயலில் உள்ள திட்டங்கள்",
    "Applications": "விண்ணப்பங்கள்",
    "Approved / Disbursed": "அங்கீகரிக்கப்பட்ட மானியம்",
    "Apply Now": "விண்ணப்பிக்கவும்",
    "Submit Application": "விண்ணப்பம் சமர்ப்பி",
    "Add New Scheme": "புதிய திட்டம் சேர்",
    "Add Government Scheme": "புதிய அரசு திட்டம் சேர்",
    "Save Scheme": "திட்டத்தைச் சேமி",
    "Scheme Applications": "திட்ட விண்ணப்பங்கள்",
    "Soil Health & NPK Calculator": "மண் வளம் & உர கணக்கீடு (NPK)",
    "New Soil Test & Calculate NPK": "புதிய மண் அறிக்கை சேர்",
    "Log Soil Lab Report & Calculate NPK": "மண் பரிசோதனை அறிக்கை & NPK கணக்கீடு",
    "Generate NPK Prescription": "உர பரிந்துரை கணக்கிடு",
    "Soil Health Card": "மண் வள அட்டை",
    "Soil Health Score": "மண் வள மதிப்பெண்",
    "Nutrient Levels (kg/ha)": "NPK சத்து நிலை (kg/ha)",
    "Recommended Dosage (Per Acre)": "ஏக்கருக்கு பரிந்துரைக்கப்படும் உரம்",
    "View NPK Plan": "விவரங்கள்",
    "Farm Labor & Equipment Tracker": "பண்ணை தொழிலாளர்கள் & இயந்திர வாடகை",
    "Add Worker": "தொழிலாளர் சேர்",
    "Log Attendance": "வருகை / கூலி பதிவு",
    "Add Equipment": "இயந்திரம் சேர்",
    "Log Usage": "இயந்திர பயன்பாடு",
    "Active Workers": "செயலில் உள்ள தொழிலாளர்கள்",
    "Total Wages Paid": "மொத்த கூலி செலவு",
    "Equipment Units": "இயந்திரங்கள்",
    "Machinery & Fuel Cost": "இயந்திரம் & எரிபொருள் செலவு",
    "Recent Labor Attendance": "சமீபத்திய தொழிலாளர் வருகை",
    "Tractor & Equipment Usage": "டிராக்டர் & இயந்திர பயன்பாடு",
    "Add Farm Worker": "பண்ணை தொழிலாளர் சேர்",
    "Log Labor Attendance & Wage": "தொழிலாளர் வருகை & கூலி பதிவு",
    "Add Tractor / Equipment": "டிராக்டர் / இயந்திரம் சேர்",
    "Log Tractor / Machinery Usage": "இயந்திர பயன்பாடு பதிவு",

    // ------------------------------------------------------------------
    // 8. COMMON BUTTONS, HEADERS, FILTERS & FORM LABELS
    // ------------------------------------------------------------------
    "Save": "சேமி",
    "Submit": "சமர்ப்பி",
    "Cancel": "ரத்து செய்",
    "Back": "பின்செல்",
    "Search": "தேடு",
    "Filter": "வடிகட்டு",
    "Reset": "மீட்டமை",
    "Clear Filters": "வடிகட்டியை நீக்கு",
    "Reset Filters": "வடிகட்டியை மீட்டமை",
    "Add": "சேர்",
    "Update": "புதுப்பி",
    "Edit": "திருத்து",
    "Delete": "நீக்கு",
    "Confirm Delete": "நீக்கத்தை உறுதி செய்",
    "Confirm Deletion": "நீக்கத்தை உறுதி செய்",
    "Yes, Delete": "ஆம், நீக்கு",
    "View": "காண்க",
    "View Details": "விவரங்கள் காண்க",
    "View details": "விவரங்கள் காண்க",
    "Details": "விவரங்கள்",
    "Action": "செயல்",
    "Actions": "செயல்கள்",
    "Status": "நிலை",
    "Category": "வகை",
    "Date": "தேதி",
    "Amount": "தொகை",
    "Quantity": "அளவு",
    "Total": "மொத்தம்",
    "Notes": "குறிப்புகள்",
    "Description": "விளக்கம்",
    "Title": "தலைப்பு",
    "Name": "பெயர்",
    "Location": "இடம்",
    "Source": "ஆதாரம்",
    "Severity": "தீவிரம்",
    "Priority": "முன்னுரிமை",
    "Duration": "கால அளவு",
    "All": "அனைத்தும்",
    "All Categories": "அனைத்து வகைகளும்",
    "All Crops": "அனைத்து பயிர்களும்",
    "All Farms": "அனைத்து பண்ணைகளும்",
    "All Statuses": "அனைத்து நிலைகளும்",
    "All Mandis": "அனைத்து மண்டிகளும்",
    "All Severities": "அனைத்து தீவிர நிலைகளும்",
    "All Priorities": "அனைத்து முன்னுரிமைகளும்",
    "All Alert Types": "அனைத்து எச்சரிக்கை வகைகளும்",
    "All Movement Types": "அனைத்து நகர்வு வகைகளும்",
    "All Payment Statuses": "அனைத்து கட்டண நிலைகளும்",
    "Planned": "திட்டமிட்டது",
    "Sown": "விதைக்கப்பட்டது",
    "Growing": "வளர்ச்சி நிலை",
    "Harvested": "அறுவடை முடிந்தது",
    "Failed": "தோல்வி",
    "Pending": "நிலுவை",
    "Paid": "செலுத்தப்பட்டது",
    "Partial": "பகுதி செலுத்தப்பட்டது",
    "Completed": "நிறைவடைந்தது",
    "In Progress": "நடைபெறுகிறது",
    "Paused": "நிறுத்தப்பட்டது",
    "Dismiss": "நிராகரி",
    "Download PDF": "PDF பதிவிறக்கம்",
    "Download CSV": "CSV பதிவிறக்கம்",
    "Download Excel": "Excel பதிவிறக்கம்",
    "Previous": "முந்தைய",
    "Next": "அடுத்தது",
    "No notifications found.": "அறிவிப்புகள் எதுவும் இல்லை.",
    "No matching users found.": "பொருந்தும் பயனர்கள் இல்லை.",
    "No matching schemes found.": "பொருந்தும் திட்டங்கள் இல்லை.",
    "No soil test reports recorded yet.": "மண் பரிசோதனை அறிக்கைகள் இன்னும் இல்லை.",
    "No labor logs recorded yet.": "தொழிலாளர் பதிவுகள் இன்னும் இல்லை.",
    "No machinery logs recorded yet.": "இயந்திரப் பதிவுகள் இன்னும் இல்லை.",
    "No open harvest listings right now. Post the first batch!": "தற்போது திறந்த அறுவடை பட்டியல் இல்லை.",
    "No incoming orders yet.": "வந்த ஆர்டர்கள் இன்னும் இல்லை.",
    "You have not placed any orders yet.": "நீங்கள் இன்னும் ஆர்டர் செய்யவில்லை.",
    "No scheme applications submitted yet.": "திட்ட விண்ணப்பங்கள் இன்னும் இல்லை.",
    "No farms registered": "பண்ணைகள் எதுவும் பதிவு செய்யப்படவில்லை",
    "No active crop cycles currently.": "நடப்பு பயிர் சுழற்சிகள் எதுவும் இல்லை.",
    "No audit logs found matching criteria.": "பொருந்தும் செயல்பாட்டு பதிவுகள் இல்லை.",

    // Django model field labels (normalized)
    "Area in acres": "பரப்பளவு (ஏக்கர்)",
    "Soil type": "மண் வகை",
    "Survey number": "சர்வே எண்",
    "Is irrigated": "பாசன வசதி",
    "Planned sowing date": "திட்டமிட்ட விதைப்பு தேதி",
    "Actual sowing date": "உண்மையான விதைப்பு தேதி",
    "Expected harvest date": "எதிர்பார்க்கும் அறுவடை தேதி",
    "Actual harvest date": "உண்மையான அறுவடை தேதி",
    "Target crop": "இலக்கு பயிர்",
    "Sample date": "மாதிரி எடுத்த தேதி",
    "Lab name": "ஆய்வகப் பெயர்",
    "Ph level": "pH அளவு",
    "Nitrogen kg ha": "நைட்ரஜன் (kg/ha)",
    "Phosphorus kg ha": "பாஸ்பரஸ் (kg/ha)",
    "Potassium kg ha": "பொட்டாசியம் (kg/ha)",
    "Organic carbon pct": "கரிம கார்பன் (%)",
    "Ec ds m": "மின் கடத்துத்திறன் (dS/m)",
    "Skill type": "திறன் வகை",
    "Daily wage": "தினசரி கூலி (₹)",
    "Is active": "செயலில் உள்ளதா",
    "Work date": "வேலை தேதி",
    "Task description": "வேலை விவரம்",
    "Attendance": "வருகை",
    "Wage paid": "கொடுத்த கூலி (₹)",
    "Ownership": "உரிமை",
    "Hourly rate": "மணி நேர கட்டணம் (₹)",
    "Vendor name": "வாடகை மையம் / உரிமையாளர்",
    "Used date": "பயன்படுத்திய தேதி",
    "Hours used": "பயன்படுத்திய மணி நேரம்",
    "Fuel cost": "எரிபொருள் செலவு (₹)",
    "Rental cost": "வாடகை செலவு (₹)",
    "Available quantity kg": "கையிருப்பு அளவு (கிலோ)",
    "Price per kg": "கிலோ விலை (₹)",
    "Quality grade": "தர நிலை",
    "Buyer name": "வாங்குபவர் பெயர்",
    "Buyer phone": "வாங்குபவர் கைபேசி",
    "Quantity kg": "அளவு (கிலோ)",
    "Offered price per kg": "கேட்கும் விலை (₹/கிலோ)",
    "Delivery notes": "டெலிவரி குறிப்புகள்",
    "Requested amount": "கோரும் தொகை (₹)",
    "Sale date": "விற்பனை தேதி",
    "Payment status": "கட்டண நிலை",
    "Amount paid": "செலுத்திய தொகை (₹)",
    "Expense category": "செலவு வகை",
    "Crop cycle": "பயிர் சுழற்சி",
    "Planting cycle": "பயிர் சுழற்சி"
  };

  const TA_PREFIXES = [
    ["Welcome back,", "நல்வரவு,"],
    ["Welcome back ", "நல்வரவு "],
    ["Weather Warning Active:", "வானிலை எச்சரிக்கை:"],
    ["Registration successful!", "பதிவு வெற்றிகரமாக முடிந்தது!"],
    ["Profile updated successfully.", "சுயவிவரம் வெற்றிகரமாக புதுப்பிக்கப்பட்டது."],
    ["Farm added successfully.", "பண்ணை வெற்றிகரமாக சேர்க்கப்பட்டது."],
    ["Farm updated successfully.", "பண்ணை வெற்றிகரமாக புதுப்பிக்கப்பட்டது."],
    ["Irrigate ", "பாசனம்: "],
    ["Harvest ", "அறுவடை: "],
    ["Collect Payment from ", "கட்டணம் வசூல்: "],
    ["Restock ", "சரக்கு நிரப்புக: "],
    ["Sold ", "விற்பனை: "],
    ["Leaf Scan: ", "இலை ஸ்கேன்: "],
    ["Irrigated ", "பாசனம் முடிந்தது: "],
    ["Expense: ", "செலவு: "],
    ["Benefit:", "பலன்:"],
    ["Eligibility:", "தகுதி:"],
    ["Docs:", "ஆவணங்கள்:"],
    ["Seller:", "விற்பனையாளர்:"],
    ["Total Requirement", "மொத்த தேவை"],
    ["Soil pH", "மண் pH"]
  ];

  const TA_PLACEHOLDERS = {
    "Choose a unique username": "தனித்துவமான பயனர்பெயர்",
    "First name": "முதல் பெயர்",
    "Last name": "கடைசி பெயர்",
    "Mobile phone number": "கைபேசி எண்",
    "Create secure password": "பாதுகாப்பான கடவுச்சொல்",
    "Confirm secure password": "கடவுச்சொல் உறுதிப்படுத்தல்",
    "Username, name, email, phone, or district": "பயனர்பெயர், பெயர், மின்னஞ்சல், எண் அல்லது மாவட்டம்",
    "Search PM-KISAN, insurance, irrigation, credit...": "PM-KISAN, காப்பீடு, பாசனம், கடன் தேடுக...",
    "Search crop, harvest title, or district/location...": "பயிர், தலைப்பு அல்லது ஊர் தேடுக...",
    "Search by username...": "பயனர்பெயரால் தேடுக...",
    "Search by crop, farm, notes...": "பயிர், பண்ணை அல்லது குறிப்பு தேடுக...",
    "Search disease name, symptoms, pathogen...": "நோய் பெயர், அறிகுறிகள் தேடுக...",
    "Search item, SKU, location, supplier...": "பொருள், SKU, இடம் தேடுக...",
    "Ask about crops, pests, irrigation, prices...": "பயிர்கள், பூச்சி, பாசனம், விலை பற்றி கேளுங்கள்...",
    "Ask a follow-up...": "தொடர் கேள்வி கேளுங்கள்...",
    "e.g. Pollachi, Kumbakonam, 641001 or 11.01,76.95": "உ-ம்: Pollachi, Kumbakonam, 641001"
  };

  function lookupExact(norm) {
    if (Object.prototype.hasOwnProperty.call(TA_EXACT, norm)) {
      return TA_EXACT[norm];
    }
    // Handle trailing ":" or " *" commonly emitted by Django form labels
    const colonMatch = norm.match(/^(.+?)\s*([:*])$/);
    if (colonMatch) {
      const base = colonMatch[1].trim();
      const suffix = colonMatch[2];
      if (Object.prototype.hasOwnProperty.call(TA_EXACT, base)) {
        return TA_EXACT[base] + (suffix === ":" ? ":" : " *");
      }
    }
    return null;
  }

  function translateText(raw) {
    if (!raw) return raw;
    const norm = raw.replace(/\s+/g, " ").trim();
    if (!norm) return raw;

    const exact = lookupExact(norm);
    if (exact) {
      const lead = raw.match(/^\s*/)[0];
      const trail = raw.match(/\s*$/)[0];
      return lead + exact + trail;
    }

    for (let i = 0; i < TA_PREFIXES.length; i++) {
      const [enPrefix, taPrefix] = TA_PREFIXES[i];
      if (norm.startsWith(enPrefix)) {
        const rest = norm.slice(enPrefix.length);
        const lead = raw.match(/^\s*/)[0];
        const trail = raw.match(/\s*$/)[0];
        return lead + taPrefix + rest + trail;
      }
    }
    return raw;
  }

  function applyTamilTranslations(root) {
    if (document.documentElement.dataset.lang !== "ta") {
      return;
    }

    const scope = root || document.body;
    if (!scope) return;

    scope.querySelectorAll("[data-ta]").forEach(function (el) {
      const taVal = el.getAttribute("data-ta");
      if (taVal && el.textContent !== taVal) {
        el.textContent = taVal;
      }
    });

    const walker = document.createTreeWalker(
      scope,
      NodeFilter.SHOW_TEXT,
      {
        acceptNode: function (node) {
          if (!node.parentElement) return NodeFilter.FILTER_REJECT;
          const tag = node.parentElement.tagName;
          if (tag === "SCRIPT" || tag === "STYLE" || tag === "TEXTAREA" || tag === "CODE" || tag === "PRE") {
            return NodeFilter.FILTER_REJECT;
          }
          if (node.parentElement.closest(".lang-switch-group") || node.parentElement.hasAttribute("data-ta")) {
            return NodeFilter.FILTER_REJECT;
          }
          return NodeFilter.FILTER_ACCEPT;
        }
      }
    );

    const nodes = [];
    let current;
    while ((current = walker.nextNode())) {
      nodes.push(current);
    }

    nodes.forEach(function (textNode) {
      const translated = translateText(textNode.nodeValue);
      if (translated !== textNode.nodeValue) {
        textNode.nodeValue = translated;
      }
    });

    scope.querySelectorAll("input[placeholder], textarea[placeholder]").forEach(function (el) {
      const ph = el.getAttribute("placeholder");
      if (ph && Object.prototype.hasOwnProperty.call(TA_PLACEHOLDERS, ph)) {
        el.setAttribute("placeholder", TA_PLACEHOLDERS[ph]);
      }
    });

    scope.querySelectorAll('input[type="submit"], input[type="button"]').forEach(function (el) {
      const val = el.value ? el.value.trim() : "";
      const hit = val ? lookupExact(val) : null;
      if (hit) {
        el.value = hit;
      }
    });

    scope.querySelectorAll("[title]").forEach(function (el) {
      if (el.closest(".lang-switch-group")) return;
      const t = el.getAttribute("title");
      const hit = t ? lookupExact(t.trim()) : null;
      if (hit) {
        el.setAttribute("title", hit);
      }
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    const lang = document.documentElement.dataset.lang || "en";
    try {
      localStorage.setItem("farmmgmt_lang", lang);
    } catch (e) {
      // Ignore storage restrictions
    }
    applyTamilTranslations(document.body);
  });
})();
