from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import pandas as pd
from feature_extractor import extract_features
from heatmap import generate_heatmap_data, get_risk_level

app = Flask(__name__)
CORS(app)

# Load model
with open('model.pkl', 'rb') as f:
    data = pickle.load(f)
    model = data['model']
    feature_names = data['features']

@app.route('/predict', methods=['POST'])
def predict():
    try:
        body = request.get_json()
        url = body.get('url', '').strip()

        if not url:
            return jsonify({'error': 'URL is required'}), 400

        if not url.startswith('http'):
            url = 'http://' + url

        features = extract_features(url)
        df = pd.DataFrame([features]).reindex(columns=feature_names, fill_value=0)

        prediction = model.predict(df)[0]
        probability = model.predict_proba(df)[0][1]

        risk_level, risk_color = get_risk_level(probability)
        heatmap_segments = generate_heatmap_data(url)

        feature_importances = model.feature_importances_
        feature_vals = df.values[0]
        top_features = sorted(
            zip(feature_names, feature_importances, feature_vals),
            key=lambda x: x[1] * abs(x[2]),
            reverse=True
        )[:5]

        return jsonify({
            'url': url,
            'prediction': 'Phishing' if prediction == 1 else 'Legitimate',
            'probability': round(float(probability) * 100, 2),
            'risk_level': risk_level,
            'risk_color': risk_color,
            'heatmap': heatmap_segments,
            'top_features': [
                {'feature': f, 'importance': round(float(i)*100, 2), 'value': round(float(v), 4)}
                for f, i, v in top_features
            ]
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'OK', 'message': 'Phishing Detector API Running'})


if __name__ == '__main__':
    app.run(debug=True, port=5000)