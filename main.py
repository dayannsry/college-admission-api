import pandas as pd
from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Boolean
import random
import os
app = Flask(__name__)
app.json.sort_keys = False

class Base(DeclarativeBase):
    pass


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///universities.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)

class College(db.Model):
    UNITID: Mapped[int] = mapped_column(Integer, primary_key=True)
    INSTNM: Mapped[str] = mapped_column(String, nullable=False)
    CITY: Mapped[str | None]
    STABBR: Mapped[str | None]
    ZIP: Mapped[str | None]
    INSTURL: Mapped[str | None]
    CONTROL: Mapped[int | None]
    ADM_RATE: Mapped[float | None]
    SAT_AVG: Mapped[float | None]
    TUITIONFEE_IN: Mapped[float | None]
    TUITIONFEE_OUT: Mapped[float | None]

    def to_dict(self):
        control_types = {1: "Public", 2: "Private nonprofit", 3: "Private for-profit"}
        return {
            "id": self.UNITID,
            "name": self.INSTNM,
            "city": self.CITY,
            "state": self.STABBR,
            "zip_code": self.ZIP,
            "website": self.INSTURL,
            "type": control_types.get(self.CONTROL),
            "admission_rate": self.ADM_RATE,
            "average_sat": self.SAT_AVG,
            "in_state_tuition": self.TUITIONFEE_IN,
            "out_of_state_tuition": self.TUITIONFEE_OUT,
        }


with app.app_context():
    db.create_all()

    if db.session.execute(db.select(College).limit(1)).first() is None:
        df = pd.read_csv("universities_clean.csv", dtype={"ZIP": str})
        df.to_sql(College.__tablename__, db.engine, if_exists="append", index=False)



@app.route("/")
def home():
    return render_template("index.html")

@app.route("/random")
def get_random_college():
    result = db.session.execute(db.select(College))
    all_colleges = result.scalars().all()
    random_college = random.choice(all_colleges)
    return jsonify(college=random_college.to_dict())


@app.route("/all")
def get_all_colleges():
    result = db.session.execute(db.select(College).order_by(College.INSTNM))
    all_colleges = result.scalars().all()
    return jsonify(colleges=[college.to_dict() for college in all_colleges])


@app.route("/search")
def search_colleges():
    query_name = request.args.get("name", "").strip()
    if not query_name:
        return jsonify(error={"Bad Request": "Please provide a name to search for."}), 400

    result = db.session.execute(
        db.select(College)
        .where(College.INSTNM.icontains(query_name, autoescape=True))
        .order_by(College.INSTNM)
    )
    colleges = result.scalars().all()

    if colleges:
        return jsonify(colleges=[college.to_dict() for college in colleges])
    return jsonify(error={"Not Found": "Sorry, we couldn't find a college with that name."}), 404



@app.route("/add", methods=["POST"])
def add_college():
    if request.args.get("api-key") != API_KEY:
        return jsonify(error={"Forbidden": "Make sure you have the correct api-key."}), 403
    name = request.form.get("name", "").strip()
    if not name:
        return jsonify(error={"Bad Request": "A college name is required."}), 400

    new_college = College(
        INSTNM=name,
        CITY=request.form.get("city"),
        STABBR=request.form.get("state"),
        ZIP=request.form.get("zip_code"),
        INSTURL=request.form.get("website"),
        CONTROL=request.form.get("type", type=int),  # 1, 2 or 3
        ADM_RATE=request.form.get("admission_rate", type=float),  # 0.45 = 45%
        SAT_AVG=request.form.get("average_sat", type=float),
        TUITIONFEE_IN=request.form.get("in_state_tuition", type=float),
        TUITIONFEE_OUT=request.form.get("out_of_state_tuition", type=float),
    )
    db.session.add(new_college)
    db.session.commit()
    return jsonify(response={"success": "Successfully added the new college.",
                             "id": new_college.UNITID}), 201

API_KEY = os.environ.get("API_KEY", "dev-only-key")



@app.route("/update-tuition/<int:college_id>", methods=["PATCH"])
def update_tuition(college_id):
    if request.args.get("api-key") != API_KEY:
        return jsonify(error={"Forbidden": "Make sure you have the correct api-key."}), 403

    college = db.session.get(College, college_id)
    if not college:
        return jsonify(error={"Not Found": "No college with that id was found."}), 404

    in_state = request.args.get("in_state", type=float)
    out_of_state = request.args.get("out_of_state", type=float)
    if in_state is None and out_of_state is None:
        return jsonify(error={"Bad Request": "Provide in_state or out_of_state as a number."}), 400

    if in_state is not None:
        college.TUITIONFEE_IN = in_state
    if out_of_state is not None:
        college.TUITIONFEE_OUT = out_of_state
    db.session.commit()
    return jsonify(response={"success": "Successfully updated the tuition."}), 200



@app.route("/delete/<int:college_id>", methods=["DELETE"])
def delete_college(college_id):
    if request.args.get("api-key") != API_KEY:
        return jsonify(error={"Forbidden": "Make sure you have the correct api-key."}), 403

    college = db.session.get(College, college_id)
    if not college:
        return jsonify(error={"Not Found": "No college with that id was found."}), 404

    db.session.delete(college)
    db.session.commit()
    return jsonify(response={"success": "Successfully deleted the college."}), 200
if __name__ == '__main__':
    app.run(debug=False)