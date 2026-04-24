import tkinter as tk
import random
import time
from PIL import Image, ImageTk
import os

ROWS = 4
COLS = 6
DELAY = 800
MAX_MOVES = 30
MAX_TIME = 60  # seconds

class MemoryAI:
    def __init__(self, level):
        self.level = level
        self.memory = {}
        self.matched = set()

    def remember(self, value, pos):
        if self.level == "easy":
            return

        if value not in self.memory:
            self.memory[value] = []
        if pos not in self.memory[value]:
            self.memory[value].append(pos)

    def get_known_pair(self):
        for value, positions in self.memory.items():
            if len(positions) == 2:
                p1, p2 = positions
                if p1 not in self.matched and p2 not in self.matched:
                    return p1, p2
        return None

    def choose_move(self, available):

        # 🟢 EASY 
        if self.level == "easy":
            p1 = random.choice(available)
            p2 = random.choice([p for p in available if p != p1])
            return p1, p2

        # 🟡 MEDIUM
        if self.level == "medium" and random.random() < 0.3:
            self.memory.clear()

        # 🔴 HARD 
        pair = self.get_known_pair()
        if pair:
            return pair

        for value, positions in self.memory.items():
            if len(positions) == 1:
                known_pos = positions[0]
                if known_pos in available:
                    choices = [p for p in available if p != known_pos]
                    if choices:
                        return known_pos, random.choice(choices)
                    
        seen_positions = []
        for positions in self.memory.values():
            for p in positions:
                if p in available:
                    seen_positions.append(p)

        if seen_positions:
            p1 = random.choice(seen_positions)
        else:
            p1 = random.choice(available)

        p2 = random.choice([p for p in available if p != p1])

        return p1, p2


class MainMenu:
    def __init__(self, root):
        self.root = root
        self.root.title("Memory Game")
        self.root.configure(bg="#2c3e50")
        
        self.main_frame = tk.Frame(root, bg="#2c3e50")
        self.main_frame.pack(expand=True, pady=100)

        title = tk.Label(self.main_frame, text="MEMORY GAME", 
                        font=("Arial", 40, "bold"), 
                        fg="#ecf0f1", bg="#2c3e50")
        title.pack(pady=40)
        
        btn_style = {"font": ("Arial", 20, "bold"), "width": 15, "pady": 10}
        
        ai_btn = tk.Button(self.main_frame, text="🤖 AI MODE", 
                        bg="#e74c3c", fg="white", 
                          command=self.ai_mode, **btn_style)
        ai_btn.pack(pady=15)
        
        human_btn = tk.Button(self.main_frame, text="👤 HUMAN MODE", 
                            bg="#3498db", fg="white", 
                             command=self.human_mode, **btn_style)
        human_btn.pack(pady=15)
        
    def ai_mode(self):
        self.main_frame.destroy()
        self.show_ai_difficulty()
        
    def show_ai_difficulty(self):
        self.diff_frame = tk.Frame(self.root, bg="#2c3e50")
        self.diff_frame.pack(expand=True, pady=100)
        
        title = tk.Label(self.diff_frame, text="Select Difficulty", 
                        font=("Arial", 30, "bold"), 
                        fg="#ecf0f1", bg="#2c3e50")
        title.pack(pady=40)
        
        btn_style = {"font": ("Arial", 18, "bold"), "width": 12, "pady": 8}
        
        easy_btn = tk.Button(self.diff_frame, text="EASY", 
                            bg="#2ecc71", fg="white",
                            command=lambda: self.start_ai_game("easy"), **btn_style)
        easy_btn.pack(pady=10)
        
        medium_btn = tk.Button(self.diff_frame, text="MEDIUM", 
                            bg="#f39c12", fg="white",
                              command=lambda: self.start_ai_game("medium"), **btn_style)
        medium_btn.pack(pady=10)
        
        hard_btn = tk.Button(self.diff_frame, text="HARD", 
                            bg="#e74c3c", fg="white",
                            command=lambda: self.start_ai_game("hard"), **btn_style)
        hard_btn.pack(pady=10)
        
    def start_ai_game(self, level):
        self.diff_frame.destroy()
        MemoryGame(self.root, level, mode="ai")
        
    def human_mode(self):
        self.main_frame.destroy()
        MemoryGame(self.root, None, mode="human")


