from flask import Flask, render_template, request, redirect, url_for, flash, send_file, current_app
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import sys
import socket
import matplotlib.pyplot as plt
from io import BytesIO
import matplotlib
matplotlib.use("Agg")

app = Flask(__name__)
app.secret_key = "ordnung"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ordnung.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

PORT = 1848
if len(sys.argv)>1:
    PORT = int(sys.argv[-1])


with open(os.path.join(os.path.dirname(__file__), "static" ,"pw.txt"), "r") as file:
    pw = file.readline().strip()
print(f"Starte Server auf {socket.gethostname()}:{PORT} mit Passwort '{pw}'")


ADMIN_USERNAME = "admin"
app.config["ADMIN_PASSWORD_HASH"] = generate_password_hash(pw)

login_manager = LoginManager(app)
login_manager.login_view = "login"


class User(UserMixin):
    def __init__(self, id):
        self.id = id
        self.username = ADMIN_USERNAME

    def get_id(self):
        return str(self.id)


@login_manager.user_loader
def load_user(user_id):
    if str(user_id) == "admin":
        return User("admin")
    return None


db = SQLAlchemy(app)

# Init tables

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, default="")
    weight_dry = db.Column(db.Float, default=0.5)
    scores = db.relationship('Score', backref='room', lazy=True, cascade="all, delete-orphan")

    @property
    def weight_wet(self):
        return round(1.0 - self.weight_dry, 2)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    max_points = db.Column(db.Integer, nullable=False)

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    day = db.Column(db.String(20), nullable=False)
    time_of_day = db.Column(db.String(10), nullable=False)
    points = db.Column(db.Integer, default=0)
    comment = db.Column(db.String(255), default="")
    task = db.relationship('Task')

# --- ROUTEN ---

