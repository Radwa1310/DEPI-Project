
import streamlit as st
import pandas as pd
import plotly.express as px

from data_loader import load_dashboard_data, calculate_rfm


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Olist Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)


# ==========================================
# 2. LOAD DATA
# ==========================================

@st.cache_data
def get_data():
    return load_dashboard_data()


data = get_data()

category_stats = data["category_stats"]
customer_summary = data["customer_summary"]
monthly_sales = data["monthly_sales"]
state_revenue = data["state_revenue"]
key_findings = data["key_findings"]

rfm_data = calculate_rfm(customer_summary)


# ==========================================
# 3. KEY METRICS
# ==========================================

total_revenue = float(key_findings["total_revenue_brl"])
total_orders = int(key_findings["total_orders"])
unique_customers = int(key_findings["unique_customers"])
avg_order_value = float(key_findings["avg_order_value_brl"])
repeat_rate = float(key_findings["repeat_customer_rate_pct"])


# ==========================================
# 4. CUSTOM FORMATTING
# ==========================================

def format_currency(value):
    return f"R$ {value:,.2f}"


# ==========================================
# 5. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("📊 Olist Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Revenue Analysis",
        "Customer Analysis",
        "Products Analysis",
        "Customer Segmentation",
        "Model Predictions"
    ]
)


# ==========================================
# 6. DASHBOARD HEADER
# ==========================================

st.title("Olist Brazilian E-Commerce Dashboard")

st.markdown("### Business Intelligence & Data Analytics")

st.divider()


# ==========================================
# 7. OVERVIEW PAGE
# ==========================================

