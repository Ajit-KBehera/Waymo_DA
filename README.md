# Waymo Autonomous Vehicle Safety Data Analysis

## Overview

This repository contains a comprehensive analysis of Waymo's autonomous vehicle safety data, covering **95.965 million miles** of operation across 4 major cities from September 2020 to June 2025. The analysis demonstrates Waymo's exceptional safety performance with **75-80% reduction** in serious crash outcomes compared to human-driven vehicle benchmarks.

## 📁 Repository Contents

```
Waymo_DA/
├── CSV1 - RO Miles per Location 202009-202506-2022benchmark.csv
├── CSV2 - Crashes with SGO ID and Group Membership 202009-202506-2022benchmark.csv
├── CSV3 - Collision Counts and Comparison to Benchmarks 202009-202506-2022benchmark.csv
├── CSV4 - Miles and Benchmark Crashes for Dynamic Benchmark 202009-202506-2022benchmark.csv
├── waymo_data_analysis.py          # Main analysis script
├── waymo_analysis_dashboard.png    # Comprehensive visualizations
├── analysis_summary_report.md      # Executive summary
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## 🎯 Key Results

### Overall Performance
- **Total Miles**: 95.965 million miles
- **Total Crashes**: 966 incidents
- **Crash Rate**: 10.07 crashes per million miles
- **Safety Improvement**: 75-80% reduction vs. human benchmarks

### Geographic Performance
| City | Miles (M) | Crashes | Rate/Million Miles | Status |
|------|-----------|---------|-------------------|--------|
| Phoenix | 46.39 | 284 | 6.12 | ✅ Excellent |
| San Francisco | 29.89 | 464 | 15.52 | ⚠️ Needs Attention |
| Los Angeles | 16.46 | 161 | 9.78 | ✅ Average |
| Austin | 3.23 | 48 | 14.88 | ⚠️ Needs Attention |

### Safety Metrics
- **NHTSA Reportable**: 91.4% of crashes
- **Injury Rate**: 8.1% of crashes involved injuries
- **Serious Injury+**: 0.2% of crashes
- **Airbag Deployment**: 3.5% of crashes

## 🔬 Methodology

### Data Sources
1. **CSV1**: RO Miles per Location (4 records)
   - Contains miles driven by operational depot
   - Used for crash rate calculations

2. **CSV2**: Crashes with SGO ID (966 records)
   - Individual crash incident data
   - Includes crash types, locations, dates, and safety metrics
   - Primary source for crash pattern analysis

3. **CSV3**: Collision Counts and Benchmarks (824 records)
   - Statistical comparisons with human-driven vehicle benchmarks
   - Contains confidence intervals and performance metrics
   - Used for safety performance evaluation

4. **CSV4**: Dynamic Benchmark Data (6,888 records)
   - Granular location-based safety data
   - S2 cell-level analysis for detailed geographic insights
   - Used for dynamic benchmark comparisons

### Analysis Framework

#### 1. Data Loading and Validation
```python
# Load all CSV files with error handling
# Validate data integrity and completeness
# Handle missing values and data type conversions
```

#### 2. Descriptive Statistics
- **Basic Data Overview**: Record counts, date ranges, location coverage
- **Crash Pattern Analysis**: Distribution by location, type, and time
- **Safety Metrics**: NHTSA reportability, injury rates, severity analysis

#### 3. Benchmark Comparisons
- **Statistical Analysis**: Compare Waymo performance vs. human-driven benchmarks
- **Confidence Intervals**: Calculate statistical significance of safety improvements
- **Rate Calculations**: Normalize crash data by miles driven

#### 4. Geographic Analysis
- **Location-Specific Performance**: Crash rates and safety metrics by city
- **Dynamic Benchmarking**: S2 cell-level analysis for granular insights
- **Operational Efficiency**: Miles-driven vs. crash correlation analysis

#### 5. Temporal Analysis
- **Monthly Trends**: Crash frequency over time
- **Seasonal Patterns**: Identify temporal crash patterns
- **Growth Impact**: Analyze safety performance as operations scale

### Statistical Methods

#### Crash Rate Calculations
```
Crash Rate = Total Crashes / Total Miles (in millions)
```

#### Benchmark Comparisons
```
Safety Improvement = (Benchmark Count - Waymo Count) / Benchmark Count × 100
```

#### Confidence Intervals
- Used existing confidence intervals from CSV3 data
- Applied statistical significance testing for safety improvements

### Visualization Strategy

#### Dashboard Components (12 panels)
1. **Miles Driven by Location**: Bar chart showing operational scale
2. **Crash Distribution**: Geographic crash frequency
3. **Crash Types**: Pie chart of incident categories
4. **Monthly Trends**: Time series of crash frequency
5. **Safety Metrics**: Summary of key safety indicators
6. **Crash Rates**: Normalized performance by location
7. **Benchmark Comparison**: Waymo vs. human-driven performance
8. **Safety Performance**: Percentage improvements by location
9. **Dynamic Outcomes**: Distribution of benchmark categories
10. **Miles vs. Crashes**: Scatter plot correlation analysis
11. **Location Trends**: Time series by geographic area
12. **Safety Heatmap**: Matrix of safety metrics by location

## 🚀 Getting Started

### Prerequisites
- Python 3.7+
- Required packages (see `requirements.txt`)

### Installation
```bash
# Clone or download the repository
cd Waymo_DA