class MemoryGame:
    def __init__(self, root, level, mode):
        self.root = root
        self.level = level
        self.mode = mode
        self.moves = 0
        self.time_remaining = MAX_TIME if mode == "human" else 0
        self.timer_running = True
        self.start_time = time.time()
        self.first_selection = None
        self.second_selection = None
        self.waiting = False
        self.matched_pairs = set()
        
        self.ai = None
        self.ai_move_pending = False
        
        self.root.configure(bg="#34495e")
        
        self.game_frame = tk.Frame(root, bg="#34495e")
        self.game_frame.pack(pady=10)
        
        self.info_frame = tk.Frame(self.game_frame, bg="#34495e")
        self.info_frame.grid(row=0, column=0, columnspan=6, pady=10)
        
        if mode == "ai":
            self.status_label = tk.Label(self.info_frame, 
                                        text=f"AI MODE - {level.upper()}", 
                                        font=("Arial", 18, "bold"), 
                                        fg="#ecf0f1", bg="#34495e")
            self.move_label = tk.Label(self.info_frame, 
                                    text=f"Moves: {self.moves}", 
                                    font=("Arial", 14), 
                                    fg="#ecf0f1", bg="#34495e")
            self.timer_label = tk.Label(self.info_frame, 
                                    text="Time: 0s", 
                                    font=("Arial", 14), 
                                    fg="#ecf0f1", bg="#34495e")
        else:  
            self.status_label = tk.Label(self.info_frame, 
                                        text="HUMAN MODE", 
                                        font=("Arial", 18, "bold"), 
                                        fg="#ecf0f1", bg="#34495e")
            self.move_label = tk.Label(self.info_frame, 
                                    text=f"Moves left: {MAX_MOVES - self.moves}", 
                                    font=("Arial", 14), 
                                    fg="#e74c3c", bg="#34495e")
            self.timer_label = tk.Label(self.info_frame, 
                                    text=f"Time left: {MAX_TIME}s", 
                                    font=("Arial", 14), 
                                    fg="#e74c3c", bg="#34495e")
        
        self.status_label.grid(row=0, column=0, columnspan=6, pady=5)
        self.move_label.grid(row=1, column=0, columnspan=3, pady=5)
        self.timer_label.grid(row=1, column=3, columnspan=3, pady=5)
        
        self.done_label = tk.Label(self.info_frame, text="DONE!", 
                                font=("Arial", 24, "bold"), 
                                fg="#2ecc71", bg="#34495e")
        
        self.load_images()
        self.setup_board()
        
        if mode == "human":
            self.update_timer_human()
        else:
            self.update_timer_ai()

        if mode == "ai":
            self.ai = MemoryAI(level)
            self.root.after(1000, self.ai_play)
    
    def load_images(self):
        self.images = {}
        self.revealed = {}
        
        for i in range(1, (ROWS * COLS // 2) + 1):
            img = Image.new("RGB", (100, 100), color=tuple(random.randint(0, 255) for _ in range(3)))
            img_path = os.path.join(r"C:\Users\dell\OneDrive\Desktop\AI 1\AI 1\AI Images", f"{i}.jpg")
            if os.path.exists(img_path):
                img = Image.open(img_path).resize((100, 100))
            self.images[i] = ImageTk.PhotoImage(img)

        back = Image.new("RGB", (100, 100), color="#7f8c8d")
        self.back_img = ImageTk.PhotoImage(back)
    
    def setup_board(self):
        self.buttons = []
        self.board = {}
        self.card_states = {}  
        
        values = list(range(1, (ROWS * COLS // 2) + 1)) * 2
        random.shuffle(values)
        
        self.available = list(range(ROWS * COLS))
        
        index = 0
        for r in range(ROWS):
            for c in range(COLS):
                btn = tk.Button(self.game_frame, image=self.back_img,
                            command=lambda idx=index: self.on_card_click(idx))
                btn.grid(row=r + 2, column=c, padx=5, pady=5)
                self.buttons.append(btn)
                self.board[index] = values[index]
                self.card_states[index] = 'hidden'
                index += 1
    
    def on_card_click(self, idx):
        if (self.waiting or self.card_states[idx] in ['revealed', 'matched'] or 
            (self.mode == "human" and (self.moves >= MAX_MOVES or self.time_remaining <= 0))):
            return
        
        self.reveal_card(idx)
        
        if self.first_selection is None:
            self.first_selection = idx
        elif self.second_selection is None and idx != self.first_selection:
            self.second_selection = idx
            self.moves += 1
            self.update_move_display()
            self.check_match()
    
    def reveal_card(self, idx):
        """Reveal a single card"""
        value = self.board[idx]
        self.buttons[idx].config(image=self.images[value], state="disabled")
        self.card_states[idx] = 'revealed'
    
    def hide_card(self, idx):
        """Hide a single card"""
        self.buttons[idx].config(image=self.back_img, state="normal")
        self.card_states[idx] = 'hidden'
    
    def check_match(self):
        """Check if the two selected cards match"""
        val1 = self.board[self.first_selection]
        val2 = self.board[self.second_selection]
        
        if val1 == val2:
            self.card_states[self.first_selection] = 'matched'
            self.card_states[self.second_selection] = 'matched'
            self.matched_pairs.add(val1)
            
            self.first_selection = None
            self.second_selection = None
            
            if len(self.matched_pairs) == (ROWS * COLS // 2):
                self.game_over(win=True)
        else:
            self.waiting = True
            self.root.after(DELAY, self.reset_selection)
    
    def reset_selection(self):
        """Hide the two selected cards"""
        if self.first_selection is not None and self.card_states[self.first_selection] == 'revealed':
            self.hide_card(self.first_selection)
        if self.second_selection is not None and self.card_states[self.second_selection] == 'revealed':
            self.hide_card(self.second_selection)
        
        self.first_selection = None
        self.second_selection = None
        self.waiting = False

        if self.mode == "ai" and not self.ai_move_pending:
            self.ai_play()
    
    def update_move_display(self):
        if self.mode == "human":
            moves_left = MAX_MOVES - self.moves
            self.move_label.config(text=f"Moves left: {moves_left}")
            if moves_left <= 0:
                self.game_over(win=False)
        else:
            self.move_label.config(text=f"Moves: {self.moves}")
    
    def update_timer_ai(self):
        if self.timer_running and self.mode == "ai":
            elapsed = int(time.time() - self.start_time)
            self.timer_label.config(text=f"Time: {elapsed}s")
            self.root.after(1000, self.update_timer_ai)
    
    def update_timer_human(self):
        if self.timer_running and self.mode == "human" and self.time_remaining > 0:
            self.time_remaining -= 1
            self.timer_label.config(text=f"Time left: {self.time_remaining}s")
            if self.time_remaining <= 0:
                self.game_over(win=False)
            else:
                self.root.after(1000, self.update_timer_human)
    
    def game_over(self, win=True):
        """End the game"""
        self.timer_running = False
        self.waiting = True  
        
        if win:
            status_text = "🎉 YOU WON! 🎉"
            self.status_label.config(text=status_text, fg="#2ecc71")
            self.done_label.grid(row=2, column=0, columnspan=6, pady=10)
        else:
            status_text = "💀 GAME OVER 💀"
            self.status_label.config(text=status_text, fg="#e74c3c")

        for btn in self.buttons:
            btn.config(state="disabled")
    
    def ai_play(self):
        """AI makes a move"""
        if self.mode != "ai" or self.waiting or not self.timer_running:
            return

        if len(self.matched_pairs) == (ROWS * COLS // 2):
            return

        available = [i for i in range(ROWS * COLS) 
                    if self.card_states[i] == 'hidden']
        
        if not available:
            return
        
        self.ai_move_pending = True
        
        # Choose move
        p1, p2 = self.ai.choose_move(available)
        
        # Reveal first card
        self.reveal_card(p1)
        self.root.update()
        time.sleep(0.3)
        
        # Reveal second card
        self.reveal_card(p2)
        self.root.update()
        time.sleep(0.3)
        
        # Check if they match
        val1 = self.board[p1]
        val2 = self.board[p2]
        
        # Remember for AI
        self.ai.remember(val1, p1)
        self.ai.remember(val2, p2)
        
        self.moves += 1
        self.update_move_display()
        
        if val1 == val2:
            # Match found
            self.card_states[p1] = 'matched'
            self.card_states[p2] = 'matched'
            self.matched_pairs.add(val1)
            self.ai.matched.add(p1)
            self.ai.matched.add(p2)
            
            if len(self.matched_pairs) == (ROWS * COLS // 2):
                self.game_over(win=True)
                self.ai_move_pending = False
                return
        else:
            # No match, hide after delay
            self.root.after(DELAY, lambda: self.hide_ai_cards(p1, p2))
            self.ai_move_pending = False
            return
        
        self.ai_move_pending = False
        self.root.after(DELAY, self.ai_play)
    
    def hide_ai_cards(self, p1, p2):
        """Hide AI's cards after mismatch"""
        if self.card_states[p1] == 'revealed':
            self.hide_card(p1)
        if self.card_states[p2] == 'revealed':
            self.hide_card(p2)
        self.ai_play()


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Memory Game")
    root.geometry("800x700")
    root.configure(bg="#2c3e50")
    MainMenu(root)
    root.mainloop()