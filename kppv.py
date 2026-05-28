"""
kppv.py  –  K Plus Proches Voisins (KNN) for League of the Ancients
Most discriminating features: frags & death (highest variance between classes)
All 4 features are used for the actual prediction (normalised Euclidean distance).
"""
import csv
import math

# ── Constants ────────────────────────────────────────────────────────────────
FEATURES   = ['frags', 'death', 'powerup', 'covdist']
CATEGORIES = ['Unicum', 'Bon', 'Moyen', 'Mauvais', 'Tomato']

TOUR_MAP = {
    'Tomato':  '1er Tour',
    'Mauvais': '2ème Tour',
    'Moyen':   '3ème Tour',
    'Bon':     '4ème Tour',
    'Unicum':  'Tour Ultime',
}

TOUR_ORDER = {
    'Tomato': 1, 'Mauvais': 2, 'Moyen': 3, 'Bon': 4, 'Unicum': 5
}

COLOR_MAP = {
    'Tomato':  '#e74c3c',
    'Mauvais': '#e67e22',
    'Moyen':   '#f1c40f',
    'Bon':     '#2ecc71',
    'Unicum':  '#9b59b6',
}

# ── Data loading ─────────────────────────────────────────────────────────────
def load_data(filename='LOTAstats.csv'):
    """Load the training CSV, return list of dicts."""
    data = []
    with open(filename, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            data.append({
                'pseudo':    row['pseudo'],
                'frags':     float(row['frags']),
                'death':     float(row['death']),
                'powerup':   float(row['powerup']),
                'covdist':   float(row['covdist']),
                'categorie': row['categorie'],
            })
    return data

# ── Normalisation ─────────────────────────────────────────────────────────────
def compute_bounds(data):
    """Return (mins, maxs) dicts for all features."""
    mins = {f: min(p[f] for p in data) for f in FEATURES}
    maxs = {f: max(p[f] for p in data) for f in FEATURES}
    return mins, maxs

def normalize_point(point, mins, maxs):
    """Min-max normalise a single player dict."""
    normed = {}
    for f in FEATURES:
        span = maxs[f] - mins[f]
        normed[f] = (point[f] - mins[f]) / span if span else 0.0
    return normed

def normalize_dataset(data, mins, maxs):
    """Normalise the whole dataset, keeping non-feature keys intact."""
    result = []
    for p in data:
        n = normalize_point(p, mins, maxs)
        n['pseudo']    = p['pseudo']
        n['categorie'] = p['categorie']
        result.append(n)
    return result

# ── Distance ──────────────────────────────────────────────────────────────────
def euclidean(p1, p2):
    """Euclidean distance over all 4 normalised features."""
    return math.sqrt(sum((p1[f] - p2[f]) ** 2 for f in FEATURES))

# ── Core KNN ─────────────────────────────────────────────────────────────────
def kppv(new_player_raw, data, k=7):
    """
    Classify a new player using K-nearest neighbours.

    Parameters
    ----------
    new_player_raw : dict  {frags, death, powerup, covdist}
    data           : list of raw training dicts (loaded from CSV)
    k              : number of neighbours

    Returns
    -------
    categorie  : str  – predicted category
    tour       : str  – corresponding tournament round
    neighbours : list – k closest neighbours (raw) with their distances
    votes      : dict – vote counts per category
    """
    mins, maxs = compute_bounds(data)
    data_norm  = normalize_dataset(data, mins, maxs)
    player_norm = normalize_point(new_player_raw, mins, maxs)

    # Compute distances to every training point
    distances = [
        (euclidean(player_norm, p), p)
        for p in data_norm
    ]
    distances.sort(key=lambda x: x[0])
    k_nearest = distances[:k]

    # Majority vote
    votes = {}
    for _, p in k_nearest:
        cat = p['categorie']
        votes[cat] = votes.get(cat, 0) + 1

    predicted = max(votes, key=votes.get)
    tour       = TOUR_MAP[predicted]

    # Return neighbours with their raw distance
    neighbours_info = [
        {'pseudo': p['pseudo'], 'categorie': p['categorie'], 'distance': round(d, 4)}
        for d, p in k_nearest
    ]

    return predicted, tour, neighbours_info, votes

# ── Batch classification for CSV upload ──────────────────────────────────────
def classify_batch(participants, data, k=7):
    """
    Classify a list of participant dicts {pseudo, frags, death, powerup, covdist}.
    Returns a list of result dicts sorted by ascending tour access order.
    """
    results = []
    for p in participants:
        cat, tour, _, _ = kppv(p, data, k)
        results.append({
            'pseudo':    p['pseudo'],
            'frags':     p['frags'],
            'death':     p['death'],
            'powerup':   p['powerup'],
            'covdist':   p['covdist'],
            'niveau':    cat,
            'tour':      tour,
            'order':     TOUR_ORDER[cat],
            'color':     COLOR_MAP[cat],
        })
    results.sort(key=lambda x: x['order'])
    return results
