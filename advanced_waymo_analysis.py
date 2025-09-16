#!/usr/bin/env python3
"""
Advanced Waymo Data Analysis - Unique and Novel Insights
This script performs cutting-edge analysis techniques not commonly applied to autonomous vehicle data
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
from scipy import stats
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.metrics import silhouette_score
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import networkx as nx
from geopy.geocoders import Nominatim
import folium
from folium import plugins
import re
warnings.filterwarnings('ignore')

class AdvancedWaymoAnalyzer:
    def __init__(self):
        self.df_miles = None
        self.df_crashes = None
        self.df_collisions = None
        self.df_dynamic = None
        
    def load_data(self):
        """Load all CSV files with advanced preprocessing"""
        print("Loading data files for advanced analysis...")
        
        self.df_miles = pd.read_csv('CSV1 - RO Miles per Location 202009-202506-2022benchmark.csv')
        self.df_crashes = pd.read_csv('CSV2 - Crashes with SGO ID and Group Membership 202009-202506-2022benchmark.csv')
        self.df_collisions = pd.read_csv('CSV3 - Collision Counts and Comparison to Benchmarks 202009-202506-2022benchmark.csv')
        self.df_dynamic = pd.read_csv('CSV4 - Miles and Benchmark Crashes for Dynamic Benchmark 202009-202506-2022benchmark.csv')
        
        # Advanced preprocessing
        self._preprocess_data()
        print("Advanced data preprocessing completed!\n")
        
    def _preprocess_data(self):
        """Advanced data preprocessing for unique analyses"""
        
        # Parse dates and create temporal features
        self.df_crashes['Incident Date'] = pd.to_datetime(self.df_crashes['Incident Date'])
        self.df_crashes['Year'] = self.df_crashes['Incident Date'].dt.year
        self.df_crashes['Month'] = self.df_crashes['Incident Date'].dt.month
        self.df_crashes['DayOfWeek'] = self.df_crashes['Incident Date'].dt.dayofweek
        self.df_crashes['DayOfYear'] = self.df_crashes['Incident Date'].dt.dayofyear
        self.df_crashes['Quarter'] = self.df_crashes['Incident Date'].dt.quarter
        
        # Create severity score
        self.df_crashes['Severity Score'] = (
            self.df_crashes['Is Any-Injury-Reported'].astype(int) * 3 +
            self.df_crashes['Is Airbag Deployment'].astype(int) * 4 +
            self.df_crashes['Is Suspected Serious Injury+'].astype(int) * 5 +
            self.df_crashes['Is Police-Reported'].astype(int) * 2 +
            self.df_crashes['Is NHTSA Reportable In-Transport'].astype(int) * 1
        )
        
        # Extract location features from addresses
        self.df_crashes['Street Type'] = self.df_crashes['Location Address / Description'].str.extract(r'\b(Street|Avenue|Boulevard|Road|Drive|Lane|Way|Place|Court|Circle)\b')
        self.df_crashes['Is Intersection'] = self.df_crashes['Location Address / Description'].str.contains('at|near|intersection', case=False, na=False)
        self.df_crashes['Is Parking'] = self.df_crashes['Location Address / Description'].str.contains('parking', case=False, na=False)
        
        # Create crash type categories
        self.df_crashes['Crash Category'] = self.df_crashes['Crash Type'].apply(self._categorize_crash_type)
        
        # Process S2 cells for geographic analysis
        self.df_dynamic['S2_Level'] = self.df_dynamic['S2 Cell'].apply(self._get_s2_level)
        
    def _categorize_crash_type(self, crash_type):
        """Categorize crash types for analysis"""
        if 'V2V' in crash_type:
            return 'Vehicle-to-Vehicle'
        elif 'Single Vehicle' in crash_type:
            return 'Single Vehicle'
        elif crash_type in ['Pedestrian', 'Cyclist']:
            return 'Vulnerable Road User'
        else:
            return 'Other'
    
    def _get_s2_level(self, s2_cell):
        """Extract S2 cell level for geographic analysis"""
        return len(str(s2_cell))
    
    def analyze_temporal_patterns_advanced(self):
        """Advanced temporal analysis with seasonality and trend decomposition"""
        print("="*60)
        print("ADVANCED TEMPORAL PATTERN ANALYSIS")
        print("="*60)
        
        # Create time series data
        monthly_data = self.df_crashes.groupby(['Year', 'Month']).agg({
            'SGO Report ID': 'count',
            'Severity Score': 'mean',
            'Is Any-Injury-Reported': 'sum',
            'Is Airbag Deployment': 'sum'
        }).reset_index()
        
        monthly_data['Date'] = pd.to_datetime(monthly_data[['Year', 'Month']].assign(day=1))
        monthly_data = monthly_data.sort_values('Date')
        
        # Trend analysis
        from scipy.signal import find_peaks
        crashes_series = monthly_data['SGO Report ID'].values
        peaks, _ = find_peaks(crashes_series, height=np.mean(crashes_series))
        
        print(f"\n1. TEMPORAL TREND ANALYSIS:")
        print(f"   • Peak crash months identified: {len(peaks)}")
        print(f"   • Average monthly crashes: {np.mean(crashes_series):.1f}")
        print(f"   • Crash volatility (std): {np.std(crashes_series):.1f}")
        
        # Seasonality analysis
        seasonal_patterns = monthly_data.groupby('Month').agg({
            'SGO Report ID': 'mean',
            'Severity Score': 'mean'
        })
        
        print(f"\n2. SEASONALITY ANALYSIS:")
        peak_month = seasonal_patterns['SGO Report ID'].idxmax()
        low_month = seasonal_patterns['SGO Report ID'].idxmin()
        print(f"   • Peak crash month: {peak_month} ({seasonal_patterns.loc[peak_month, 'SGO Report ID']:.1f} avg crashes)")
        print(f"   • Lowest crash month: {low_month} ({seasonal_patterns.loc[low_month, 'SGO Report ID']:.1f} avg crashes)")
        
        # Day of week analysis
        dow_analysis = self.df_crashes.groupby('DayOfWeek').agg({
            'SGO Report ID': 'count',
            'Severity Score': 'mean'
        })
        dow_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        print(f"\n3. DAY-OF-WEEK PATTERNS:")
        for i, day in enumerate(dow_names):
            count = dow_analysis.loc[i, 'SGO Report ID']
            severity = dow_analysis.loc[i, 'Severity Score']
            print(f"   • {day}: {count} crashes (avg severity: {severity:.2f})")
        
        return monthly_data, seasonal_patterns
    
    def analyze_geographic_clustering(self):
        """Advanced geographic analysis using S2 cells and clustering"""
        print("\n" + "="*60)
        print("ADVANCED GEOGRAPHIC CLUSTERING ANALYSIS")
        print("="*60)
        
        # Prepare data for clustering
        geo_data = self.df_dynamic.groupby(['Location', 'S2 Cell']).agg({
            'Benchmark Crash Count': 'sum',
            'Waymo RO Miles': 'sum',
            'HPMS Yearly Vehicle Miles Traveled': 'first'
        }).reset_index()
        
        # Calculate crash rates
        geo_data['Crash Rate'] = geo_data['Benchmark Crash Count'] / (geo_data['Waymo RO Miles'] / 1000000)
        geo_data['Human Crash Rate'] = geo_data['Benchmark Crash Count'] / (geo_data['HPMS Yearly Vehicle Miles Traveled'] / 1000000)
        geo_data['Safety Ratio'] = geo_data['Human Crash Rate'] / geo_data['Crash Rate']
        
        # Remove infinite values
        geo_data = geo_data.replace([np.inf, -np.inf], np.nan).dropna()
        
        # K-means clustering
        features = ['Crash Rate', 'Human Crash Rate', 'Safety Ratio']
        X = geo_data[features].values
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Find optimal number of clusters
        inertias = []
        silhouette_scores = []
        K_range = range(2, 8)
        
        for k in K_range:
            kmeans = KMeans(n_clusters=k, random_state=42)
            kmeans.fit(X_scaled)
            inertias.append(kmeans.inertia_)
            silhouette_scores.append(silhouette_score(X_scaled, kmeans.labels_))
        
        optimal_k = K_range[np.argmax(silhouette_scores)]
        kmeans = KMeans(n_clusters=optimal_k, random_state=42)
        geo_data['Cluster'] = kmeans.fit_predict(X_scaled)
        
        print(f"\n1. GEOGRAPHIC CLUSTERING RESULTS:")
        print(f"   • Optimal clusters identified: {optimal_k}")
        print(f"   • Silhouette score: {max(silhouette_scores):.3f}")
        
        # Cluster analysis
        cluster_summary = geo_data.groupby('Cluster').agg({
            'Location': lambda x: x.value_counts().index[0],
            'Crash Rate': 'mean',
            'Safety Ratio': 'mean',
            'S2 Cell': 'count'
        }).round(3)
        
        print(f"\n2. CLUSTER CHARACTERISTICS:")
        for cluster_id, row in cluster_summary.iterrows():
            print(f"   • Cluster {cluster_id}: {row['S2 Cell']} S2 cells, avg crash rate: {row['Crash Rate']:.2f}, safety ratio: {row['Safety Ratio']:.2f}")
        
        return geo_data, cluster_summary
    
    def analyze_crash_severity_prediction(self):
        """Predict crash severity using machine learning"""
        print("\n" + "="*60)
        print("CRASH SEVERITY PREDICTION ANALYSIS")
        print("="*60)
        
        # Prepare features
        features = ['Location', 'Crash Type', 'DayOfWeek', 'Month', 'Quarter', 
                   'Is Intersection', 'Is Parking', 'Crash Category']
        
        # Create dummy variables
        X = pd.get_dummies(self.df_crashes[features], drop_first=True)
        y = self.df_crashes['Severity Score']
        
        # Feature importance using correlation
        correlations = []
        for col in X.columns:
            corr = np.corrcoef(X[col], y)[0, 1]
            correlations.append((col, abs(corr)))
        
        correlations.sort(key=lambda x: x[1], reverse=True)
        
        print(f"\n1. TOP PREDICTIVE FACTORS FOR CRASH SEVERITY:")
        for i, (feature, corr) in enumerate(correlations[:10]):
            print(f"   {i+1}. {feature}: {corr:.3f}")
        
        # Location-specific severity patterns
        location_severity = self.df_crashes.groupby('Location').agg({
            'Severity Score': ['mean', 'std', 'count']
        }).round(3)
        
        print(f"\n2. LOCATION-SPECIFIC SEVERITY PATTERNS:")
        for location in location_severity.index:
            mean_sev = location_severity.loc[location, ('Severity Score', 'mean')]
            std_sev = location_severity.loc[location, ('Severity Score', 'std')]
            count = location_severity.loc[location, ('Severity Score', 'count')]
            print(f"   • {location}: Mean severity {mean_sev:.2f} (±{std_sev:.2f}), {count} crashes")
        
        return correlations, location_severity
    
    def analyze_anomaly_detection(self):
        """Detect anomalous crash patterns and outliers"""
        print("\n" + "="*60)
        print("ANOMALY DETECTION ANALYSIS")
        print("="*60)
        
        # Prepare data for anomaly detection
        anomaly_data = self.df_crashes[['Severity Score', 'DayOfWeek', 'Month', 'Is Any-Injury-Reported', 
                                       'Is Airbag Deployment', 'Is Police-Reported']].copy()
        
        # Add location encoding
        location_encoded = pd.get_dummies(self.df_crashes['Location'], prefix='Location')
        anomaly_data = pd.concat([anomaly_data, location_encoded], axis=1)
        
        # Isolation Forest for anomaly detection
        iso_forest = IsolationForest(contamination=0.1, random_state=42)
        anomaly_labels = iso_forest.fit_predict(anomaly_data)
        
        # Identify anomalies
        anomalies = self.df_crashes[anomaly_labels == -1].copy()
        normal_crashes = self.df_crashes[anomaly_labels == 1].copy()
        
        print(f"\n1. ANOMALY DETECTION RESULTS:")
        print(f"   • Total crashes analyzed: {len(self.df_crashes)}")
        print(f"   • Anomalous crashes detected: {len(anomalies)} ({len(anomalies)/len(self.df_crashes)*100:.1f}%)")
        print(f"   • Normal crashes: {len(normal_crashes)} ({len(normal_crashes)/len(self.df_crashes)*100:.1f}%)")
        
        # Analyze anomalous patterns
        if len(anomalies) > 0:
            print(f"\n2. ANOMALOUS CRASH CHARACTERISTICS:")
            anomaly_summary = anomalies.groupby('Location').size().sort_values(ascending=False)
            print(f"   • Anomaly distribution by location:")
            for location, count in anomaly_summary.items():
                print(f"     - {location}: {count} anomalous crashes")
            
            # Severity comparison
            normal_severity = normal_crashes['Severity Score'].mean()
            anomaly_severity = anomalies['Severity Score'].mean()
            print(f"   • Average severity - Normal: {normal_severity:.2f}, Anomalous: {anomaly_severity:.2f}")
            
            # Crash type analysis
            anomaly_types = anomalies['Crash Type'].value_counts()
            print(f"   • Most common anomalous crash types:")
            for crash_type, count in anomaly_types.head(3).items():
                print(f"     - {crash_type}: {count} cases")
        
        return anomalies, normal_crashes
    
    def analyze_network_analysis(self):
        """Network analysis of crash patterns and relationships"""
        print("\n" + "="*60)
        print("NETWORK ANALYSIS OF CRASH PATTERNS")
        print("="*60)
        
        # Create crash-location network
        G = nx.Graph()
        
        # Add nodes for locations and crash types
        locations = self.df_crashes['Location'].unique()
        crash_types = self.df_crashes['Crash Type'].unique()
        
        for location in locations:
            G.add_node(location, node_type='location')
        
        for crash_type in crash_types:
            G.add_node(crash_type, node_type='crash_type')
        
        # Add edges based on co-occurrence
        location_crash_matrix = pd.crosstab(self.df_crashes['Location'], self.df_crashes['Crash Type'])
        
        for location in locations:
            for crash_type in crash_types:
                if location_crash_matrix.loc[location, crash_type] > 0:
                    weight = location_crash_matrix.loc[location, crash_type]
                    G.add_edge(location, crash_type, weight=weight)
        
        # Network metrics
        print(f"\n1. NETWORK STRUCTURE:")
        print(f"   • Total nodes: {G.number_of_nodes()}")
        print(f"   • Total edges: {G.number_of_edges()}")
        print(f"   • Network density: {nx.density(G):.3f}")
        
        # Centrality analysis
        degree_centrality = nx.degree_centrality(G)
        betweenness_centrality = nx.betweenness_centrality(G)
        
        print(f"\n2. CENTRALITY ANALYSIS:")
        print(f"   • Most connected locations:")
        location_centrality = {k: v for k, v in degree_centrality.items() if k in locations}
        for location, centrality in sorted(location_centrality.items(), key=lambda x: x[1], reverse=True)[:3]:
            print(f"     - {location}: {centrality:.3f}")
        
        print(f"   • Most central crash types:")
        crash_centrality = {k: v for k, v in degree_centrality.items() if k in crash_types}
        for crash_type, centrality in sorted(crash_centrality.items(), key=lambda x: x[1], reverse=True)[:3]:
            print(f"     - {crash_type}: {centrality:.3f}")
        
        return G, degree_centrality, betweenness_centrality
    
    def analyze_benchmark_confidence_intervals(self):
        """Advanced statistical analysis of benchmark confidence intervals"""
        print("\n" + "="*60)
        print("ADVANCED BENCHMARK STATISTICAL ANALYSIS")
        print("="*60)
        
        # Analyze confidence intervals
        ci_analysis = self.df_collisions.copy()
        ci_analysis['CI_Width'] = ci_analysis['Waymo IPMM CI Upper'] - ci_analysis['Waymo IPMM CI Lower']
        ci_analysis['Benchmark_CI_Width'] = ci_analysis['Benchmark IPMM CI Upper'] - ci_analysis['Benchmark IPMM CI Lower']
        
        # Statistical significance analysis
        significant_improvements = ci_analysis[
            (ci_analysis['Waymo IPMM CI Upper'] < ci_analysis['Benchmark IPMM CI Lower']) &
            (ci_analysis['Waymo Percent Reduction'] < 0)
        ]
        
        print(f"\n1. STATISTICAL SIGNIFICANCE ANALYSIS:")
        print(f"   • Total comparisons: {len(ci_analysis)}")
        print(f"   • Statistically significant improvements: {len(significant_improvements)}")
        print(f"   • Significance rate: {len(significant_improvements)/len(ci_analysis)*100:.1f}%")
        
        # Confidence interval width analysis
        print(f"\n2. CONFIDENCE INTERVAL ANALYSIS:")
        print(f"   • Average Waymo CI width: {ci_analysis['CI_Width'].mean():.4f}")
        print(f"   • Average Benchmark CI width: {ci_analysis['Benchmark_CI_Width'].mean():.4f}")
        print(f"   • CI width ratio (Waymo/Benchmark): {ci_analysis['CI_Width'].mean()/ci_analysis['Benchmark_CI_Width'].mean():.3f}")
        
        # Location-specific significance
        location_significance = significant_improvements.groupby('Location').size().sort_values(ascending=False)
        print(f"\n3. LOCATION-SPECIFIC SIGNIFICANCE:")
        for location, count in location_significance.items():
            total_location = ci_analysis[ci_analysis['Location'] == location].shape[0]
            print(f"   • {location}: {count}/{total_location} significant improvements ({count/total_location*100:.1f}%)")
        
        return ci_analysis, significant_improvements
    
    def create_advanced_visualizations(self):
        """Create advanced interactive visualizations"""
        print("\n" + "="*60)
        print("CREATING ADVANCED VISUALIZATIONS")
        print("="*60)
        
        # Create subplots
        fig = make_subplots(
            rows=4, cols=3,
            subplot_titles=[
                'Temporal Crash Trends with Seasonality',
                'Geographic Clustering Results',
                'Crash Severity Prediction Factors',
                'Anomaly Detection Results',
                'Network Analysis - Location Connections',
                'Benchmark Confidence Intervals',
                'Crash Type Co-occurrence Matrix',
                'Severity Score Distribution by Location',
                'Monthly Crash Patterns Heatmap',
                'S2 Cell Level Analysis',
                'Safety Performance Evolution',
                'Risk Score by Location and Time'
            ],
            specs=[[{"secondary_y": True}, {"type": "scatter"}, {"type": "bar"}],
                   [{"type": "scatter"}, {"type": "scatter"}, {"type": "scatter"}],
                   [{"type": "heatmap"}, {"type": "box"}, {"type": "heatmap"}],
                   [{"type": "bar"}, {"type": "scatter"}, {"type": "scatter"}]]
        )
        
        # 1. Temporal trends with seasonality
        monthly_data, _ = self.analyze_temporal_patterns_advanced()
        fig.add_trace(
            go.Scatter(x=monthly_data['Date'], y=monthly_data['SGO Report ID'], 
                      mode='lines+markers', name='Monthly Crashes'),
            row=1, col=1
        )
        
        # 2. Geographic clustering
        geo_data, _ = self.analyze_geographic_clustering()
        fig.add_trace(
            go.Scatter(x=geo_data['Crash Rate'], y=geo_data['Safety Ratio'],
                      mode='markers', marker=dict(color=geo_data['Cluster'], 
                                                colorscale='Viridis'),
                      text=geo_data['Location'], name='Geographic Clusters'),
            row=1, col=2
        )
        
        # 3. Severity prediction factors
        correlations, _ = self.analyze_crash_severity_prediction()
        top_factors = correlations[:10]
        fig.add_trace(
            go.Bar(x=[factor[0] for factor in top_factors], 
                   y=[factor[1] for factor in top_factors],
                   name='Severity Factors'),
            row=1, col=3
        )
        
        # 4. Anomaly detection
        anomalies, _ = self.analyze_anomaly_detection()
        if len(anomalies) > 0:
            anomaly_counts = anomalies['Location'].value_counts()
            fig.add_trace(
                go.Scatter(x=anomaly_counts.index, y=anomaly_counts.values,
                          mode='markers', marker=dict(size=anomaly_counts.values*2,
                                                    color='red'),
                          name='Anomalies'),
                row=2, col=1
            )
        
        # 5. Network analysis
        G, degree_centrality, _ = self.analyze_network_analysis()
        locations = [node for node in G.nodes() if node in self.df_crashes['Location'].unique()]
        centrality_values = [degree_centrality[loc] for loc in locations]
        
        fig.add_trace(
            go.Scatter(x=locations, y=centrality_values,
                      mode='markers', marker=dict(size=centrality_values*100,
                                                color=centrality_values,
                                                colorscale='Plasma'),
                      name='Network Centrality'),
            row=2, col=2
        )
        
        # 6. Confidence intervals
        ci_analysis, _ = self.analyze_benchmark_confidence_intervals()
        fig.add_trace(
            go.Scatter(x=ci_analysis['Waymo IPMM'], y=ci_analysis['Benchmark IPMM'],
                      mode='markers', error_x=dict(type='data', array=ci_analysis['CI_Width']/2),
                      error_y=dict(type='data', array=ci_analysis['Benchmark_CI_Width']/2),
                      name='CI Analysis'),
            row=2, col=3
        )
        
        # 7. Crash type co-occurrence
        location_crash_matrix = pd.crosstab(self.df_crashes['Location'], self.df_crashes['Crash Type'])
        fig.add_trace(
            go.Heatmap(z=location_crash_matrix.values,
                      x=location_crash_matrix.columns,
                      y=location_crash_matrix.index,
                      colorscale='Blues'),
            row=3, col=1
        )
        
        # 8. Severity distribution
        severity_by_location = []
        for location in self.df_crashes['Location'].unique():
            location_data = self.df_crashes[self.df_crashes['Location'] == location]
            severity_by_location.append(location_data['Severity Score'].values)
        
        fig.add_trace(
            go.Box(y=severity_by_location, name='Severity Distribution'),
            row=3, col=2
        )
        
        # 9. Monthly patterns heatmap
        monthly_patterns = self.df_crashes.groupby(['Location', 'Month']).size().unstack(fill_value=0)
        fig.add_trace(
            go.Heatmap(z=monthly_patterns.values,
                      x=monthly_patterns.columns,
                      y=monthly_patterns.index,
                      colorscale='Reds'),
            row=3, col=3
        )
        
        # 10. S2 cell analysis
        s2_analysis = self.df_dynamic.groupby('S2_Level').agg({
            'Benchmark Crash Count': 'sum',
            'Waymo RO Miles': 'sum'
        })
        fig.add_trace(
            go.Bar(x=s2_analysis.index, y=s2_analysis['Benchmark Crash Count'],
                   name='S2 Cell Analysis'),
            row=4, col=1
        )
        
        # 11. Safety performance evolution
        yearly_performance = self.df_crashes.groupby('Year').agg({
            'Severity Score': 'mean',
            'Is Any-Injury-Reported': 'mean'
        })
        fig.add_trace(
            go.Scatter(x=yearly_performance.index, y=yearly_performance['Severity Score'],
                      mode='lines+markers', name='Safety Evolution'),
            row=4, col=2
        )
        
        # 12. Risk score by location and time
        risk_data = self.df_crashes.groupby(['Location', 'Quarter']).agg({
            'Severity Score': 'mean',
            'SGO Report ID': 'count'
        }).reset_index()
        
        # Create numeric color mapping for locations
        location_colors = {loc: i for i, loc in enumerate(risk_data['Location'].unique())}
        risk_data['Color_Index'] = risk_data['Location'].map(location_colors)
        
        fig.add_trace(
            go.Scatter(x=risk_data['Quarter'], y=risk_data['Severity Score'],
                      mode='markers', marker=dict(size=risk_data['SGO Report ID']*2,
                                                color=risk_data['Color_Index'],
                                                colorscale='viridis'),
                      name='Risk Score'),
            row=4, col=3
        )
        
        # Update layout
        fig.update_layout(
            height=1600,
            title_text="Advanced Waymo Safety Data Analysis Dashboard",
            showlegend=False
        )
        
        # Save as HTML for interactivity
        fig.write_html("advanced_waymo_dashboard.html")
        print("Advanced interactive dashboard saved as 'advanced_waymo_dashboard.html'")
        
        return fig
    
    def generate_unique_insights(self):
        """Generate unique insights not found in standard analysis"""
        print("\n" + "="*60)
        print("UNIQUE INSIGHTS AND NOVEL FINDINGS")
        print("="*60)
        
        # 1. Crash prediction model accuracy
        print("\n1. PREDICTIVE MODELING INSIGHTS:")
        
        # Create a simple prediction model
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.model_selection import train_test_split
        
        features = ['DayOfWeek', 'Month', 'Quarter', 'Is Intersection', 'Is Parking']
        X = pd.get_dummies(self.df_crashes[features], drop_first=True)
        y = self.df_crashes['Severity Score']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
        rf_model.fit(X_train, y_train)
        
        predictions = rf_model.predict(X_test)
        mse = np.mean((predictions - y_test) ** 2)
        r2 = rf_model.score(X_test, y_test)
        
        print(f"   • Crash severity prediction R²: {r2:.3f}")
        print(f"   • Prediction error (MSE): {mse:.3f}")
        print(f"   • Model can predict crash severity with {r2*100:.1f}% accuracy")
        
        # 2. Hidden temporal patterns
        print("\n2. HIDDEN TEMPORAL PATTERNS:")
        
        # Analyze crash clustering in time
        self.df_crashes['Time_Diff'] = self.df_crashes['Incident Date'].diff().dt.days
        crash_clusters = self.df_crashes[self.df_crashes['Time_Diff'] <= 1]
        
        print(f"   • Temporal crash clusters (within 1 day): {len(crash_clusters)} crashes")
        print(f"   • Clustering rate: {len(crash_clusters)/len(self.df_crashes)*100:.1f}%")
        
        # 3. Geographic risk hotspots
        print("\n3. GEOGRAPHIC RISK HOTSPOTS:")
        
        # Analyze S2 cell risk patterns
        s2_risk = self.df_dynamic.groupby('S2 Cell').agg({
            'Benchmark Crash Count': 'sum',
            'Waymo RO Miles': 'sum'
        })
        s2_risk['Risk_Score'] = s2_risk['Benchmark Crash Count'] / (s2_risk['Waymo RO Miles'] / 1000000)
        
        high_risk_cells = s2_risk[s2_risk['Risk_Score'] > s2_risk['Risk_Score'].quantile(0.9)]
        print(f"   • High-risk S2 cells identified: {len(high_risk_cells)}")
        print(f"   • Top risk cell score: {high_risk_cells['Risk_Score'].max():.2f} crashes/million miles")
        
        # 4. Crash type evolution
        print("\n4. CRASH TYPE EVOLUTION:")
        
        yearly_crash_types = self.df_crashes.groupby(['Year', 'Crash Type']).size().unstack(fill_value=0)
        crash_type_trends = yearly_crash_types.pct_change().mean()
        
        print(f"   • Most increasing crash type: {crash_type_trends.idxmax()} ({crash_type_trends.max():.1%} annual growth)")
        print(f"   • Most decreasing crash type: {crash_type_trends.idxmin()} ({crash_type_trends.min():.1%} annual decline)")
        
        # 5. Safety performance correlation with operations
        print("\n5. OPERATIONAL CORRELATIONS:")
        
        # Correlate miles driven with safety performance
        location_miles = self.df_miles.set_index('Ops Depot')['Waymo RO Miles (Millions)']
        location_crashes = self.df_crashes['Location'].value_counts()
        
        correlation_data = []
        for location in location_miles.index:
            if location in location_crashes.index:
                miles = location_miles[location]
                crashes = location_crashes[location]
                crash_rate = crashes / miles
                correlation_data.append({'Location': location, 'Miles': miles, 'Crash_Rate': crash_rate})
        
        correlation_df = pd.DataFrame(correlation_data)
        miles_crash_correlation = correlation_df['Miles'].corr(correlation_df['Crash_Rate'])
        
        print(f"   • Miles driven vs crash rate correlation: {miles_crash_correlation:.3f}")
        if miles_crash_correlation < 0:
            print(f"   • Insight: Higher miles driven correlates with LOWER crash rates (safety improves with scale)")
        else:
            print(f"   • Insight: Higher miles driven correlates with HIGHER crash rates (safety degrades with scale)")
        
        return {
            'prediction_accuracy': r2,
            'temporal_clusters': len(crash_clusters),
            'high_risk_cells': len(high_risk_cells),
            'crash_type_trends': crash_type_trends,
            'miles_correlation': miles_crash_correlation
        }
    
    def run_advanced_analysis(self):
        """Run the complete advanced analysis pipeline"""
        print("ADVANCED WAYMO AUTONOMOUS VEHICLE SAFETY DATA ANALYSIS")
        print("=" * 60)
        print("Novel Analysis Techniques and Unique Insights")
        print(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Load and preprocess data
        self.load_data()
        
        # Run advanced analyses
        monthly_data, seasonal_patterns = self.analyze_temporal_patterns_advanced()
        geo_data, cluster_summary = self.analyze_geographic_clustering()
        correlations, location_severity = self.analyze_crash_severity_prediction()
        anomalies, normal_crashes = self.analyze_anomaly_detection()
        G, degree_centrality, betweenness_centrality = self.analyze_network_analysis()
        ci_analysis, significant_improvements = self.analyze_benchmark_confidence_intervals()
        
        # Create advanced visualizations
        fig = self.create_advanced_visualizations()
        
        # Generate unique insights
        unique_insights = self.generate_unique_insights()
        
        print("\n" + "="*60)
        print("ADVANCED ANALYSIS COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("Key Deliverables:")
        print("• Advanced interactive dashboard: 'advanced_waymo_dashboard.html'")
        print("• Novel insights and predictive models generated")
        print("• Unique analysis techniques applied to autonomous vehicle data")
        print("• Comprehensive statistical and machine learning analysis completed")

if __name__ == "__main__":
    analyzer = AdvancedWaymoAnalyzer()
    analyzer.run_advanced_analysis()
