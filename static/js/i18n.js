/**
 * Smart FarmMgmt — English / Tamil (தமிழ்) UI Translation Layer
 * Synced with Django's LocaleMiddleware via <html data-lang="en|ta">.
 */
(function () {
  "use strict";

  const TA_EXACT = {
    // Navbar & Navigation
    "Dashboard": "முகப்பு",
    "Farm Ops": "பண்ணை செயல்பாடுகள்",
    "My Farms": "என் பண்ணைகள்",
    "Crop Cycles": "பயிர் சுழற்சிகள்",
    "Irrigation Schedules": "பாசன அட்டவணை",
    "Smart Agri": "நவீன வேளாண்மை",
    "AI Disease Scan": "AI நோய் கண்டறிதல்",
    "Crop Recommendation": "பயிர் பரிந்துரை",
    "Weather Forecast": "வானிலை முன்னறிவிப்பு",
    "Business Hub": "வணிக மையம்",
    "Market Intelligence": "சந்தை நிலவரம்",
    "Sales & Invoices": "விற்பனை & பில்கள்",
    "Inventory & Supplies": "சரக்கு & பொருட்கள்",
    "Analytics & Reports": "பகுப்பாய்வு & அறிக்கைகள்",
    "Farm Analytics": "பண்ணை பகுப்பாய்வு",
    "Export Reports": "அறிக்கை பதிவிறக்கம்",
    "Audit Activity Logs": "செயல்பாட்டு பதிவுகள்",
    "Alerts": "எச்சரிக்கைகள்",
    "Admin": "நிர்வாகம்",
    "Install App": "ஆப் நிறுவு",
    "My Profile": "என் சுயவிவரம்",
    "Sign Out": "வெளியேறு",
    "Login": "உள்நுழைக",
    "Register": "பதிவு செய்க",

    // Mobile Bottom Nav & Footer
    "Home": "முகப்பு",
    "Crops": "பயிர்கள்",
    "Scan": "ஸ்கேன்",
    "Market": "சந்தை",
    "Progressive Web App • Offline Field Ready": "ஆப் வசதி • இணையம் இல்லாமலும் இயங்கும்",

    // Role Labels
    "Administrator": "நிர்வாகி",
    "Agriculture Officer": "வேளாண் அலுவலர்",
    "Farmer": "விவசாயி",

    // Login & Register Pages
    "Farmer Sign In": "விவசாயி உள்நுழைவு",
    "Access your farm management portal": "உங்கள் பண்ணை மேலாண்மை தளத்தை அணுகவும்",
    "Sign In to Account": "கணக்கில் உள்நுழையவும்",
    "New to FarmMgmt?": "FarmMgmt-க்கு புதியவரா?",
    "Create an account": "புதிய கணக்கு உருவாக்கவும்",
    "Farmer Account Registration": "விவசாயி கணக்கு பதிவு",
    "Join the Smart Agriculture network to manage farms, crops, sales, and advisory.": "பண்ணைகள், பயிர்கள், விற்பனை மற்றும் ஆலோசனைகளை நிர்வகிக்க இணையுங்கள்.",
    "Username": "பயனர்பெயர் (Username)",
    "Username:": "பயனர்பெயர்:",
    "First Name": "முதல் பெயர்",
    "Last Name": "கடைசி பெயர்",
    "Email Address": "மின்னஞ்சல் முகவரி",
    "Mobile Number": "கைபேசி எண்",
    "State": "மாநிலம்",
    "District": "மாவட்டம்",
    "Password": "கடவுச்சொல் (Password)",
    "Password:": "கடவுச்சொல்:",
    "Confirm Password": "கடவுச்சொல்லை உறுதி செய்க",
    "Password Security Requirements:": "கடவுச்சொல் பாதுகாப்பு விதிகள்:",
    "Must contain at least 8 characters.": "குறைந்தது 8 எழுத்துகள் இருக்க வேண்டும்.",
    "Cannot be entirely numeric or commonly used.": "முழுவதும் எண்களாகவோ எளிய சொல்லாகவோ இருக்கக் கூடாது.",
    "Cannot be overly similar to your personal information.": "உங்கள் தனிப்பட்ட தகவலுக்கு மிகவும் ஒத்திருக்கக் கூடாது.",
    "Create Farmer Account": "விவசாயி கணக்கை உருவாக்கவும்",
    "Already registered?": "ஏற்கனவே பதிவு செய்துள்ளீர்களா?",
    "Sign in here": "இங்கே உள்நுழையவும்",
    "-- Select District --": "-- மாவட்டத்தைத் தேர்ந்தெடுக்கவும் --",

    // Farmer Dashboard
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
    "Crop": "பயிர்",
    "Farm Location": "பண்ணை இடம்",
    "Planted Area": "பயிரிடப்பட்ட பரப்பு",
    "Sown Date": "விதைத்த தேதி",
    "Est. Harvest": "எதிர்பார்க்கும் அறுவடை",
    "Status": "நிலை",
    "Actions": "செயல்கள்",
    "Edit": "திருத்து",
    "Delete": "நீக்கு",
    "Plant a new crop": "புதிய பயிர் நடு",

    // Admin Dashboard
    "🛠️ System Administration & Agro-Analytics": "🛠️ கணினி நிர்வாகம் & வேளாண் பகுப்பாய்வு",
    "Platform-wide operations, active acreage, financial volume, and farmer activity.": "தளத்தின் ஒட்டுமொத்த செயல்பாடுகள், சாகுபடி பரப்பு, வருவாய் மற்றும் விவசாயி விவரங்கள்.",
    "Open Django Admin →": "Django நிர்வாகத்தைத் திற →",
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

    // Common Buttons, Labels & Statuses
    "Save": "சேமி",
    "Submit": "சமர்ப்பி",
    "Cancel": "ரத்து செய்",
    "Back": "பின்செல்",
    "Search": "தேடு",
    "Filter": "வடிகட்டு",
    "Reset": "மீட்டமை",
    "Add": "சேர்",
    "Update": "புதுப்பி",
    "View": "காண்க",
    "Details": "விவரங்கள்",
    "Download PDF": "PDF பதிவிறக்கம்",
    "Download CSV": "CSV பதிவிறக்கம்",
    "Download Excel": "Excel பதிவிறக்கம்",
    "Mark All Read": "அனைத்தையும் படித்ததாகக் குறி",
    "No notifications": "அறிவிப்புகள் இல்லை",
    "Sown": "விதைக்கப்பட்டது",
    "Growing": "வளர்ச்சி நிலை",
    "Harvested": "அறுவடை முடிந்தது",
    "Failed": "தோல்வி",
    "Pending": "நிலுவை",
    "Paid": "செலுத்தப்பட்டது",
    "Partial": "பகுதி செலுத்தப்பட்டது"
  };

  const TA_PREFIXES = [
    ["Welcome back, ", "நல்வரவு, "],
    ["Weather Warning Active:", "வானிலை எச்சரிக்கை:"],
    ["Registration successful!", "பதிவு வெற்றிகரமாக முடிந்தது!"],
    ["Profile updated successfully.", "சுயவிவரம் வெற்றிகரமாக புதுப்பிக்கப்பட்டது."],
    ["Farm added successfully.", "பண்ணை வெற்றிகரமாக சேர்க்கப்பட்டது."],
    ["Farm updated successfully.", "பண்ணை வெற்றிகரமாக புதுப்பிக்கப்பட்டது."]
  ];

  const TA_PLACEHOLDERS = {
    "Choose a unique username": "தனித்துவமான பயனர்பெயர்",
    "First name": "முதல் பெயர்",
    "Last name": "கடைசி பெயர்",
    "name@example.com": "name@example.com",
    "Mobile phone number": "கைபேசி எண்",
    "Create secure password": "பாதுகாப்பான கடவுச்சொல்",
    "Confirm secure password": "கடவுச்சொல் உறுதிப்படுத்தல்"
  };

  function translateText(raw) {
    if (!raw) return raw;
    const trimmed = raw.trim();
    if (!trimmed) return raw;

    if (Object.prototype.hasOwnProperty.call(TA_EXACT, trimmed)) {
      return raw.replace(trimmed, TA_EXACT[trimmed]);
    }

    for (let i = 0; i < TA_PREFIXES.length; i++) {
      const [enPrefix, taPrefix] = TA_PREFIXES[i];
      if (trimmed.startsWith(enPrefix)) {
        const rest = trimmed.slice(enPrefix.length);
        return raw.replace(trimmed, taPrefix + rest);
      }
    }
    return raw;
  }

  function applyTamilTranslations() {
    if (document.documentElement.dataset.lang !== "ta") {
      return;
    }

    document.querySelectorAll("[data-ta]").forEach(function (el) {
      const taVal = el.getAttribute("data-ta");
      if (taVal) {
        el.textContent = taVal;
      }
    });

    const walker = document.createTreeWalker(
      document.body,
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

    document.querySelectorAll("input[placeholder], textarea[placeholder]").forEach(function (el) {
      const ph = el.getAttribute("placeholder");
      if (ph && Object.prototype.hasOwnProperty.call(TA_PLACEHOLDERS, ph)) {
        el.setAttribute("placeholder", TA_PLACEHOLDERS[ph]);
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
    applyTamilTranslations();
  });
})();
