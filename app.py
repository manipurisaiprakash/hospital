from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = "hospital_secret_key"

# Database config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hospital.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Excel File Path
EXCEL_PATH = r"C:\Users\DELL\OneDrive\Attachments\Desktop\hospital_project\db.xlsx"

# Model
class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    disease = db.Column(db.String(100), nullable=False)

# Routes
@app.route('/')
def patient_list():
    patients = Patient.query.all()
    return render_template('patients.html', patients=patients)

@app.route('/add_patient', methods=['POST'])
def add_patient():
    try:
        # Get form data
        name = request.form['name']
        age = int(request.form['age'])
        disease = request.form['disease']

        # Add to database
        patient = Patient(name=name, age=age, disease=disease)
        db.session.add(patient)
        db.session.commit()

        # Append to Excel
        append_patient_to_excel(patient)

        flash("Patient added successfully and saved to Excel ✅", "success")
    except Exception as e:
        flash(f"Error adding patient: {str(e)}", "danger")
    return redirect(url_for('patient_list'))

# Function to append a single patient to Excel
def append_patient_to_excel(patient):
    # Check if Excel exists
    if os.path.exists(EXCEL_PATH):
        df = pd.read_excel(EXCEL_PATH)
    else:
        df = pd.DataFrame(columns=['name', 'age', 'disease'])

    # Append new patient
    df = pd.concat([df, pd.DataFrame([{
        'name': patient.name,
        'age': patient.age,
        'disease': patient.disease
    }])], ignore_index=True)

    # Save back to Excel
    df.to_excel(EXCEL_PATH, index=False)

# Main
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
