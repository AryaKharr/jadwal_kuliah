from flask import Flask, render_template_string, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import os
import sys

app = Flask(__name__)

# Konfigurasi Database
basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'jadwal.db')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# HTML & CSS Template (Inline)
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Jadwal Kuliah</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; background-color: #f5f5f5; }
        h1 { color: #333; margin-bottom: 30px; text-align: center; }
        table { width: 100%; border-collapse: collapse; background-color: white; box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1); }
        th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
        th { background-color: #4CAF50; color: white; font-weight: bold; }
        tr:hover { background-color: #f9f9f9; }
        .tugas-list { font-size: 0.9em; color: #555; margin: 0; padding-left: 20px; }
        .tugas-list li { margin-bottom: 5px; }
        form { display: flex; gap: 8px; }
        input[type="text"] { padding: 8px; border: 1px solid #ddd; border-radius: 4px; flex: 1; font-size: 0.9em; }
        button { padding: 8px 16px; background-color: #4CAF50; color: white; border: none; border-radius: 4px; cursor: pointer; font-weight: bold; transition: background-color 0.3s; }
        button:hover { background-color: #45a049; }
        button:active { background-color: #3d8b40; }
        .btn-hapus { background-color: #f44336; padding: 4px 8px; font-size: 0.85em; margin-left: 8px; }
        .btn-hapus:hover { background-color: #da190b; }
        @media (max-width: 768px) { body { margin: 20px; } table { font-size: 0.9em; } th, td { padding: 8px; } form { flex-direction: column; } }
    </style>
</head>
<body>
    <h1>Jadwal Kuliah Semester Genap 2025/2026</h1>
    <table>
        <tr>
            <th>Hari</th>
            <th>Pukul</th>
            <th>Mata Kuliah</th>
            <th>Ruang</th>
            <th>Tugas Aktif</th>
            <th>Aksi</th>
        </tr>
        {% for item in jadwal %}
        <tr>
            <td>{{ item.hari }}</td>
            <td>{{ item.jam }}</td>
            <td>{{ item.matkul }}</td>
            <td>{{ item.ruang }}</td>
            <td>
                <ul class="tugas-list">
                    {% for t in item.tugas %}
                    <li>{{ t.deskripsi }} <form action="/hapus_tugas/{{ t.id }}" method="POST" style="display: inline;"><button type="submit" class="btn-hapus">✕</button></form></li>
                    {% endfor %}
                </ul>
            </td>
            <td>
                <form action="/tambah_tugas" method="POST">
                    <input type="hidden" name="jadwal_id" value="{{ item.id }}">
                    <input type="text" name="tugas" placeholder="Tambah tugas...">
                    <button type="submit">Tambah</button>
                </form>
            </td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
'''

# Model Database
class Jadwal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hari = db.Column(db.String(20), nullable=False)
    jam = db.Column(db.String(20), nullable=False)
    matkul = db.Column(db.String(100), nullable=False)
    ruang = db.Column(db.String(50), nullable=False)
    tugas = db.relationship('Tugas', backref='jadwal', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Jadwal {self.matkul}>'

class Tugas(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    deskripsi = db.Column(db.String(200), nullable=False)
    jadwal_id = db.Column(db.Integer, db.ForeignKey('jadwal.id'), nullable=False)

    def __repr__(self):
        return f'<Tugas {self.deskripsi}>'

# Data Default Jadwal Kuliah
jadwal_default = [
    {"hari": "Senin", "jam": "08.30 - 10.10", "matkul": "Studi Al-Quran dan Al-Hadits", "ruang": "D.222"},
    {"hari": "Senin", "jam": "09.50 - 11.30", "matkul": "Database", "ruang": "B.306"},
    {"hari": "Senin", "jam": "12.20 - 14.00", "matkul": "Web Programming Practicum", "ruang": "Lab. Multimedia"},
    {"hari": "Selasa", "jam": "08.30 - 10.10", "matkul": "Computer Network", "ruang": "B.317"},
    {"hari": "Selasa", "jam": "09.00 - 11.30", "matkul": "Software Engineering", "ruang": "B.316"},
    {"hari": "Rabu", "jam": "08.30 - 10.10", "matkul": "Web Programming", "ruang": "B.306"},
    {"hari": "Rabu", "jam": "08.10 - 09.50", "matkul": "Algorithm Complexity", "ruang": "B.314"},
    {"hari": "Rabu", "jam": "10.40 - 12.20", "matkul": "Computer Network Practicum", "ruang": "Lab. Computer Network"},
    {"hari": "Kamis", "jam": "08.30 - 10.10", "matkul": "Database Practicum", "ruang": "Lab. Database"},
    {"hari": "Kamis", "jam": "09.00 - 11.30", "matkul": "Bahasa Inggris Akademik", "ruang": "D.222"},
    {"hari": "Kamis", "jam": "11.30 - 14.00", "matkul": "Data Science", "ruang": "B.306"},
    {"hari": "Kamis", "jam": "14.00 - 15.40", "matkul": "Software Engineering Practicum", "ruang": "Lab. Mobile Programming"},
]

def init_database():
    """Initialize database dengan data default"""
    with app.app_context():
        try:
            db.create_all()
            if Jadwal.query.count() == 0:
                for j in jadwal_default:
                    jadwal = Jadwal(
                        hari=j['hari'],
                        jam=j['jam'],
                        matkul=j['matkul'],
                        ruang=j['ruang']
                    )
                    db.session.add(jadwal)
                db.session.commit()
                print("[SUCCESS] Database initialized with default data", file=sys.stderr)
        except Exception as e:
            print(f"[ERROR] Database init failed: {e}", file=sys.stderr)
            db.session.rollback()

@app.route('/')
def index():
    try:
        jadwal = Jadwal.query.order_by(Jadwal.id).all()
        return render_template_string(HTML_TEMPLATE, jadwal=jadwal)
    except Exception as e:
        print(f"[ERROR] index route: {e}", file=sys.stderr)
        return f"<h1>Error</h1><p>{str(e)}</p>", 500

@app.route('/tambah_tugas', methods=['POST'])
def tambah_tugas():
    try:
        jadwal_id = int(request.form.get('jadwal_id', 0))
        tugas_baru = request.form.get('tugas', '').strip()
        
        if tugas_baru and jadwal_id > 0:
            tugas = Tugas(deskripsi=tugas_baru, jadwal_id=jadwal_id)
            db.session.add(tugas)
            db.session.commit()
            print(f"[INFO] Tugas added: {tugas_baru}", file=sys.stderr)
        
        return redirect(url_for('index'))
    except Exception as e:
        print(f"[ERROR] tambah_tugas: {e}", file=sys.stderr)
        return redirect(url_for('index'))

@app.route('/hapus_tugas/<int:tugas_id>', methods=['POST'])
def hapus_tugas(tugas_id):
    try:
        tugas = Tugas.query.get(tugas_id)
        if tugas:
            db.session.delete(tugas)
            db.session.commit()
            print(f"[INFO] Tugas deleted: {tugas_id}", file=sys.stderr)
        return redirect(url_for('index'))
    except Exception as e:
        print(f"[ERROR] hapus_tugas: {e}", file=sys.stderr)
        return redirect(url_for('index'))

@app.route('/reset_db')
def reset_db():
    """Reset database"""
    try:
        with app.app_context():
            db.drop_all()
            db.create_all()
            for j in jadwal_default:
                jadwal = Jadwal(
                    hari=j['hari'],
                    jam=j['jam'],
                    matkul=j['matkul'],
                    ruang=j['ruang']
                )
                db.session.add(jadwal)
            db.session.commit()
        print("[INFO] Database reset", file=sys.stderr)
        return redirect(url_for('index'))
    except Exception as e:
        print(f"[ERROR] reset_db: {e}", file=sys.stderr)
        return f"<h1>Error</h1><p>{str(e)}</p>", 500

if __name__ == '__main__':
    print("[START] Initializing database...", file=sys.stderr)
    init_database()
    print("[START] Starting Flask app...", file=sys.stderr)
    try:
        # Production mode - debug False
        app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False, threaded=True)
    except Exception as e:
        print(f"[ERROR] Failed to start app: {e}", file=sys.stderr)
        sys.exit(1)