from flask import Flask, request, jsonify, render_template
import json
import numpy as np
import joblib
import os

app = Flask(__name__)

__data_columns = None
__locations = None
__model = None

def load_saved_artifacts():
    print("Loading saved artifacts...start")
    global __data_columns
    global __locations
    global __model

    base_path = os.path.dirname(os.path.abspath(__file__))

    with open(os.path.join(base_path, 'columns.json'), 'r') as f:
        __data_columns = json.load(f)['data_columns']
        __locations = [item for item in __data_columns if item not in ('total_sqft', 'bath', 'bhk', 'balcony')]

    if __model is None:
        with open(os.path.join(base_path, 'model.pkl'), 'rb') as f:
            __model = joblib.load(f)
    print("Loading saved artifacts...done")

# Call the function so it executes when Vercel imports the server
load_saved_artifacts()

@app.route('/')
def home():
    return render_template('app.html')

@app.route('/get_location_names', methods=['GET'])
def get_location_names():
    response = jsonify({
        'locations': __locations
    })
    return response

@app.route('/predict_home_price', methods=['GET', 'POST'])
def predict_home_price():
    total_sqft = float(request.form['total_sqft'])
    location = request.form['location']
    bhk = int(request.form['bhk'])
    bath = int(request.form['bath'])
    balcony = int(request.form.get('balcony', 0))

    location = location.lower()
    loc_index = -1
    if location in __data_columns:
        loc_index = __data_columns.index(location)

    x = np.zeros(len(__data_columns))
    if 'total_sqft' in __data_columns: x[__data_columns.index('total_sqft')] = total_sqft
    if 'bath' in __data_columns: x[__data_columns.index('bath')] = bath
    if 'bhk' in __data_columns: x[__data_columns.index('bhk')] = bhk
    if 'balcony' in __data_columns: x[__data_columns.index('balcony')] = balcony
    if loc_index >= 0:
        x[loc_index] = 1

    price = round(__model.predict([x])[0], 2)

    response = jsonify({
        'estimated_price': price
    })
    return response

if __name__ == "__main__":
    print("Starting Python Flask Server For Home Price Prediction...")
    app.run(debug=True, port=5000)
