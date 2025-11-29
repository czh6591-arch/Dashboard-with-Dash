import json
import pandas as pd
from datetime import datetime

def get_data_summary(data):
    """获取数据摘要信息"""
    summary = {
        'total_records': len(data),
        'columns': list(data.columns),
        'numeric_columns': list(data.select_dtypes(include=['int64', 'float64']).columns),
        'categorical_columns': list(data.select_dtypes(include=['object']).columns),
        'date_columns': list(data.select_dtypes(include=['datetime64']).columns)
    }
    return summary

def apply_filters(data, filters):
    """应用筛选器到数据"""
    filtered_data = data.copy()
    
    # 分类筛选
    if filters.get('make'):
        filtered_data = filtered_data[filtered_data['make'].isin(filters['make'])]
    
    if filters.get('body_style'):
        filtered_data = filtered_data[filtered_data['body-style'].isin(filters['body_style'])]
    
    if filters.get('drive_wheels'):
        filtered_data = filtered_data[filtered_data['drive-wheels'].isin(filters['drive_wheels'])]
    
    if filters.get('fuel_type'):
        filtered_data = filtered_data[filtered_data['fuel-type'].isin(filters['fuel_type'])]
    
    if filters.get('aspiration'):
        filtered_data = filtered_data[filtered_data['aspiration'].isin(filters['aspiration'])]
    
    # 数值范围筛选
    if filters.get('price_range') and len(filters['price_range']) == 2:
        min_price, max_price = filters['price_range']
        filtered_data = filtered_data[
            (filtered_data['price'] >= min_price) & 
            (filtered_data['price'] <= max_price)
        ]
    
    if filters.get('horsepower_range') and len(filters['horsepower_range']) == 2:
        min_hp, max_hp = filters['horsepower_range']
        filtered_data = filtered_data[
            (filtered_data['horsepower'] >= min_hp) & 
            (filtered_data['horsepower'] <= max_hp)
        ]
    
    if filters.get('mpg_range') and len(filters['mpg_range']) == 2:
        min_mpg, max_mpg = filters['mpg_range']
        filtered_data = filtered_data[
            (filtered_data['highway-mpg'] >= min_mpg) & 
            (filtered_data['highway-mpg'] <= max_mpg)
        ]
    
    return filtered_data

def validate_filters(filters, data):
    """验证筛选器参数"""
    errors = []
    
    # 检查价格范围
    if 'price_range' in filters:
        min_price, max_price = filters['price_range']
        if min_price > max_price:
            errors.append("最小价格不能大于最大价格")
        
        data_min = data['price'].min()
        data_max = data['price'].max()
        
        if min_price < data_min or max_price > data_max:
            errors.append(f"价格范围应在 {data_min} 到 {data_max} 之间")
    
    return errors