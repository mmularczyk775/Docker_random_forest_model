from flask import Flask, request, jsonify
import joblib
import psycopg2
import os

app = Flask(__name__)

MODEL_PATH = os.path.join('models', 'housing_model.pkl')
model = joblib.load(MODEL_PATH)

def init_db():
    conn = psycopg2.connect(
        host="ml_postgres",
        database="postgres",
        user="postgres",
        password="mysecret"
    )
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS housing_predictions (
            id SERIAL PRIMARY KEY,
            prediction_usd DOUBLE PRECISION NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    cur.close()
    conn.close()

init_db()

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        features = data['features']
        
        raw_prediction = model.predict([features])[0]
        prediction_usd = float(raw_prediction * 100000)
        
        conn = psycopg2.connect(host="ml_postgres", database="postgres", user="postgres", password="mysecret")
        cur = conn.cursor()
        cur.execute("INSERT INTO housing_predictions (prediction_usd) VALUES (%s);", (prediction_usd,))
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({
            'status': 'success',
            'predicted_price_usd': round(prediction_usd, 2)
        })
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
