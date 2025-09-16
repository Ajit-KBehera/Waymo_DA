#!/usr/bin/env python3
"""
Waymo Data Analysis Script
Comprehensive analysis of Waymo autonomous vehicle safety data
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class WaymoDataAnalyzer:
    def __init__(self):
        self.df_miles = None
        self.df_crashes = None
        self.df_collisions = None
        self.df_dynamic = None
        
    def load_data(self):
        """Load all CSV files"""
        print("Loading data files...")
        
        # Load CSV1 - RO Miles per Location
        self.df_miles = pd.read_csv('CSV1 - RO Miles per Location 202009-202506-2022benchmark.csv')
        print(f"Loaded CSV1: {len(self.df_miles)} rows")
        
        # Load CSV2 - Crashes with SGO ID and Group Membership
        self.df_crashes = pd.read_csv('CSV2 - Crashes with SGO ID and Group Membership 202009-202506-2022benchmark.csv')
        print(f"Loaded CSV2: {len(self.df_crashes)} rows")
        
        # Load CSV3 - Collision Counts and Comparison to Benchmarks
        self.df_collisions = pd.read_csv('CSV3 - Collision Counts and Comparison to Benchmarks 202009-202506-2022benchmark.csv')
        print(f"Loaded CSV3: {len(self.df_collisions)} rows")
        
        # Load CSV4 - Miles and Benchmark Crashes for Dynamic Benchmark
        self.df_dynamic = pd.read_csv('CSV4 - Miles and Benchmark Crashes for Dynamic Benchmark 202009-202506-2022benchmark.csv')
        print(f"Loaded CSV4: {len(self.df_dynamic)} rows")
        
        print("Data loading completed!\n")
        
    def basic_data_overview(self):
        """Provide basic overview of all datasets"""
        print("="*60)
        print("BASIC DATA OVERVIEW")
        print("="*60)
        
        # CSV1 Overview
        print("\n1. RO MILES PER LOCATION (CSV1):")
        print("-" * 40)
        print(self.df_miles.to_string(index=False))
        print(f"\nTotal RO Miles: {self.df_miles['Waymo RO Miles (Millions)'].sum():.3f} million miles")
        
        # CSV2 Overview
        print("\n2. CRASHES WITH SGO ID (CSV2):")
        print("-" * 40)
        print(f"Total crashes: {len(self.df_crashes)}")
        print(f"Date range: {self.df_crashes['Year Month'].min()} to {self.df_crashes['Year Month'].max()}")
        print(f"Locations: {', '.join(self.df_crashes['Location'].unique())}")
        print(f"Crash types: {', '.join(self.df_crashes['Crash Type'].unique())}")
        
        # CSV3 Overview
        print("\n3. COLLISION COUNTS AND BENCHMARKS (CSV3):")
        print("-" * 40)
        print(f"Total records: {len(self.df_collisions)}")
        print(f"Outcomes analyzed: {', '.join(self.df_collisions['Outcome'].unique())}")
        print(f"Locations: {', '.join(self.df_collisions['Location'].unique())}")
        
        # CSV4 Overview
        print("\n4. DYNAMIC BENCHMARK DATA (CSV4):")
        print("-" * 40)
        print(f"Total records: {len(self.df_dynamic)}")
        print(f"Outcomes: {', '.join(self.df_dynamic['Outcome'].unique())}")
        print(f"Locations: {', '.join(self.df_dynamic['Location'].unique())}")
        
    def analyze_crash_patterns(self):
        """Analyze crash patterns and trends"""
        print("\n" + "="*60)
        print("CRASH PATTERN ANALYSIS")
        print("="*60)
        
        # Crash distribution by location
        print("\n1. CRASH DISTRIBUTION BY LOCATION:")
        print("-" * 40)
        location_crashes = self.df_crashes['Location'].value_counts()
        print(location_crashes)
        
        # Crash distribution by type
        print("\n2. CRASH DISTRIBUTION BY TYPE:")
        print("-" * 40)
        crash_types = self.df_crashes['Crash Type'].value_counts()
        print(crash_types)
        
        # Monthly crash trends
        print("\n3. MONTHLY CRASH TRENDS:")
        print("-" * 40)
        monthly_crashes = self.df_crashes['Year Month'].value_counts().sort_index()
        print(monthly_crashes)
        
        # Safety metrics analysis
        print("\n4. SAFETY METRICS ANALYSIS:")
        print("-" * 40)
        safety_metrics = {
            'NHTSA Reportable': self.df_crashes['Is NHTSA Reportable In-Transport'].sum(),
            'Police Reported': self.df_crashes['Is Police-Reported'].sum(),
            'Any Injury Reported': self.df_crashes['Is Any-Injury-Reported'].sum(),
            'Airbag Deployment': self.df_crashes['Is Airbag Deployment'].sum(),
            'Suspected Serious Injury+': self.df_crashes['Is Suspected Serious Injury+'].sum()
        }
        
        for metric, count in safety_metrics.items():
            percentage = (count / len(self.df_crashes)) * 100
            print(f"{metric}: {count} ({percentage:.1f}%)")
            
    def analyze_benchmark_comparisons(self):
        """Analyze benchmark comparisons and safety performance"""
        print("\n" + "="*60)
        print("BENCHMARK COMPARISON ANALYSIS")
        print("="*60)
        
        # Overall safety performance
        print("\n1. OVERALL SAFETY PERFORMANCE:")
        print("-" * 40)
        
        # Filter for "All Locations" data to get overall performance
        all_locations = self.df_collisions[self.df_collisions['Location'] == 'All Locations (mileage blended)']
        
        if not all_locations.empty:
            key_metrics = ['Airbag Deployment', 'Any Injury', 'Police Reported', 'Fatal']
            for metric in key_metrics:
                metric_data = all_locations[all_locations['Outcome'].str.contains(metric, case=False, na=False)]
                if not metric_data.empty:
                    row = metric_data.iloc[0]
                    waymo_count = row['Waymo Count']
                    benchmark_count = row['Predicted Benchmark Count']
                    reduction = row['Waymo Percent Reduction'] * 100
                    print(f"{metric}:")
                    print(f"  Waymo Count: {waymo_count}")
                    print(f"  Benchmark Count: {benchmark_count:.1f}")
                    print(f"  Reduction: {reduction:.1f}%")
                    print()
        
        # Location-specific performance
        print("\n2. LOCATION-SPECIFIC PERFORMANCE:")
        print("-" * 40)
        
        locations = ['AUSTIN', 'PHOENIX', 'SAN_FRANCISCO', 'LOS_ANGELES']
        for location in locations:
            location_data = self.df_collisions[self.df_collisions['Location'] == location]
            if not location_data.empty:
                # Get airbag deployment data as a key safety metric
                airbag_data = location_data[location_data['Outcome'] == 'Airbag Deployment']
                if not airbag_data.empty:
                    row = airbag_data.iloc[0]
                    waymo_count = row['Waymo Count']
                    benchmark_count = row['Predicted Benchmark Count']
                    reduction = row['Waymo Percent Reduction'] * 100
                    print(f"{location}:")
                    print(f"  Airbag Deployments - Waymo: {waymo_count}, Benchmark: {benchmark_count:.1f}")
                    print(f"  Reduction: {reduction:.1f}%")
                    print()
                    
    def analyze_miles_and_safety_rates(self):
        """Analyze miles driven and safety rates"""
        print("\n" + "="*60)
        print("MILES AND SAFETY RATES ANALYSIS")
        print("="*60)
        
        # Calculate crash rates per million miles
        print("\n1. CRASH RATES PER MILLION MILES:")
        print("-" * 40)
        
        # Merge miles data with crash data
        location_crashes = self.df_crashes['Location'].value_counts()
        
        for location in self.df_miles['Ops Depot']:
            miles = self.df_miles[self.df_miles['Ops Depot'] == location]['Waymo RO Miles (Millions)'].iloc[0]
            crashes = location_crashes.get(location, 0)
            crash_rate = crashes / miles if miles > 0 else 0
            print(f"{location}: {crashes} crashes / {miles:.3f}M miles = {crash_rate:.2f} crashes/million miles")
            
        # Analyze dynamic benchmark data
        print("\n2. DYNAMIC BENCHMARK ANALYSIS:")
        print("-" * 40)
        
        # Group by location and outcome
        dynamic_summary = self.df_dynamic.groupby(['Location', 'Outcome']).agg({
            'Benchmark Crash Count': 'sum',
            'Waymo RO Miles': 'sum'
        }).reset_index()
        
        # Calculate rates for key outcomes
        key_outcomes = ['airbag', 'observed_any_injury', 'police_reported']
        for outcome in key_outcomes:
            outcome_data = dynamic_summary[dynamic_summary['Outcome'] == outcome]
            if not outcome_data.empty:
                print(f"\n{outcome.upper()} OUTCOMES:")
                for _, row in outcome_data.iterrows():
                    location = row['Location']
                    benchmark_count = row['Benchmark Crash Count']
                    miles = row['Waymo RO Miles']
                    rate = benchmark_count / (miles / 1000000) if miles > 0 else 0
                    print(f"  {location}: {benchmark_count:.1f} expected crashes per million miles")
                    
    def create_visualizations(self):
        """Create comprehensive visualizations"""
        print("\n" + "="*60)
        print("CREATING VISUALIZATIONS")
        print("="*60)
        
        # Set up the plotting area
        fig = plt.figure(figsize=(20, 24))
        
        # 1. Miles driven by location
        plt.subplot(4, 3, 1)
        plt.bar(self.df_miles['Ops Depot'], self.df_miles['Waymo RO Miles (Millions)'])
        plt.title('Waymo RO Miles by Location')
        plt.ylabel('Miles (Millions)')
        plt.xticks(rotation=45)
        
        # 2. Crash distribution by location
        plt.subplot(4, 3, 2)
        location_crashes = self.df_crashes['Location'].value_counts()
        plt.bar(location_crashes.index, location_crashes.values)
        plt.title('Crash Distribution by Location')
        plt.ylabel('Number of Crashes')
        plt.xticks(rotation=45)
        
        # 3. Crash types distribution
        plt.subplot(4, 3, 3)
        crash_types = self.df_crashes['Crash Type'].value_counts()
        plt.pie(crash_types.values, labels=crash_types.index, autopct='%1.1f%%')
        plt.title('Crash Types Distribution')
        
        # 4. Monthly crash trends
        plt.subplot(4, 3, 4)
        monthly_crashes = self.df_crashes['Year Month'].value_counts().sort_index()
        plt.plot(monthly_crashes.index, monthly_crashes.values, marker='o')
        plt.title('Monthly Crash Trends')
        plt.ylabel('Number of Crashes')
        plt.xticks(rotation=45)
        
        # 5. Safety metrics comparison
        plt.subplot(4, 3, 5)
        safety_metrics = {
            'NHTSA Reportable': self.df_crashes['Is NHTSA Reportable In-Transport'].sum(),
            'Police Reported': self.df_crashes['Is Police-Reported'].sum(),
            'Any Injury': self.df_crashes['Is Any-Injury-Reported'].sum(),
            'Airbag Deployment': self.df_crashes['Is Airbag Deployment'].sum(),
            'Serious Injury+': self.df_crashes['Is Suspected Serious Injury+'].sum()
        }
        plt.bar(safety_metrics.keys(), safety_metrics.values())
        plt.title('Safety Metrics Summary')
        plt.ylabel('Count')
        plt.xticks(rotation=45)
        
        # 6. Crash rates per million miles
        plt.subplot(4, 3, 6)
        location_crashes = self.df_crashes['Location'].value_counts()
        crash_rates = []
        locations = []
        for location in self.df_miles['Ops Depot']:
            miles = self.df_miles[self.df_miles['Ops Depot'] == location]['Waymo RO Miles (Millions)'].iloc[0]
            crashes = location_crashes.get(location, 0)
            crash_rate = crashes / miles if miles > 0 else 0
            crash_rates.append(crash_rate)
            locations.append(location)
        
        plt.bar(locations, crash_rates)
        plt.title('Crash Rate per Million Miles by Location')
        plt.ylabel('Crashes per Million Miles')
        plt.xticks(rotation=45)
        
        # 7. Benchmark comparison for airbag deployments
        plt.subplot(4, 3, 7)
        airbag_data = self.df_collisions[self.df_collisions['Outcome'] == 'Airbag Deployment']
        if not airbag_data.empty:
            locations = airbag_data['Location'].unique()
            waymo_counts = []
            benchmark_counts = []
            for loc in locations:
                loc_data = airbag_data[airbag_data['Location'] == loc]
                if not loc_data.empty:
                    waymo_counts.append(loc_data['Waymo Count'].iloc[0])
                    benchmark_counts.append(loc_data['Predicted Benchmark Count'].iloc[0])
            
            x = np.arange(len(locations))
            width = 0.35
            plt.bar(x - width/2, waymo_counts, width, label='Waymo', alpha=0.8)
            plt.bar(x + width/2, benchmark_counts, width, label='Benchmark', alpha=0.8)
            plt.title('Airbag Deployments: Waymo vs Benchmark')
            plt.ylabel('Count')
            plt.xticks(x, locations, rotation=45)
            plt.legend()
        
        # 8. Safety performance by location (reduction percentages)
        plt.subplot(4, 3, 8)
        if not airbag_data.empty:
            locations = airbag_data['Location'].unique()
            reductions = []
            for loc in locations:
                loc_data = airbag_data[airbag_data['Location'] == loc]
                if not loc_data.empty:
                    reductions.append(loc_data['Waymo Percent Reduction'].iloc[0] * 100)
            
            colors = ['green' if r < 0 else 'red' for r in reductions]
            plt.bar(locations, reductions, color=colors, alpha=0.7)
            plt.title('Safety Performance: % Reduction vs Benchmark')
            plt.ylabel('Percent Reduction (%)')
            plt.xticks(rotation=45)
            plt.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        
        # 9. Dynamic benchmark outcomes
        plt.subplot(4, 3, 9)
        outcome_counts = self.df_dynamic['Outcome'].value_counts()
        plt.bar(outcome_counts.index, outcome_counts.values)
        plt.title('Dynamic Benchmark Outcomes Distribution')
        plt.ylabel('Count')
        plt.xticks(rotation=45)
        
        # 10. Miles vs Crashes scatter plot
        plt.subplot(4, 3, 10)
        miles_list = []
        crashes_list = []
        for location in self.df_miles['Ops Depot']:
            miles = self.df_miles[self.df_miles['Ops Depot'] == location]['Waymo RO Miles (Millions)'].iloc[0]
            crashes = location_crashes.get(location, 0)
            miles_list.append(miles)
            crashes_list.append(crashes)
        
        plt.scatter(miles_list, crashes_list, s=100, alpha=0.7)
        for i, location in enumerate(self.df_miles['Ops Depot']):
            plt.annotate(location, (miles_list[i], crashes_list[i]), 
                        xytext=(5, 5), textcoords='offset points')
        plt.xlabel('Miles Driven (Millions)')
        plt.ylabel('Number of Crashes')
        plt.title('Miles Driven vs Crashes by Location')
        
        # 11. Monthly crash trends by location
        plt.subplot(4, 3, 11)
        for location in self.df_crashes['Location'].unique():
            location_data = self.df_crashes[self.df_crashes['Location'] == location]
            monthly_data = location_data['Year Month'].value_counts().sort_index()
            plt.plot(monthly_data.index, monthly_data.values, marker='o', label=location)
        plt.title('Monthly Crash Trends by Location')
        plt.ylabel('Number of Crashes')
        plt.xticks(rotation=45)
        plt.legend()
        
        # 12. Safety metrics heatmap
        plt.subplot(4, 3, 12)
        safety_matrix = []
        locations = self.df_crashes['Location'].unique()
        metrics = ['Is NHTSA Reportable In-Transport', 'Is Police-Reported', 
                  'Is Any-Injury-Reported', 'Is Airbag Deployment', 'Is Suspected Serious Injury+']
        
        for location in locations:
            location_data = self.df_crashes[self.df_crashes['Location'] == location]
            row = []
            for metric in metrics:
                count = location_data[metric].sum()
                total = len(location_data)
                percentage = (count / total) * 100 if total > 0 else 0
                row.append(percentage)
            safety_matrix.append(row)
        
        safety_matrix = np.array(safety_matrix)
        im = plt.imshow(safety_matrix, cmap='YlOrRd', aspect='auto')
        plt.colorbar(im, label='Percentage (%)')
        plt.xticks(range(len(metrics)), [m.replace('Is ', '').replace(' In-Transport', '') for m in metrics], rotation=45)
        plt.yticks(range(len(locations)), locations)
        plt.title('Safety Metrics Heatmap by Location')
        
        plt.tight_layout()
        plt.savefig('waymo_analysis_dashboard.png', dpi=300, bbox_inches='tight')
        print("Visualizations saved as 'waymo_analysis_dashboard.png'")
        
    def generate_insights_and_recommendations(self):
        """Generate key insights and recommendations"""
        print("\n" + "="*60)
        print("KEY INSIGHTS AND RECOMMENDATIONS")
        print("="*60)
        
        # Calculate key metrics
        total_miles = self.df_miles['Waymo RO Miles (Millions)'].sum()
        total_crashes = len(self.df_crashes)
        overall_crash_rate = total_crashes / total_miles
        
        # Safety performance analysis
        airbag_data = self.df_collisions[self.df_collisions['Outcome'] == 'Airbag Deployment']
        avg_reduction = airbag_data['Waymo Percent Reduction'].mean() * 100 if not airbag_data.empty else 0
        
        print(f"\n1. OVERALL PERFORMANCE SUMMARY:")
        print(f"   • Total miles driven: {total_miles:.3f} million miles")
        print(f"   • Total crashes: {total_crashes}")
        print(f"   • Overall crash rate: {overall_crash_rate:.2f} crashes per million miles")
        print(f"   • Average safety improvement vs benchmark: {avg_reduction:.1f}%")
        
        print(f"\n2. KEY INSIGHTS:")
        
        # Location analysis
        location_crashes = self.df_crashes['Location'].value_counts()
        highest_crash_location = location_crashes.index[0]
        print(f"   • {highest_crash_location} has the highest number of crashes ({location_crashes.iloc[0]})")
        
        # Crash type analysis
        crash_types = self.df_crashes['Crash Type'].value_counts()
        most_common_crash = crash_types.index[0]
        print(f"   • Most common crash type: {most_common_crash} ({crash_types.iloc[0]} incidents)")
        
        # Safety metrics
        nhtsa_reportable = self.df_crashes['Is NHTSA Reportable In-Transport'].sum()
        injury_rate = (self.df_crashes['Is Any-Injury-Reported'].sum() / total_crashes) * 100
        print(f"   • {nhtsa_reportable} crashes ({nhtsa_reportable/total_crashes*100:.1f}%) were NHTSA reportable")
        print(f"   • Injury rate: {injury_rate:.1f}% of crashes involved injuries")
        
        print(f"\n3. RECOMMENDATIONS:")
        print(f"   • Focus safety improvements on {highest_crash_location} operations")
        print(f"   • Investigate {most_common_crash} crash patterns for targeted interventions")
        print(f"   • Continue monitoring safety performance as miles increase")
        print(f"   • Consider location-specific safety protocols based on crash patterns")
        
        # Performance by location
        print(f"\n4. LOCATION-SPECIFIC RECOMMENDATIONS:")
        for location in self.df_miles['Ops Depot']:
            miles = self.df_miles[self.df_miles['Ops Depot'] == location]['Waymo RO Miles (Millions)'].iloc[0]
            crashes = location_crashes.get(location, 0)
            crash_rate = crashes / miles if miles > 0 else 0
            
            if crash_rate > overall_crash_rate * 1.2:  # 20% above average
                print(f"   • {location}: Above-average crash rate ({crash_rate:.2f}/M miles) - needs attention")
            elif crash_rate < overall_crash_rate * 0.8:  # 20% below average
                print(f"   • {location}: Below-average crash rate ({crash_rate:.2f}/M miles) - good performance")
            else:
                print(f"   • {location}: Average crash rate ({crash_rate:.2f}/M miles) - maintain current practices")
        
    def run_complete_analysis(self):
        """Run the complete analysis pipeline"""
        print("WAYMO AUTONOMOUS VEHICLE SAFETY DATA ANALYSIS")
        print("=" * 60)
        print(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Load data
        self.load_data()
        
        # Run all analyses
        self.basic_data_overview()
        self.analyze_crash_patterns()
        self.analyze_benchmark_comparisons()
        self.analyze_miles_and_safety_rates()
        
        # Create visualizations
        self.create_visualizations()
        
        # Generate insights
        self.generate_insights_and_recommendations()
        
        print("\n" + "="*60)
        print("ANALYSIS COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("Check 'waymo_analysis_dashboard.png' for comprehensive visualizations.")

if __name__ == "__main__":
    analyzer = WaymoDataAnalyzer()
    analyzer.run_complete_analysis()