@app.route('/', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'POST':
        for room in Room.query.all():
            room.name = request.form.get(f'name_{room.id}')
            room.description = request.form.get(f'desc_{room.id}') # Beschreibung speichern
            weight_val = request.form.get(f'weight_{room.id}')
            if weight_val: room.weight_dry = float(weight_val) / 100
        db.session.commit()
        flash("Zimmerdaten erfolgreich aktualisiert", "success")
        return redirect(url_for('index'))
    
    rooms = Room.query.all()
    return render_template('index.html', rooms=rooms)

@app.route('/add_room', methods=['POST'])
@login_required
def add_room():
    db.session.add(Room(name="Neues Zimmer"))
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/delete_room/<int:id>')
@login_required
def delete_room(id):
    room = Room.query.get_or_404(id)
    db.session.delete(room)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/auswertung')
@login_required
def auswertung():
    rooms = Room.query.all()
    results = []
    for room in rooms:
        total = 0
        scores = Score.query.filter_by(room_id=room.id).all()
        for s in scores:
            if not s.task: continue
            
            # Thursday is "Punkte-Tag" -> everything is doubled to get the participants motivated again
            multiplier = 2 if s.day == 'Donnerstag' else 1
            
            current_points = s.points * multiplier
            
            if s.task.category == 'Feucht':
                total += current_points * room.weight_wet
            elif s.task.category == 'Trocken':
                total += current_points * room.weight_dry
            else: 
                total += current_points
        results.append({'room': room, 'total': float(round(total, 2))})
    
    results = sorted(results, key=lambda x: x['total'], reverse=True)
    return render_template('auswertung.html', results=results)

def getpointsperday(room_id):
    room = Room.query.get(room_id)
    percentage = room.weight_dry

    scores = Score.query.filter_by(room_id=room.id).all()
    tasks = {t.id: t for t in Task.query.all()}

    dailyscores = dict()
    days = ['Sonntag','Montag','Dienstag','Mittwoch','Donnerstag','Freitag']
    for day in days:
        points = [0.0,0.0,0.0]
        for score in scores:
            task = tasks.get(score.task_id)
            reached = score.points
            if score.day == day:
                if task.category == "Feucht":
                    points[0] += reached * (1-percentage)
                elif task.category == "Trocken":
                    points[0] += reached * percentage
                else:
                    if score.time_of_day == "VM":
                        points[1] += reached
                    else:
                        points[2] += reached
        if day == "Donnerstag":
            points = [i*2 for i in points]
        dailyscores[day] = [round(i,2) for i in points]
    return dailyscores


@app.route('/room/<int:room_id>', methods=['GET', 'POST'])
@login_required
def view_room(room_id):
    room = Room.query.get_or_404(room_id)
    days = ['Sonntag', 'Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag']
    tasks = Task.query.all()

    if request.method == 'POST':
        for day in days:
            for time in ['VM', 'NM']:
                for task in tasks:
                    if task.category in ['Feucht', 'Trocken'] and time == 'NM': continue
                    p_val = request.form.get(f"p_{day}_{time}_{task.id}")
                    c_val = request.form.get(f"c_{day}_{time}_{task.id}", "")
                    if p_val is not None and p_val != "":
                        points = min(float(p_val), task.max_points)
                        score = Score.query.filter_by(room_id=room.id, task_id=task.id, day=day, time_of_day=time).first()
                        if score:
                            score.points, score.comment = points, c_val
                        else:
                            db.session.add(Score(room_id=room.id, task_id=task.id, day=day, time_of_day=time, points=points, comment=c_val))
        db.session.commit()
        return redirect('/')

    scores = Score.query.filter_by(room_id=room.id).all()
    score_data = {f"{s.day}_{s.time_of_day}_{s.task_id}": s for s in scores}
    cat_tasks = {cat: [t for t in tasks if t.category == cat] for cat in ['Feucht', 'Trocken', 'Zimmer']}
    return render_template('room.html', room=room, days=days, cat_tasks=cat_tasks, score_data=score_data, ppd=getpointsperday(room_id), weight=room.weight_dry)

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    tasks = Task.query.all()
    if request.method == 'POST':
        for task in tasks:
            task.name = request.form.get(f'task_name_{task.id}')
            task.max_points = int(request.form.get(f'task_max_{task.id}'))
        
        new_cat = request.form.get('new_cat')
        new_name = request.form.get('new_name')
        new_max = request.form.get('new_max')
        if new_cat and new_name and new_max:
            db.session.add(Task(category=new_cat, name=new_name, max_points=int(new_max)))
        
        db.session.commit()
        return redirect('/')
    
    # Get sums to display above list
    cat_sums = {
        'Feucht': sum(t.max_points for t in tasks if t.category == 'Feucht'),
        'Trocken': sum(t.max_points for t in tasks if t.category == 'Trocken'),
        'Zimmer': sum(t.max_points for t in tasks if t.category == 'Zimmer')
    }
    
    return render_template('settings.html', tasks=tasks, cat_sums=cat_sums)

@app.route('/settings/delete_task/<int:task_id>')
@login_required
def delete_task(task_id):
    Score.query.filter_by(task_id=task_id).delete()
    db.session.delete(Task.query.get(task_id))
    db.session.commit()
    return redirect(url_for('settings'))

# DB-Setup
def setup_db():
    with app.app_context():
        db.create_all()
        if not Task.query.first(): # Dict contains the default parameters. Once others are saved to ordnung.db these are ignored, even on restart
            data = {
                'Feucht': {'Duschen': 4, 'Toiletten innen': 1, 'Toilettenbrillen': 2, 'Toilettenkabine': 2, 'Mülleimer': 2, 'Oberflächen': 3, 'Boden': 4, 'Wände': 1, 'Spinnweben': 1, 'hinter Türen': 2, 'Sonstige': 3},
                'Trocken': {'Spinnweben': 2, 'Fußleisten': 2, 'Boden': 4, 'Oberflächen': 3, 'Ecken': 2, 'Objekte im Raum': 3, 'Türen': 2, 'Besenschränke': 2, 'Mülleimer': 2, 'Sonstige': 3},
                'Zimmer': {'Waschbecken/Spiegel/etc': 2, 'Ecken': 2, 'Fußleisten': 2, 'Tür': 2, 'unter Betten': 2, 'Spinnweben': 1, 'Möbel Position': 2, 'Mülleimer': 2, 'Nur notwendiges im Zimmer': 2, 'Oberflächen sauber': 2, 'Boden sauber': 3, 'Sonstige': 3}
            }
            for cat, t_dict in data.items():
                for name, mp in t_dict.items(): db.session.add(Task(category=cat, name=name, max_points=mp))
            db.session.commit()

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password", "")
        if (
            username == ADMIN_USERNAME
            and check_password_hash(app.config["ADMIN_PASSWORD_HASH"], password)
        ):
            user = User("admin")
            login_user(user)
            flash("Erfolgreich angemeldet", "success")
            next_page = request.args.get("next") or url_for("index")
            return redirect(next_page)
        flash("Ungültige Zugangsdaten", "danger")
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Abgemeldet", "info")
    return redirect(url_for("login"))

@app.route("/export")
@login_required
def export():
    db_path = os.path.join(current_app.instance_path, 'ordnung.db')
    return send_file(db_path, as_attachment=True, download_name="ordnung_"+str(datetime.now().strftime("%d-%m-%Y@%H-%M-%S")+".db"))

@app.route("/del")
@login_required
def resetdb():
    db.session.query(Room).delete()
    db.session.query(Score).delete()
    db.session.commit()
    return redirect(url_for("index"))


@app.route("/insight/<int:room_id>")
def analyze(room_id):
    room = Room.query.get_or_404(room_id)
    data = getpointsperday(room_id)
    x = list(data.keys())
    y1 = [data[i][0]*0.5 if i == "Donnerstag" else data[i][0] for i in data.keys()]
    y2 = [data[i][1]*0.5 if i == "Donnerstag" else data[i][1] for i in data.keys()]
    y3 = [data[i][2]*0.5 if i == "Donnerstag" else data[i][2] for i in data.keys()]

    
    fig, ax = plt.subplots()
    ax.scatter(x, y1, label="Revier", color="C0", marker="o")
    ax.plot(x, y1, color="C0", linestyle="--", alpha=0.6)

    ax.scatter(x, y2, label="Zimmer Vormittag", color="C1", marker="o")
    ax.plot(x, y2, color="C1", linestyle="-.", alpha=0.6)

    ax.scatter(x, y3, label="Zimmer Nachmittag", color="C2", marker="o")
    ax.plot(x, y3, color="C2", linestyle="-.", alpha=0.6)

    ax.set_xlabel("Tag")
    ax.set_ylabel("Punkte")
    ax.set_title(room.name)
    ax.legend()
    fig.tight_layout()

    buf = BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return send_file(
        buf,
        mimetype="image/png",
        as_attachment=True,
        download_name=f"{room_id}_insight.png"
    )


if __name__ == '__main__':
    setup_db()
    app.run(debug=False, host="0.0.0.0", port=PORT)