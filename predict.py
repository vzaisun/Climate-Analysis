import argparse
import pandas as pd
import os
import sys

# coeffecient stored
MODEL_FILE = 'Project/climate_model_coefficients.csv'

def load_model():
    """ return the pandas dataframe version of the model"""
    if not os.path.exists(MODEL_FILE):
        print("Error: Model file not found.")
        print("Please run the training step in the notebook first.")
        sys.exit(1)
    

    df = pd.read_csv(MODEL_FILE)
    df['entity_lower'] = df['entity'].str.lower()  #for specific country
    return df

def predict_temperature(country, co2_amount, model_df):
    """Calculates predicted warming."""
    # Search for the country 
    row = model_df[model_df['entity_lower'] == country.lower()]
    
    if row.empty:
        return None, None
    
    # Get slope, intercept
    slope = row.iloc[0]['slope']
    intercept = row.iloc[0]['intercept']
    real_name = row.iloc[0]['entity']
    
    # Predicted eqn from linear regression
    prediction = (slope * co2_amount) + intercept
    return prediction, real_name

def main():
    # Argument Parser
    parser = argparse.ArgumentParser(
        description="Predict warming for a specific country based on CO2 emissions."
    )
    
    parser.add_argument(
        'country', 
        type=str, 
        help="Name of the country ('India', 'Australia', 'France')"
    )
    
    parser.add_argument(
        'co2', 
        type=float, 
        help="Cumulative CO2 emissions in GtC (e.g., 500, 1000)"
    )
    
    parser.add_argument(
        '--output', 
        type=str, 
        help="Optional: Path to save the result as a CSV file",
        default=None
    )

    args = parser.parse_args()

    # Load Data
    model_df = load_model()

    # Make Prediction
    prediction, real_name = predict_temperature(args.country, args.co2, model_df)

    if prediction is None:
        print(f"Error: Country '{args.country}' not found in the model.")
        print("Available countries (first 5):", ", ".join(model_df['entity'].head(5).tolist()))
        sys.exit(1)

    # Display Result
    print(f"Prediction for: {real_name}")
    print(f"Cumulative CO2: {args.co2} GtC")
    print(f"Predicted Warming: {prediction:.4f} K")
  

    # Save to File
    if args.output:
        result_data = {
            'country': [real_name],
            'cumulative_co2': [args.co2],
            'predicted_warming': [prediction]
        }
        result_df = pd.DataFrame(result_data)
        
        # Append if file exists or create new
        if os.path.exists(args.output):
            result_df.to_csv(args.output, mode='a', header=False, index=False)
            print(f"Result appended to {args.output}")
        else:
            result_df.to_csv(args.output, index=False)
            print(f"Result saved to new file {args.output}")

if __name__ == "__main__":
    main()