# Install dependencies
pip install -r requirements.txt
```

### Running the Analysis
```bash
# Execute the complete analysis
python3 waymo_data_analysis.py
```

This will:
1. Load and validate all CSV files
2. Perform comprehensive statistical analysis
3. Generate 12-panel visualization dashboard
4. Output detailed insights and recommendations
5. Save results as `waymo_analysis_dashboard.png`

### Expected Output
- **Console Output**: Detailed analysis results and insights
- **Visualization**: High-resolution dashboard saved as PNG
- **Analysis Time**: ~30-60 seconds depending on system

## 📊 Key Findings

### 1. Exceptional Safety Performance
Waymo's autonomous vehicles demonstrate **75-80% fewer serious crashes** compared to human-driven vehicles, particularly in:
- Airbag deployment incidents (75.6% reduction)
- Injury-causing crashes (74.6% reduction)

### 2. Geographic Variations
- **Phoenix**: Best performing location with lowest crash rate
- **San Francisco**: Highest crash volume, requires focused attention
- **Austin**: Small operation with concerning crash rate
- **Los Angeles**: Average performance, maintain current practices

### 3. Crash Pattern Insights
- **Most Common**: V2V F2R (Front-to-Rear) collisions (25.5%)
- **Low Severity**: Only 8.1% of crashes involved injuries
- **Comprehensive Reporting**: 91.4% of crashes were NHTSA reportable

### 4. Operational Scaling
- Crash frequency increased over time due to operational expansion
- Safety performance remained consistent despite scaling
- No degradation in safety metrics with increased deployment

## 🎯 Recommendations

### Immediate Actions
1. **San Francisco Operations**: Investigate factors contributing to high crash rate
2. **Austin Safety Protocols**: Review safety measures for smaller-scale operations
3. **V2V F2R Focus**: Develop targeted interventions for most common crash type

### Strategic Initiatives
1. **Location-Specific Protocols**: Implement customized safety measures per city
2. **Predictive Analytics**: Use crash patterns for proactive safety improvements
3. **Continuous Monitoring**: Maintain rigorous safety tracking as operations scale

### Long-term Goals
1. **Benchmark Excellence**: Maintain 75%+ safety improvement over human drivers
2. **Operational Scaling**: Ensure consistent safety performance with growth
3. **Industry Leadership**: Share best practices for autonomous vehicle safety

## 🔍 Technical Details

### Data Quality
- **Completeness**: All datasets loaded successfully with minimal missing values
- **Consistency**: Cross-validation between datasets confirmed data integrity
- **Coverage**: Analysis spans 4+ years of operational data

### Limitations
- **Temporal Scope**: Data covers September 2020 to June 2025
- **Geographic Scope**: Limited to 4 operational cities
- **Benchmark Assumptions**: Human-driven benchmarks based on historical data

### Future Enhancements
- Real-time analysis capabilities
- Predictive modeling for crash prevention
- Integration with operational metrics
- Expanded geographic coverage analysis

## 📈 Business Impact

### Safety Leadership
- Demonstrated 75-80% safety improvement over human drivers
- Established autonomous vehicle safety benchmarks
- Validated safety-first approach to autonomous deployment

### Operational Insights
- Identified location-specific optimization opportunities
- Provided data-driven recommendations for safety improvements
- Enabled evidence-based decision making for operational scaling

### Industry Implications
- Set new standards for autonomous vehicle safety reporting
- Demonstrated comprehensive safety analysis methodology
- Provided framework for industry-wide safety comparisons

## 📞 Contact & Support

For questions about this analysis or methodology:
- Review the detailed analysis in `analysis_summary_report.md`
- Examine the visualization dashboard in `waymo_analysis_dashboard.png`
- Run the analysis script for custom insights

---

**Analysis Date**: September 16, 2025  
**Data Period**: September 2020 - June 2025  
**Total Scope**: 95.965 million miles across 4 operational cities  
**Methodology**: Comprehensive statistical analysis with benchmark comparisons
