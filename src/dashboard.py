import duckdb
import streamlit as st
from config import DB_PATH

st.set_page_config(page_title="Customer Retention Radar", layout="wide")

con = duckdb.connect(DB_PATH, read_only=True)

n = con.execute("SELECT COUNT(DISTINCT customer_id) FROM sales_all").fetchone()[0]
n_orders, total = con.execute("SELECT COUNT(*), SUM(order_value) FROM orders").fetchone()

monthly = con.execute("""
    SELECT strftime(invoice_date, '%Y-%m') AS month,
           ROUND(SUM(line_total), 0) AS sales
    FROM sales_all
    WHERE customer_id IS NOT NULL
    GROUP BY month
    ORDER BY month
""").df()

by_country = con.execute("""
    SELECT country,
           ROUND(SUM(line_total), 0) AS sales,
           COUNT(DISTINCT customer_id) AS customers
    FROM sales_all
    WHERE customer_id IS NOT NULL
    GROUP BY country
    ORDER BY sales DESC
    LIMIT 10
""").df()

n_risk, risk_value = con.execute(
    "SELECT COUNT(*), SUM(value_at_risk_90d) FROM customer_risk"
).fetchone()

top_risk = con.execute("""
    SELECT customer_id, n_orders, days_since_last, overdue_ratio, value_at_risk_90d
    FROM customer_risk
    ORDER BY value_at_risk_90d DESC
    LIMIT 10
""").df()

st.title("Customer Retention Radar")
st.caption("ข้อมูลตัวอย่างร้านขายของขวัญในอังกฤษ ธ.ค. 2009 ถึง 9 ธ.ค. 2011 หน่วยเป็นปอนด์ (£) นับเฉพาะลูกค้าที่มีรหัส")

c1, c2, c3 = st.columns(3)
c1.metric("จำนวนลูกค้า", f"{n:,}", border=True)
c2.metric("จำนวนออเดอร์", f"{n_orders:,}", border=True)
c3.metric("ยอดขายรวม", f"£{total:,.0f}", border=True)

left, right = st.columns([3, 2])

with left:
    with st.container(border=True):
        st.subheader("ยอดขายรายเดือน")
        st.bar_chart(monthly, x="month", y="sales", color="#0F766E", height=340)
        st.caption("แท่งสุดท้าย (2011-12) เตี้ยเพราะข้อมูลหยุดที่วันที่ 9")

with right:
    with st.container(border=True):
        st.subheader("ยอดขายแยกประเทศ (10 อันดับแรก)")
        st.dataframe(
            by_country,
            hide_index=True,
            height=390,
            column_config={
                "country": "ประเทศ",
                "sales": st.column_config.NumberColumn("ยอดขาย (£)", format="localized"),
                "customers": st.column_config.NumberColumn("ลูกค้า (ราย)"),
            },
        )

st.header("ลูกค้ากลุ่มเสี่ยงหาย")
st.caption(
    "ลูกค้าที่เคยสั่งประจำ (อย่างน้อย 3 ครั้ง) แต่ตอนนี้เงียบหายไปนานผิดปกติ "
    "นับเมื่อห่างจากออเดอร์ล่าสุดนานกว่าที่เขาสั่งปกติเกิน 3 เท่า ถ้าหายไปเกิน 180 วันถือว่าไปแล้ว ไม่นับ "
    "ยอดที่เสี่ยงหายเป็นการประมาณจากยอดซื้อเดิม ไม่ใช่การทำนาย"
)
r1, r2 = st.columns(2)
r1.metric("จำนวนลูกค้ากลุ่มเสี่ยง", f"{n_risk:,}", border=True)
r2.metric("ยอดที่เสี่ยงหายใน 90 วัน (ประมาณการ)", f"£{risk_value:,.0f}", border=True)

with st.container(border=True):
    st.subheader("10 ราย ที่เสี่ยงหายเงินมากที่สุด")
    st.dataframe(
        top_risk,
        hide_index=True,
        column_config={
            "customer_id": "รหัสลูกค้า",
            "n_orders": st.column_config.NumberColumn("จำนวนออเดอร์"),
            "days_since_last": st.column_config.NumberColumn("ห่างจากออเดอร์ล่าสุด (วัน)"),
            "overdue_ratio": st.column_config.NumberColumn("ช้ากว่าจังหวะปกติ (เท่า)", format="%.1f"),
            "value_at_risk_90d": st.column_config.NumberColumn("ยอดที่เสี่ยงหาย 90 วัน (£)", format="localized"),
        },
    )