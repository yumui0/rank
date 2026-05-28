import csv
import random

def generate_lota_stats(n=500, filename='LOTAstats.csv'):
    """
    Generates n player stats correlated with their skill level.
    Distribution: Unicum 10%, Bon 25%, Moyen 30%, Mauvais 20%, Tomato 15%
    """
    categories = (
        ['Unicum']  * int(n * 0.10) +
        ['Bon']     * int(n * 0.25) +
        ['Moyen']   * int(n * 0.30) +
        ['Mauvais'] * int(n * 0.20) +
        ['Tomato']  * (n - int(n*0.10) - int(n*0.25) - int(n*0.30) - int(n*0.20))
    )
    random.shuffle(categories)

    # (mean, std) per stat per category
    params = {
        'Unicum':  {'frags': (35, 6),  'death': (7,  3),  'powerup': (55, 8),  'covdist': (18, 3)},
        'Bon':     {'frags': (27, 6),  'death': (14, 4),  'powerup': (44, 9),  'covdist': (14, 3)},
        'Moyen':   {'frags': (19, 5),  'death': (23, 5),  'powerup': (33, 8),  'covdist': (10, 3)},
        'Mauvais': {'frags': (11, 4),  'death': (34, 6),  'powerup': (22, 7),  'covdist': (6,  2)},
        'Tomato':  {'frags': (5,  3),  'death': (47, 7),  'powerup': (13, 5),  'covdist': (3,  2)},
    }

    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(['pseudo', 'frags', 'death', 'powerup', 'covdist', 'categorie'])
        for i, cat in enumerate(categories):
            p = params[cat]
            frags   = max(1,   round(random.gauss(p['frags'][0],   p['frags'][1]),   1))
            death   = max(1,   round(random.gauss(p['death'][0],   p['death'][1]),   1))
            powerup = max(1,   round(random.gauss(p['powerup'][0], p['powerup'][1]), 1))
            covdist = max(0.5, round(random.gauss(p['covdist'][0], p['covdist'][1]), 1))
            writer.writerow([f'Player{i+1:03d}', frags, death, powerup, covdist, cat])

    print(f"[OK] {n} players written to {filename}")

if __name__ == '__main__':
    generate_lota_stats()
