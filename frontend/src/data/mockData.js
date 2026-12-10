export const translations = {
  en: {
    appName: "Uzhavan Agri",
    tagline: "Smart Agriculture Management",
    dashboard: "Overview",
    crops: "Crops & Harvest",
    weather: "Weather & Agro",
    disease: "AI Disease Doctor",
    irrigation: "Smart Irrigation",
    market: "Mandi Prices",
    sales: "Sales & Invoices",
    analytics: "Financial Analytics",
    assistant: "AI Agri Expert",
    alerts: "Alerts & Advisories",
    settings: "Farm Profile",
    quickActions: "Quick Actions",
    greeting: "Vanakkam, Karthikeyan!",
    greetingSub: "Here is your live farm telemetry and daily agricultural schedule.",
    totalLand: "Total Land Holding",
    activeCrops: "Crops in Cultivation",
    estimatedYield: "Projected Harvest Yield",
    monthlyRevenue: "Quarterly Revenue",
    liveWeather: "Live Micro-Climate",
    addCrop: "Log New Sowing",
    diagnosePlant: "Scan Plant Disease",
    triggerIrrigation: "Start Water Valve",
    checkMarket: "Check Mandi Rate",
  },
  ta: {
    appName: "உழவன் அக்ரி",
    tagline: "நவீன விவசாய மேலாண்மை தளம்",
    dashboard: "முகப்பு மேலோட்டம்",
    crops: "பயிர்கள் & அறுவடை",
    weather: "வானிலை & முன்னறிவிப்பு",
    disease: "AI பயிர் நோய் கண்டறிதல்",
    irrigation: "நுண்ணீர் பாசனம்",
    market: "மண்டி சந்தை நிலவரம்",
    sales: "விற்பனை & பில்கள்",
    analytics: "வருவாய் பகுப்பாய்வு",
    assistant: "AI வேளாண் ஆலோசகர்",
    alerts: "எச்சரிக்கைகள் & தகவல்கள்",
    settings: "விவசாயி சுயவிவரம்",
    quickActions: "விரைவு செயல்பாடுகள்",
    greeting: "வணக்கம், கார்த்திகேயன்!",
    greetingSub: "உங்கள் பண்ணை நிலவரம் மற்றும் இன்றைய விவசாய பணிகளின் சுருக்கம்.",
    totalLand: "மொத்த நிலப்பரப்பு",
    activeCrops: "நடப்பு பயிர்கள்",
    estimatedYield: "எதிர்பார்க்கப்படும் மகசூல்",
    monthlyRevenue: "காலாண்டு வருமானம்",
    liveWeather: "நேரலை தட்பவெப்பநிலை",
    addCrop: "புதிய பயிர் பதிவு",
    diagnosePlant: "நோய் ஸ்கேன் செய்க",
    triggerIrrigation: "பாசனத்தை துவங்கு",
    checkMarket: "சந்தை விலை காண்க",
  }
};

export const initialFarmerProfile = {
  name: "Karthikeyan Ramasamy",
  nameTa: "கார்த்திகேயன் ராமசாமி",
  farmerId: "TN-CBE-2024-8841",
  farmName: "Annapoorani Natural Farms",
  location: "Pollachi, Coimbatore, Tamil Nadu",
  coordinates: "10.6609° N, 77.0048° E",
  totalAcres: 14.5,
  soilType: "Red Loamy & Black Clay",
  waterSource: "Open Well & Drip Borewell",
  organicCertified: true,
  phone: "+91 98421 67890",
};

