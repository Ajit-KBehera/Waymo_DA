#!/usr/bin/env python3
"""
Unique Insights Analysis for Waymo Data
Focus on novel findings and advanced analytical techniques
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import networkx as nx
warnings.filterwarnings('ignore')

class UniqueInsightsAnalyzer:
    def __init__(self):
        self.df_miles = None
        self.df_crashes = None
        self.df_collisions = None
        self.df_dynamic = None
        
    def load_data(self):
        """Load and preprocess data"""
        print("Loading data for unique insights analysis...")
        
        self.df_miles = pd.read_csv('CSV1 - RO Miles per Location 202009-202506-2022benchmark.csv')
        self.df_crashes = pd.read_csv('CSV2 - Crashes with SGO ID and Group Membership 202009-202506-2022benchmark.csv')
        self.df_collisions = pd.read_csv('CSV3 - Collision Counts and Comparison to Benchmarks 202009-202506-2022benchmark.csv')
        self.df_dynamic = pd.read_csv('CSV4 - Miles and Benchmark Crashes for Dynamic Benchmark 202009-202506-2022benchmark.csv')
        
        # Advanced preprocessing
        self._preprocess_data()
        print("Data preprocessing completed!\n")
        
    def _preprocess_data(self):
        """Advanced data preprocessing"""
        # Parse dates and create temporal features
        self.df_crashes['Incident Date'] = pd.to_datetime(self.df_crashes['Incident Date'])
        self.df_crashes['Year'] = self.df_crashes['Incident Date'].dt.year
        self.df_crashes['Month'] = self.df_crashes['Incident Date'].dt.month
        self.df_crashes['DayOfWeek'] = self.df_crashes['Incident Date'].dt.dayofweek
        self.df_crashes['Quarter'] = self.df_crashes['Incident Date'].dt.quarter
        
        # Create severity score
        self.df_crashes['Severity Score'] = (
            self.df_crashes['Is Any-Injury-Reported'].astype(int) * 3 +
            self.df_crashes['Is Airbag Deployment'].astype(int) * 4 +
            self.df_crashes['Is Suspected Serious Injury+'].astype(int) * 5 +
            self.df_crashes['Is Police-Reported'].astype(int) * 2 +
            self.df_crashes['Is NHTSA Reportable In-Transport'].astype(int) * 1
        )
        
        # Extract location features
        self.df_crashes['Is Intersection'] = self.df_crashes['Location Address / Description'].str.contains('at|near|intersection', case=False, na=False)
        self.df_crashes['Is Parking'] = self.df_crashes['Location Address / Description'].str.contains('parking', case=False, na=False)
        
        # Process S2 cells
        self.df_dynamic['S2_Level'] = self.df_dynamic['S2 Cell'].apply(lambda x: len(str(x)))
    
    def analyze_temporal_anomalies(self):
        """Analyze temporal anomalies and unusual patterns"""
        print("="*60)
        print("TEMPORAL ANOMALY ANALYSIS")
        print("="*60)
        
        # Monthly crash analysis with anomaly detection
        monthly_crashes = self.df_crashes.groupby(['Year', 'Month']).size().reset_index(name='Crash_Count')
        monthly_crashes['Date'] = pd.to_datetime(monthly_crashes[['Year', 'Month']].assign(day=1))
        
        # Detect temporal anomalies
        crash_counts = monthly_crashes['Crash_Count'].values
        mean_crashes = np.mean(crash_counts)
        std_crashes = np.std(crash_counts)
        
        # Identify months with unusual crash patterns
        anomaly_threshold = mean_crashes + 2 * std_crashes
        anomaly_months = monthly_crashes[monthly_crashes['Crash_Count'] > anomaly_threshold]
        
        print(f"\n1. TEMPORAL ANOMALY DETECTION:")
        print(f"   • Average monthly crashes: {mean_crashes:.1f}")
        print(f"   • Standard deviation: {std_crashes:.1f}")
        print(f"   • Anomaly threshold: {anomaly_threshold:.1f}")
        print(f"   • Anomalous months identified: {len(anomaly_months)}")
        
        if len(anomaly_months) > 0:
            print(f"   • Anomalous months:")
            for _, row in anomaly_months.iterrows():
                print(f"     - {int(row['Year'])}-{int(row['Month']):02d}: {row['Crash_Count']} crashes")
        
        # Day-of-week anomaly analysis
        dow_analysis = self.df_crashes.groupby('DayOfWeek').agg({
            'SGO Report ID': 'count',
            'Severity Score': 'mean'
        })
        dow_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        # Find unusual day-of-week patterns
        avg_daily_crashes = dow_analysis['SGO Report ID'].mean()
        dow_anomalies = dow_analysis[dow_analysis['SGO Report ID'] > avg_daily_crashes * 1.5]
        
        print(f"\n2. DAY-OF-WEEK ANOMALIES:")
        print(f"   • Average daily crashes: {avg_daily_crashes:.1f}")
        print(f"   • Unusual days (50% above average):")
        for dow_idx in dow_anomalies.index:
            count = dow_anomalies.loc[dow_idx, 'SGO Report ID']
            severity = dow_anomalies.loc[dow_idx, 'Severity Score']
            print(f"     - {dow_names[dow_idx]}: {count} crashes (severity: {severity:.2f})")
        
        return monthly_crashes, anomaly_months
    
    def analyze_geographic_hotspots(self):
        """Identify geographic hotspots using S2 cell analysis"""
        print("\n" + "="*60)
        print("GEOGRAPHIC HOTSPOT ANALYSIS")
        print("="*60)
        
        # Analyze S2 cell risk patterns
        s2_analysis = self.df_dynamic.groupby(['Location', 'S2 Cell']).agg({
            'Benchmark Crash Count': 'sum',
            'Waymo RO Miles': 'sum',
            'HPMS Yearly Vehicle Miles Traveled': 'first'
        }).reset_index()
        
        # Calculate risk metrics
        s2_analysis['Waymo_Risk'] = s2_analysis['Benchmark Crash Count'] / (s2_analysis['Waymo RO Miles'] / 1000000)
        s2_analysis['Human_Risk'] = s2_analysis['Benchmark Crash Count'] / (s2_analysis['HPMS Yearly Vehicle Miles Traveled'] / 1000000)
        s2_analysis['Safety_Advantage'] = s2_analysis['Human_Risk'] / s2_analysis['Waymo_Risk']
        
        # Remove infinite values
        s2_analysis = s2_analysis.replace([np.inf, -np.inf], np.nan).dropna()
        
        # Identify high-risk hotspots
        risk_90th_percentile = s2_analysis['Waymo_Risk'].quantile(0.9)
        hotspots = s2_analysis[s2_analysis['Waymo_Risk'] > risk_90th_percentile]
        
        print(f"\n1. HIGH-RISK HOTSPOTS (Top 10%):")
        print(f"   • Total S2 cells analyzed: {len(s2_analysis)}")
        print(f"   • High-risk hotspots identified: {len(hotspots)}")
        print(f"   • Risk threshold (90th percentile): {risk_90th_percentile:.2f} crashes/million miles")
        
        # Location-specific hotspot analysis
        location_hotspots = hotspots.groupby('Location').size().sort_values(ascending=False)
        print(f"\n2. HOTSPOTS BY LOCATION:")
        for location, count in location_hotspots.items():
            total_cells = len(s2_analysis[s2_analysis['Location'] == location])
            hotspot_percentage = (count / total_cells) * 100
            print(f"   • {location}: {count}/{total_cells} cells ({hotspot_percentage:.1f}% are hotspots)")
        
        # Safety advantage analysis
        safety_advantage_analysis = s2_analysis.groupby('Location').agg({
            'Safety_Advantage': ['mean', 'std', 'count']
        }).round(2)
        
        print(f"\n3. SAFETY ADVANTAGE BY LOCATION:")
        for location in safety_advantage_analysis.index:
            mean_advantage = safety_advantage_analysis.loc[location, ('Safety_Advantage', 'mean')]
            std_advantage = safety_advantage_analysis.loc[location, ('Safety_Advantage', 'std')]
            count = safety_advantage_analysis.loc[location, ('Safety_Advantage', 'count')]
            print(f"   • {location}: {mean_advantage:.2f}x advantage (±{std_advantage:.2f}, {count} cells)")
        
        return s2_analysis, hotspots
    
    def analyze_crash_severity_prediction(self):
        """Build predictive model for crash severity"""
        print("\n" + "="*60)
        print("CRASH SEVERITY PREDICTION MODEL")
        print("="*60)
        
        # Prepare features for prediction
        features = ['Location', 'Crash Type', 'DayOfWeek', 'Month', 'Quarter', 
                   'Is Intersection', 'Is Parking']
        
        # Create dummy variables
        X = pd.get_dummies(self.df_crashes[features], drop_first=True)
        y = self.df_crashes['Severity Score']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Train Random Forest model
        rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
        rf_model.fit(X_train, y_train)
        
        # Make predictions
        y_pred = rf_model.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        
        print(f"\n1. MODEL PERFORMANCE:")
        print(f"   • R² Score: {r2:.3f}")
        print(f"   • Prediction accuracy: {r2*100:.1f}%")
        print(f"   • Features used: {X.shape[1]}")
        
        # Feature importance analysis
        feature_importance = pd.DataFrame({
            'Feature': X.columns,
            'Importance': rf_model.feature_importances_
        }).sort_values('Importance', ascending=False)
        
        print(f"\n2. TOP PREDICTIVE FACTORS:")
        for i, (_, row) in enumerate(feature_importance.head(10).iterrows()):
            print(f"   {i+1}. {row['Feature']}: {row['Importance']:.3f}")
        
        # Severity prediction by location
        location_predictions = []
        for location in self.df_crashes['Location'].unique():
            location_data = self.df_crashes[self.df_crashes['Location'] == location]
            if len(location_data) > 10:  # Only for locations with sufficient data
                X_loc = pd.get_dummies(location_data[features], drop_first=True)
                # Align columns with training data
                X_loc = X_loc.reindex(columns=X.columns, fill_value=0)
                y_loc_pred = rf_model.predict(X_loc)
                avg_predicted_severity = np.mean(y_loc_pred)
                actual_severity = location_data['Severity Score'].mean()
                
                location_predictions.append({
                    'Location': location,
                    'Predicted_Severity': avg_predicted_severity,
                    'Actual_Severity': actual_severity,
                    'Prediction_Error': abs(avg_predicted_severity - actual_severity)
                })
        
        location_pred_df = pd.DataFrame(location_predictions)
        print(f"\n3. LOCATION-SPECIFIC PREDICTIONS:")
        for _, row in location_pred_df.iterrows():
            print(f"   • {row['Location']}: Predicted {row['Predicted_Severity']:.2f}, Actual {row['Actual_Severity']:.2f} (Error: {row['Prediction_Error']:.2f})")
        
        return rf_model, feature_importance, location_pred_df
    
    def analyze_anomaly_detection(self):
        """Detect anomalous crash patterns"""
        print("\n" + "="*60)
        print("ANOMALY DETECTION ANALYSIS")
        print("="*60)
        
        # Prepare data for anomaly detection
        anomaly_features = ['Severity Score', 'DayOfWeek', 'Month', 'Quarter', 
                           'Is Any-Injury-Reported', 'Is Airbag Deployment', 'Is Police-Reported']
        
        # Add location encoding
        location_encoded = pd.get_dummies(self.df_crashes['Location'], prefix='Location')
        anomaly_data = pd.concat([self.df_crashes[anomaly_features], location_encoded], axis=1)
        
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
            
            # Location distribution of anomalies
            anomaly_locations = anomalies['Location'].value_counts()
            print(f"   • Anomaly distribution by location:")
            for location, count in anomaly_locations.items():
                percentage = (count / len(anomalies)) * 100
                print(f"     - {location}: {count} ({percentage:.1f}%)")
            
            # Severity comparison
            normal_severity = normal_crashes['Severity Score'].mean()
            anomaly_severity = anomalies['Severity Score'].mean()
            print(f"   • Average severity - Normal: {normal_severity:.2f}, Anomalous: {anomaly_severity:.2f}")
            print(f"   • Severity difference: {anomaly_severity - normal_severity:.2f}")
            
            # Crash type analysis
            anomaly_types = anomalies['Crash Type'].value_counts()
            print(f"   • Most common anomalous crash types:")
            for crash_type, count in anomaly_types.head(5).items():
                percentage = (count / len(anomalies)) * 100
                print(f"     - {crash_type}: {count} ({percentage:.1f}%)")
            
            # Temporal patterns of anomalies
            anomaly_monthly = anomalies.groupby(['Year', 'Month']).size().reset_index(name='Anomaly_Count')
            if len(anomaly_monthly) > 0:
                peak_anomaly_month = anomaly_monthly.loc[anomaly_monthly['Anomaly_Count'].idxmax()]
                print(f"   • Peak anomaly month: {int(peak_anomaly_month['Year'])}-{int(peak_anomaly_month['Month']):02d} ({peak_anomaly_month['Anomaly_Count']} anomalies)")
        
        return anomalies, normal_crashes
    
    def analyze_network_relationships(self):
        """Analyze network relationships between crash patterns"""
        print("\n" + "="*60)
        print("NETWORK RELATIONSHIP ANALYSIS")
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
        print(f"   • Average clustering coefficient: {nx.average_clustering(G):.3f}")
        
        # Centrality analysis
        degree_centrality = nx.degree_centrality(G)
        betweenness_centrality = nx.betweenness_centrality(G)
        
        print(f"\n2. CENTRALITY ANALYSIS:")
        
        # Most connected locations
        location_centrality = {k: v for k, v in degree_centrality.items() if k in locations}
        top_locations = sorted(location_centrality.items(), key=lambda x: x[1], reverse=True)[:3]
        print(f"   • Most connected locations:")
        for location, centrality in top_locations:
            print(f"     - {location}: {centrality:.3f}")
        
        # Most central crash types
        crash_centrality = {k: v for k, v in degree_centrality.items() if k in crash_types}
        top_crash_types = sorted(crash_centrality.items(), key=lambda x: x[1], reverse=True)[:3]
        print(f"   • Most central crash types:")
        for crash_type, centrality in top_crash_types:
            print(f"     - {crash_type}: {centrality:.3f}")
        
        # Betweenness centrality (bridge nodes)
        top_betweenness = sorted(betweenness_centrality.items(), key=lambda x: x[1], reverse=True)[:5]
        print(f"   • Most important bridge nodes:")
        for node, centrality in top_betweenness:
            print(f"     - {node}: {centrality:.3f}")
        
        return G, degree_centrality, betweenness_centrality
    
    def analyze_learning_curves(self):
        """Analyze learning curves and operational improvement over time"""
        print("\n" + "="*60)
        print("LEARNING CURVE ANALYSIS")
        print("="*60)
        
        # Analyze safety improvement over time
        yearly_analysis = self.df_crashes.groupby('Year').agg({
            'Severity Score': 'mean',
            'Is Any-Injury-Reported': 'mean',
            'Is Airbag Deployment': 'mean',
            'Is Police-Reported': 'mean',
            'SGO Report ID': 'count'
        }).round(3)
        
        print(f"\n1. YEARLY SAFETY TRENDS:")
        for year in yearly_analysis.index:
            row = yearly_analysis.loc[year]
            print(f"   • {year}: {row['SGO Report ID']} crashes, avg severity: {row['Severity Score']:.2f}")
            print(f"     - Injury rate: {row['Is Any-Injury-Reported']*100:.1f}%")
            print(f"     - Airbag deployment: {row['Is Airbag Deployment']*100:.1f}%")
            print(f"     - Police reported: {row['Is Police-Reported']*100:.1f}%")
        
        # Calculate improvement trends
        if len(yearly_analysis) > 1:
            severity_trend = np.polyfit(yearly_analysis.index, yearly_analysis['Severity Score'], 1)[0]
            injury_trend = np.polyfit(yearly_analysis.index, yearly_analysis['Is Any-Injury-Reported'], 1)[0]
            
            print(f"\n2. IMPROVEMENT TRENDS:")
            print(f"   • Severity trend: {severity_trend:.3f} per year ({'improving' if severity_trend < 0 else 'worsening'})")
            print(f"   • Injury rate trend: {injury_trend:.3f} per year ({'improving' if injury_trend < 0 else 'worsening'})")
        
        # Operational scaling analysis
        yearly_crashes = yearly_analysis['SGO Report ID']
        yearly_severity = yearly_analysis['Severity Score']
        
        # Calculate correlation between operational scale and safety
        if len(yearly_analysis) > 2:
            scale_safety_correlation = np.corrcoef(yearly_crashes, yearly_severity)[0, 1]
            print(f"\n3. SCALING IMPACT:")
            print(f"   • Scale-safety correlation: {scale_safety_correlation:.3f}")
            if scale_safety_correlation < 0:
                print(f"   • Insight: Safety improves with operational scale")
            elif scale_safety_correlation > 0:
                print(f"   • Insight: Safety degrades with operational scale")
            else:
                print(f"   • Insight: Safety is independent of operational scale")
        
        return yearly_analysis
    
    def generate_unique_insights_summary(self):
        """Generate comprehensive summary of unique insights"""
        print("\n" + "="*60)
        print("UNIQUE INSIGHTS SUMMARY")
        print("="*60)
        
        # Run all analyses
        monthly_crashes, anomaly_months = self.analyze_temporal_anomalies()
        s2_analysis, hotspots = self.analyze_geographic_hotspots()
        rf_model, feature_importance, location_pred_df = self.analyze_crash_severity_prediction()
        anomalies, normal_crashes = self.analyze_anomaly_detection()
        G, degree_centrality, betweenness_centrality = self.analyze_network_relationships()
        yearly_analysis = self.analyze_learning_curves()
        
        print(f"\n" + "="*60)
        print("COMPREHENSIVE UNIQUE INSIGHTS")
        print("="*60)
        
        print(f"\n1. PREDICTIVE CAPABILITIES:")
        # Get R2 from the prediction model analysis
        features = ['Location', 'Crash Type', 'DayOfWeek', 'Month', 'Quarter', 'Is Intersection', 'Is Parking']
        X = pd.get_dummies(self.df_crashes[features], drop_first=True)
        y = self.df_crashes['Severity Score']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        rf_model_summary = RandomForestRegressor(n_estimators=100, random_state=42)
        rf_model_summary.fit(X_train, y_train)
        y_pred = rf_model_summary.predict(X_test)
        r2_summary = r2_score(y_test, y_pred)
        
        print(f"   • Crash severity prediction accuracy: {r2_summary*100:.1f}%")
        print(f"   • Top predictive factor: {feature_importance.iloc[0]['Feature']}")
        print(f"   • Model can predict crash severity with {r2_summary*100:.1f}% accuracy")
        
        print(f"\n2. ANOMALY DETECTION:")
        print(f"   • {len(anomalies)} anomalous crashes identified ({len(anomalies)/len(self.df_crashes)*100:.1f}%)")
        print(f"   • Anomalous crashes are {anomalies['Severity Score'].mean() - normal_crashes['Severity Score'].mean():.2f} points more severe on average")
        
        print(f"\n3. GEOGRAPHIC INSIGHTS:")
        print(f"   • {len(hotspots)} high-risk S2 cells identified")
        print(f"   • Average safety advantage: {s2_analysis['Safety_Advantage'].mean():.2f}x over human drivers")
        
        print(f"\n4. NETWORK ANALYSIS:")
        print(f"   • {G.number_of_nodes()} nodes, {G.number_of_edges()} edges in crash network")
        print(f"   • Most central location: {max(degree_centrality, key=lambda x: degree_centrality[x] if x in self.df_crashes['Location'].unique() else 0)}")
        
        print(f"\n5. TEMPORAL PATTERNS:")
        print(f"   • {len(anomaly_months)} months with unusual crash patterns")
        print(f"   • Peak crash month: {monthly_crashes.loc[monthly_crashes['Crash_Count'].idxmax(), 'Date'].strftime('%Y-%m')}")
        
        print(f"\n6. OPERATIONAL INSIGHTS:")
        if len(yearly_analysis) > 1:
            severity_trend = np.polyfit(yearly_analysis.index, yearly_analysis['Severity Score'], 1)[0]
            print(f"   • Safety trend: {severity_trend:.3f} severity points per year")
            print(f"   • Operational maturity: {len(yearly_analysis)} years of data analyzed")
        
        return {
            'prediction_accuracy': r2_summary,
            'anomaly_count': len(anomalies),
            'hotspot_count': len(hotspots),
            'network_density': nx.density(G),
            'temporal_anomalies': len(anomaly_months),
            'safety_advantage': s2_analysis['Safety_Advantage'].mean()
        }
    
    def run_unique_analysis(self):
        """Run the complete unique insights analysis"""
        print("UNIQUE WAYMO AUTONOMOUS VEHICLE SAFETY INSIGHTS")
        print("=" * 60)
        print("Advanced Analysis Techniques and Novel Findings")
        print(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Load data
        self.load_data()
        
        # Generate unique insights
        insights = self.generate_unique_insights_summary()
        
        print(f"\n" + "="*60)
        print("ANALYSIS COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("Key Unique Insights Generated:")
        print(f"• Predictive model accuracy: {insights['prediction_accuracy']*100:.1f}%")
        print(f"• Anomalous patterns detected: {insights['anomaly_count']}")
        print(f"• Geographic hotspots identified: {insights['hotspot_count']}")
        print(f"• Network complexity: {insights['network_density']:.3f} density")
        print(f"• Temporal anomalies: {insights['temporal_anomalies']}")
        print(f"• Safety advantage: {insights['safety_advantage']:.2f}x over human drivers")

if __name__ == "__main__":
    analyzer = UniqueInsightsAnalyzer()
    analyzer.run_unique_analysis()
