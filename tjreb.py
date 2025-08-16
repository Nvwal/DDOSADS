import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
import warnings
import pickle

warnings.filterwarnings("ignore")

# Load the dataset
data = pd.read_csv("sampled_dataset.csv")

# Define the features of interest
features_of_interest = ['Flow Duration', 'Total Fwd Packets', 'Total Backward Packets', 'Protocol', 'FIN Flag Count', 'Label']
data = data[features_of_interest]

label_mapping = {'Benign': 0, 'TFTP': 1, 'MSSQL': 2, 'Portmap': 3, 'DrDoS_NTP': 4, 'DrDoS_UDP': 5}

# Replace non-mapped labels with NaN
data['Label'] = data['Label'].map(label_mapping)
data['Label'].fillna('Unknown', inplace=True)

# Drop rows with unknown labels
data = data[data['Label'] != 'Unknown']

# Convert the DataFrame to a numpy array
data = np.array(data)
X = data[:, :-1]  # Extract features excluding the last column (label)
y = data[:, -1]

# Convert labels to integers
try:
    y = y.astype('int')
except ValueError as e:
    print("Error:", e)
    print("Please check your dataset for non-numeric values in the 'Label' column.")

X = X.astype('int')

# Split the data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=0)

# Train the Naive Bayes model
naive_bayes = GaussianNB()
naive_bayes.fit(X_train, y_train)

# Train the Random Forest model
random_forest = RandomForestClassifier()
random_forest.fit(X_train, y_train)

# Train the SVM model
svm_model = SVC(probability=True)
svm_model.fit(X_train, y_train)

# Example input data
inputt = [45, 32, 60, 0, 0]  # Adjust this to match the features you're interested in
final = [np.array(inputt)]

# Predict probabilities for the example input
naive_bayes_prediction = naive_bayes.predict_proba(final)
random_forest_prediction = random_forest.predict_proba(final)
svm_prediction = svm_model.predict_proba(final)

# Save the models to files
pickle.dump(naive_bayes, open('naive_bayes_model.pkl', 'wb'))
pickle.dump(random_forest, open('random_forest_model.pkl', 'wb'))
pickle.dump(svm_model, open('svm_model.pkl', 'wb'))
