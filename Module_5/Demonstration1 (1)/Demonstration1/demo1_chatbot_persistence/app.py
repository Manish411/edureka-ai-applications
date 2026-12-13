import streamlit as st

from graph import build_graph, seed_customer_facts

st.set_page_config(page_title="ShopEase Chatbot", page_icon="\U0001F6CD")
st.title("ShopEase Support Chatbot")
st.caption("Demo 1 -- Multi-turn memory with a LangGraph checkpointer + store")

if "app" not in st.session_state:
    st.session_state.app, st.session_state.store = build_graph()
    st.session_state.transcript = {}

with st.sidebar:
    st.header("Session")
    user_id = st.text_input("user_id", value="cust_482")
    thread_id = st.text_input("thread_id", value="conv-1")
    st.caption("Change thread_id (keep the same user_id) to simulate a brand-new conversation.")

    st.divider()
    st.subheader("Durable facts for this user_id")
    facts = st.text_area(
        "Stored in the cross-thread store",
        value="Preferred name: Priya. VIP tier: Gold. Last order: SE-10293.",
        height=100,
    )
    if st.button("Save facts to store"):
        seed_customer_facts(st.session_state.store, user_id, facts)
        st.success(f"Saved durable facts for {user_id}")

key = (user_id, thread_id)
st.session_state.transcript.setdefault(key, [])

item = st.session_state.store.get(("customer_facts", user_id), "profile")
known_facts = item.value["facts"] if item else "none on file yet"
st.info(f"**What the assistant currently knows about `{user_id}` (from the store):** {known_facts}")

for role, text in st.session_state.transcript[key]:
    with st.chat_message(role):
        st.write(text)

user_text = st.chat_input("Message ShopEase support...")
if user_text:
    st.session_state.transcript[key].append(("user", user_text))
    with st.chat_message("user"):
        st.write(user_text)

    config = {"configurable": {"thread_id": thread_id, "user_id": user_id}}
    result = st.session_state.app.invoke({"messages": [("user", user_text)]}, config)
    reply = result["messages"][-1].content

    st.session_state.transcript[key].append(("assistant", reply))
    with st.chat_message("assistant"):
        st.write(reply)
