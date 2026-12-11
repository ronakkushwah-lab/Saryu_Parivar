"""Approximate district centres used to place member counts on the directory map."""

DISTRICT_COORDINATES = {
    'indore': (22.7196, 75.8577),
    'ujjain': (23.1765, 75.7885),
    'ratlam': (23.3315, 75.0367),
    'rajgarh': (23.8500, 76.7333),
    'badwani': (22.0363, 74.9022),
    'barwani': (22.0363, 74.9022),
    'bhopal': (23.2599, 77.4126),
    'dewas': (22.9676, 76.0534),
    'dhar': (22.6013, 75.3025),
    'khandwa': (21.8260, 76.3526),
    'khargone': (21.8230, 75.6140),
    'mandsaur': (24.0768, 75.0693),
    'neemuch': (24.4764, 74.8624),
    'shajapur': (23.4264, 76.2730),
    'agar': (23.7118, 76.0157),
    'alirajpur': (22.3131, 74.3640),
    'jabalpur': (23.1815, 79.9864),
    'gwalior': (26.2183, 78.1828),
    'ayodhya': (26.7922, 82.1998),
    'faizabad': (26.7755, 82.1409),
    'sultanpur': (26.2648, 82.0727),
    'pratapgarh': (25.8973, 81.9420),
    'ambedkar nagar': (26.4058, 82.6976),
    'amethi': (26.1560, 81.8100),
    'raebareli': (26.2309, 81.2331),
    'rae bareli': (26.2309, 81.2331),
    'lucknow': (26.8467, 80.9462),
    'varanasi': (25.3176, 82.9739),
    'jaunpur': (25.7464, 82.6837),
    'azamgarh': (26.0739, 83.1859),
    'gorakhpur': (26.7606, 83.3732),
    'basti': (26.8140, 82.7630),
    'gonDa': (27.1330, 81.9619),
    'gonda': (27.1330, 81.9619),
    'bahraich': (27.5743, 81.5947),
    'balrampur': (27.4296, 82.1800),
    'shravasti': (27.5070, 82.0350),
    'siddharthnagar': (27.2580, 83.0950),
    'sant kabir nagar': (26.7900, 83.0350),
    'bhadohi': (25.3950, 82.5700),
    'prayagraj': (25.4358, 81.8463),
    'allahabad': (25.4358, 81.8463),
    'kanpur': (26.4499, 80.3319),
    'delhi': (28.6139, 77.2090),
    'new delhi': (28.6139, 77.2090),
    'mumbai': (19.0760, 72.8777),
    'pune': (18.5204, 73.8567),
    'ahmedabad': (23.0225, 72.5714),
    'surat': (21.1702, 72.8311),
    'kolkata': (22.5726, 88.3639),
    'bengaluru': (12.9716, 77.5946),
    'bangalore': (12.9716, 77.5946),
    'hyderabad': (17.3850, 78.4867),
    'chennai': (13.0827, 80.2707),
    'jaipur': (26.9124, 75.7873),
}


def coordinates_for(district):
    if not district:
        return None
    key = ' '.join(str(district).strip().lower().split())
    point = DISTRICT_COORDINATES.get(key)
    if not point:
        return None
    return {'name': str(district).strip(), 'lat': point[0], 'lng': point[1]}