export const initialCrops = [
  {
    id: "crop-1",
    name: "Ponni Paddy (Rice)",
    nameTa: "பொன்னி நெல்",
    variety: "BPT 5204",
    field: "North Field - Sector A",
    area: "5.0 Acres",
    sownDate: "2024-01-15",
    expectedHarvest: "2024-05-20",
    stage: "Tillering & Flowering",
    progress: 68,
    status: "Healthy",
    healthScore: 94,
    estYield: "12,500 kg",
    waterNeeds: "High (5 cm standing water)",
    fertilizerStatus: "Bio-NPK applied 12 days ago",
  },
  {
    id: "crop-2",
    name: "Robusta Banana",
    nameTa: "ரோபஸ்டா வாழை",
    variety: "Grand Naine / G9",
    field: "River View Orchard - Sector B",
    area: "4.0 Acres",
    sownDate: "2023-10-05",
    expectedHarvest: "2024-08-15",
    stage: "Bunch Emergence",
    progress: 75,
    status: "Attention Needed",
    healthScore: 82,
    estYield: "38,000 kg",
    waterNeeds: "Moderate Drip (45 L/plant/day)",
    fertilizerStatus: "Potash scheduled this Friday",
  },
  {
    id: "crop-3",
    name: "Co-3 Hybrid Tomato",
    nameTa: "கோ-3 தக்காளி",
    variety: "TNAU Co-3 Semi-determinate",
    field: "Polyhouse & Open Bed - Sector C",
    area: "2.5 Acres",
    sownDate: "2024-02-01",
    expectedHarvest: "2024-04-28",
    stage: "Fruit Maturation",
    progress: 88,
    status: "Healthy",
    healthScore: 96,
    estYield: "22,000 kg",
    waterNeeds: "Drip Fertigation active",
    fertilizerStatus: "Micronutrient spray completed",
  },
  {
    id: "crop-4",
    name: "Erode Gold Turmeric",
    nameTa: "ஈரோடு மஞ்சள்",
    variety: "Curcuma Longa (High Curcumin)",
    field: "East Terrace - Sector D",
    area: "3.0 Acres",
    sownDate: "2023-07-20",
    expectedHarvest: "2024-04-10",
    stage: "Rhizome Ripening",
    progress: 95,
    status: "Ready for Harvest",
    healthScore: 98,
    estYield: "7,800 kg (cured)",
    waterNeeds: "Low (Soil drying phase)",
    fertilizerStatus: "Final neem cake mulched",
  }
];

export const weatherTelemetry = {
  temperature: 31,
  feelsLike: 34,
  condition: "Partly Cloudy",
  conditionTa: "பகுதி மேகமூட்டம்",
  humidity: 64,
  rainfallProb: 18,
  windSpeed: "12 km/h ENE",
  soilMoisture: "62% (Optimal)",
  uvIndex: "7 (High)",
  barometer: "1012 hPa",
  advisory: "Favorable conditions for foliar spray. Low rain chance over the next 48 hours in Pollachi belt.",
  forecast: [
    { day: "Today", temp: "31° / 23°", rain: "15%", icon: "🌤️", status: "Ideal for field spray" },
    { day: "Tomorrow", temp: "32° / 22°", rain: "20%", icon: "☀️", status: "Warm & sunny" },
    { day: "Saturday", temp: "33° / 24°", rain: "35%", icon: "⛅", status: "Afternoon breeze" },
    { day: "Sunday", temp: "29° / 22°", rain: "65%", icon: "🌧️", status: "Moderate showers expected" },
    { day: "Monday", temp: "28° / 21°", rain: "50%", icon: "🌦️", status: "Light drizzle" }
  ]
};

export const sampleDiseases = [
  {
    id: "dis-1",
    crop: "Rice / Paddy",
    diseaseName: "Paddy Blast (Magnaporthe oryzae)",
    tamilName: "நெல் குலை நோய்",
    severity: "High",
    confidence: "96.4%",
    symptoms: "Spindle-shaped elliptical spots with grayish-white centers and brownish margins on leaf blades.",
    organicCure: "Spray 10% Pseudomonas fluorescens broth or Neem seed kernel extract (NSKE 5%).",
    chemicalCure: "Foliar application of Tricyclazole 75% WP @ 0.6g/L of water at early appearance.",
    preventive: "Avoid excessive nitrogenous fertilizer application. Ensure clean field borders.",
    demoImage: "https://images.unsplash.com/photo-1530595467537-0b5996c41f2d?w=400&auto=format&fit=crop&q=80"
  },
  {
    id: "dis-2",
    crop: "Tomato",
    diseaseName: "Early Blight (Alternaria solani)",
    tamilName: "தக்காளி இலை கருகல் நோய்",
    severity: "Medium",
    confidence: "94.8%",
    symptoms: "Concentric target-board rings with yellow halos on lower foliage, spreading upwards.",
    organicCure: "Spray Trichoderma viride or Panchagavya 3% spray in evening hours.",
    chemicalCure: "Mancozeb 75% WP @ 2g/L or Chlorothalonil 75% WP @ 2g/L water.",
    preventive: "Stake tomato vines off moist ground and practice drip irrigation instead of overhead sprinklers.",
    demoImage: "https://images.unsplash.com/photo-1592417817098-8f3d6910985b?w=400&auto=format&fit=crop&q=80"
  },
  {
    id: "dis-3",
    crop: "Banana",
    diseaseName: "Black Sigatoka Leaf Spot",
    tamilName: "வாழை சிகடோகா இலைப்புள்ளி",
    severity: "High",
    confidence: "91.2%",
    symptoms: "Reddish-brown narrow streaks parallel to leaf veins, turning dark brown and drying leaf surface.",
    organicCure: "Prune badly infected leaves. Spray mineral oil emulsified with copper hydroxide.",
    chemicalCure: "Propiconazole 25% EC @ 1ml/L + wetting agent during rainy transitions.",
    preventive: "Maintain proper drainage in banana rows to avoid waterlogging and high humidity pockets.",
    demoImage: "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400&auto=format&fit=crop&q=80"
  }
];

