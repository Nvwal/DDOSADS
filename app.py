from flask import Flask, render_template, request
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
import warnings
import pickle

app = Flask(__name__)

warnings.filterwarnings("ignore")

# Load the models
naive_bayes_model = pickle.load(open('naive_bayes_model.pkl', 'rb'))
random_forest_model = pickle.load(open('random_forest_model.pkl', 'rb'))
svm_model = pickle.load(open('svm_model.pkl', 'rb'))

# Store results
results_history = []

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if request.method == 'POST':
        # Get the uploaded file
        file = request.files['file']
        
        # Read the CSV file
        if file:
            df = pd.read_csv(file)
            # Extract the features of interest
            features_of_interest = ['Flow Duration', 'Total Fwd Packets', 'Total Backward Packets','Protocol', 'FIN Flag Count']
            X = df[features_of_interest].astype(int)

            # Get the selected algorithm from the form
            selected_algorithm = request.form['algorithm']

            # Predict using the selected model
            if selected_algorithm == 'naive_bayes':
                model = naive_bayes_model
            elif selected_algorithm == 'random_forest':
                model = random_forest_model
            elif selected_algorithm == 'svm':
                model = svm_model

            predictions = model.predict(X)

            # Define the label mapping dictionary
            label_mapping = {0: 'Benign', 1: 'TFTP', 2: 'MSSQL', 3: 'Portmap', 4: 'DrDoS_NTP', 5: 'DrDoS_UDP'}
            
            # Combine predictions with features
            result = pd.DataFrame(X, columns=['Flow Duration', 'Total Fwd Packets', 'Total Backward Packets', 'Protocol', 'FIN Flag Count'])
            result['Predicted Label'] = predictions
            result['Predicted Label'] = result['Predicted Label'].map(label_mapping)  # Mapping to meaningful terms
            result['Class'] = result['Predicted Label'].apply(lambda x: 'benign' if x == 'Benign' else 'attack')

            # Add result to history
            results_history.append(result.to_html())

            return result.to_html()
        else:
            return "No file uploaded"
    else:
        return "Method not allowed"




    
@app.route('/home')
def homee():
    return render_template('home.html')

@app.route('/history')
def history():
    return render_template('history.html', results=results_history)

@app.route('/delete_all_results', methods=['POST'])
def delete_all_results():
    if request.method == 'POST':
        # Clear the results history list
        results_history.clear()
        return "All results deleted successfully"
    else:
        return "Method not allowed"

if __name__ == '__main__':
    app.run(debug=True)