if page == "Overview":

    st.header("Business Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        format_currency(total_revenue)
    )

    col2.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

    col3.metric(
        "Unique Customers",
        f"{unique_customers:,}"
    )

    col4.metric(
        "Repeat Purchase Rate",
        f"{repeat_rate:.2f}%"
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Order Value",
        format_currency(avg_order_value)
    )

    col2.metric(
        "Best Month",
        key_findings["best_month"]
    )

    col3.metric(
        "Top State",
        key_findings["top_state_by_revenue"]
    )

    st.divider()

    st.subheader("Monthly Revenue Trend")

    fig = px.line(
        monthly_sales,
        x="month",
        y="revenue",
        markers=True,
        title="Monthly Revenue Over Time",
        labels={
            "month": "Month",
            "revenue": "Revenue (BRL)"
        }
    )

    fig.update_layout(
        template="plotly_dark",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Top 10 Product Categories")

        top_categories = category_stats.nlargest(
            10, "revenue"
        ).sort_values("revenue")

        fig = px.bar(
            top_categories,
            x="revenue",
            y="category",
            orientation="h",
            title="Revenue by Category",
            labels={
                "revenue": "Revenue (BRL)",
                "category": "Category"
            }
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        st.subheader("Top 10 States")

        top_states = state_revenue.nlargest(
            10, "revenue"
        ).sort_values("revenue")

        fig = px.bar(
            top_states,
            x="revenue",
            y="state",
            orientation="h",
            title="Revenue by State",
            labels={
                "revenue": "Revenue (BRL)",
                "state": "State"
            }
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ==========================================
# 8. REVENUE ANALYSIS
# ==========================================

elif page == "Revenue Analysis":

    st.header("Revenue Analysis")

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Revenue",
        format_currency(total_revenue)
    )

    col2.metric(
        "Average Order Value",
        format_currency(avg_order_value)
    )

    st.subheader("Monthly Revenue")

    fig = px.bar(
        monthly_sales,
        x="month",
        y="revenue",
        title="Monthly Revenue",
        labels={
            "month": "Month",
            "revenue": "Revenue (BRL)"
        }
    )

    fig.update_layout(template="plotly_dark")

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Revenue by State")

    fig = px.bar(
        state_revenue.nlargest(15, "revenue"),
        x="state",
        y="revenue",
        title="Top 15 States by Revenue"
    )

    fig.update_layout(template="plotly_dark")

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# 9. CUSTOMER ANALYSIS
# ==========================================

elif page == "Customer Analysis":

    st.header("Customer Analysis")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Unique Customers",
        f"{unique_customers:,}"
    )

    col2.metric(
        "Repeat Purchase Rate",
        f"{repeat_rate:.2f}%"
    )

    col3.metric(
        "Average Orders per Customer",
        key_findings["avg_orders_per_customer"]
    )

    st.subheader("Customer Purchase Frequency")

    fig = px.histogram(
        customer_summary,
        x="n_orders",
        title="Number of Orders per Customer",
        labels={
            "n_orders": "Number of Orders",
            "count": "Number of Customers"
        }
    )

    fig.update_layout(template="plotly_dark")

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Customer Spending Distribution")

    fig = px.histogram(
        customer_summary,
        x="total_spend",
        nbins=50,
        title="Customer Total Spending",
        labels={
            "total_spend": "Total Spending (BRL)"
        }
    )

    fig.update_layout(template="plotly_dark")

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# 10. PRODUCTS ANALYSIS
# ==========================================

elif page == "Products Analysis":

    st.header("Products Analysis")

    st.metric(
        "Number of Product Categories",
        f"{len(category_stats):,}"
    )

    st.subheader("Top Product Categories by Revenue")

    top_categories = category_stats.nlargest(
        15, "revenue"
    ).sort_values("revenue")

    fig = px.bar(
        top_categories,
        x="revenue",
        y="category",
        orientation="h",
        color="revenue",
        title="Top 15 Product Categories",
        labels={
            "revenue": "Revenue (BRL)",
            "category": "Category"
        }
    )

    fig.update_layout(template="plotly_dark")

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Category Statistics")

    st.dataframe(
        category_stats.sort_values(
            "revenue",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 11. CUSTOMER SEGMENTATION
# ==========================================

elif page == "Customer Segmentation":

    st.title("Customer Segmentation")

    st.markdown("### RFM Analysis")

    SEG_ORDER = [
        "New / Promising",
        "Hibernating",
        "Potential",
        "Loyal & Repeat",
        "Lost / One-time"
    ]

    # -----------------------------------
    # Segment Statistics
    # -----------------------------------

    seg = (
        rfm_data.groupby("segment")
        .agg(
            customers=("monetary", "size"),
            revenue=("monetary", "sum")
        )
        .reindex(SEG_ORDER, fill_value=0)
    )

    seg["cust_share"] = (
        seg["customers"] /
        seg["customers"].sum() * 100
    )

    seg["rev_share"] = (
        seg["revenue"] /
        seg["revenue"].sum() * 100
    )

    total_customers = int(seg["customers"].sum())

    loyal_customers = int(
        seg.loc["Loyal & Repeat", "customers"]
    )

    loyal_revenue_share = seg.loc[
        "Loyal & Repeat", "rev_share"
    ]

    # -----------------------------------
    # KPI Cards
    # -----------------------------------

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Customers",
        f"{total_customers:,}"
    )

    col2.metric(
        "Loyal & Repeat Customers",
        f"{loyal_customers:,}"
    )

    col3.metric(
        "Loyal Revenue Share",
        f"{loyal_revenue_share:.1f}%"
    )

    st.divider()

    # -----------------------------------
    # Revenue Distribution
    # -----------------------------------

    st.subheader("Revenue Distribution by Segment")

    fig_segments = px.pie(
        seg.reset_index(),
        names="segment",
        values="revenue",
        hole=0.64,
        category_orders={
            "segment": SEG_ORDER
        },
        custom_data=[
            "customers",
            "rev_share"
        ],
        color="segment",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )

    fig_segments.update_traces(
        textinfo="none",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Revenue Share: %{customdata[1]:.1f}%<br>"
            "Customers: %{customdata[0]:,.0f}"
            "<extra></extra>"
        )
    )

    fig_segments.add_annotation(
        text=f"<b>{total_customers:,}</b><br>Customers",
        x=0.5,
        y=0.5,
        showarrow=False
    )

    fig_segments.update_layout(
        height=400,
        legend_title="Customer Segment",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig_segments,
        use_container_width=True
    )

    st.divider()

    # -----------------------------------
    # Segment Performance
    # -----------------------------------

    st.subheader("Segment Performance")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Number of Customers**")

        fig_customers = px.bar(
            seg.reset_index(),
            x="segment",
            y="customers",
            color="segment",
            category_orders={
                "segment": SEG_ORDER
            },
            color_discrete_sequence=px.colors.qualitative.Pastel
        )

        fig_customers.update_layout(
            showlegend=False,
            xaxis_title="Segment",
            yaxis_title="Customers",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig_customers,
            use_container_width=True
        )

    with col2:

        st.markdown("**Revenue by Segment**")

        fig_revenue = px.bar(
            seg.reset_index(),
            x="segment",
            y="revenue",
            color="segment",
            category_orders={
                "segment": SEG_ORDER
            },
            color_discrete_sequence=px.colors.qualitative.Pastel
        )

        fig_revenue.update_layout(
            showlegend=False,
            xaxis_title="Segment",
            yaxis_title="Revenue (BRL)",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig_revenue,
            use_container_width=True
        )

    st.divider()

    # -----------------------------------
    # Segment Summary Table
    # -----------------------------------

    st.subheader("Segment Summary")

    summary_table = seg.reset_index().rename(
        columns={
            "segment": "Segment",
            "customers": "Customers",
            "revenue": "Revenue (BRL)",
            "cust_share": "Customer Share (%)",
            "rev_share": "Revenue Share (%)"
        }
    )

    st.dataframe(
        summary_table.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # -----------------------------------
    # RFM Scatter Plot
    # -----------------------------------

    st.subheader("Customer Value Analysis")

    fig_scatter = px.scatter(
        rfm_data,
        x="frequency",
        y="monetary",
        color="segment",
        hover_data=[
            "recency",
            "r_score",
            "m_score"
        ],
        title="Customer Frequency vs Monetary Value",
        labels={
            "frequency": "Number of Orders",
            "monetary": "Total Spending (BRL)",
            "segment": "Customer Segment",
            "recency": "Days Since Last Order",
            "r_score": "Recency Score",
            "m_score": "Monetary Score"
        }
    )

    fig_scatter.update_layout(
        template="plotly_dark",
        height=500
    )

    st.plotly_chart(
        fig_scatter,
        use_container_width=True
    )

    st.divider()

    # -----------------------------------
    # Customer Details
    # -----------------------------------

    st.subheader("RFM Customer Details")

    selected_segment = st.selectbox(
        "Filter by Segment",
        ["All Segments"] + SEG_ORDER
    )

    filtered_rfm = rfm_data.copy()

    if selected_segment != "All Segments":

        filtered_rfm = filtered_rfm[
            filtered_rfm["segment"] == selected_segment
        ]

    customer_table = filtered_rfm[
        [
            "customer_unique_id",
            "recency",
            "frequency",
            "monetary",
            "r_score",
            "m_score",
            "segment"
        ]
    ].rename(
        columns={
            "customer_unique_id": "Customer ID",
            "recency": "Recency (Days)",
            "frequency": "Frequency",
            "monetary": "Monetary (BRL)",
            "r_score": "R Score",
            "m_score": "M Score",
            "segment": "Segment"
        }
    )

    st.caption(
        f"Showing {len(customer_table):,} customers"
    )

    st.dataframe(
        customer_table,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "RFM scores are calculated using quintile-based ranking. "
        "Segment thresholds are provisional."
    )


# ==========================================
# 12. MODEL PREDICTIONS
# ==========================================

elif page == "Model Predictions":

    st.title("Model Predictions")

    st.markdown("### 180-Day Repurchase Prediction")

    st.write(
        "Evaluating machine learning models that predict "
        "whether a customer will make another purchase "
        "within 180 days."
    )

    st.info(
        "The target is highly imbalanced. Only around 1.8% "
        "of customers repurchased. Therefore, PR-AUC, "
        "ROC-AUC and Precision@10% are used instead of "
        "relying on accuracy."
    )

    # -----------------------------------
    # 1. Final Test Performance
    # -----------------------------------

    st.subheader("Final Model Performance")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Test ROC-AUC",
        "0.5689"
    )

    col2.metric(
        "Test PR-AUC",
        "0.0191"
    )

    col3.metric(
        "Precision @ Top 10%",
        "2.04%"
    )

    st.caption(
        "Final test results of Logistic Regression "
        "from the original ML experiment."
    )

    st.divider()

    # -----------------------------------
    # 2. Validation Model Comparison
    # -----------------------------------

    st.subheader("Model Performance Comparison")

    validation_results = pd.DataFrame({
        "Model": [
            "Dummy Baseline",
            "Logistic Regression",
            "Hist Gradient Boosting"
        ],
        "PR-AUC": [
            0.0167,
            0.0184,
            0.0186
        ],
        "ROC-AUC": [
            0.5000,
            0.5411,
            0.5347
        ],
        "Precision@10%": [
            None,
            0.0153,
            0.0153
        ]
    })

    col1, col2 = st.columns(2)

    with col1:

        fig_pr = px.bar(
            validation_results,
            x="Model",
            y="PR-AUC",
            color="Model",
            title="PR-AUC Comparison",
            text_auto=".4f"
        )

        fig_pr.update_layout(
            showlegend=False,
            height=400,
            xaxis_title="",
            yaxis_title="PR-AUC",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig_pr,
            use_container_width=True
        )

    with col2:

        fig_roc = px.bar(
            validation_results,
            x="Model",
            y="ROC-AUC",
            color="Model",
            title="ROC-AUC Comparison",
            text_auto=".4f"
        )

        fig_roc.update_layout(
            showlegend=False,
            height=400,
            xaxis_title="",
            yaxis_title="ROC-AUC",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig_roc,
            use_container_width=True
        )

    st.subheader("Validation Results Table")

    st.dataframe(
        validation_results,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # -----------------------------------
    # 3. Validation vs Test
    # -----------------------------------

    st.subheader(
        "Logistic Regression: Validation vs Test"
    )

    split_results = pd.DataFrame({
        "Split": [
            "Validation",
            "Test"
        ],
        "PR-AUC": [
            0.0184,
            0.0191
        ],
        "ROC-AUC": [
            0.5411,
            0.5689
        ],
        "Precision@10%": [
            0.0153,
            0.0204
        ]
    })

    selected_metric = st.selectbox(
        "Select Evaluation Metric",
        [
            "PR-AUC",
            "ROC-AUC",
            "Precision@10%"
        ]
    )

    fig_split = px.bar(
        split_results,
        x="Split",
        y=selected_metric,
        color="Split",
        text_auto=".4f",
        title=f"{selected_metric} by Data Split"
    )

    fig_split.update_layout(
        showlegend=False,
        height=350,
        yaxis_title=selected_metric,
        template="plotly_dark"
    )

    st.plotly_chart(
        fig_split,
        use_container_width=True
    )

    st.divider()

    # -----------------------------------
    # 4. Model Interpretation
    # -----------------------------------

    st.subheader("Model Interpretation")

    st.markdown("""
    **Logistic Regression**

    - Uses customer and order-related features.
    - Applies numerical scaling and categorical One-Hot Encoding.
    - Uses `class_weight='balanced'` to handle class imbalance.
    - Predicts the probability of repurchase within 180 days.

    **Temporal Data Splitting**

    - 70% Training Data
    - 15% Validation Data
    - 15% Test Data

    The data is sorted by delivery date before splitting.
    """)

    st.divider()

    # -----------------------------------
    # 5. Business Insights
    # -----------------------------------

    st.subheader("Business Insights")

    st.markdown("""
    **1. Model Performance**

    Logistic Regression performs better than the Dummy
    baseline on the validation set.

    **2. Class Imbalance**

    The repurchase class represents only around 1.8% of
    customers, making prediction challenging.

    **3. Evaluation Metrics**

    PR-AUC is particularly important because the positive
    class is rare. ROC-AUC measures the model's ability
    to rank positive cases above negative cases.

    **4. Business Application**

    A future improvement is to use customer repurchase
    scores to prioritize retention campaigns and customer
    engagement activities.
    """)

    st.divider()

    st.caption(
        "Source: Original ML experiment — Logistic Regression, "
        "Hist Gradient Boosting and Dummy Classifier. "
        "Displayed values are reported experiment results, "
        "not newly generated predictions."
    )
