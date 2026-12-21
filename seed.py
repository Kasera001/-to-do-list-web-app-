from app import app, db, User, TodoList, Item
from werkzeug.security import generate_password_hash

with app.app_context():
    u = User.query.filter_by(email="judge@example.com").first()
    if u is None:
        u = User(email="judge@example.com",
                 password_hash=generate_password_hash("JudgePass123"))
        db.session.add(u)
        db.session.flush()

    if not u.lists:
        groceries = TodoList(name="Groceries", user_id=u.id)
        work = TodoList(name="Work", user_id=u.id)
        db.session.add_all([groceries, work])
        db.session.flush()
        db.session.add_all([
            Item(text="Milk", list_id=groceries.id, is_done=True),
            Item(text="Bread", list_id=groceries.id),
            Item(text="Eggs", list_id=groceries.id),
            Item(text="Send report", list_id=work.id, is_done=True),
            Item(text="Prepare slides", list_id=work.id),
        ])

    db.session.commit()
    print("Seeded judge@example.com")