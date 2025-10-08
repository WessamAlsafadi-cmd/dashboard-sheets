# import streamlit as st
# import pandas as pd
# import io
# import plotly.express as px

# st.set_page_config(page_title="📊 Dynamic Spreadsheet Analyzer", layout="wide")
# st.title("📊 Dynamic Spreadsheet Analyzer")

# # --- File Upload ---
# uploaded_file = st.file_uploader(
#     "Upload a CSV, XLSX, XLS, TSV, TXT, or JSON file",
#     type=["csv", "xlsx", "xls", "tsv", "txt", "json"]
# )

# # --- File Loader ---
# def load_file(file):
#     file_name = file.name.lower()
#     if file_name.endswith(".csv"):
#         return pd.read_csv(file, encoding='utf-8', on_bad_lines='skip')
#     elif file_name.endswith(".tsv"):
#         return pd.read_csv(file, sep='\t', encoding='utf-8', on_bad_lines='skip')
#     elif file_name.endswith(".txt"):
#         try:
#             return pd.read_csv(file, sep=',', encoding='utf-8', on_bad_lines='skip')
#         except:
#             file.seek(0)
#             return pd.read_csv(file, sep='\t', encoding='utf-8', on_bad_lines='skip')
#     elif file_name.endswith(".xlsx") or file_name.endswith(".xls"):
#         return pd.read_excel(file, engine='openpyxl')
#     elif file_name.endswith(".json"):
#         return pd.read_json(file)
#     else:
#         return None

# # --- Custom Summary ---
# def custom_summary(df):
#     summary = {}
#     total_rows = len(df)
#     for col in df.columns:
#         data = df[col]
#         col_summary = {}
#         col_summary["count"] = data.count()

#         if pd.api.types.is_numeric_dtype(data):
#             col_summary["mean"] = data.mean()
#             col_summary["min"] = data.min()
#             col_summary["max"] = data.max()
#         elif pd.api.types.is_datetime64_any_dtype(data):
#             col_summary["earliest"] = data.min()
#             col_summary["latest"] = data.max()
#         else:
#             # Categorical column - only values >=10%
#             value_counts = data.value_counts(normalize=True)
#             value_counts = value_counts[value_counts >= 0.1]
#             col_summary["top_values"] = value_counts.to_dict()
#             col_summary["unique"] = data.nunique()

#         summary[col] = col_summary
#     return summary

# if uploaded_file:
#     try:
#         df = load_file(uploaded_file)
#         if df is None:
#             st.error("❌ Unsupported file format.")
#         else:
#             st.success(f"✅ File loaded successfully — {df.shape[0]} rows × {df.shape[1]} columns")

#             # --- Preview ---
#             st.subheader("🧾 Preview")
#             st.dataframe(df.head())

#             # --- Column Selection ---
#             selected_columns = st.multiselect(
#                 "Select columns to analyze",
#                 df.columns.tolist(),
#                 default=df.columns.tolist()
#             )
#             df_selected = df[selected_columns]

#             # --- Custom Summary ---
#             st.subheader("📈 Summary Statistics")
#             summary_stats = custom_summary(df_selected)
#             for col, stats in summary_stats.items():
#                 st.markdown(f"**Column: {col}**")
#                 for key, value in stats.items():
#                     if key == "top_values":
#                         st.write("Top values (≥10% of rows):")
#                         for val, freq in value.items():
#                             st.write(f"- {val}: {freq*100:.1f}%")
#                         # Plot chart for categorical values
#                         if value:
#                             fig_cat = px.bar(
#                                 x=[str(v) for v in value.keys()],
#                                 y=[f*100 for f in value.values()],
#                                 labels={"x": col, "y": "Percentage (%)"},
#                                 title=f"Top categories in {col}"
#                             )
#                             st.plotly_chart(fig_cat, use_container_width=True)
#                     else:
#                         st.write(f"{key}: {value}")
#                 st.markdown("---")

#             # --- Numeric Visualization Section ---
#             numeric_cols = df_selected.select_dtypes(include='number').columns.tolist()
#             st.subheader("📊 Create a Visualization")
#             x_axis = st.selectbox("X-Axis", df_selected.columns)
#             y_axis = st.selectbox("Y-Axis (optional for numeric)", ["None"] + numeric_cols)
#             chart_type = st.selectbox("Chart Type", ["Bar", "Pie", "Line"])

