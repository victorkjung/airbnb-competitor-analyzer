"""
Airbnb/VRBO Competitor Research App
Streamlit app for analyzing vacation rental competition
"""

import streamlit as st
import pandas as pd
import datetime
from datetime import datetime, timedelta

# Page config
st.set_page_config(
    page_title="Airbnb Competitor Analyzer",
    page_icon="🏠",
    layout="wide"
)

# Cache data loading
@st.cache_data
def load_data(file):
    """Load and preprocess competitor data from CSV"""
    data = pd.read_csv(file)
    
    # Parse dates if they exist
    if 'Check in Date' in data.columns:
        data['Check in Date'] = pd.to_datetime(data['Check in Date'])
    if 'Check Out Date' in data.columns:
        data['Check Out Date'] = pd.to_datetime(data['Check Out Date'])
    if 'Date Added' in data.columns:
        data['Date Added'] = pd.to_datetime(data['Date Added'])
    
    return data

@st.cache_data
def load_sample_data():
    """Generate sample data for demonstration"""
    import numpy as np
    
    np.random.seed(42)
    n = 50
    
    data = pd.DataFrame({
        'Property': [f'Cabin {i}' for i in range(1, n+1)],
        'Location': np.random.choice(['Lanesville', 'Hunter', 'Phoenicia', 'Windham', 'Catskill'], n),
        'Price Night': np.random.randint(100, 500, n),
        'Beds': np.random.choice([1, 2, 3, 4], n),
        'Baths': np.random.choice([1, 1.5, 2, 2.5], n),
        'Pet Friendly': np.random.choice(['Yes', 'No'], n),
        'Rating': np.round(np.random.uniform(3.5, 5.0, n), 1),
        'Reviews': np.random.randint(5, 200, n),
        'Hot Tub': np.random.choice(['Yes', 'No'], n),
        'Sauna': np.random.choice(['Yes', 'No'], n),
        'WiFi': np.random.choice(['Yes', 'No'], n),
        'Cleaning Fee': np.random.randint(50, 150, n),
    })
    
    return data

# Sidebar
st.sidebar.header("🏠 Competitor Analyzer")
st.sidebar.text("Analyze Airbnb/VRBO listings")

# File uploader
uploaded_file = st.sidebar.file_uploader("Upload CSV file", type=['csv'])

# Load data
if uploaded_file is not None:
    df = load_data(uploaded_file)
    st.sidebar.success("Data loaded!")
else:
    st.sidebar.info("Using sample data")
    df = load_sample_data()

# Analysis options
st.sidebar.header("📊 Analysis Options")
analysis_type = st.sidebar.selectbox(
    "Choose Analysis",
    [
        "📈 Overview",
        "💰 Pricing",
        "📍 Location",
        "🏷️ Amenities",
        "⭐ Ratings",
        "🐕 Pet-Friendly"
    ]
)

# Main content
st.title("🏠 Airbnb/VRBO Competitor Research")

# Overview
if analysis_type == "📈 Overview":
    st.header("📈 Market Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Properties", len(df))
    with col2:
        if 'Price Night' in df.columns:
            st.metric("Avg Price/night", f"${df['Price Night'].mean():.0f}")
    with col3:
        if 'Rating' in df.columns:
            st.metric("Avg Rating", f"{df['Rating'].mean():.1f}")
    with col4:
        if 'Beds' in df.columns:
            st.metric("Avg Beds", f"{df['Beds'].mean():.1f}")
    
    st.subheader("Sample Data")
    st.dataframe(df.head(10), use_container_width=True)

# Pricing Analysis
elif analysis_type == "💰 Pricing":
    st.header("💰 Pricing Analysis")
    
    if 'Price Night' in df.columns:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Price Distribution")
            st.bar_chart(df['Price Night'].value_counts().sort_index())
        
        with col2:
            st.subheader("Price Statistics")
            st.write(df['Price Night'].describe())
        
        # Price by location
        if 'Location' in df.columns:
            st.subheader("Price by Location")
            location_prices = df.groupby('Location')['Price Night'].mean().sort_values(ascending=False)
            st.bar_chart(location_prices)
        
        # Price range filter
        min_price, max_price = st.slider(
            "Price Range",
            int(df['Price Night'].min()),
            int(df['Price Night'].max()),
            (int(df['Price Night'].min()), int(df['Price Night'].max()))
        )
        
        filtered = df[(df['Price Night'] >= min_price) & (df['Price Night'] <= max_price)]
        st.write(f"Showing {len(filtered)} properties in selected range")
        st.dataframe(filtered, use_container_width=True)

