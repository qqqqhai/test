import random
import streamlit as st

# 设置页面
st.set_page_config(page_title="21点 Blackjack", page_icon="🃏", layout="centered")

# 初始化
suits = ["♠", "♥", "♣", "♦"]
ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]

if "game_state" not in st.session_state:
    st.session_state.game_state = None

def card_value(card):
    rank = card[:-1]
    if rank in ["J", "Q", "K"]:
        return 10
    elif rank == "A":
        return 11
    else:
        return int(rank)

def hand_value(hand):
    total = sum(card_value(c) for c in hand)
    aces = sum(1 for c in hand if c.startswith("A"))
    while total > 21 and aces > 0:
        total -= 10
        aces -= 1
    return total

def card_html(card):
    rank = card[:-1]
    suit = card[-1]
    color = "red" if suit in ["♥", "♦"] else "black"
    return f'<span style="font-size:24px; color:{color}; border:1px solid #ccc; padding:8px 12px; border-radius:5px; margin:2px; display:inline-block">{suit}{rank}</span>'

def new_game():
    deck = []
    for suit in suits:
        for rank in ranks:
            deck.append(f"{rank}{suit}")
    random.shuffle(deck)
    return {
        "deck": deck,
        "player": [deck.pop(), deck.pop()],
        "dealer": [deck.pop(), deck.pop()],
        "game_over": False,
        "result": None,
        "reveal": False,
    }

# 标题
st.title("🃏 21 点 Blackjack")
st.markdown("---")

# 按钮
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🆕 新一局", use_container_width=True):
        st.session_state.game_state = new_game()
with col2:
    if st.button("💳 要牌", use_container_width=True):
        gs = st.session_state.game_state
        if gs and not gs["game_over"]:
            gs["player"].append(gs["deck"].pop())
            if hand_value(gs["player"]) > 21:
                gs["game_over"] = True
                gs["result"] = "爆了！你输了..."
                gs["reveal"] = True
with col3:
    if st.button("✋ 停牌", use_container_width=True):
        gs = st.session_state.game_state
        if gs and not gs["game_over"]:
            while hand_value(gs["dealer"]) < 17:
                gs["dealer"].append(gs["deck"].pop())
            gs["game_over"] = True
            gs["reveal"] = True
            p = hand_value(gs["player"])
            d = hand_value(gs["dealer"])
            if d > 21:
                gs["result"] = "庄家爆牌！你赢了！"
            elif p > d:
                gs["result"] = "你赢了！"
            elif p == d:
                gs["result"] = "平局！"
            else:
                gs["result"] = "庄家赢了..."

# 显示
if st.session_state.game_state:
    gs = st.session_state.game_state

    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("🤵 庄家")
        if gs["reveal"]:
            st.markdown(" ".join(card_html(c) for c in gs["dealer"]), unsafe_allow_html=True)
            st.write(f"**点数: {hand_value(gs['dealer'])}**")
        else:
            st.markdown(card_html(gs["dealer"][0]) + " 🂠", unsafe_allow_html=True)
            st.write("**点数: ?**")

    with col_b:
        st.subheader("👤 玩家")
        st.markdown(" ".join(card_html(c) for c in gs["player"]), unsafe_allow_html=True)
        p_val = hand_value(gs["player"])
        color = "green" if p_val == 21 else "red" if p_val > 21 else "black"
        st.markdown(f"**点数: <span style='color:{color}'>{p_val}</span>**", unsafe_allow_html=True)

    if gs["game_over"] and gs["result"]:
        st.markdown("---")
        st.markdown(f"### {gs['result']}")
else:
    st.info("👈 点击「新一局」开始游戏！")