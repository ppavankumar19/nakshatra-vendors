"""Scraper configuration: cities, search mappings, user agents."""

# Cities grouped by state for reference
ANDHRA_PRADESH_CITIES = [
    "Vijayawada",
    "Visakhapatnam",
    "Guntur",
    "Tirupati",
    "Rajahmundry",
    "Nellore",
    "Kurnool",
    "Kakinada",
    "Eluru",
    "Ongole",
    "Anantapur",
    "Kadapa",
    "Chittoor",
    "Srikakulam",
    "Vizianagaram",
]

TELANGANA_CITIES = [
    "Hyderabad",
    "Secunderabad",
    "Warangal",
    "Karimnagar",
    "Khammam",
    "Nizamabad",
    "Mahbubnagar",
    "Nalgonda",
    "Adilabad",
    "Sangareddy",
    "Suryapet",
    "Miryalaguda",
]

TARGET_CITIES = ANDHRA_PRADESH_CITIES + TELANGANA_CITIES

# Maps our categories -> (search queries, default services to link)
CATEGORY_SEARCH_MAP: dict[str, dict] = {
    "Astrology & Vaasthu": {
        "queries": ["astrologers", "vastu-consultants", "numerologists"],
        "default_services": ["Horoscope Reading", "Vaasthu Consultation"],
    },
    "Purohith": {
        "queries": ["pandits", "purohit-services", "pooja-services"],
        "default_services": ["Wedding Ceremonies", "Griha Pravesham"],
    },
    "Function Halls": {
        "queries": ["function-halls", "banquet-halls", "marriage-halls"],
        "default_services": ["Wedding Halls", "Banquet Halls"],
    },
    "Catering": {
        "queries": ["caterers", "wedding-caterers", "vegetarian-caterers"],
        "default_services": ["Veg Catering", "Outdoor Catering"],
    },
    "Printing Press": {
        "queries": ["wedding-card-printers", "printing-press"],
        "default_services": ["Wedding Cards", "Digital Printing"],
    },
    "Photography & Videography": {
        "queries": ["wedding-photographers", "videographers"],
        "default_services": ["Wedding Photography", "Cinematic Videography"],
    },
    "Tent House & DJ": {
        "queries": ["tent-house", "dj-services", "stage-decorators"],
        "default_services": ["Tent Setup", "DJ Services"],
    },
    "Beauty Parlour": {
        "queries": ["bridal-makeup-artists", "beauty-parlours"],
        "default_services": ["Bridal Makeup", "Hair Styling"],
    },
    "Boutique": {
        "queries": ["bridal-wear-shops", "saree-shops"],
        "default_services": ["Bridal Wear", "Saree Collection"],
    },
    "Flower Decor": {
        "queries": ["flower-decorators", "wedding-decorators"],
        "default_services": ["Wedding Decoration", "Stage Flower Decor"],
    },
    "Mehendi": {
        "queries": ["mehendi-artists"],
        "default_services": ["Bridal Mehendi", "Arabic Mehendi"],
    },
    "Pooja Stores": {
        "queries": ["pooja-items-shops"],
        "default_services": ["Pooja Items", "Pooja Kits"],
    },
    "Event Managers": {
        "queries": ["event-organisers", "wedding-planners"],
        "default_services": ["Wedding Planning", "Corporate Events"],
    },
    "Tours & Travels": {
        "queries": ["tour-operators", "travel-agents", "car-rentals"],
        "default_services": ["Pilgrimage Tours", "Car Rental"],
    },
    "Skill Hub": {
        "queries": ["music-classes", "dance-classes"],
        "default_services": ["Music Classes", "Dance Classes"],
    },
    "Singers & Musicians": {
        "queries": ["orchestra-groups", "musicians-for-wedding"],
        "default_services": ["Nadaswaram", "Light Music"],
    },
    "Classical Dance": {
        "queries": ["bharatanatyam-dance-classes", "classical-dance-classes"],
        "default_services": ["Bharatanatyam", "Kuchipudi"],
    },
}

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
]

# Delay between requests (seconds)
MIN_DELAY = 3
MAX_DELAY = 6