# Location Analysis
elif analysis_type == "📍 Location":
    st.header("📍 Location Analysis")
    
    if 'Location' in df.columns:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Properties by Location")
            loc_counts = df['Location'].value_counts()
            st.bar_chart(loc_counts)
        
        with col2:
            st.subheader("Location Distribution")
            st.pie_chart(loc_counts)
        
        # Filter by location
        locations = df['Location'].unique()
        selected_locs = st.multiselect("Select Locations", locations, default=locations)
        
        filtered = df[df['Location'].isin(selected_locs)]
        st.write(f"Showing {len(filtered)} properties")
        st.dataframe(filtered, use_container_width=True)

# Amenities Analysis
elif analysis_type == "🏷️ Amenities":
    st.header("🏷️ Amenities Analysis")
    
    amenity_cols = [col for col in df.columns if col in ['Hot Tub', 'Sauna', 'WiFi', 'Parking', 'Fire Pit']]
    
    if amenity_cols:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Amenity Counts")
            for amenity in amenity_cols:
                count = (df[amenity] == 'Yes').sum()
                st.write(f"{amenity}: {count} properties ({count/len(df)*100:.0f}%)")
        
        with col2:
            st.subheader("Amenity Distribution")
            amenity_data = {amenity: (df[amenity] == 'Yes').sum() for amenity in amenity_cols}
            st.bar_chart(amenity_data)
        
        # Filter by amenities
        st.subheader("🔍 Filter by Amenities")
        selected_amenities = st.multiselect("Select Required Amenities", amenity_cols)
        
        if selected_amenities:
            filtered = df.copy()
            for amenity in selected_amenities:
                filtered = filtered[filtered[amenity] == 'Yes']
            st.write(f"Found {len(filtered)} properties with all selected amenities")
            st.dataframe(filtered, use_container_width=True)
    else:
        st.info("No amenity columns found in data")

# Ratings Analysis
elif analysis_type == "⭐ Ratings":
    st.header("⭐ Ratings Analysis")
    
    if 'Rating' in df.columns:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Rating Distribution")
            st.bar_chart(df['Rating'].value_counts().sort_index())
        
        with col2:
            st.subheader("Rating Statistics")
            st.write(df['Rating'].describe())
        
        # Filter by rating
        min_rating = st.slider("Minimum Rating", 0.0, 5.0, 4.0, 0.1)
        filtered = df[df['Rating'] >= min_rating]
        st.write(f"Showing {len(filtered)} properties with {min_rating}+ rating")
        st.dataframe(filtered.sort_values('Rating', ascending=False), use_container_width=True)
    else:
        st.info("No rating data found")

# Pet-Friendly Analysis
elif analysis_type == "🐕 Pet-Friendly":
    st.header("🐕 Pet-Friendly Analysis")
    
    if 'Pet Friendly' in df.columns:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Pet-Friendly Distribution")
            pet_counts = df['Pet Friendly'].value_counts()
            st.bar_chart(pet_counts)
        
        with col2:
            pet_yes = df[df['Pet Friendly'] == 'Yes']
            pet_no = df[df['Pet Friendly'] == 'No']
            
            if 'Price Night' in df.columns:
                st.subheader("Price Comparison")
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("Pet-Friendly Avg", f"${pet_yes['Price Night'].mean():.0f}")
                with col_b:
                    st.metric("No Pets Avg", f"${pet_no['Price Night'].mean():.0f}")
        
        # Show pet-friendly only
        st.subheader("🐕 Pet-Friendly Properties")
        pet_properties = df[df['Pet Friendly'] == 'Yes']
        st.dataframe(pet_properties, use_container_width=True)
    else:
        st.info("No pet-friendly data found")

# Download filtered data
st.sidebar.header("💾 Export")
if st.sidebar.button("Download Current View"):
    csv = df.to_csv(index=False)
    st.sidebar.download_button("Download CSV", csv, "competitors.csv", "text/csv")

if __name__ == "__main__":
    # Streamlit runs automatically in newer versions
    pass
