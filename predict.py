import json
import numpy as np
import joblib

print("Loading model and features...")

# Load the saved model and columns
try:
    with open('model.pkl', 'rb') as f:
        model = joblib.load(f)
        
    with open('columns.json', 'r') as f:
        data_columns = json.load(f)['data_columns']
        locations = [col for col in data_columns if col not in ['total_sqft', 'bath', 'bhk', 'balcony']]
except FileNotFoundError:
    print("Error: model.pkl or columns.json not found. Please run model_pipeline.py first.")
    exit(1)

def predict_price(location, sqft, bath, bhk, balcony):
    # Convert location to lower case as columns are saved in lower case
    location = location.lower()
    
    loc_index = -1
    if location in data_columns:
        loc_index = data_columns.index(location)
        
    x = np.zeros(len(data_columns))
    if 'total_sqft' in data_columns: x[data_columns.index('total_sqft')] = sqft
    if 'bath' in data_columns: x[data_columns.index('bath')] = bath
    if 'bhk' in data_columns: x[data_columns.index('bhk')] = bhk
    if 'balcony' in data_columns: x[data_columns.index('balcony')] = balcony
    if loc_index >= 0:
        x[loc_index] = 1
        
    return model.predict([x])[0]

def main():
    print("\n" + "="*50)
    print("Welcome to the Bengaluru Real Estate Price Predictor!")
    print("="*50)
    
    while True:
        try:
            print("\nPlease enter the property details (or type 'quit' to exit, 'list' for locations):")
            
            location_input = input("Location (e.g. Whitefield, or number from list): ").strip()
            if location_input.lower() == 'quit':
                break
            elif location_input.lower() == 'list':
                print("\n" + "-"*30 + " Available Locations " + "-"*30)
                for i in range(0, len(locations), 3):
                    cols = [f"{i+j+1:3d}. {locations[i+j].title():<26}" for j in range(min(3, len(locations) - i))]
                    print("".join(cols))
                print("-" * 81)
                continue
                
            if location_input.isdigit() and 1 <= int(location_input) <= len(locations):
                location = locations[int(location_input) - 1]
                print(f"Selected Location: {location.title()}")
            else:
                location = location_input
                
            sqft = input("Total Square Feet (e.g. 1000): ").strip()
            if sqft.lower() == 'quit': break
            sqft = float(sqft)
            
            bhk = input("Number of BHK (e.g. 2): ").strip()
            if bhk.lower() == 'quit': break
            bhk = int(bhk)
            
            bath = input("Number of Bathrooms (e.g. 2): ").strip()
            if bath.lower() == 'quit': break
            bath = int(bath)
            
            balcony = input("Number of Balconies (e.g. 1): ").strip()
            if balcony.lower() == 'quit': break
            balcony = int(balcony)
            
            # Predict
            price = predict_price(location, sqft, bath, bhk, balcony)
            print("\n" + "-"*40)
            print(f"Predicted Price: {price:.2f} Lakh Rupees")
            print("-"*40)
            
        except ValueError:
            print("\n[!] Error: Please enter valid numbers for Sqft, BHK, Bathrooms, and Balconies.")
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"\n[!] An error occurred: {e}")

if __name__ == '__main__':
    main()
