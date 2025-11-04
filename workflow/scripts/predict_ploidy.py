import pandas as pd
import numpy as np
import joblib
import sys
import sklearn
import os

# Load trained model with scaler (Pipeline())
MODEL_PATH = "workflow/scripts/model/ploidy_prediction_model.pkl"
THRESHOLD = 0.6  # probability threshold for NA classification

def load_model(model_path):
    """
    Load the trained Random Forest model and StandardScaler.

    Args:
        model_path (str): Path to the trained model file. Contains a pipeline with scaler and model

    Returns:
        Loaded model.
    """
    if not os.path.exists(model_path):
        print(model_path)
        sys.exit("Error: Model w/ scaler file not found. Train the model first.")

    model = joblib.load(model_path)

    return model

def load_and_check_data(csv_file, expected_features):
    """
    Load new data from a CSV file and ensure it contains the required features.

    Args:
        csv_file (str): Path to the CSV file containing new data.
        expected_features (list): List of required feature names.

    Returns:
        pd.DataFrame: Processed DataFrame if valid, else exits.
    """
    if not os.path.exists(csv_file):
        sys.exit(f"Error: File '{csv_file}' not found.")

    try:
        data = pd.read_csv(csv_file)
    except Exception as e:
        sys.exit(f"Error reading CSV file: {e}")

    # Ensure all required features are present
    missing_features = [f for f in expected_features if f not in data.columns]
    if missing_features:
        sys.exit(f"Error: Missing required features in input data: {missing_features}")
    
    # Exclude the 'strain' (or other specified in main()) column from numeric columns
    numeric_columns = data.select_dtypes(include='number').columns 

    return data

def predict_new_data(model, new_data, expected_features):
    """
    Scale the input data and make predictions using the trained model.

    Args:
        model: Trained RandomForestClassifier model.
        new_data (pd.DataFrame): Data to predict on.
        expected_features (list): List of required features.

    Returns:
        pd.DataFrame: DataFrame containing strain and predicted ploidy.
    """
    # Extract strain column if it exists
    strain_column = "strain" if "strain" in new_data.columns else None

    # Select only feature columns for prediction
    feature_data = new_data[expected_features]

    # Predict
    predictions = model.predict(feature_data)

    # Create a results DataFrame
    results = pd.DataFrame({
        "strain": new_data[strain_column] if strain_column else range(len(new_data)),
        "predicted_ploidy": predictions
    })

    return results

def predict_new_data_with_NA(model, new_data, expected_features, threshold):
    """
    Make predictions using the trained model, applying a probability threshold.
    Samples with max probability < threshold are assigned as 'NA'.
    """
    strain_column = "strain" if "strain" in new_data.columns else None
    feature_data = new_data[expected_features]

    # Predict probabilities
    y_proba = model.predict_proba(feature_data)
    classes = model.named_steps["classifier"].classes_

    # Compute max probability and class index
    max_proba = np.max(y_proba, axis=1)
    predicted_labels = np.array(classes)[np.argmax(y_proba, axis=1)]

    # Apply threshold
    final_labels = np.where(max_proba < threshold, "NA", predicted_labels)

    # Build results DataFrame
    results = pd.DataFrame({
        "strain": new_data[strain_column] if strain_column else range(len(new_data)),
        "ploidy": final_labels,
        "max_probability": max_proba
    })

    return results

def main():
    """
    Main function to handle command-line arguments and run predictions.
    Uses sys.argv to get the input CSV filename.
    """
    if len(sys.argv) != 4:
        sys.exit("Usage: python predict.py <input_csv_file> <output_csv_file>")

    csv_file = sys.argv[1]
    output_file_noNA = sys.argv[2]
    output_file_withNA = sys.argv[3]

    # Define expected feature names (update based on your dataset)
    expected_features = [
        "[0.00-0.05]","[0.05-0.10]","[0.10-0.15]","[0.15-0.20]",
        "[0.20-0.25]","[0.25-0.30]","[0.30-0.35]","[0.35-0.40]",
        "[0.40-0.45]","[0.45-0.50]","[0.50-0.55]","[0.55-0.60]",
        "[0.60-0.65]","[0.65-0.70]","[0.70-0.75]","[0.75-0.80]",
        "[0.80-0.85]","[0.85-0.90]","[0.90-0.95]","[0.95-1.00]"]

    # Load model with scaler (pipeline)
    model = load_model(MODEL_PATH)

    # Load and validate input data
    new_data = load_and_check_data(csv_file, expected_features + ["strain"])  # Keep "strain" column if present
    print(new_data)
    
    # Make predictions (w/o NA class)
    results = predict_new_data(model, new_data, expected_features)
    results.to_csv(output_file_noNA, index=False)
    
    # Make predictions (w/ NA class: RECOMMENDED)
    results_NA = predict_new_data_with_NA(model, new_data, expected_features, THRESHOLD)
    results.to_csv(output_file_withNA, index=False)

if __name__ == "__main__":
    main()