export const irrigationZones = [
  {
    id: "zone-1",
    name: "Sector A - Paddy Field Lowlands",
    nameTa: "பிரிவு A - நெல் வயல் பகுதி",
    method: "Canal & Submersible Motor",
    status: "Idle",
    soilMoisture: 72,
    valveOpen: false,
    nextSchedule: "Today at 05:30 PM (2 Hours)",
    flowRate: "120 L/min",
    lastRun: "Yesterday, 3h 15m",
  },
  {
    id: "zone-2",
    name: "Sector B - Banana Drip Line",
    nameTa: "பிரிவு B - வாழை சொட்டுநீர்",
    method: "Automated Pressure Compensating Drip",
    status: "Active",
    soilMoisture: 58,
    valveOpen: true,
    nextSchedule: "Active now (Closes at 01:00 PM)",
    flowRate: "85 L/min",
    lastRun: "Currently Running",
  },
  {
    id: "zone-3",
    name: "Sector C - Tomato Bed Sprinklers",
    nameTa: "பிரிவு C - தக்காளி தெளிப்பு பாசனம்",
    method: "Micro-Sprinklers with Fertigation",
    status: "Idle",
    soilMoisture: 65,
    valveOpen: false,
    nextSchedule: "Tomorrow at 06:00 AM (45 Mins)",
    flowRate: "45 L/min",
    lastRun: "Today, 45m at 06:00 AM",
  }
];

export const mandiRates = [
  {
    commodity: "Ponni Paddy (Grade A)",
    tamilName: "பொன்னி நெல் (முதல் தரம்)",
    mandi: "Pollachi Regulated Market",
    price: 2450,
    unit: "per Quintal (100kg)",
    trend: "+₹65 (2.7%)",
    direction: "up",
    stateAverage: 2380,
    demand: "High",
  },
  {
    commodity: "Cavendish Banana (G9)",
    tamilName: "வாழைத்தார் (G9)",
    mandi: "Oddanchatram Central Market",
    price: 32,
    unit: "per kg",
    trend: "-₹2 (-5.8%)",
    direction: "down",
    stateAverage: 30,
    demand: "Moderate",
  },
  {
    commodity: "Tomato (Hybrid Country)",
    tamilName: "தக்காளி (நாட்டு & கலப்பினம்)",
    mandi: "Koyambedu Wholesale, Chennai",
    price: 48,
    unit: "per kg",
    trend: "+₹8 (+20.0%)",
    direction: "up",
    stateAverage: 42,
    demand: "Very High",
  },
  {
    commodity: "Finger Turmeric (Unpolished)",
    tamilName: "மஞ்சள் விரலி (ஈரோடு)",
    mandi: "Erode Turmeric Complex",
    price: 16800,
    unit: "per Quintal (100kg)",
    trend: "+₹350 (+2.1%)",
    direction: "up",
    stateAverage: 16200,
    demand: "Bullish",
  },
  {
    commodity: "Coconut (Dry Copra)",
    tamilName: "தேங்காய் பருப்பு (கொப்பரை)",
    mandi: "Kangayam Mandi",
    price: 92,
    unit: "per kg",
    trend: "+₹4 (+4.5%)",
    direction: "up",
    stateAverage: 88,
    demand: "Steady",
  }
];

export const recentSales = [
  {
    id: "INV-2024-001",
    buyer: "Cauvery Organic Retailers",
    crop: "Erode Gold Turmeric",
    quantity: "2,400 kg",
    amount: "₹4,03,200",
    date: "2024-02-18",
    status: "Paid",
    invoicePdf: "#"
  },
  {
    id: "INV-2024-002",
    buyer: "Nilgiri Fresh Produce Consortium",
    crop: "Tomato Hybrid Co-3",
    quantity: "4,500 kg",
    amount: "₹1,89,000",
    date: "2024-02-28",
    status: "Paid",
    invoicePdf: "#"
  },
  {
    id: "INV-2024-003",
    buyer: "ITC Agri Business Division",
    crop: "BPT Ponni Paddy Seed",
    quantity: "6,000 kg",
    amount: "₹1,56,000",
    date: "2024-03-05",
    status: "Pending Clearance",
    invoicePdf: "#"
  },
  {
    id: "INV-2024-004",
    buyer: "Kovai Export Fruits Hub",
    crop: "Robusta Banana Bunches",
    quantity: "8,200 kg",
    amount: "₹2,62,400",
    date: "2024-03-12",
    status: "Paid",
    invoicePdf: "#"
  }
];

