"""
Dashboard Module - Data cleaning, chart generation, and insights
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from datetime import datetime
from models import apply_ml_models

def detect_date_columns(df):
    """Detect columns that might contain dates"""
    date_columns = []
    for col in df.columns:
        # Try to convert to datetime
        try:
            pd.to_datetime(df[col], errors='raise')
            date_columns.append(col)
        except:
            pass
    return date_columns

def detect_numeric_columns(df):
    """Detect numeric columns"""
    return df.select_dtypes(include=[np.number]).columns.tolist()

def detect_categorical_columns(df):
    """Detect categorical columns (text columns with limited unique values)"""
    categorical = []
    for col in df.columns:
        if df[col].dtype == 'object':
            unique_count = df[col].nunique()
            # Consider as categorical if less than 20 unique values or less than 10% of total rows
            if unique_count < 20 or unique_count < len(df) * 0.1:
                categorical.append(col)
    return categorical

def detect_outliers_iqr(df, column):
    """Detect outliers using IQR method"""
    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)
    IQR = Q3 - Q1
    
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    
    outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
    return len(outliers), lower_bound, upper_bound

def process_uploaded_file(filepath):
    """
    Process uploaded file: read, clean, and prepare data
    Returns cleaning summary and basic info
    """
    # Read file based on extension
    if filepath.endswith('.csv'):
        df = pd.read_csv(filepath)
    else:  # Excel
        df = pd.read_excel(filepath)
    
    original_rows = len(df)
    original_cols = len(df.columns)
    
    # Initialize cleaning summary
    cleaning_summary = {
        'original_rows': original_rows,
        'original_columns': original_cols,
        'removed_duplicates': 0,
        'missing_values_fixed': {},
        'outliers_detected': {},
        'date_columns_converted': [],
        'final_rows': 0
    }
    
    # Step 1: Remove duplicate rows
    df_before = len(df)
    df = df.drop_duplicates()
    df_after = len(df)
    cleaning_summary['removed_duplicates'] = df_before - df_after
    
    # Step 2: Detect and convert date columns
    date_cols = detect_date_columns(df)
    for col in date_cols:
        try:
            df[col] = pd.to_datetime(df[col])
            cleaning_summary['date_columns_converted'].append(col)
        except:
            pass
    
    # Step 3: Handle missing values
    for col in df.columns:
        missing_count = df[col].isnull().sum()
        if missing_count > 0:
            if df[col].dtype in ['int64', 'float64']:
                # Fill numeric columns with mean
                mean_value = df[col].mean()
                df[col].fillna(mean_value, inplace=True)
                cleaning_summary['missing_values_fixed'][col] = {
                    'type': 'numeric',
                    'count': int(missing_count),
                    'method': 'filled with mean',
                    'value': round(float(mean_value), 2)
                }
            else:
                # Fill text columns with mode (most common value)
                if not df[col].mode().empty:
                    mode_value = df[col].mode()[0]
                    df[col].fillna(mode_value, inplace=True)
                    cleaning_summary['missing_values_fixed'][col] = {
                        'type': 'text',
                        'count': int(missing_count),
                        'method': 'filled with most common value',
                        'value': str(mode_value)
                    }
    
    # Step 4: Detect outliers (don't remove, just detect)
    numeric_cols = detect_numeric_columns(df)
    for col in numeric_cols:
        if len(df[col].dropna()) > 0:
            outlier_count, lower, upper = detect_outliers_iqr(df, col)
            if outlier_count > 0:
                cleaning_summary['outliers_detected'][col] = {
                    'count': int(outlier_count),
                    'lower_bound': round(float(lower), 2),
                    'upper_bound': round(float(upper), 2)
                }
    
    cleaning_summary['final_rows'] = len(df)
    
    # Save cleaned data
    cleaned_filepath = filepath.replace('.csv', '_cleaned.csv').replace('.xlsx', '_cleaned.csv').replace('.xls', '_cleaned.csv')
    df.to_csv(cleaned_filepath, index=False)
    
    return {
        'cleaning_summary': cleaning_summary,
        'columns': df.columns.tolist(),
        'rows': len(df)
    }

def generate_dashboard(filepath):
    """
    Generate dashboard with charts and insights
    Returns all charts as JSON and insights as text
    """
    # Load cleaned data
    cleaned_filepath = filepath.replace('.csv', '_cleaned.csv').replace('.xlsx', '_cleaned.csv').replace('.xls', '_cleaned.csv')
    df = pd.read_csv(cleaned_filepath)
    
    # Detect column types
    numeric_cols = detect_numeric_columns(df)
    categorical_cols = detect_categorical_columns(df)
    date_cols = [col for col in df.columns if 'date' in col.lower() or 'time' in col.lower()]
    
    # Convert date columns
    for col in date_cols:
        try:
            df[col] = pd.to_datetime(df[col])
        except:
            date_cols.remove(col)
    
    charts = []
    insights = []
    
    # Chart 1: Bar Chart - Categories vs Total Value
    if len(categorical_cols) > 0 and len(numeric_cols) > 0:
        cat_col = categorical_cols[0]
        num_col = numeric_cols[0]
        
        # Group by category and sum
        grouped = df.groupby(cat_col)[num_col].sum().sort_values(ascending=False).head(10)
        
        fig = px.bar(
            x=grouped.index,
            y=grouped.values,
            labels={'x': cat_col, 'y': f'Total {num_col}'},
            title=f'{cat_col} vs Total {num_col}'
        )
        fig.update_layout(showlegend=False)
        charts.append({
            'type': 'bar',
            'data': fig.to_json()
        })
        
        # Insight
        top_category = grouped.index[0]
        top_value = grouped.values[0]
        total = grouped.sum()
        percentage = (top_value / total) * 100
        
        insights.append(f"📊 {top_category} contributes the most with {round(percentage, 1)}% of total {num_col}")
    
    # Chart 2: Line Chart - Trend Over Time
    if len(date_cols) > 0 and len(numeric_cols) > 0:
        date_col = date_cols[0]
        num_col = numeric_cols[0]
        
        # Sort by date and plot
        df_sorted = df.sort_values(date_col)
        
        fig = px.line(
            df_sorted,
            x=date_col,
            y=num_col,
            title=f'{num_col} Trend Over Time'
        )
        charts.append({
            'type': 'line',
            'data': fig.to_json()
        })
        
        # Insight: Check if increasing or decreasing
        first_half = df_sorted[num_col].head(len(df_sorted)//2).mean()
        second_half = df_sorted[num_col].tail(len(df_sorted)//2).mean()
        
        if second_half > first_half * 1.1:
            trend = "increasing"
            insights.append(f"📈 {num_col} shows an increasing trend over time (up {round(((second_half/first_half - 1) * 100), 1)}%)")
        elif second_half < first_half * 0.9:
            trend = "decreasing"
            insights.append(f"📉 {num_col} shows a decreasing trend over time (down {round(((1 - second_half/first_half) * 100), 1)}%)")
        else:
            insights.append(f"➡️ {num_col} remains relatively stable over time")
    
    # Chart 3: Histogram - Distribution
    if len(numeric_cols) > 0:
        num_col = numeric_cols[0]
        
        fig = px.histogram(
            df,
            x=num_col,
            nbins=30,
            title=f'Distribution of {num_col}'
        )
        charts.append({
            'type': 'histogram',
            'data': fig.to_json()
        })
        
        # Insight
        mean_val = df[num_col].mean()
        median_val = df[num_col].median()
        
        if mean_val > median_val * 1.2:
            insights.append(f"📊 {num_col} distribution is right-skewed (mean > median), indicating some high outliers")
        elif mean_val < median_val * 0.8:
            insights.append(f"📊 {num_col} distribution is left-skewed (mean < median), indicating some low outliers")
        else:
            insights.append(f"📊 {num_col} shows a fairly balanced distribution")
    
    # Chart 4: Scatter Plot with Regression Line
    if len(numeric_cols) >= 2:
        x_col = numeric_cols[0]
        y_col = numeric_cols[1]
        
        fig = px.scatter(
            df,
            x=x_col,
            y=y_col,
            trendline="ols",
            title=f'{x_col} vs {y_col} with Regression Line'
        )
        charts.append({
            'type': 'scatter',
            'data': fig.to_json()
        })
        
        # Correlation insight
        corr = df[x_col].corr(df[y_col])
        if abs(corr) > 0.7:
            strength = "strong"
        elif abs(corr) > 0.4:
            strength = "moderate"
        else:
            strength = "weak"
        
        direction = "positive" if corr > 0 else "negative"
        insights.append(f"🔗 {strength.capitalize()} {direction} correlation ({round(corr, 2)}) found between {x_col} and {y_col}")
    
    # Apply ML Models
    ml_results = apply_ml_models(df, numeric_cols, categorical_cols, date_cols)
    
    # Add ML charts and insights
    if ml_results['clustering']['chart']:
        charts.append({
            'type': 'cluster',
            'data': ml_results['clustering']['chart']
        })
    insights.extend(ml_results['clustering']['insights'])
    
    if ml_results['regression']['chart']:
        charts.append({
            'type': 'regression',
            'data': ml_results['regression']['chart']
        })
    insights.extend(ml_results['regression']['insights'])
    
    insights.extend(ml_results['correlation']['insights'])
    
    return {
        'charts': charts,
        'insights': insights,
        'summary': {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'numeric_columns': len(numeric_cols),
            'categorical_columns': len(categorical_cols),
            'date_columns': len(date_cols)
        }
    }

def generate_cleaning_summary_text(cleaning_summary):
    """Generate human-readable cleaning summary"""
    text = []
    
    text.append(f"Original data: {cleaning_summary['original_rows']} rows, {cleaning_summary['original_columns']} columns")
    
    if cleaning_summary['removed_duplicates'] > 0:
        text.append(f"✓ Removed {cleaning_summary['removed_duplicates']} duplicate rows")
    
    if cleaning_summary['missing_values_fixed']:
        total_fixed = sum([v['count'] for v in cleaning_summary['missing_values_fixed'].values()])
        text.append(f"✓ Fixed {total_fixed} missing values across {len(cleaning_summary['missing_values_fixed'])} columns")
        
        for col, info in cleaning_summary['missing_values_fixed'].items():
            text.append(f"  - {col}: {info['count']} values {info['method']}")
    
    if cleaning_summary['date_columns_converted']:
        text.append(f"✓ Converted {len(cleaning_summary['date_columns_converted'])} date columns")
    
    if cleaning_summary['outliers_detected']:
        total_outliers = sum([v['count'] for v in cleaning_summary['outliers_detected'].values()])
        text.append(f"⚠ Detected {total_outliers} outliers across {len(cleaning_summary['outliers_detected'])} columns")
    
    text.append(f"Final data: {cleaning_summary['final_rows']} rows")
    
    return '\n'.join(text)
