from datetime import date, timedelta

from flask import Flask, redirect, render_template, request

from database import add_bill, run, setup

app = Flask(__name__)
setup()


@app.route("/")
def home():
    today = date.today().isoformat()
    soon = (date.today() + timedelta(days=7)).isoformat()
    unpaid = run("SELECT id, name, amount, due_date FROM bills WHERE paid_on IS NULL ORDER BY due_date")
    months = run("""SELECT substr(paid_on, 1, 7) AS month, SUM(amount) FROM bills
                    WHERE paid_on IS NOT NULL GROUP BY month ORDER BY month DESC LIMIT 6""")
    days = {b[0]: (date.fromisoformat(b[3]) - date.today()).days for b in unpaid}
    return render_template(
        "index.html", unpaid=unpaid, days=days, months=months, today=today, soon=soon,
        total=sum(b[2] for b in unpaid),
        overdue=sum(b[2] for b in unpaid if b[3] < today),
        week=sum(b[2] for b in unpaid if today <= b[3] <= soon),
        top=max((m[1] for m in months), default=1))


@app.route("/add", methods=["POST"])
def add():
    try:
        name = request.form["name"].strip()
        amount = round(float(request.form["amount"]), 2)
        due = date.fromisoformat(request.form["due_date"])
    except ValueError:
        return "Invalid amount or date. Go back and try again.", 400
    if not name or not 0 < amount < 10_000_000:
        return "Enter a name and a sensible amount.", 400
    add_bill(name, amount, due.isoformat())
    return redirect("/")


@app.route("/pay/<int:bill_id>", methods=["POST"])
def pay(bill_id):
    run("UPDATE bills SET paid_on = ? WHERE id = ? AND paid_on IS NULL",
        (date.today().isoformat(), bill_id))
    return redirect("/")


if __name__ == "__main__":
    app.run(port=5001)
