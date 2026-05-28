"""
app.py  –  League of the Ancients  –  Flask web application
"""
import os
import csv
import io
import uuid
from flask import (Flask, render_template, request,
                   redirect, url_for, send_file, flash)
from kppv import load_data, kppv, classify_batch, TOUR_MAP, COLOR_MAP

# ── App setup ─────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = 'lota-secret-2024'

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
CSV_TRAIN   = os.path.join(BASE_DIR, 'LOTAstats.csv')
UPLOAD_DIR  = os.path.join(BASE_DIR, 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Load training data once at startup
training_data = load_data(CSV_TRAIN)

# ── Routes ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/formulaire')
def formulaire():
    return render_template('formulaire.html')


@app.route('/resultat', methods=['POST'])
def resultat():
    try:
        player = {
            'pseudo':  request.form.get('pseudo', 'Joueur Anonyme').strip(),
            'frags':   float(request.form['frags']),
            'death':   float(request.form['death']),
            'powerup': float(request.form['powerup']),
            'covdist': float(request.form['covdist']),
        }
    except (ValueError, KeyError):
        flash('Veuillez remplir tous les champs correctement.', 'error')
        return redirect(url_for('formulaire'))

    categorie, tour, neighbours, votes = kppv(player, training_data, k=7)

    return render_template('resultat.html',
                           player=player,
                           categorie=categorie,
                           tour=tour,
                           neighbours=neighbours,
                           votes=votes,
                           color=COLOR_MAP[categorie])


@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'GET':
        return render_template('upload.html')

    # POST – process uploaded CSV
    if 'csv_file' not in request.files:
        flash('Aucun fichier sélectionné.', 'error')
        return redirect(url_for('upload'))

    f = request.files['csv_file']
    if f.filename == '':
        flash('Aucun fichier sélectionné.', 'error')
        return redirect(url_for('upload'))

    # Parse uploaded CSV
    participants = []
    try:
        stream = io.StringIO(f.stream.read().decode('utf-8'))
        reader = csv.DictReader(stream, delimiter=';')
        for row in reader:
            participants.append({
                'pseudo':  row['pseudo'].strip('"'),
                'frags':   float(row['frags']),
                'death':   float(row['death']),
                'powerup': float(row['powerup']),
                'covdist': float(row['covdist']),
            })
    except Exception as e:
        flash(f'Erreur lors de la lecture du fichier : {e}', 'error')
        return redirect(url_for('upload'))

    if not participants:
        flash('Le fichier CSV est vide.', 'error')
        return redirect(url_for('upload'))

    # Classify all participants
    results = classify_batch(participants, training_data, k=7)

    # Build result CSV and save temporarily
    result_filename = f'resultats_{uuid.uuid4().hex[:8]}.csv'
    result_path     = os.path.join(UPLOAD_DIR, result_filename)
    with open(result_path, 'w', newline='', encoding='utf-8') as out:
        writer = csv.writer(out, delimiter=';')
        writer.writerow(['Pseudo participant', 'Niveau', 'Rang'])
        for r in results:
            writer.writerow([r['pseudo'], r['niveau'], r['tour']])

    return render_template('resultats_csv.html',
                           results=results,
                           result_filename=result_filename,
                           total=len(results))


@app.route('/download/<filename>')
def download(filename):
    """Serve a previously generated result CSV."""
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path):
        flash('Fichier introuvable.', 'error')
        return redirect(url_for('upload'))
    return send_file(path, as_attachment=True,
                     download_name='resultats_lota.csv',
                     mimetype='text/csv')


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True)
