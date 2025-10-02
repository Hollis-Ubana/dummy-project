# app.py
"""
Simple Flask 3.x app that serves:
 - GET /         => HTML form
 - POST /submit  => saves validated rows to SQLite via SQLAlchemy
 - GET /api/submissions => JSON list of last submissions
This version intentionally runs as HTTP (no ssl_context) to avoid cryptography dependency.
"""

import os
import logging
from decimal import Decimal

from flask import Flask, render_template_string, request, redirect, url_for, flash, jsonify
from flask_wtf import FlaskForm, CSRFProtect
from wtforms import StringField, IntegerField, DecimalField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, NumberRange

from flask_sqlalchemy import SQLAlchemy
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman  # optional, provides security headers

# -------- App configuration --------
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-change-me")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///submissions.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Minimal Content Security Policy (keeps pages safer)
Talisman(app, content_security_policy={
    "default-src": ["'self'"],
    "script-src": ["'self'"],
    "style-src": ["'self' 'unsafe-inline'"]
})

# -------- Extensions --------
db = SQLAlchemy(app)
csrf = CSRFProtect(app)

# Limiter: create then init (works with various flask-limiter versions)
limiter = Limiter(key_func=get_remote_address, default_limits=["200 per day", "50 per hour"])
limiter.init_app(app)

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -------- Database model --------
class Submission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    brand = db.Column(db.String(128), nullable=False)
    product = db.Column(db.String(128), nullable=False)
    contact_email = db.Column(db.String(256), nullable=False)
    quantity = db.Column(db.Integer)
    price = db.Column(db.Numeric(10,2))
    notes = db.Column(db.Text)

# Create tables at startup (inside app context)
with app.app_context():
    db.create_all()

# -------- Form definition and HTML template --------
class SubmissionForm(FlaskForm):
    brand = StringField('Brand', validators=[DataRequired(), Length(max=128)])
    product = StringField('Product', validators=[DataRequired(), Length(max=128)])
    contact_email = StringField('Contact Email', validators=[DataRequired(), Email(), Length(max=256)])
    quantity = IntegerField('Quantity', validators=[NumberRange(min=0)], default=0)
    price = DecimalField('Price', validators=[NumberRange(min=0)], places=2, default=Decimal('0.00'))
    notes = TextAreaField('Notes', validators=[Length(max=1000)])

FORM_HTML = """
<!doctype html>
<html>
  <head>
    <meta charset="utf-8">
    <title>Brand Submission</title>
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <style>
      body { font-family: Arial, sans-serif; padding: 1.5rem; max-width: 720px; margin: auto; }
      label { font-weight: bold; display:block; margin-top:.5rem; }
      input, textarea { width: 100%; padding:.5rem; margin-top:.25rem; box-sizing:border-box; }
      button { padding:.6rem 0.9rem; margin-top:.6rem; border-radius:6px; }
      .msg { background:#f6f6f6; padding:.6rem; border-radius:6px; margin-bottom:.75rem; }
    </style>
  </head>
  <body>
    <h1>Submit brand data</h1>
    <form method="post" action="{{ url_for('submit') }}">
      {{ form.hidden_tag() }}
      <label>{{ form.brand.label }}</label>{{ form.brand }}
      <label>{{ form.product.label }}</label>{{ form.product }}
      <label>{{ form.contact_email.label }}</label>{{ form.contact_email }}
      <label>{{ form.quantity.label }}</label>{{ form.quantity }}
      <label>{{ form.price.label }}</label>{{ form.price }}
      <label>{{ form.notes.label }}</label>{{ form.notes }}
      <div><button type="submit">Send</button></div>
    </form>

    {% with messages = get_flashed_messages() %}
      {% if messages %}
        <div class="msg"><ul>{% for msg in messages %}<li>{{msg}}</li>{% endfor %}</ul></div>
      {% endif %}
    {% endwith %}

    <hr>
    <p>API endpoint: <a href="{{ url_for('api_submissions') }}">{{ url_for('api_submissions', _external=True) }}</a></p>
  </body>
</html>
"""

# -------- Routes --------
@app.route("/", methods=["GET"])
def index():
    form = SubmissionForm()
    return render_template_string(FORM_HTML, form=form)

@app.route("/submit", methods=["POST"])
@limiter.limit("20 per minute")
def submit():
    form = SubmissionForm()
    if not form.validate_on_submit():
        flash("Validation failed — check inputs.")
        return redirect(url_for("index"))

    try:
        s = Submission(
            brand=form.brand.data.strip(),
            product=form.product.data.strip(),
            contact_email=form.contact_email.data.strip(),
            quantity=int(form.quantity.data or 0),
            price=form.price.data,
            notes=form.notes.data.strip() if form.notes.data else None
        )
        db.session.add(s)
        db.session.commit()
        logger.info("Saved submission: %s %s", s.brand, s.product)
        flash("Saved.")
    except Exception:
        db.session.rollback()
        logger.exception("DB error saving submission")
        flash("Server error — try again later.")

    return redirect(url_for("index"))

@app.route("/api/submissions", methods=["GET"])
@limiter.limit("10 per minute")
def api_submissions():
    limit = min(int(request.args.get("limit", 20)), 200)
    items = Submission.query.order_by(Submission.id.desc()).limit(limit).all()
    return jsonify([{
        "id": i.id,
        "brand": i.brand,
        "product": i.product,
        "contact_email": i.contact_email,
        "quantity": i.quantity,
        "price": str(i.price),
        "notes": i.notes
    } for i in items])

# -------- Run --------
if __name__ == "__main__":
    # Running as plain HTTP locally (keeps setup simplest)
    app.run(host="127.0.0.1", port=5000, debug=True)