export const farmAlerts = [
  {
    id: "alt-1",
    type: "warning",
    title: "Heavy Rainfall Forecast for Sunday",
    titleTa: "ஞாயிற்றுக்கிழமை கனமழை எச்சரிக்கை",
    description: "IMD radar detects cyclonic trough moving across southern TN. Clear drainage channels around Paddy plots.",
    time: "2 hours ago",
    read: false
  },
  {
    id: "alt-2",
    type: "urgent",
    title: "Tomato Market Spike Alert (+20%)",
    titleTa: "தக்காளி சந்தை விலை உயர்வு (+20%)",
    description: "Koyambedu Mandi price reached ₹48/kg due to supply crunch. Optimum time to harvest Sector C tomatoes.",
    time: "4 hours ago",
    read: false
  },
  {
    id: "alt-3",
    type: "info",
    title: "Drip Irrigation Zone 2 Cycle Completed",
    titleTa: "வாழை சொட்டுநீர் பாசனம் வெற்றிகரமாக முடிந்தது",
    description: "Banana plot received 8,500 Liters of water today. Soil moisture is at optimal 68%.",
    time: "Yesterday",
    read: true
  }
];

export const assistantPredefinedPrompts = [
  {
    en: "What is the recommended NPK ratio for paddy flowering stage?",
    ta: "நெல் பூக்கும் பருவத்தில் பரிந்துரைக்கப்படும் உரம் என்ன?",
    responseEn: "For paddy in the flowering to panicle stage, top-dressing with Potassium (MOP @ 25 kg/acre) along with 2% DAP or 1% Urea foliar spray increases grain filling and reduces chaffy grains. Ensure standing water of 2.5 to 5 cm.",
    responseTa: "நெல் பூக்கும் மற்றும் கதிர் வரும் தருணத்தில், ஏக்கருக்கு 25 கிலோ பொட்டாஷ் (MOP) இடவேண்டும். மேலும் 2% DAP அல்லது 1% யூரியா இலைவழி தெளிப்பு மணிகள் திரட்சியாகவும், பதர் குறையவும் உதவும்."
  },
  {
    en: "How to apply for Tamil Nadu drip irrigation subsidy (PMKSY)?",
    ta: "தமிழ்நாடு சொட்டுநீர் பாசன மானியம் பெறுவது எப்படி?",
    responseEn: "Small & marginal farmers get 100% subsidy; others get 75% subsidy under PMKSY. Apply via the TNHORT portal or visit your local Block Assistant Director of Horticulture office with Chitta, Adangal, Aadhaar, and FMB sketch.",
    responseTa: "சிறு மற்றும் குறு விவசாயிகளுக்கு 100% மானியமும், மற்ற விவசாயிகளுக்கு 75% மானியமும் வழங்கப்படுகிறது. சிட்டா, அடங்கல், ஆதார், வரைபடத்துடன் வட்டார தோட்டக்கலை உதவி இயக்குனர் அலுவலகத்திலோ அல்லது TNHORT இணையதளத்திலோ விண்ணப்பிக்கலாம்."
  },
  {
    en: "How do I control leaf spot in turmeric organically?",
    ta: "மஞ்சள் இலைப்புள்ளி நோயை இயற்கை முறையில் கட்டுப்படுத்துவது எப்படி?",
    responseEn: "Spray Pseudomonas fluorescens @ 10g/L or 3% Panchagavya with 0.5% Neem oil at 15-day intervals. Avoid excess moisture in furrows and ensure proper drainage.",
    responseTa: "சூடோமோனாஸ் 10 கிராம்/லிட்டர் அல்லது 3% பஞ்சகாவ்யாவுடன் 0.5% வேப்ப எண்ணெய் கலந்து 15 நாட்கள் இடைவெளியில் தெளிக்கவும். பாத்திகளில் தேங்கும் தண்ணீரை உடனடியாக வெளியேற்றவும்."
  }
];
