"""
Robust Data Loader for External Data (CSV, Excel, etc.)
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Union, Any
from pathlib import Path
import logging
import warnings

logger = logging.getLogger(__name__)


class RobustDataLoader:
    """Load and validate data from multiple formats with comprehensive preprocessing"""
    
    SUPPORTED_FORMATS = ['.csv', '.xlsx', '.xls', '.tsv', '.json', '.parquet', '.feather']
    
    def __init__(self):
        self.loading_stats = {}
        self.validation_warnings = []
    
    def load(self, file_path: str, **kwargs) -> pd.DataFrame:
        """
        Load data from file with automatic format detection and validation.
        
        Args:
            file_path: Path to data file
            **kwargs: Additional parameters for pandas readers
            
        Returns:
            Validated DataFrame
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is unsupported or data is invalid
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if not path.suffix.lower() in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported format: {path.suffix}. Supported formats: {self.SUPPORTED_FORMATS}")
        
        # Load data based on extension
        df = self._load_by_extension(path, **kwargs)
        
        # Validate and clean
        df = self._validate_and_clean(df)
        
        # Store loading stats
        self.loading_stats[file_path] = {
            "original_shape": df.shape,
            "format": path.suffix,
            "warnings": self.validation_warnings.copy()
        }
        
        logger.info(f"✅ Loaded {file_path}: {df.shape[0]} rows, {df.shape[1]} columns")
        return df
    
    def _load_by_extension(self, path: Path, **kwargs) -> pd.DataFrame:
        """Load data based on file extension"""
        extension = path.suffix.lower()
        
        try:
            if extension == '.csv':
                # Try different encodings
                for encoding in ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']:
                    try:
                        df = pd.read_csv(path, encoding=encoding, **kwargs)
                        logger.info(f"📄 Loaded CSV with encoding: {encoding}")
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    raise ValueError("Could not decode CSV file with any standard encoding")
                    
            elif extension in ['.xlsx', '.xls']:
                # Handle Excel files
                sheet_name = kwargs.pop('sheet_name', 0)
                df = pd.read_excel(path, sheet_name=sheet_name, **kwargs)
                logger.info(f"📊 Loaded Excel file, sheet: {sheet_name}")
                
            elif extension == '.tsv':
                df = pd.read_csv(path, sep='\t', **kwargs)
                logger.info("📄 Loaded TSV file")
                
            elif extension == '.json':
                df = pd.read_json(path, **kwargs)
                logger.info("📄 Loaded JSON file")
                
            elif extension == '.parquet':
                df = pd.read_parquet(path, **kwargs)
                logger.info("📄 Loaded Parquet file")
                
            elif extension == '.feather':
                df = pd.read_feather(path, **kwargs)
                logger.info("📄 Loaded Feather file")
            
            return df
            
        except Exception as e:
            logger.error(f"❌ Failed to load {path}: {str(e)}")
            raise ValueError(f"Failed to load file {path}: {str(e)}")
    
    def _validate_and_clean(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate and clean loaded data"""
        self.validation_warnings = []
        
        # Check for empty DataFrame
        if df.empty:
            raise ValueError("Loaded DataFrame is empty")
        
        # Detect and convert data types
        df = self._infer_types(df)
        
        # Handle missing values
        df = self._handle_missing(df)
        
        # Remove duplicates
        original_rows = len(df)
        df = df.drop_duplicates()
        if len(df) < original_rows:
            self.validation_warnings.append(f"Removed {original_rows - len(df)} duplicate rows")
        
        # Detect outliers (flag, don't remove)
        df = self._flag_outliers(df)
        
        # Validate column names
        df = self._clean_column_names(df)
        
        return df
    
    def _infer_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """Infer and convert appropriate data types"""
        for col in df.columns:
            original_dtype = df[col].dtype
            
            # Skip if already numeric
            if pd.api.types.is_numeric_dtype(df[col]):
                continue
            
            # Try to convert to numeric
            if df[col].dtype == 'object':
                # Check if it's actually numeric
                numeric_converted = pd.to_numeric(df[col], errors='coerce')
                non_null_count = numeric_converted.notna().sum()
                total_count = len(df[col])
                
                # If more than 80% can be converted to numeric, do it
                if non_null_count / total_count > 0.8:
                    df[col] = numeric_converted
                    self.validation_warnings.append(f"Converted '{col}' from {original_dtype} to numeric")
                    continue
            
            # Try to convert to datetime
            if df[col].dtype == 'object':
                datetime_converted = pd.to_datetime(df[col], errors='coerce')
                non_null_count = datetime_converted.notna().sum()
                total_count = len(df[col])
                
                # If more than 80% can be converted to datetime, do it
                if non_null_count / total_count > 0.8:
                    df[col] = datetime_converted
                    self.validation_warnings.append(f"Converted '{col}' from {original_dtype} to datetime")
                    continue
            
            # Try to convert to category if low cardinality
            if df[col].dtype == 'object':
                unique_count = df[col].nunique()
                total_count = len(df[col])
                
                # If less than 10% unique values, convert to category
                if unique_count / total_count < 0.1 and unique_count < 50:
                    df[col] = df[col].astype('category')
                    self.validation_warnings.append(f"Converted '{col}' from {original_dtype} to category")
        
        return df
    
    def _handle_missing(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values with summary"""
        missing_summary = df.isnull().sum()
        missing_percentage = (missing_summary / len(df)) * 100
        
        # Report missing values
        missing_cols = missing_summary[missing_summary > 0]
        if len(missing_cols) > 0:
            self.validation_warnings.append("Missing values detected:")
            for col, count in missing_cols.items():
                percentage = missing_percentage[col]
                self.validation_warnings.append(f"  {col}: {count} ({percentage:.1f}%)")
        
        # For now, we don't automatically impute missing values
        # This should be done explicitly by the user based on domain knowledge
        
        return df
    
    def _flag_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Flag outliers using IQR method"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            if df[col].notna().sum() < 4:  # Need at least 4 values for IQR
                continue
                
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            
            if IQR > 0:  # Avoid division by zero
                lower_bound = Q1 - 3 * IQR  # 3 IQR for extreme outliers
                upper_bound = Q3 + 3 * IQR
                
                outlier_mask = (df[col] < lower_bound) | (df[col] > upper_bound)
                outlier_count = outlier_mask.sum()
                
                if outlier_count > 0:
                    df[f'{col}_is_outlier'] = outlier_mask
                    outlier_percentage = (outlier_count / len(df)) * 100
                    self.validation_warnings.append(f"Flagged {outlier_count} outliers in '{col}' ({outlier_percentage:.1f}%)")
        
        return df
    
    def _clean_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean column names"""
        original_names = df.columns.tolist()
        
        # Clean column names
        df.columns = df.columns.str.strip()  # Remove whitespace
        df.columns = df.columns.str.replace(r'\s+', '_', regex=True)  # Replace spaces with underscores
        df.columns = df.columns.str.replace(r'[^\w\s]', '', regex=True)  # Remove special characters
        df.columns = df.columns.str.lower()  # Convert to lowercase
        
        # Check for duplicate column names
        if df.columns.duplicated().any():
            # Add suffix to duplicate columns
            df.columns = pd.io.common.dedup_names(df.columns, is_potential_multiindex=False)
            self.validation_warnings.append("Found and renamed duplicate column names")
        
        # Check if names changed
        if original_names != df.columns.tolist():
            self.validation_warnings.append("Cleaned column names")
        
        return df
    
    def get_data_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get comprehensive data summary"""
        summary = {
            "shape": df.shape,
            "memory_usage": df.memory_usage(deep=True).sum(),
            "dtypes": df.dtypes.astype(str).to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "missing_percentage": (df.isnull().sum() / len(df) * 100).to_dict(),
            "numeric_columns": df.select_dtypes(include=[np.number]).columns.tolist(),
            "categorical_columns": df.select_dtypes(include=['category', 'object']).columns.tolist(),
            "datetime_columns": df.select_dtypes(include=['datetime64']).columns.tolist(),
            "outlier_columns": [col for col in df.columns if col.endswith('_is_outlier')],
            "basic_stats": {}
        }
        
        # Basic statistics for numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            summary["basic_stats"] = df[numeric_cols].describe().to_dict()
        
        # Categorical column info
        categorical_cols = df.select_dtypes(include=['category', 'object']).columns
        summary["categorical_info"] = {}
        for col in categorical_cols:
            summary["categorical_info"][col] = {
                "unique_count": df[col].nunique(),
                "most_frequent": df[col].mode().iloc[0] if not df[col].mode().empty else None,
                "frequency": df[col].value_counts().head().to_dict()
            }
        
        return summary
    
    def validate_for_analysis(self, df: pd.DataFrame, analysis_type: str) -> Dict[str, Any]:
        """Validate data suitability for specific analysis types"""
        validation_result = {
            "suitable": True,
            "warnings": [],
            "recommendations": []
        }
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['category', 'object']).columns
        
        if analysis_type == "t_test":
            if len(numeric_cols) == 0:
                validation_result["suitable"] = False
                validation_result["warnings"].append("No numeric columns found for t-test")
            
            if len(categorical_cols) == 0:
                validation_result["warnings"].append("No categorical columns found for grouping")
                validation_result["recommendations"].append("Consider adding a grouping variable")
        
        elif analysis_type == "anova":
            if len(numeric_cols) == 0:
                validation_result["suitable"] = False
                validation_result["warnings"].append("No numeric columns found for ANOVA")
            
            if len(categorical_cols) == 0:
                validation_result["warnings"].append("No categorical columns found for grouping")
        
        elif analysis_type == "correlation":
            if len(numeric_cols) < 2:
                validation_result["suitable"] = False
                validation_result["warnings"].append("Need at least 2 numeric columns for correlation analysis")
        
        elif analysis_type == "regression":
            if len(numeric_cols) < 2:
                validation_result["suitable"] = False
                validation_result["warnings"].append("Need at least 2 numeric columns for regression analysis")
        
        # Check for sufficient sample size
        if len(df) < 30:
            validation_result["warnings"].append("Small sample size (< 30) may affect statistical power")
            validation_result["recommendations"].append("Consider collecting more data")
        
        # Check for missing values
        missing_cols = df.columns[df.isnull().any()].tolist()
        if missing_cols:
            validation_result["warnings"].append(f"Missing values in columns: {missing_cols}")
            validation_result["recommendations"].append("Consider imputation or exclusion of missing values")
        
        return validation_result
    
    def get_loading_stats(self) -> Dict[str, Any]:
        """Get statistics about loaded files"""
        return self.loading_stats.copy()
    
    def clear_stats(self):
        """Clear loading statistics"""
        self.loading_stats = {}
        self.validation_warnings = []
