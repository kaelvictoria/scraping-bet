"""
Data Analysis and Validation Utility for Kerala Voters Data
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoterDataAnalyzer:
    """Analyzer class for voter data validation and insights"""
    
    def __init__(self, data_file: str):
        self.data_file = data_file
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Load data from CSV or JSON file"""
        try:
            if self.data_file.endswith('.csv'):
                self.df = pd.read_csv(self.data_file, encoding='utf-8')
            elif self.data_file.endswith('.json'):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.df = pd.DataFrame(data)
            else:
                raise ValueError("Unsupported file format. Use CSV or JSON.")
            
            logger.info(f"Loaded {len(self.df)} records from {self.data_file}")
            
        except Exception as e:
            logger.error(f"Failed to load data: {e}")
            raise
    
    def basic_info(self) -> Dict:
        """Get basic information about the dataset"""
        info = {
            'total_records': len(self.df),
            'columns': list(self.df.columns),
            'memory_usage': self.df.memory_usage(deep=True).sum() / 1024 / 1024,  # MB
            'missing_values': self.df.isnull().sum().to_dict(),
            'duplicates': self.df.duplicated().sum()
        }
        
        # Add unique counts for categorical columns
        categorical_cols = ['district', 'local_body', 'ward', 'polling_station', 'gender']
        for col in categorical_cols:
            if col in self.df.columns:
                info[f'unique_{col}'] = self.df[col].nunique()
        
        return info
    
    def validate_data_quality(self) -> Dict:
        """Validate data quality and identify issues"""
        issues = {
            'missing_data': {},
            'invalid_data': {},
            'duplicates': {},
            'anomalies': {}
        }
        
        # Check for missing values
        missing_counts = self.df.isnull().sum()
        for col, count in missing_counts.items():
            if count > 0:
                issues['missing_data'][col] = {
                    'count': int(count),
                    'percentage': float(count / len(self.df) * 100)
                }
        
        # Check for duplicates
        duplicate_count = self.df.duplicated().sum()
        if duplicate_count > 0:
            issues['duplicates']['total_duplicates'] = int(duplicate_count)
        
        # Check for invalid gender values
        if 'gender' in self.df.columns:
            invalid_genders = self.df[~self.df['gender'].isin(['M', 'F', 'Male', 'Female'])]
            if len(invalid_genders) > 0:
                issues['invalid_data']['gender'] = {
                    'count': len(invalid_genders),
                    'values': invalid_genders['gender'].unique().tolist()
                }
        
        # Check for empty names
        if 'name' in self.df.columns:
            empty_names = self.df[self.df['name'].str.strip() == '']
            if len(empty_names) > 0:
                issues['invalid_data']['empty_names'] = len(empty_names)
        
        return issues
    
    def district_analysis(self) -> pd.DataFrame:
        """Analyze data by district"""
        if 'district' not in self.df.columns:
            return pd.DataFrame()
        
        district_stats = self.df.groupby('district').agg({
            'name': 'count',
            'gender': lambda x: (x == 'M').sum() if 'M' in x.values else 0,
            'local_body': 'nunique',
            'ward': 'nunique',
            'polling_station': 'nunique'
        }).rename(columns={
            'name': 'total_voters',
            'gender': 'male_voters',
            'local_body': 'local_bodies',
            'ward': 'wards',
            'polling_station': 'polling_stations'
        })
        
        district_stats['female_voters'] = district_stats['total_voters'] - district_stats['male_voters']
        district_stats['male_percentage'] = (district_stats['male_voters'] / district_stats['total_voters'] * 100).round(2)
        district_stats['female_percentage'] = (district_stats['female_voters'] / district_stats['total_voters'] * 100).round(2)
        
        return district_stats.sort_values('total_voters', ascending=False)
    
    def gender_distribution(self) -> Dict:
        """Analyze gender distribution"""
        if 'gender' not in self.df.columns:
            return {}
        
        gender_counts = self.df['gender'].value_counts()
        gender_percentages = (gender_counts / len(self.df) * 100).round(2)
        
        return {
            'counts': gender_counts.to_dict(),
            'percentages': gender_percentages.to_dict(),
            'total': len(self.df)
        }
    
    def polling_station_analysis(self) -> pd.DataFrame:
        """Analyze data by polling station"""
        if 'polling_station' not in self.df.columns:
            return pd.DataFrame()
        
        station_stats = self.df.groupby(['district', 'local_body', 'ward', 'polling_station']).agg({
            'name': 'count',
            'gender': lambda x: (x == 'M').sum() if 'M' in x.values else 0
        }).rename(columns={
            'name': 'total_voters',
            'gender': 'male_voters'
        })
        
        station_stats['female_voters'] = station_stats['total_voters'] - station_stats['male_voters']
        station_stats = station_stats.sort_values('total_voters', ascending=False)
        
        return station_stats
    
    def find_anomalies(self) -> Dict:
        """Find potential data anomalies"""
        anomalies = {}
        
        # Check for polling stations with very few voters
        if 'polling_station' in self.df.columns:
            station_counts = self.df.groupby('polling_station')['name'].count()
            small_stations = station_counts[station_counts < 10]
            if len(small_stations) > 0:
                anomalies['small_polling_stations'] = {
                    'count': len(small_stations),
                    'stations': small_stations.to_dict()
                }
        
        # Check for very large polling stations
        large_stations = station_counts[station_counts > 1000]
        if len(large_stations) > 0:
            anomalies['large_polling_stations'] = {
                'count': len(large_stations),
                'stations': large_stations.to_dict()
            }
        
        # Check for duplicate names in same polling station
        if 'name' in self.df.columns and 'polling_station' in self.df.columns:
            duplicates = self.df.groupby('polling_station')['name'].apply(
                lambda x: x[x.duplicated()].tolist()
            )
            duplicates = duplicates[duplicates.apply(len) > 0]
            if len(duplicates) > 0:
                anomalies['duplicate_names'] = {
                    'polling_stations': duplicates.to_dict()
                }
        
        return anomalies
    
    def generate_summary_report(self) -> str:
        """Generate a comprehensive summary report"""
        report = []
        report.append("=" * 60)
        report.append("KERALA VOTERS DATA ANALYSIS REPORT")
        report.append("=" * 60)
        report.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Data file: {self.data_file}")
        report.append("")
        
        # Basic info
        info = self.basic_info()
        report.append("BASIC INFORMATION:")
        report.append(f"  Total records: {info['total_records']:,}")
        report.append(f"  Memory usage: {info['memory_usage']:.2f} MB")
        report.append(f"  Duplicate records: {info['duplicates']}")
        report.append("")
        
        # Data quality
        issues = self.validate_data_quality()
        report.append("DATA QUALITY ISSUES:")
        if not any(issues.values()):
            report.append("  No issues found")
        else:
            for issue_type, details in issues.items():
                if details:
                    report.append(f"  {issue_type.upper()}:")
                    for key, value in details.items():
                        report.append(f"    {key}: {value}")
        report.append("")
        
        # Gender distribution
        gender_stats = self.gender_distribution()
        if gender_stats:
            report.append("GENDER DISTRIBUTION:")
            for gender, count in gender_stats['counts'].items():
                percentage = gender_stats['percentages'][gender]
                report.append(f"  {gender}: {count:,} ({percentage}%)")
        report.append("")
        
        # District summary
        district_stats = self.district_analysis()
        if not district_stats.empty:
            report.append("TOP 5 DISTRICTS BY VOTER COUNT:")
            for district, row in district_stats.head().iterrows():
                report.append(f"  {district}: {row['total_voters']:,} voters")
        report.append("")
        
        # Anomalies
        anomalies = self.find_anomalies()
        if anomalies:
            report.append("POTENTIAL ANOMALIES:")
            for anomaly_type, details in anomalies.items():
                report.append(f"  {anomaly_type}: {details}")
        else:
            report.append("POTENTIAL ANOMALIES: None found")
        
        report.append("=" * 60)
        
        return "\n".join(report)
    
    def save_analysis_report(self, output_file: str = "analysis_report.txt"):
        """Save analysis report to file"""
        report = self.generate_summary_report()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        logger.info(f"Analysis report saved to {output_file}")
    
    def create_visualizations(self, output_dir: str = "analysis_plots"):
        """Create and save data visualizations"""
        Path(output_dir).mkdir(exist_ok=True)
        
        # Set style
        plt.style.use('default')
        sns.set_palette("husl")
        
        # 1. District voter count bar chart
        if 'district' in self.df.columns:
            district_stats = self.district_analysis()
            if not district_stats.empty:
                plt.figure(figsize=(12, 8))
                district_stats['total_voters'].plot(kind='bar')
                plt.title('Voter Count by District')
                plt.xlabel('District')
                plt.ylabel('Number of Voters')
                plt.xticks(rotation=45, ha='right')
                plt.tight_layout()
                plt.savefig(f"{output_dir}/district_voter_counts.png", dpi=300, bbox_inches='tight')
                plt.close()
        
        # 2. Gender distribution pie chart
        gender_stats = self.gender_distribution()
        if gender_stats:
            plt.figure(figsize=(8, 8))
            plt.pie(gender_stats['counts'].values(), labels=gender_stats['counts'].keys(), autopct='%1.1f%%')
            plt.title('Gender Distribution')
            plt.savefig(f"{output_dir}/gender_distribution.png", dpi=300, bbox_inches='tight')
            plt.close()
        
        # 3. Polling station size distribution
        if 'polling_station' in self.df.columns:
            station_counts = self.df.groupby('polling_station')['name'].count()
            plt.figure(figsize=(10, 6))
            plt.hist(station_counts, bins=50, alpha=0.7, edgecolor='black')
            plt.title('Distribution of Polling Station Sizes')
            plt.xlabel('Number of Voters per Polling Station')
            plt.ylabel('Number of Polling Stations')
            plt.savefig(f"{output_dir}/polling_station_sizes.png", dpi=300, bbox_inches='tight')
            plt.close()
        
        logger.info(f"Visualizations saved to {output_dir}/")

def main():
    """Main function to run data analysis"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python data_analyzer.py <data_file>")
        print("Example: python data_analyzer.py kerala_voters_data.csv")
        return
    
    data_file = sys.argv[1]
    
    try:
        # Initialize analyzer
        analyzer = VoterDataAnalyzer(data_file)
        
        # Generate and save report
        analyzer.save_analysis_report()
        
        # Create visualizations
        analyzer.create_visualizations()
        
        # Print summary to console
        print(analyzer.generate_summary_report())
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise

if __name__ == "__main__":
    main() 