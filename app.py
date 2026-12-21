import os 
from  datetime import timedelta
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

app = Flask(__name__)
is_prod = os.environ.get("FLASK_ENV") == "production"
db_url = os.environ.get("DATABASE_URL", "sqlite:///todo.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg2://", 1)
elif db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)


app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key"),
                  SQLALCHEMY_DATABASE_URI=db_url,
                  SESSION_COOKIE_HTTPONLY=True,
                  SESSION_COOKIE_SAMESITE="Lax",
                  SESSION_COOKIE_SECURE=is_prod,
                  REMEMBER_COOKIE_HTTPONLY=True,
                  REMEMBER_COOKIE_SECURE=is_prod,
                  REMEMBER_COOKIE_DURATION=timedelta(days=7),
                  )
db = SQLAlchemy(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "please log in to continue"

# build the app models
class User(UserMixin,db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(100),nullable=False)
    lists = db.relationship("TodoList", backref="owner", cascade="all, delete-orphan")


class TodoList(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"),nullable=False)
    name = db.Column(db.String(100),nullable=False)
    items = db.relationship("Item", backref="todo_list", cascade="all, delete-orphan")

    @property
    def open_count(self):
        return sum( 1 for i in self.items if not i.is_done)


class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    list_id = db.Column(db.Integer, db.ForeignKey("todo_list.id"), nullable=False)
    text = db.Column(db.String(200),nullable=False)
    is_done = db.Column(db.Boolean, default=False, nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# the security core of the models
def owned_list_or_404(list_id):
    return TodoList.query.filter_by(
        id=list_id, user_id=current_user.id).first_or_404()


def owned_item_or_404(item_id):
    return (Item.query.join(TodoList)
            .filter(Item.id == item_id, TodoList.user_id == current_user.id)
            .first_or_404())


# authentication on the app
@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("lists"))
    return redirect(url_for("login"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("lists"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not email or not password:
            flash("Email and password are required.", "error")
        elif "@" not in email:
            flash("Please enter a valid email address.", "error")
        elif len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
        elif User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "error")
        else:
            user = User(email=email,
                        password_hash=generate_password_hash(password))
            db.session.add(user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash("An account with that email already exists.", "error")
            else:
                login_user(user, remember=True)
                return redirect(url_for("lists"))
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("lists"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not email or not password:
            flash("Email and password are required.", "error")
        else:
            user = User.query.filter_by(email=email).first()
            if user and check_password_hash(user.password_hash, password):
                login_user(user, remember=True)
                return redirect(url_for("lists"))
            flash("Invalid email or password.", "error")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


# Lists
@app.route("/lists")
@login_required
def lists():
    user_lists = (TodoList.query.filter_by(user_id=current_user.id)
                  .order_by(TodoList.id).all())
    return render_template("lists.html", lists=user_lists)


@app.route("/lists/create", methods=["POST"])
@login_required
def create_list():
    name = request.form.get("name", "").strip()
    if not name:
        flash("List name cannot be empty.", "error")
        return redirect(url_for("lists"))
    lst = TodoList(name=name[:100], user_id=current_user.id)
    db.session.add(lst)
    db.session.commit()
    return redirect(url_for("view_list", list_id=lst.id))


@app.route("/lists/<int:list_id>")
@login_required
def view_list(list_id):
    lst = owned_list_or_404(list_id)
    items = sorted(lst.items, key=lambda i: (i.is_done, i.id))
    return render_template("list_detail.html", lst=lst, items=items)


@app.route("/lists/<int:list_id>/rename", methods=["POST"])
@login_required
def rename_list(list_id):
    lst = owned_list_or_404(list_id)
    name = request.form.get("name", "").strip()
    if not name:
        flash("List name cannot be empty.", "error")
    else:
        lst.name = name[:100]
        db.session.commit()
    return redirect(url_for("view_list", list_id=lst.id))


@app.route("/lists/<int:list_id>/delete", methods=["POST"])
@login_required
def delete_list(list_id):
    lst = owned_list_or_404(list_id)
    db.session.delete(lst)
    db.session.commit()
    return redirect(url_for("lists"))


# Items
@app.route("/lists/<int:list_id>/items", methods=["POST"])
@login_required
def add_item(list_id):
    lst = owned_list_or_404(list_id)
    text = request.form.get("text", "").strip()
    if not text:
        flash("Item text cannot be empty.", "error")
    else:
        db.session.add(Item(text=text[:200], list_id=lst.id))
        db.session.commit()
    return redirect(url_for("view_list", list_id=lst.id))


@app.route("/items/<int:item_id>/edit", methods=["POST"])
@login_required
def edit_item(item_id):
    item = owned_item_or_404(item_id)
    text = request.form.get("text", "").strip()
    if not text:
        flash("Item text cannot be empty.", "error")
    else:
        item.text = text[:200]
        db.session.commit()
    return redirect(url_for("view_list", list_id=item.list_id))


@app.route("/items/<int:item_id>/toggle", methods=["POST"])
@login_required
def toggle_item(item_id):
    item = owned_item_or_404(item_id)
    item.is_done = not item.is_done
    db.session.commit()
    return redirect(url_for("view_list", list_id=item.list_id))


@app.route("/items/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id):
    item = owned_item_or_404(item_id)
    list_id = item.list_id
    db.session.delete(item)
    db.session.commit()
    return redirect(url_for("view_list", list_id=list_id))


with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=not is_prod)

