import streamlit as st

from order_graph import MAX_ATTEMPTS, graph, new_order

st.set_page_config(page_title="ShopEase Refund State Machine", page_icon="🔁")
st.title("Demo 4 — Order-Processing State Machine")
st.caption(f"Flaky gateway + bounded retry (max {MAX_ATTEMPTS} attempts) + escalate-to-human")

order_id = st.text_input("Order ID", "SE-1001")
days = st.number_input("Days since delivery", min_value=0, max_value=200, value=10)
opened = st.checkbox("Item opened?", value=False)
electronics = st.checkbox("Is electronics?", value=False)

if st.button("Process refund", type="primary"):
    final = graph.invoke(new_order(order_id, int(days), opened, electronics))
    status = final["status"]
    msg = f"Status: **{status}**  |  attempts: {final['attempts']}  |  error: {final['error']}"
    if status == "refunded":
        st.success(msg)
    elif status == "escalated":
        st.warning(msg)
    else:
        st.error(msg)
    with st.expander("Raw final state"):
        st.json(final)
