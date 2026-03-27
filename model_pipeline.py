import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import joblib

def is_float(x):
    try:
        float(x)
    except:
        return False
    return True

def convert_sqft_to_num(x):
    tokens = str(x).split('-')
    if len(tokens) == 2:
        return (float(tokens[0]) + float(tokens[1])) / 2
    try:
        return float(x)
    except:
        return None

def main():
    print("Loading dataset...")
    df = pd.read_csv('Bengaluru_House_Data.csv')
    
    # 1. Data Cleaning
    print("Cleaning data...")
    # Drop less important features
    df = df.drop(['area_type', 'society', 'availability'], axis='columns')
    # Drop NAs
    df = df.dropna()
    
    # Extract BHK size
    df['bhk'] = df['size'].apply(lambda x: int(x.split(' ')[0]))
    
    # Convert total_sqft to numeric
    df['total_sqft'] = df['total_sqft'].apply(convert_sqft_to_num)
    df = df[~df['total_sqft'].isnull()]
    
    # 2. Feature Engineering
    print("Engineering features...")
    df['price_per_sqft'] = df['price'] * 100000 / df['total_sqft']
    
    df['location'] = df['location'].apply(lambda x: x.strip())
    location_stats = df.groupby('location')['location'].agg('count').sort_values(ascending=False)
    location_stats_less_than_10 = location_stats[location_stats <= 10]
    
    df['location'] = df['location'].apply(lambda x: 'other' if x in location_stats_less_than_10 else x)
    
    # 3. Outlier Removal
    print("Removing outliers...")
    # Remove obvious outliers where sqft per bhk is < 300
    df = df[~(df['total_sqft'] / df['bhk'] < 300)]
    
    # Remove price_per_sqft outliers grouping by location
    def remove_pps_outliers(df):
        df_out = pd.DataFrame()
        for key, subdf in df.groupby('location'):
            m = np.mean(subdf['price_per_sqft'])
            st = np.std(subdf['price_per_sqft'])
            reduced_df = subdf[(subdf['price_per_sqft'] > (m - st)) & (subdf['price_per_sqft'] <= (m + st))]
            df_out = pd.concat([df_out, reduced_df], ignore_index=True)
        return df_out
    df = remove_pps_outliers(df)
    
    # Remove BHK outliers
    def remove_bhk_outliers(df):
        exclude_indices = np.array([])
        for location, location_df in df.groupby('location'):
            bhk_stats = {}
            for bhk, bhk_df in location_df.groupby('bhk'):
                bhk_stats[bhk] = {
                    'mean': np.mean(bhk_df.price_per_sqft),
                    'std': np.std(bhk_df.price_per_sqft),
                    'count': bhk_df.shape[0]
                }
            for bhk, bhk_df in location_df.groupby('bhk'):
                stats = bhk_stats.get(bhk - 1)
                if stats and stats['count'] > 5:
                    exclude_indices = np.append(exclude_indices, bhk_df[bhk_df.price_per_sqft < (stats['mean'])].index.values)
        return df.drop(exclude_indices, axis='index')
    df = remove_bhk_outliers(df)
    
    # Remove bathroom outliers (more baths than rooms + 2 is unusual)
    df = df[df['bath'] < df['bhk'] + 2]
    
    # Drop cost-based price_per_sqft as we don't need it for the model anymore
    df = df.drop(['size', 'price_per_sqft'], axis='columns')
    
    # 4. Model Building
    print("Building model...")
    # One hot encoding for location
    dummies = pd.get_dummies(df['location']).astype(int)
    # Drop 'other' to avoid dummy variable trap
    df = pd.concat([df, dummies.drop('other', axis='columns')], axis='columns')
    df = df.drop('location', axis='columns')
    
    X = df.drop('price', axis='columns')
    y = df['price']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=10)
    
    lr_clf = LinearRegression()
    lr_clf.fit(X_train, y_train)
    score = lr_clf.score(X_test, y_test)
    print(f"Model trained successfully. R^2 Score on test set: {score:.4f}")
    
    # Save the model
    with open('model.pkl', 'wb') as f:
        joblib.dump(lr_clf, f)
    print("Model saved as model.pkl")

    # Save X columns for prediction
    columns = {'data_columns': [col.lower() for col in X.columns]}
    import json
    with open('columns.json', 'w') as f:
        f.write(json.dumps(columns))

    return lr_clf, X.columns

def predict_price(location, sqft, bath, bhk, balcony, model, X_columns):
    loc_index = -1
    if location in X_columns:
        loc_index = np.where(X_columns == location)[0][0]
        
    x = np.zeros(len(X_columns))
    if 'total_sqft' in X_columns: x[np.where(X_columns == 'total_sqft')[0][0]] = sqft
    if 'bath' in X_columns: x[np.where(X_columns == 'bath')[0][0]] = bath
    if 'bhk' in X_columns: x[np.where(X_columns == 'bhk')[0][0]] = bhk
    if 'balcony' in X_columns: x[np.where(X_columns == 'balcony')[0][0]] = balcony
    if loc_index >= 0:
        x[loc_index] = 1
        
    return model.predict([x])[0]

if __name__ == '__main__':
    model, features = main()
    
    print("\nTesting Predictions:")
    loc = '1st Phase JP Nagar'
    sqft = 1000
    bath = 2
    bhk = 2
    balcony = 1
    price = predict_price(loc, sqft, bath, bhk, balcony, model, features)
    print(f"Predicted Price for {bhk} BHK, {sqft} sqft, {bath} baths, {balcony} balcony in {loc}: {price:.2f} Lakhs")

    loc = '1st Phase JP Nagar'
    sqft = 1000
    bath = 3
    bhk = 3
    balcony = 2
    price = predict_price(loc, sqft, bath, bhk, balcony, model, features)
    print(f"Predicted Price for {bhk} BHK, {sqft} sqft, {bath} baths, {balcony} balcony in {loc}: {price:.2f} Lakhs")

    loc = 'Indira Nagar'
    sqft = 1000
    bath = 2
    bhk = 2
    balcony = 1
    price = predict_price(loc, sqft, bath, bhk, balcony, model, features)
    print(f"Predicted Price for {bhk} BHK, {sqft} sqft, {bath} baths, {balcony} balcony in {loc}: {price:.2f} Lakhs")
