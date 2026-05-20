import random
import streamlit as st

st.set_page_config(page_title="扫雷", page_icon="💣", layout="centered")

# 初始化
if "game" not in st.session_state:
    st.session_state.game = None

class MinesweeperGame:
    def __init__(self, w, h, mines):
        self.w = w
        self.h = h
        self.mines = mines
        self.board = [[' ' for _ in range(w)] for _ in range(h)]
        self.mine_map = [[False for _ in range(w)] for _ in range(h)]
        self.revealed = [[False for _ in range(w)] for _ in range(h)]
        self.flagged = [[False for _ in range(w)] for _ in range(h)]
        self.game_over = False
        self.won = False
        self.first_click = True

    def place_mines(self, sx, sy):
        positions = []
        for y in range(self.h):
            for x in range(self.w):
                if abs(x-sx) > 1 or abs(y-sy) > 1:
                    positions.append((x, y))
        random.shuffle(positions)
        for i in range(min(self.mines, len(positions))):
            x, y = positions[i]
            self.mine_map[y][x] = True

    def count(self, x, y):
        c = 0
        for dy in [-1,0,1]:
            for dx in [-1,0,1]:
                if dx==0 and dy==0: continue
                nx, ny = x+dx, y+dy
                if 0<=nx<self.w and 0<=ny<self.h and self.mine_map[ny][nx]:
                    c += 1
        return c

    def reveal(self, x, y):
        if not (0<=x<self.w and 0<=y<self.h): return
        if self.revealed[y][x] or self.flagged[y][x]: return
        if self.first_click:
            self.first_click = False
            self.place_mines(x, y)
        self.revealed[y][x] = True
        if self.mine_map[y][x]:
            self.game_over = True
            return
        if self.count(x, y) == 0:
            for dy in [-1,0,1]:
                for dx in [-1,0,1]:
                    if dx==0 and dy==0: continue
                    self.reveal(x+dx, y+dy)
        if sum(sum(row) for row in self.revealed) == self.w*self.h - self.mines:
            self.won = True

    def flag(self, x, y):
        if not (0<=x<self.w and 0<=y<self.h): return
        if self.revealed[y][x]: return
        self.flagged[y][x] = not self.flagged[y][x]

def new_game(diff):
    if diff == "初级":
        return MinesweeperGame(9, 9, 10)
    elif diff == "中级":
        return MinesweeperGame(16, 16, 40)
    else:
        return MinesweeperGame(30, 16, 99)

# UI
st.title("💣 扫 雷")

col1, col2, col3 = st.columns([1,1,1])
with col1:
    diff = st.selectbox("难度", ["初级", "中级", "高级"], index=0)
with col2:
    if st.button("🆕 新游戏", use_container_width=True):
        st.session_state.game = new_game(diff)
        st.rerun()

if st.session_state.game is None:
    st.session_state.game = new_game("初级")

game = st.session_state.game

# 游戏信息
col_a, col_b, col_c = st.columns(3)
with col_a:
    st.metric("💣 地雷", game.mines)
with col_b:
    flags = sum(sum(row) for row in game.flagged)
    st.metric("🚩 旗子", f"{flags}/{game.mines}")
with col_c:
    revealed = sum(sum(row) for row in game.revealed)
    total = game.w * game.h
    st.metric("📊 进度", f"{revealed}/{total - game.mines}")

# 游戏结束提示
if game.game_over:
    st.error("💥 踩到地雷了！游戏结束！")
    if st.button("重新开始"):
        st.session_state.game = new_game(diff)
        st.rerun()
elif game.won:
    st.success("🎉 恭喜你赢了！")
    if st.button("再来一局"):
        st.session_state.game = new_game(diff)
        st.rerun()

# 游戏面板
st.markdown("---")

# CSS 美化
st.markdown("""
<style>
    .mine-btn {
        width: 40px;
        height: 40px;
        padding: 0;
        font-size: 16px;
        text-align: center;
        line-height: 40px;
        border: 1px solid #999;
        border-radius: 3px;
        cursor: pointer;
    }
    .mine-btn:active {
        transform: scale(0.95);
    }
</style>
""", unsafe_allow_html=True)

# 绘制棋盘
for y in range(game.h):
    cols = st.columns(game.w)
    for x in range(game.w):
        with cols[x]:
            cell = game.board[y][x]
            revealed = game.revealed[y][x]
            flagged = game.flagged[y][x]

            if game.game_over and game.mine_map[y][x]:
                st.markdown('<div class="mine-btn" style="background:#ff4444;">💣</div>', unsafe_allow_html=True)
            elif flagged:
                if st.button("🚩", key=f"f_{y}_{x}", use_container_width=True):
                    game.flag(x, y)
                    st.rerun()
            elif not revealed:
                if st.button("⬜", key=f"r_{y}_{x}", use_container_width=True):
                    game.reveal(x, y)
                    st.rerun()
            else:
                cnt = game.count(x, y)
                if cnt == 0:
                    st.markdown('<div class="mine-btn" style="background:#ddd;"> </div>', unsafe_allow_html=True)
                else:
                    colors = ["", "blue", "green", "red", "darkblue", "darkred", "teal", "black", "gray"]
                    color = colors[cnt] if cnt < len(colors) else "black"
                    st.markdown(f'<div class="mine-btn" style="background:#eee;color:{color};font-weight:bold;">{cnt}</div>', unsafe_allow_html=True)