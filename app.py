import streamlit as st
import time
import json
import os
from game import MemoryBoard

st.set_page_config(page_title="Memory Match Game", page_icon="🧩")

st.title("🧩 카드 뒤집기 (Memory Match) 게임")
st.write("같은 그림의 카드 짝을 모두 맞춰보세요!")

# ── Best score helpers ─────────────────────────────────────────────────────────
SCORES_FILE = os.path.join(os.path.dirname(__file__), "scores.json")

def load_best_score(difficulty):
    if os.path.exists(SCORES_FILE):
        try:
            with open(SCORES_FILE, "r") as f:
                data = json.load(f)
            if "best_turns" in data:  # Legacy format
                data = {"Easy": data}
            diff_data = data.get(difficulty, {})
            return diff_data.get("best_turns", None), diff_data.get("best_time", None)
        except:
            return None, None
    return None, None

def save_best_score(difficulty, turns, elapsed):
    data = {}
    if os.path.exists(SCORES_FILE):
        try:
            with open(SCORES_FILE, "r") as f:
                data = json.load(f)
            if "best_turns" in data:  # Legacy format
                data = {"Easy": data}
        except:
            pass
            
    best_turns, best_time = load_best_score(difficulty)
    updated = False
    if best_turns is None or turns < best_turns or (turns == best_turns and elapsed < best_time):
        data[difficulty] = {"best_turns": turns, "best_time": elapsed}
        with open(SCORES_FILE, "w") as f:
            json.dump(data, f)
        updated = True
    return updated

# ── Session state ──────────────────────────────────────────────────────────────
if 'difficulty' not in st.session_state:
    st.session_state.difficulty = "Easy"

if 'board' not in st.session_state:
    st.session_state.board = MemoryBoard(st.session_state.difficulty)
    st.session_state.flipped_indices = []
    st.session_state.matched_indices = []
    st.session_state.turns = 0
    st.session_state.show_preview = True
    st.session_state.start_time = None

def reset_game(difficulty=None):
    if difficulty is not None:
        st.session_state.difficulty = difficulty
    st.session_state.board = MemoryBoard(st.session_state.difficulty)
    st.session_state.flipped_indices = []
    st.session_state.matched_indices = []
    st.session_state.turns = 0
    st.session_state.show_preview = True
    st.session_state.start_time = None
    if 'final_time' in st.session_state:
        del st.session_state.final_time
    if 'new_record' in st.session_state:
        del st.session_state.new_record

# ── Sidebar Configuration ──────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ 설정")
    new_difficulty = st.selectbox(
        "난이도 선택", 
        ["Easy", "Normal", "Hard"], 
        index=["Easy", "Normal", "Hard"].index(st.session_state.difficulty)
    )
    if new_difficulty != st.session_state.difficulty:
        reset_game(new_difficulty)
        st.rerun()

# ── UI Controls ────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns([2, 2, 2])
with col1:
    st.metric("턴 (시도 횟수)", st.session_state.turns)
with col2:
    if st.session_state.start_time is not None:
        if len(st.session_state.matched_indices) == st.session_state.board.total_cards:
            elapsed = st.session_state.get('final_time', int(time.time() - st.session_state.start_time))
            st.session_state.final_time = elapsed
        else:
            elapsed = int(time.time() - st.session_state.start_time)
        st.metric("진행 시간", f"{elapsed}초")
    else:
        st.metric("진행 시간", "0초")
with col3:
    if st.button("🔄 게임 초기화", use_container_width=True):
        reset_game()
        st.rerun()

# ── Best score display ─────────────────────────────────────────────────────────
best_turns, best_time = load_best_score(st.session_state.difficulty)
if best_turns is not None:
    st.info(f"🏆 최고 기록: **{best_turns} 턴 / {best_time}초**")
else:
    st.info("🏆 최고 기록: 아직 없습니다. 첫 번째 도전자가 되어보세요!")

st.divider()

# ── Matching logic ─────────────────────────────────────────────────────────────
if len(st.session_state.flipped_indices) == 2:
    idx1, idx2 = st.session_state.flipped_indices
    card1 = st.session_state.board.get_card(idx1)
    card2 = st.session_state.board.get_card(idx2)
    if card1.symbol == card2.symbol:
        st.session_state.matched_indices.extend([idx1, idx2])
        st.session_state.flipped_indices = []
    else:
        pass

# ── Board rendering ────────────────────────────────────────────────────────────
board_container = st.empty()

if st.session_state.show_preview:
    preview_time = {"Easy": 5, "Normal": 7, "Hard": 10}.get(st.session_state.difficulty, 5)
    with board_container.container():
        cols = st.columns(st.session_state.board.cols)
        for i in range(st.session_state.board.total_cards):
            card = st.session_state.board.get_card(i)
            with cols[i % st.session_state.board.cols]:
                st.button(card.symbol, key=f"preview_{i}", disabled=True, use_container_width=True)
    with st.spinner(f"👀 {preview_time}초 동안 카드의 위치를 잘 기억하세요!"):
        time.sleep(preview_time)
    st.session_state.show_preview = False
    st.session_state.start_time = time.time()
    st.rerun()

else:
    with board_container.container():
        cols = st.columns(st.session_state.board.cols)
        for i in range(st.session_state.board.total_cards):
            card = st.session_state.board.get_card(i)
            is_flipped = i in st.session_state.flipped_indices
            is_matched = i in st.session_state.matched_indices
            with cols[i % st.session_state.board.cols]:
                if is_matched:
                    st.button(f"✅ {card.symbol}", key=f"matched_{i}", disabled=True, use_container_width=True)
                elif is_flipped:
                    st.button(card.symbol, key=f"flipped_{i}", disabled=True, use_container_width=True)
                else:
                    if st.button("❓", key=f"hidden_{i}", use_container_width=True):
                        if len(st.session_state.flipped_indices) == 2:
                            st.session_state.flipped_indices = []
                        st.session_state.flipped_indices.append(i)
                        if len(st.session_state.flipped_indices) == 2:
                            st.session_state.turns += 1
                        st.rerun()

st.divider()

# ── Victory check ──────────────────────────────────────────────────────────────
if len(st.session_state.matched_indices) == st.session_state.board.total_cards:
    final_time = st.session_state.get('final_time', 0)
    # Save best score (only once per win)
    if 'new_record' not in st.session_state:
        is_new_record = save_best_score(st.session_state.difficulty, st.session_state.turns, final_time)
        st.session_state.new_record = is_new_record

    if st.session_state.new_record:
        st.success(f"🥇 새 최고 기록! {st.session_state.turns} 턴, {final_time}초 만에 모든 카드를 다 맞추셨습니다!")
    else:
        st.success(f"🎉 축하합니다! {st.session_state.turns} 턴, {final_time}초 만에 모든 카드를 다 맞추셨습니다!")
    st.balloons()
