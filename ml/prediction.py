import joblib

# Load model
model = joblib.load('model/scam_model.pkl')

def predict_message(message):

    prediction = model.predict([message])[0]

    return prediction