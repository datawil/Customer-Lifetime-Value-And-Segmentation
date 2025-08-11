import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="LTV & Customer Segmentation Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- DATABASE CONNECTION ---
# Use st.cache_resource to only run this function once
@st.cache_resource
def get_connection():
    """Establishes a connection to the PostgreSQL database."""
    print("Establishing database connection...")
    user = 'admin'
    password = 'password'
    host = 'postgres'
    port = '5432'
    db = 'ltv_db'
    try:
        engine = create_engine(f'postgresql://{user}:{password}@{host}:{port}/{db}')
        return engine
    except Exception as e:
        st.error(f"Error connecting to the database: {e}")
        return None

# Use st.cache_data to cache the data loading
@st.cache_data(ttl=600) # Cache data for 10 minutes
def load_data(_engine):
    """Loads the customer prediction data from the database."""
    print("Loading data from database...")
    if _engine is None:
        return pd.DataFrame() # Return empty dataframe if connection failed
    
    query = "SELECT * FROM analytics.customer_predictions"
    try:
        df = pd.read_sql(query, _engine)
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

# --- LOAD DATA ---
engine = get_connection()
df = load_data(engine)

# --- MAIN APPLICATION ---
if df.empty:
    st.warning("Could not load data. Please ensure the Mage pipeline has been run successfully.")
else:
    # --- SIDEBAR ---
    st.sidebar.title("Dashboard Controls")
    st.sidebar.info(
        "Use the filters below to explore customer segments and their value."
    )
    
    # Segment filter
    all_segments = df['segment'].unique()
    selected_segments = st.sidebar.multiselect(
        "Filter by Customer Segment:",
        options=all_segments,
        default=all_segments
    )
    
    # Filter data based on selection
    filtered_df = df[df['segment'].isin(selected_segments)]

    # --- HEADER ---
    st.title("📊 Customer Lifetime Value & RFM Segmentation")
    st.markdown("An interactive dashboard to analyze customer behavior and predict future value.")

    # --- KPIs ---
    st.markdown("### Key Performance Indicators")
    col1, col2, col3 = st.columns(3)
    
    total_customers = filtered_df['customer_id'].nunique()
    total_revenue = filtered_df['monetary'].sum()
    avg_ltv = filtered_df['predicted_ltv'].mean()

    col1.metric("Total Customers", f"{total_customers:,}")
    col2.metric("Total Revenue", f"${total_revenue:,.2f}")
    col3.metric("Average Predicted LTV", f"${avg_ltv:,.2f}")
    
    st.markdown("---")

    # --- VISUALIZATIONS ---
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Customer Segment Distribution")
        segment_counts = filtered_df['segment'].value_counts().reset_index()
        segment_counts.columns = ['segment', 'count']
        
        fig_pie = px.pie(
            segment_counts,
            names='segment',
            values='count',
            hole=0.3,
            color_discrete_sequence=px.colors.sequential.RdBu
        )
        fig_pie.update_layout(legend_title_text='Segments')
        st.plotly_chart(fig_pie, use_container_width=True)

    with col2:
        st.subheader("RFM Analysis by Segment")
        segment_analysis = filtered_df.groupby('segment')[['recency', 'frequency', 'monetary']].mean().reset_index()
        st.dataframe(
            segment_analysis.style.format({
                'recency': '{:.1f} days',
                'frequency': '{:.1f}',
                'monetary': '${:,.2f}'
            }),
            use_container_width=True
        )

    st.markdown("---")
    
    # --- SCATTER PLOT ---
    st.subheader("Explore Customer Relationships")
    
    x_axis = st.selectbox("X-Axis", ['recency', 'frequency', 'monetary'], index=0)
    y_axis = st.selectbox("Y-Axis", ['recency', 'frequency', 'monetary'], index=2)

    fig_scatter = px.scatter(
        filtered_df,
        x=x_axis,
        y=y_axis,
        color='segment',
        hover_name='customer_id',
        hover_data=['predicted_ltv'],
        title=f'{y_axis.title()} vs. {x_axis.title()}'
    )
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    # --- DATA TABLE ---
    st.subheader("Raw Data Explorer")
    st.dataframe(filtered_df, use_container_width=True)

