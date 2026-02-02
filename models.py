"""
Machine Learning Models - Simple and Explainable ML
Linear Regression, KMeans Clustering, Correlation Analysis
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import plotly.express as px
import plotly.graph_objects as go
import json

def apply_linear_regression(df, x_col, y_col):
    """
    Apply Linear Regression to predict y from x
    Returns prediction chart and insights
    """
    try:
        # Prepare data
        X = df[[x_col]].dropna()
        y = df[y_col].dropna()
        
        # Make sure we have matching indices
        common_idx = X.index.intersection(y.index)
        X = X.loc[common_idx]
        y = y.loc[common_idx]
        
        if len(X) < 10:
            return None, []
        
        # Fit model
        model = LinearRegression()
        model.fit(X, y)
        
        # Make predictions
        y_pred = model.predict(X)
        
        # Calculate R² score
        from sklearn.metrics import r2_score
        r2 = r2_score(y, y_pred)
        
        # Create chart
        fig = go.Figure()
        
        # Add scatter plot of actual data
        fig.add_trace(go.Scatter(
            x=X[x_col],
            y=y,
            mode='markers',
            name='Actual Data',
            marker=dict(color='blue', size=8, opacity=0.6)
        ))
        
        # Add regression line
        # Sort for smooth line
        sort_idx = X[x_col].argsort()
        fig.add_trace(go.Scatter(
            x=X[x_col].iloc[sort_idx],
            y=y_pred[sort_idx],
            mode='lines',
            name='Regression Line',
            line=dict(color='red', width=3)
        ))
        
        fig.update_layout(
            title=f'Linear Regression: {x_col} → {y_col}',
            xaxis_title=x_col,
            yaxis_title=y_col,
            showlegend=True
        )
        
        # Generate insights
        insights = []
        
        slope = model.coef_[0]
        intercept = model.intercept_
        
        if slope > 0:
            insights.append(f"📈 Linear trend: When {x_col} increases by 1, {y_col} increases by approximately {round(slope, 2)}")
        else:
            insights.append(f"📉 Linear trend: When {x_col} increases by 1, {y_col} decreases by approximately {round(abs(slope), 2)}")
        
        if r2 > 0.7:
            insights.append(f"✓ Strong model fit (R² = {round(r2, 2)}): The model explains {round(r2*100, 1)}% of the variance")
        elif r2 > 0.4:
            insights.append(f"~ Moderate model fit (R² = {round(r2, 2)}): The model explains {round(r2*100, 1)}% of the variance")
        else:
            insights.append(f"⚠ Weak model fit (R² = {round(r2, 2)}): Other factors may be more important")
        
        return fig.to_json(), insights
    
    except Exception as e:
        return None, []

def apply_kmeans_clustering(df, numeric_cols):
    """
    Apply KMeans Clustering to group similar data
    Returns cluster chart and insights
    """
    try:
        # Select only numeric columns with no missing values
        df_clean = df[numeric_cols].dropna()
        
        if len(df_clean) < 10 or len(numeric_cols) < 2:
            return None, []
        
        # Take first 2-3 numeric columns for clustering
        cols_to_use = numeric_cols[:min(3, len(numeric_cols))]
        X = df_clean[cols_to_use]
        
        # Standardize data
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Determine optimal number of clusters (3-5)
        n_clusters = min(4, max(3, len(df_clean) // 100))
        
        # Apply KMeans
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(X_scaled)
        
        # Add cluster labels to dataframe
        df_clean['Cluster'] = clusters
        
        # Create visualization
        if len(cols_to_use) >= 2:
            fig = px.scatter(
                df_clean,
                x=cols_to_use[0],
                y=cols_to_use[1],
                color='Cluster',
                title=f'KMeans Clustering ({n_clusters} groups)',
                labels={'Cluster': 'Group'},
                color_continuous_scale='viridis'
            )
        else:
            # If only one column, use index as x
            fig = px.scatter(
                df_clean,
                x=df_clean.index,
                y=cols_to_use[0],
                color='Cluster',
                title=f'KMeans Clustering ({n_clusters} groups)',
                labels={'Cluster': 'Group'},
                color_continuous_scale='viridis'
            )
        
        # Generate insights
        insights = []
        insights.append(f"🎯 Data grouped into {n_clusters} distinct clusters based on {', '.join(cols_to_use)}")
        
        # Analyze cluster sizes
        cluster_sizes = df_clean['Cluster'].value_counts().sort_index()
        largest_cluster = cluster_sizes.idxmax()
        largest_size = cluster_sizes.max()
        
        insights.append(f"📊 Largest group is Cluster {largest_cluster} with {largest_size} data points ({round(largest_size/len(df_clean)*100, 1)}%)")
        
        # Analyze cluster characteristics
        for cluster_id in range(n_clusters):
            cluster_data = df_clean[df_clean['Cluster'] == cluster_id]
            main_col = cols_to_use[0]
            avg_value = cluster_data[main_col].mean()
            insights.append(f"  • Group {cluster_id}: Average {main_col} = {round(avg_value, 2)}")
        
        return fig.to_json(), insights
    
    except Exception as e:
        return None, []

def calculate_correlations(df, numeric_cols):
    """
    Calculate correlation matrix and generate insights
    Returns correlation insights
    """
    try:
        if len(numeric_cols) < 2:
            return []
        
        # Calculate correlation matrix
        corr_matrix = df[numeric_cols].corr()
        
        insights = []
        
        # Find strong correlations
        strong_correlations = []
        for i in range(len(numeric_cols)):
            for j in range(i+1, len(numeric_cols)):
                col1 = numeric_cols[i]
                col2 = numeric_cols[j]
                corr = corr_matrix.loc[col1, col2]
                
                if abs(corr) > 0.6:  # Strong correlation threshold
                    strong_correlations.append((col1, col2, corr))
        
        if strong_correlations:
            insights.append(f"🔗 Found {len(strong_correlations)} strong correlations:")
            for col1, col2, corr in sorted(strong_correlations, key=lambda x: abs(x[2]), reverse=True):
                direction = "positive" if corr > 0 else "negative"
                insights.append(f"  • {col1} ↔ {col2}: {direction} correlation ({round(corr, 2)})")
        else:
            insights.append("🔗 No strong correlations found between numeric variables")
        
        return insights
    
    except Exception as e:
        return []

def apply_ml_models(df, numeric_cols, categorical_cols, date_cols):
    """
    Apply all ML models and return results
    """
    results = {
        'regression': {
            'chart': None,
            'insights': []
        },
        'clustering': {
            'chart': None,
            'insights': []
        },
        'correlation': {
            'insights': []
        }
    }
    
    # Linear Regression
    if len(numeric_cols) >= 2:
        # Use first two numeric columns
        x_col = numeric_cols[0]
        y_col = numeric_cols[1]
        
        chart, insights = apply_linear_regression(df, x_col, y_col)
        results['regression']['chart'] = chart
        results['regression']['insights'] = insights
    
    # KMeans Clustering
    if len(numeric_cols) >= 2:
        chart, insights = apply_kmeans_clustering(df, numeric_cols)
        results['clustering']['chart'] = chart
        results['clustering']['insights'] = insights
    
    # Correlation Analysis
    if len(numeric_cols) >= 2:
        insights = calculate_correlations(df, numeric_cols)
        results['correlation']['insights'] = insights
    
    return results

def predict_future_values(df, date_col, value_col, periods=3):
    """
    Predict future values using linear regression on time series
    """
    try:
        df_sorted = df.sort_values(date_col)
        
        # Convert dates to numeric (days since first date)
        df_sorted['days'] = (df_sorted[date_col] - df_sorted[date_col].min()).dt.days
        
        X = df_sorted[['days']]
        y = df_sorted[value_col]
        
        # Fit model
        model = LinearRegression()
        model.fit(X, y)
        
        # Predict future
        last_day = df_sorted['days'].max()
        future_days = np.array([[last_day + 30*i] for i in range(1, periods+1)])
        predictions = model.predict(future_days)
        
        return predictions.tolist()
    
    except Exception as e:
        return []
