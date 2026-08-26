import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Amazon Reviews - Aspect Sentiment Dashboard", layout="wide")

st.title("📊 Amazon Reviews: Aspect & Sentiment Dashboard")

# 1. Tải dữ liệu
@st.cache_data
def load_data():
    summary = pd.read_csv('aspect_summary.csv')
    details = pd.read_csv('final_sentiment_aspect.csv')
    return summary, details

summary_df, details_df = load_data()

# 2. Hàng chỉ số tổng quan (KPIs)
col1, col2, col3 = st.columns(3)
col1.metric("Tổng câu phân tích", f"{len(details_df):,}")
col2.metric("Số khía cạnh", len(summary_df))
top_p1 = summary_df[summary_df['priority_level'].str.contains('P1', na=False)]
col3.metric("Khía cạnh ưu tiên P1", top_p1['aspect'].values[0] if not top_p1.empty else "None")

# 3. Biểu đồ trực quan
tab1, tab2, tab3 = st.tabs(["Biểu đồ phân bố", "Bảng xếp hạng ưu tiên", "Thẻ hỗ trợ quyết định"])

with tab1:
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.subheader("Phân bố cảm xúc")
        sentiment_counts = details_df['sentiment'].value_counts().reindex(['Negative', 'Neutral', 'Positive']).fillna(0)
        fig1, ax1 = plt.subplots(figsize=(6, 4))
        sentiment_counts.plot(kind='bar', color=['#d9534f', '#6c757d', '#28a745'], ax=ax1)
        ax1.set_ylabel("Số lượng câu")
        plt.xticks(rotation=0)
        st.pyplot(fig1)

    with col_chart2:
        st.subheader("Số lượng câu theo khía cạnh")
        aspect_counts = details_df['aspect'].value_counts().sort_values(ascending=True)
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        aspect_counts.plot(kind='barh', color='#337ab7', ax=ax2)
        ax2.set_xlabel("Số câu")
        st.pyplot(fig2)

with tab2:
    st.subheader("Xếp hạng mức độ ưu tiên giải quyết")
    st.dataframe(
        summary_df[['aspect', 'total_sentences', 'negative_rate', 'avg_rating', 'priority_score', 'priority_level']],
        use_container_width=True
    )

with tab3:
    st.subheader("🎯 Thẻ hỗ trợ quyết định (Decision-Support Card)")
    selected_aspect = st.selectbox("Chọn khía cạnh cần phân tích:", summary_df['aspect'].unique())
    
    aspect_info = summary_df[summary_df['aspect'] == selected_aspect].iloc[0]
    st.markdown(f"""
    - **Mức độ ưu tiên:** `{aspect_info['priority_level']}`
    - **Tổng số câu đánh giá:** `{aspect_info['total_sentences']}`
    - **Tỷ lệ tiêu cực:** `{aspect_info['negative_rate']*100:.1f}%`
    - **Điểm đánh giá TB:** `{aspect_info['avg_rating']:.2f} ⭐`
    """)
    
    # Hiển thị các câu tiêu cực mẫu
    neg_examples = details_df[(details_df['aspect'] == selected_aspect) & (details_df['sentiment'] == 'Negative')]['sentence'].head(5)
    st.markdown("**Các câu phản ánh tiêu cực tiêu biểu:**")
    for sentence in neg_examples:
        st.info(f"💬 {sentence}")