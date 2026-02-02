"""
Compare Module - Compare two files and generate comparison charts
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def compare_files(filepath1, filepath2, name1, name2):
    """
    Compare two CSV/Excel files and generate comparison charts and insights
    """
    # Load cleaned versions of both files
    cleaned_filepath1 = filepath1.replace('.csv', '_cleaned.csv').replace('.xlsx', '_cleaned.csv').replace('.xls', '_cleaned.csv')
    cleaned_filepath2 = filepath2.replace('.csv', '_cleaned.csv').replace('.xlsx', '_cleaned.csv').replace('.xls', '_cleaned.csv')
    
    df1 = pd.read_csv(cleaned_filepath1)
    df2 = pd.read_csv(cleaned_filepath2)
    
    # Find common columns
    common_cols = list(set(df1.columns) & set(df2.columns))
    
    # Get numeric columns from common columns
    numeric_cols = []
    for col in common_cols:
        if df1[col].dtype in ['int64', 'float64'] and df2[col].dtype in ['int64', 'float64']:
            numeric_cols.append(col)
    
    # Get categorical columns from common columns
    categorical_cols = []
    for col in common_cols:
        if df1[col].dtype == 'object' and df2[col].dtype == 'object':
            if df1[col].nunique() < 20 and df2[col].nunique() < 20:
                categorical_cols.append(col)
    
    charts = []
    insights = []
    
    # Basic comparison insights
    insights.append(f"📁 File 1 ({name1}): {len(df1)} rows, {len(df1.columns)} columns")
    insights.append(f"📁 File 2 ({name2}): {len(df2)} rows, {len(df2.columns)} columns")
    insights.append(f"🔗 Common columns: {len(common_cols)}")
    
    # Chart 1: Bar Chart Comparison
    if len(categorical_cols) > 0 and len(numeric_cols) > 0:
        cat_col = categorical_cols[0]
        num_col = numeric_cols[0]
        
        # Group by category for both files
        grouped1 = df1.groupby(cat_col)[num_col].sum().sort_values(ascending=False).head(10)
        grouped2 = df2.groupby(cat_col)[num_col].sum().sort_values(ascending=False).head(10)
        
        # Get all unique categories from both
        all_categories = list(set(grouped1.index) | set(grouped2.index))
        
        # Create comparison bar chart
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=all_categories,
            y=[grouped1.get(cat, 0) for cat in all_categories],
            name=name1,
            marker_color='lightblue'
        ))
        
        fig.add_trace(go.Bar(
            x=all_categories,
            y=[grouped2.get(cat, 0) for cat in all_categories],
            name=name2,
            marker_color='lightcoral'
        ))
        
        fig.update_layout(
            title=f'Comparison: {cat_col} vs {num_col}',
            xaxis_title=cat_col,
            yaxis_title=num_col,
            barmode='group'
        )
        
        charts.append({
            'type': 'bar_comparison',
            'data': fig.to_json()
        })
        
        # Insight
        total1 = grouped1.sum()
        total2 = grouped2.sum()
        diff_percent = ((total2 - total1) / total1) * 100 if total1 > 0 else 0
        
        if diff_percent > 10:
            insights.append(f"📊 File 2 has {round(abs(diff_percent), 1)}% higher total {num_col} than File 1")
        elif diff_percent < -10:
            insights.append(f"📊 File 1 has {round(abs(diff_percent), 1)}% higher total {num_col} than File 2")
        else:
            insights.append(f"📊 Both files have similar total {num_col}")
    
    # Chart 2: Line Chart Comparison (if numeric data exists)
    if len(numeric_cols) > 0:
        num_col = numeric_cols[0]
        
        # Create aggregated trend (using index as time proxy)
        fig = go.Figure()
        
        # Calculate rolling average for smoother comparison
        window = max(1, len(df1) // 20)
        
        fig.add_trace(go.Scatter(
            x=list(range(len(df1))),
            y=df1[num_col].rolling(window=window, min_periods=1).mean(),
            mode='lines',
            name=name1,
            line=dict(color='blue', width=2)
        ))
        
        fig.add_trace(go.Scatter(
            x=list(range(len(df2))),
            y=df2[num_col].rolling(window=window, min_periods=1).mean(),
            mode='lines',
            name=name2,
            line=dict(color='red', width=2)
        ))
        
        fig.update_layout(
            title=f'Trend Comparison: {num_col}',
            xaxis_title='Data Points',
            yaxis_title=num_col
        )
        
        charts.append({
            'type': 'line_comparison',
            'data': fig.to_json()
        })
        
        # Insight
        avg1 = df1[num_col].mean()
        avg2 = df2[num_col].mean()
        
        if avg2 > avg1 * 1.1:
            insights.append(f"📈 File 2 has higher average {num_col} ({round(avg2, 2)}) compared to File 1 ({round(avg1, 2)})")
        elif avg2 < avg1 * 0.9:
            insights.append(f"📉 File 1 has higher average {num_col} ({round(avg1, 2)}) compared to File 2 ({round(avg2, 2)})")
        else:
            insights.append(f"➡️ Both files have similar average {num_col} (File 1: {round(avg1, 2)}, File 2: {round(avg2, 2)})")
    
    # Chart 3: Histogram Comparison
    if len(numeric_cols) > 0:
        num_col = numeric_cols[0]
        
        fig = go.Figure()
        
        fig.add_trace(go.Histogram(
            x=df1[num_col],
            name=name1,
            opacity=0.6,
            marker_color='blue',
            nbinsx=30
        ))
        
        fig.add_trace(go.Histogram(
            x=df2[num_col],
            name=name2,
            opacity=0.6,
            marker_color='red',
            nbinsx=30
        ))
        
        fig.update_layout(
            title=f'Distribution Comparison: {num_col}',
            xaxis_title=num_col,
            yaxis_title='Frequency',
            barmode='overlay'
        )
        
        charts.append({
            'type': 'histogram_comparison',
            'data': fig.to_json()
        })
        
        # Insight: Compare spread/variance
        std1 = df1[num_col].std()
        std2 = df2[num_col].std()
        
        if std2 > std1 * 1.2:
            insights.append(f"📊 File 2 shows more variability in {num_col} (std: {round(std2, 2)}) than File 1 (std: {round(std1, 2)})")
        elif std2 < std1 * 0.8:
            insights.append(f"📊 File 1 shows more variability in {num_col} (std: {round(std1, 2)}) than File 2 (std: {round(std2, 2)})")
        else:
            insights.append(f"📊 Both files show similar variability in {num_col}")
    
    # Summary comparison
    if len(numeric_cols) > 1:
        # Compare multiple numeric columns
        comparison_summary = []
        for col in numeric_cols[:3]:  # Top 3 numeric columns
            avg1 = df1[col].mean()
            avg2 = df2[col].mean()
            diff = ((avg2 - avg1) / avg1) * 100 if avg1 != 0 else 0
            comparison_summary.append(f"  • {col}: {round(diff, 1)}% {'higher' if diff > 0 else 'lower'} in File 2")
        
        insights.append("📊 Overall comparison of key metrics:")
        insights.extend(comparison_summary)
    
    # Statistical summary
    insights.append(f"\n📈 Statistical Summary:")
    insights.append(f"  • File 1 data range: {len(df1)} records")
    insights.append(f"  • File 2 data range: {len(df2)} records")
    
    if len(df2) > len(df1):
        insights.append(f"  • File 2 contains {round((len(df2)/len(df1) - 1) * 100, 1)}% more records")
    elif len(df1) > len(df2):
        insights.append(f"  • File 1 contains {round((len(df1)/len(df2) - 1) * 100, 1)}% more records")
    
    return {
        'charts': charts,
        'insights': insights,
        'summary': {
            'file1_rows': len(df1),
            'file2_rows': len(df2),
            'common_columns': len(common_cols),
            'file1_name': name1,
            'file2_name': name2
        }
    }

def generate_comparison_summary_text(comparison):
    """Generate human-readable comparison summary"""
    text = []
    
    text.append(f"Comparing: {comparison['summary']['file1_name']} vs {comparison['summary']['file2_name']}")
    text.append(f"File 1: {comparison['summary']['file1_rows']} rows")
    text.append(f"File 2: {comparison['summary']['file2_rows']} rows")
    text.append(f"Common columns: {comparison['summary']['common_columns']}")
    
    return '\n'.join(text)