#             fig = None
#             if chart_type == "Bar":
#                 if y_axis != "None":
#                     fig = px.bar(df_selected, x=x_axis, y=y_axis)
#                 else:
#                     fig = px.bar(df_selected[x_axis].value_counts().reset_index(),
#                                  x="index", y=x_axis)
#             elif chart_type == "Pie":
#                 fig = px.pie(df_selected, names=x_axis)
#             elif chart_type == "Line" and y_axis != "None":
#                 fig = px.line(df_selected, x=x_axis, y=y_axis)

#             if fig:
#                 st.plotly_chart(fig, use_container_width=True)

#             # --- Download Button ---
#             csv_buffer = io.StringIO()
#             df_selected.to_csv(csv_buffer, index=False)
#             st.download_button(
#                 "📥 Download Filtered Data",
#                 csv_buffer.getvalue(),
#                 file_name="filtered_data.csv",
#                 mime="text/csv"
#             )
#     except Exception as e:
#         st.error(f"❌ Error reading file: {e}")

import streamlit as st
import pandas as pd
import io
import plotly.express as px
import plotly.graph_objects as go

# --- Page Config ---
st.set_page_config(
    page_title="📊 Spreadsheet Analyzer",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS ---
st.markdown("""
    <style>
    /* Main container */
    .main {
        padding: 2rem;
    }
    
    /* Headers */
    h1 {
        font-size: 2.5rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.5rem !important;
    }
    
    h2 {
        font-size: 1.5rem !important;
        font-weight: 600 !important;
        margin-top: 2rem !important;
        margin-bottom: 1rem !important;
    }
    
    h3 {
        font-size: 1.2rem !important;
        font-weight: 600 !important;
        color: #4A90E2 !important;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        font-size: 2rem !important;
        font-weight: 700 !important;
    }
    
    /* Cards */
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* Dataframe styling */
    [data-testid="stDataFrame"] {
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        border: 2px dashed #667eea;
        border-radius: 12px;
        padding: 2rem;
        background: rgba(102, 126, 234, 0.05);
    }
    
    /* Divider */
    hr {
        margin: 2rem 0;
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, #667eea, transparent);
    }
    </style>
""", unsafe_allow_html=True)

# --- Title ---
st.title("📊 Spreadsheet Analyzer")
st.markdown("Upload your data and explore it with powerful visualizations")
st.markdown("---")

# --- File Upload ---
uploaded_file = st.file_uploader(
    "📁 Upload your file",
    type=["csv", "xlsx", "xls", "tsv", "txt", "json"],
    help="Supported formats: CSV, XLSX, XLS, TSV, TXT, JSON"
)

# --- File Loader ---
def load_file(file):
    file_name = file.name.lower()
    if file_name.endswith(".csv"):
        return pd.read_csv(file, encoding='utf-8', on_bad_lines='skip')
    elif file_name.endswith(".tsv"):
        return pd.read_csv(file, sep='\t', encoding='utf-8', on_bad_lines='skip')
    elif file_name.endswith(".txt"):
        try:
            return pd.read_csv(file, sep=',', encoding='utf-8', on_bad_lines='skip')
        except:
            file.seek(0)
            return pd.read_csv(file, sep='\t', encoding='utf-8', on_bad_lines='skip')
    elif file_name.endswith(".xlsx") or file_name.endswith(".xls"):
        return pd.read_excel(file, engine='openpyxl')
    elif file_name.endswith(".json"):
        return pd.read_json(file)
    else:
        return None

# --- Custom Summary ---
def custom_summary(df):
    summary = {}
    for col in df.columns:
        data = df[col]
        col_summary = {}
        col_summary["count"] = data.count()
        col_summary["missing"] = data.isna().sum()

        if pd.api.types.is_numeric_dtype(data):
            col_summary["type"] = "Numeric"
            col_summary["mean"] = data.mean()
            col_summary["median"] = data.median()
            col_summary["min"] = data.min()
            col_summary["max"] = data.max()
            col_summary["std"] = data.std()
        elif pd.api.types.is_datetime64_any_dtype(data):
            col_summary["type"] = "Date/Time"
            col_summary["earliest"] = data.min()
            col_summary["latest"] = data.max()
        else:
            col_summary["type"] = "Categorical"
            value_counts = data.value_counts(normalize=True)
            value_counts = value_counts[value_counts >= 0.1]
            col_summary["top_values"] = value_counts.to_dict()
            col_summary["unique"] = data.nunique()

        summary[col] = col_summary
    return summary

if uploaded_file:
    try:
        df = load_file(uploaded_file)
        if df is None:
            st.error("❌ Unsupported file format.")
        else:
            # --- Success Message & Key Metrics ---
            st.success(f"✅ File loaded successfully: **{uploaded_file.name}**")
            
            # Key metrics in columns
            met1, met2, met3, met4 = st.columns(4)
            with met1:
                st.metric("📊 Total Rows", f"{df.shape[0]:,}")
            with met2:
                st.metric("📋 Total Columns", f"{df.shape[1]:,}")
            with met3:
                st.metric("💾 Memory Usage", f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
            with met4:
                missing_pct = (df.isna().sum().sum() / (df.shape[0] * df.shape[1]) * 100)
                st.metric("⚠️ Missing Data", f"{missing_pct:.1f}%")
            
            st.markdown("---")

            # --- Sidebar for Column Selection ---
            with st.sidebar:
                st.header("⚙️ Configuration")
                st.markdown("### Select Columns")
                selected_columns = st.multiselect(
                    "Choose columns to analyze",
                    df.columns.tolist(),
                    default=df.columns.tolist(),
                    help="Select one or more columns"
                )
                
                if selected_columns:
                    df_selected = df[selected_columns]
                else:
                    st.warning("Please select at least one column")
                    df_selected = df

            # --- Tabs for better organization ---
            tab1, tab2, tab3 = st.tabs(["📋 Data Preview", "📊 Statistics", "📈 Visualizations"])

            with tab1:
                st.subheader("Data Preview")
                
                # Show/hide options
                col_a, col_b = st.columns([1, 3])
                with col_a:
                    n_rows = st.slider("Number of rows to display", 5, 50, 10)
                
                st.dataframe(df_selected.head(n_rows), use_container_width=True, height=400)
                
                # Data types
                with st.expander("📌 Column Information"):
                    col_info = pd.DataFrame({
                        'Column': df_selected.columns,
                        'Type': df_selected.dtypes.astype(str),
                        'Non-Null': df_selected.count().values,
                        'Null': df_selected.isna().sum().values
                    })
                    st.dataframe(col_info, use_container_width=True)

            with tab2:
                st.subheader("Statistical Summary")
                
                summary_stats = custom_summary(df_selected)
                
                # Group by type
                numeric_cols = [col for col, stats in summary_stats.items() if stats.get("type") == "Numeric"]
                categorical_cols = [col for col, stats in summary_stats.items() if stats.get("type") == "Categorical"]
                
                if numeric_cols:
                    st.markdown("### 🔢 Numeric Columns")
                    for col_name in numeric_cols:
                        stats = summary_stats[col_name]
                        with st.expander(f"**{col_name}**", expanded=True):
                            c1, c2, c3, c4 = st.columns(4)
                            c1.metric("Mean", f"{stats['mean']:.2f}")
                            c2.metric("Median", f"{stats['median']:.2f}")
                            c3.metric("Min", f"{stats['min']:.2f}")
                            c4.metric("Max", f"{stats['max']:.2f}")
                            
                            # Distribution chart
                            fig = go.Figure()
                            fig.add_trace(go.Histogram(
                                x=df_selected[col_name].dropna(),
                                name=col_name,
                                marker_color='#667eea'
                            ))
                            fig.update_layout(
                                title=f"Distribution of {col_name}",
                                xaxis_title=col_name,
                                yaxis_title="Frequency",
                                height=300,
                                showlegend=False
                            )
                            st.plotly_chart(fig, use_container_width=True)
                
                if categorical_cols:
                    st.markdown("### 📑 Categorical Columns")
                    for col_name in categorical_cols:
                        stats = summary_stats[col_name]
                        with st.expander(f"**{col_name}**", expanded=True):
                            c1, c2 = st.columns(2)
                            c1.metric("Unique Values", stats['unique'])
                            c2.metric("Non-Null Count", stats['count'])
                            
                            if stats.get('top_values'):
                                st.write("**Top categories (≥10% frequency):**")
                                
                                # Bar chart
                                fig = px.bar(
                                    x=list(stats['top_values'].keys()),
                                    y=[v*100 for v in stats['top_values'].values()],
                                    labels={"x": col_name, "y": "Percentage (%)"},
                                    color_discrete_sequence=['#667eea']
                                )
                                fig.update_layout(
                                    title=f"Top categories in {col_name}",
                                    height=300,
                                    showlegend=False
                                )
                                st.plotly_chart(fig, use_container_width=True)

            with tab3:
                st.subheader("Create Custom Visualizations")
                
                viz_col1, viz_col2 = st.columns([2, 1])
                
                with viz_col2:
                    st.markdown("### Chart Settings")
                    chart_type = st.selectbox(
                        "Chart Type",
                        ["Bar Chart", "Pie Chart", "Line Chart", "Scatter Plot", "Box Plot"],
                        help="Select your visualization type"
                    )
                    
                    x_axis = st.selectbox("X-Axis", df_selected.columns)
                    
                    numeric_cols = df_selected.select_dtypes(include='number').columns.tolist()
                    
                    if chart_type in ["Line Chart", "Scatter Plot", "Box Plot"]:
                        y_axis = st.selectbox("Y-Axis", numeric_cols)
                    elif chart_type == "Bar Chart":
                        y_axis = st.selectbox("Y-Axis (optional)", ["Count"] + numeric_cols)
                    else:
                        y_axis = None
                    
                    color_col = st.selectbox("Color by (optional)", ["None"] + df_selected.columns.tolist())
                
                with viz_col1:
                    fig = None
                    
                    if chart_type == "Bar Chart":
                        if y_axis == "Count" or y_axis is None:
                            counts = df_selected[x_axis].value_counts().reset_index()
                            counts.columns = [x_axis, 'Count']
                            fig = px.bar(counts, x=x_axis, y='Count', color_discrete_sequence=['#667eea'])
                        else:
                            color = None if color_col == "None" else color_col
                            fig = px.bar(df_selected, x=x_axis, y=y_axis, color=color)
                    
                    elif chart_type == "Pie Chart":
                        fig = px.pie(df_selected, names=x_axis, color_discrete_sequence=px.colors.sequential.Purples_r)
                    
                    elif chart_type == "Line Chart" and y_axis:
                        color = None if color_col == "None" else color_col
                        fig = px.line(df_selected, x=x_axis, y=y_axis, color=color)
                    
                    elif chart_type == "Scatter Plot" and y_axis:
                        color = None if color_col == "None" else color_col
                        fig = px.scatter(df_selected, x=x_axis, y=y_axis, color=color)
                    
                    elif chart_type == "Box Plot" and y_axis:
                        color = None if color_col == "None" else color_col
                        fig = px.box(df_selected, x=x_axis, y=y_axis, color=color)
                    
                    if fig:
                        fig.update_layout(height=500)
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("👆 Configure your chart using the settings on the right")

            # --- Download Section ---
            st.markdown("---")
            st.subheader("💾 Export Data")
            
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write("Download your filtered dataset in CSV format")
            
            with col2:
                csv_buffer = io.StringIO()
                df_selected.to_csv(csv_buffer, index=False)
                st.download_button(
                    "📥 Download CSV",
                    csv_buffer.getvalue(),
                    file_name="filtered_data.csv",
                    mime="text/csv",
                    use_container_width=True
                )

    except Exception as e:
        st.error(f"❌ Error reading file: {e}")
        st.info("💡 Please make sure your file is properly formatted")

else:
    # --- Welcome Screen ---
    st.info("👆 **Get started by uploading a file above**")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### 📊 Analyze
        Get instant statistical insights from your data
        """)
    
    with col2:
        st.markdown("""
        ### 📈 Visualize
        Create beautiful charts and graphs
        """)
    
    with col3:
        st.markdown("""
        ### 💾 Export
        Download your filtered results
        """)