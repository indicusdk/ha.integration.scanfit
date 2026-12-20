"""Konstanter for Scanfit-integrationen (uofficiel)."""

DOMAIN = "scanfit"

# Offentlige Firebase-klientværdier fra Scanfit-appen (ikke hemmelige – de ligger i appen).
FIREBASE_API_KEY = "AIzaSyBBUkEGc9ojyOXxSv2kqa1Tj1yqeQBD1Cc"
FIREBASE_PROJECT = "scanfit-2de58"

SIGNIN_URL = (
    "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key="
    + FIREBASE_API_KEY
)
REFRESH_URL = "https://securetoken.googleapis.com/v1/token?key=" + FIREBASE_API_KEY
FIRESTORE_BASE = (
    f"https://firestore.googleapis.com/v1/projects/{FIREBASE_PROJECT}/databases/(default)/documents"
)
COLLECTION = "health-measurements"

# Kilder der er aktivitet fra telefonen – ikke vejninger.
ACTIVITY_SOURCES = {"appleHealth", "garmin", "healthconnect"}
WEIGHT_KEY = "01-body-weight"

UPDATE_MINUTES = 15

# nøgle: (navn, enhed, ikon, decimaler)
METRICS = {
    "01-body-weight": ("Vægt", "kg", "mdi:scale-bathroom", 2),
    "02-muscle-mass": ("Muskelprocent", "%", "mdi:arm-flex", 1),
    "03-fat-mass": ("Fedtprocent", "%", "mdi:water-percent", 1),
    "04-water-percentage": ("Vandprocent", "%", "mdi:water", 1),
    "06-body-age": ("Kropsalder", "år", "mdi:account-clock", 0),
    "07-muscle-fat-age": ("Muskel/fedt-alder", "år", "mdi:account-clock-outline", 0),
    "08-heart-rate": ("Puls", "bpm", "mdi:heart-pulse", 0),
    "09-cell-mass": ("Cellemasse", "kg", "mdi:dna", 1),
    "10-visceral-fat": ("Visceralt fedt", None, "mdi:stomach", 0),
    "11-intracellular": ("Intracellulært vand", None, "mdi:water-outline", 1),
    "12-extracellular": ("Ekstracellulært vand", None, "mdi:water-outline", 1),
    "13-subcutaneous": ("Underhudsfedt", "%", "mdi:layers", 1),
    "14-bone-mass": ("Knoglemasse", "kg", "mdi:bone", 2),
    "15-protein-mass": ("Protein", None, "mdi:food-steak", 1),
    "16-skeletal-index": ("Skeletmuskel-indeks", None, "mdi:human", 1),
    "17-bmi": ("BMI", None, "mdi:human-male-height", 1),
    "18-minerals-mass": ("Mineraler", "kg", "mdi:diamond-stone", 2),
    "19-skeletal-muscle-mass": ("Skeletmuskelmasse", "kg", "mdi:arm-flex-outline", 1),
    "20-body-score": ("Kropsscore", None, "mdi:star-circle", 0),
    "42-bmr": ("Basalforbrænding (BMR)", "kcal", "mdi:fire", 0),
}
