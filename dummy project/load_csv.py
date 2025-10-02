# load_csv.py
import csv
from decimal import Decimal
from app import app, db, Submission

def main():
    with app.app_context():            # required so SQLAlchemy knows the right app
        db.create_all()                # safe-guard: create tables if missing

        count = 0
        with open("dummy_brands.csv", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # strip whitespace so fields like " NovaWear " become "NovaWear"
                brand = row.get("brand", "").strip()
                product = row.get("product", "").strip()
                email = row.get("contact_email", "").strip()
                qty = int(row.get("quantity") or 0)
                price = Decimal(row.get("price") or "0.00")
                notes = row.get("notes") or None

                submission = Submission(
                    brand=brand,
                    product=product,
                    contact_email=email,
                    quantity=qty,
                    price=price,
                    notes=notes
                )
                db.session.add(submission)
                count += 1

        db.session.commit()
        print(f"✅ Loaded {count} rows into the database.")

if __name__ == "__main__":
    main()
