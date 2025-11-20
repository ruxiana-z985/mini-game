import pygame
import math
import random
from enum import Enum

pygame.init()

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# Colors
BG_DARK = (20, 20, 30)
BG_PANEL = (35, 35, 50)
COLOR_PRIMARY = (100, 200, 255)
COLOR_SUCCESS = (100, 255, 150)
COLOR_ERROR = (255, 100, 100)
COLOR_WARNING = (255, 200, 80)
COLOR_TEXT = (255, 255, 255)
COLOR_MUTED = (150, 150, 170)

class GameState(Enum):
    MENU = 1
    LEVEL1 = 2
    LEVEL2 = 3
    LEVEL3 = 4

# ============ LEVEL 1: BUG FIX THE MONSTER ============

class SteelBar:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)

    def draw(self, screen):
        pygame.draw.rect(screen, (100, 100, 120), self.rect, 3)
        pygame.draw.rect(screen, (80, 80, 100), self.rect)

class Level1:
    def __init__(self):
        self.monster_x = 600
        self.monster_y = 400
        self.bars = []
        self.num_bars = random.randint(2, 5)
        self.setup_bars()
        self.editor_active = False
        self.editor_text = ""
        self.cursor_pos = 0
        self.message = ""
        self.message_timer = 0
        self.current_challenge = self.get_random_challenge()
        
    def setup_bars(self):
        angles = [i * (360 / self.num_bars) for i in range(self.num_bars)]
        for angle in angles:
            rad = math.radians(angle)
            x = self.monster_x + math.cos(rad) * 150
            y = self.monster_y + math.sin(rad) * 150
            bar = SteelBar(x - 20, y - 10, 40, 20)
            self.bars.append(bar)
    
    def get_random_challenge(self):
        challenges = [
            {"code": "for i in range(10)", "fix": "for i in range(10):", "hint": "Add ':' at the end"},
            {"code": "if x = 5", "fix": "if x == 5:", "hint": "Use == not =, add ':'"},
            {"code": "print nam", "fix": "print(name)", "hint": "Add parentheses, fix typo"},
            {"code": "def greet(", "fix": "def greet():", "hint": "Add ')' and ':'"},
            {"code": "x = '5' + 10", "fix": "x = int('5') + 10", "hint": "Convert string to int"},
        ]
        return random.choice(challenges)
    
    def handle_key(self, key):
        if key == "backspace":
            if self.cursor_pos > 0:
                self.editor_text = self.editor_text[:self.cursor_pos - 1] + self.editor_text[self.cursor_pos:]
                self.cursor_pos -= 1
        elif key == "delete":
            if self.cursor_pos < len(self.editor_text):
                self.editor_text = self.editor_text[:self.cursor_pos] + self.editor_text[self.cursor_pos + 1:]
        elif key == "left":
            if self.cursor_pos > 0:
                self.cursor_pos -= 1
        elif key == "right":
            if self.cursor_pos < len(self.editor_text):
                self.cursor_pos += 1
        elif len(key) == 1:
            self.editor_text = self.editor_text[:self.cursor_pos] + key + self.editor_text[self.cursor_pos:]
            self.cursor_pos += 1
    
    def check_answer(self):
        if self.editor_text.strip() == self.current_challenge["fix"]:
            self.message = "Correct! Steel bar destroyed!"
            self.message_timer = 60
            if self.bars:
                self.bars.pop(0)
            self.editor_active = False
            self.editor_text = ""
            self.cursor_pos = 0
            if not self.bars:
                return "WIN"
            self.current_challenge = self.get_random_challenge()
            return "CORRECT"
        else:
            self.message = "Wrong! Try again."
            self.message_timer = 40
            return "WRONG"
    
    def draw(self, screen):
        screen.fill(BG_DARK)
        
        # Draw monster
        pygame.draw.circle(screen, COLOR_WARNING, (self.monster_x, self.monster_y), 50)
        pygame.draw.circle(screen, (0, 0, 0), (self.monster_x - 15, self.monster_y - 10), 8)
        pygame.draw.circle(screen, (0, 0, 0), (self.monster_x + 15, self.monster_y - 10), 8)
        
        # Draw bars
        for bar in self.bars:
            bar.draw(screen)
        
        font_large = pygame.font.Font(None, 36)
        font_normal = pygame.font.Font(None, 24)
        
        title = font_large.render("LEVEL 1: Destroy the Monster!", True, COLOR_PRIMARY)
        screen.blit(title, (50, 50))
        
        bars_left = font_normal.render(f"Steel Bars Left: {len(self.bars)}", True, COLOR_TEXT)
        screen.blit(bars_left, (50, 100))
        
        hint = font_normal.render(f"Press C to fix a bug and break a bar! Hint: {self.current_challenge['hint']}", True, COLOR_SUCCESS)
        screen.blit(hint, (50, 150))
        
        if self.message_timer > 0:
            color = COLOR_SUCCESS if "Correct" in self.message else COLOR_ERROR
            msg = font_large.render(self.message, True, color)
            screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, 250))
            self.message_timer -= 1
        
        if self.editor_active:
            self.draw_editor(screen)
        
        return None
    
    def draw_editor(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        editor_w, editor_h = 600, 350
        editor_x = (SCREEN_WIDTH - editor_w) // 2
        editor_y = (SCREEN_HEIGHT - editor_h) // 2
        
        pygame.draw.rect(screen, BG_PANEL, (editor_x, editor_y, editor_w, editor_h))
        pygame.draw.rect(screen, COLOR_PRIMARY, (editor_x, editor_y, editor_w, editor_h), 3)
        
        font = pygame.font.Font(None, 26)
        
        label = font.render("Fix this bug:", True, COLOR_TEXT)
        screen.blit(label, (editor_x + 20, editor_y + 20))
        
        code = font.render(f"  {self.current_challenge['code']}", True, COLOR_MUTED)
        screen.blit(code, (editor_x + 20, editor_y + 60))
        
        input_box = pygame.Rect(editor_x + 20, editor_y + 120, editor_w - 40, 50)
        pygame.draw.rect(screen, (50, 50, 70), input_box)
        pygame.draw.rect(screen, COLOR_PRIMARY, input_box, 2)
        
        text = font.render(self.editor_text, True, COLOR_TEXT)
        screen.blit(text, (input_box.x + 10, input_box.y + 15))
        
        cursor_x = input_box.x + 10 + font.size(self.editor_text[:self.cursor_pos])[0]
        cursor = font.render("_", True, COLOR_PRIMARY)
        if pygame.time.get_ticks() // 500 % 2:
            screen.blit(cursor, (cursor_x, input_box.y + 15))
        
        submit = font.render("ENTER: Submit | ESC: Close", True, COLOR_SUCCESS)
        screen.blit(submit, (editor_x + 20, editor_y + editor_h - 40))

# ============ LEVEL 2: SCARECROW DEFENSE ============

class Bird:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 2  # Slightly slower birds
        self.radius = 12
    
    def update(self):
        self.y += self.speed
    
    def draw(self, screen):
        pygame.draw.circle(screen, COLOR_ERROR, (self.x, self.y), self.radius)
        pygame.draw.polygon(screen, (200, 100, 50), [(self.x - 8, self.y + 5), (self.x + 8, self.y + 5), (self.x, self.y + 12)])

class Corn:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.alive = True
    
    def draw(self, screen):
        if self.alive:
            pygame.draw.circle(screen, (255, 200, 0), (self.x, self.y), 10)
            pygame.draw.rect(screen, (100, 150, 0), (self.x - 3, self.y + 5, 6, 15))

class Level2:
    def __init__(self):
        self.scarecrow_x = 600
        self.scarecrow_y = 100
        self.corns = [Corn(550, 650), Corn(600, 650), Corn(650, 650)]
        self.birds = []
        self.spawn_timer = 0
        self.spawn_interval = 240  # Increased from 120 to 240 (4 seconds)
        self.editor_active = False
        self.editor_text = ""
        self.cursor_pos = 0
        self.message = ""
        self.message_timer = 0
        self.score = 0
        self.current_code = self.get_random_code()
    
    def get_random_code(self):
        codes = [
            {"code": "x = 5\ny = 3\nprint(x + y)", "output": "8"},
            {"code": "x = 10\nprint(x * 2)", "output": "20"},
            {"code": "x = 'hello'\nprint(len(x))", "output": "5"},
            {"code": "for i in range(3):\n    pass\nprint(i)", "output": "2"},
            {"code": "x = [1, 2, 3]\nprint(x[1])", "output": "2"},
            {"code": "x = 7\nif x > 5:\n    print('big')", "output": "big"},
        ]
        return random.choice(codes)
    
    def handle_key(self, key):
        if key == "backspace":
            if self.cursor_pos > 0:
                self.editor_text = self.editor_text[:self.cursor_pos - 1] + self.editor_text[self.cursor_pos:]
                self.cursor_pos -= 1
        elif key == "delete":
            if self.cursor_pos < len(self.editor_text):
                self.editor_text = self.editor_text[:self.cursor_pos] + self.editor_text[self.cursor_pos + 1:]
        elif key == "left":
            if self.cursor_pos > 0:
                self.cursor_pos -= 1
        elif key == "right":
            if self.cursor_pos < len(self.editor_text):
                self.cursor_pos += 1
        elif len(key) == 1:
            self.editor_text = self.editor_text[:self.cursor_pos] + key + self.editor_text[self.cursor_pos:]
            self.cursor_pos += 1
    
    def check_answer(self):
        if self.editor_text.strip() == self.current_code["output"]:
            self.message = "Correct! Bird hit!"
            self.message_timer = 60
            if self.birds:
                self.birds.pop(0)
            self.score += 10
            self.editor_active = False
            self.editor_text = ""
            self.cursor_pos = 0
            self.current_code = self.get_random_code()
            return "CORRECT"
        else:
            self.message = "Wrong! Try again."
            self.message_timer = 40
            return "WRONG"
    
    def update(self):
        self.spawn_timer += 1
        if self.spawn_timer > self.spawn_interval:
            self.birds.append(Bird(random.randint(400, 800), 50))
            self.spawn_timer = 0
        
        for bird in self.birds[:]:
            bird.update()
            if bird.y > 700:
                self.birds.remove(bird)
                alive_corns = [c for c in self.corns if c.alive]
                if alive_corns:
                    alive_corns[0].alive = False
    
    def draw(self, screen):
        screen.fill(BG_DARK)
        
        # Draw scarecrow
        pygame.draw.line(screen, (139, 69, 19), (self.scarecrow_x, self.scarecrow_y), (self.scarecrow_x, self.scarecrow_y + 100), 8)
        pygame.draw.circle(screen, (200, 160, 120), (self.scarecrow_x, self.scarecrow_y - 20), 15)
        pygame.draw.line(screen, (139, 69, 19), (self.scarecrow_x - 40, self.scarecrow_y + 20), (self.scarecrow_x + 40, self.scarecrow_y + 20), 6)
        
        # Draw birds
        for bird in self.birds:
            bird.draw(screen)
        
        # Draw corns
        for corn in self.corns:
            corn.draw(screen)
        
        font_large = pygame.font.Font(None, 36)
        font_normal = pygame.font.Font(None, 24)
        
        title = font_large.render("LEVEL 2: Predict the Output!", True, COLOR_PRIMARY)
        screen.blit(title, (50, 50))
        
        alive_corns = len([c for c in self.corns if c.alive])
        status = font_normal.render(f"Corns Left: {alive_corns} | Score: {self.score}", True, COLOR_TEXT)
        screen.blit(status, (50, 100))
        
        birds_left = font_normal.render(f"Birds: {len(self.birds)}", True, COLOR_TEXT)
        screen.blit(birds_left, (50, 140))
        
        hint = font_normal.render("Press C to predict code output and hit a bird!", True, COLOR_SUCCESS)
        screen.blit(hint, (50, 180))
        
        if self.message_timer > 0:
            color = COLOR_SUCCESS if "Correct" in self.message else COLOR_ERROR
            msg = font_large.render(self.message, True, color)
            screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, 250))
            self.message_timer -= 1
        
        if self.editor_active:
            self.draw_editor(screen)
        
        return None
    
    def draw_editor(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        editor_w, editor_h = 650, 450
        editor_x = (SCREEN_WIDTH - editor_w) // 2
        editor_y = (SCREEN_HEIGHT - editor_h) // 2
        
        pygame.draw.rect(screen, BG_PANEL, (editor_x, editor_y, editor_w, editor_h))
        pygame.draw.rect(screen, COLOR_PRIMARY, (editor_x, editor_y, editor_w, editor_h), 3)
        
        font = pygame.font.Font(None, 24)
        
        label = font.render("What is the output of this code?", True, COLOR_TEXT)
        screen.blit(label, (editor_x + 20, editor_y + 20))
        
        y_offset = editor_y + 70
        for line in self.current_code["code"].split("\n"):
            code_line = font.render(line, True, COLOR_MUTED)
            screen.blit(code_line, (editor_x + 40, y_offset))
            y_offset += 30
        
        input_box = pygame.Rect(editor_x + 20, y_offset + 30, editor_w - 40, 50)
        pygame.draw.rect(screen, (50, 50, 70), input_box)
        pygame.draw.rect(screen, COLOR_PRIMARY, input_box, 2)
        
        text = font.render(self.editor_text, True, COLOR_TEXT)
        screen.blit(text, (input_box.x + 10, input_box.y + 15))
        
        cursor_x = input_box.x + 10 + font.size(self.editor_text[:self.cursor_pos])[0]
        cursor = font.render("_", True, COLOR_PRIMARY)
        if pygame.time.get_ticks() // 500 % 2:
            screen.blit(cursor, (cursor_x, input_box.y + 15))
        
        submit = font.render("ENTER: Submit | ESC: Close", True, COLOR_SUCCESS)
        screen.blit(submit, (editor_x + 20, editor_y + editor_h - 40))

# ============ LEVEL 3: HANGMAN CODE CHALLENGE ============

class HangmanFigure:
    def __init__(self):
        self.parts = ["head", "torso", "left_arm", "right_arm", "left_leg", "right_leg"]
        self.lost_parts = []
    
    def remove_part(self):
        if len(self.lost_parts) < len(self.parts):
            self.lost_parts.append(self.parts[len(self.lost_parts)])
            return True
        return False
    
    def is_game_over(self):
        return len(self.lost_parts) >= len(self.parts)
    
    def draw(self, screen):
        # Draw gallows
        pygame.draw.line(screen, COLOR_TEXT, (900, 600), (900, 300), 4)
        pygame.draw.line(screen, COLOR_TEXT, (900, 300), (1050, 300), 4)
        pygame.draw.line(screen, COLOR_TEXT, (1050, 300), (1050, 330), 4)
        pygame.draw.line(screen, COLOR_TEXT, (850, 600), (950, 600), 6)
        
        # Draw remaining parts (if not lost)
        if "head" not in self.lost_parts:
            pygame.draw.circle(screen, COLOR_TEXT, (1050, 345), 15, 2)
        
        if "torso" not in self.lost_parts:
            pygame.draw.line(screen, COLOR_TEXT, (1050, 360), (1050, 420), 2)
        
        if "left_arm" not in self.lost_parts:
            pygame.draw.line(screen, COLOR_TEXT, (1050, 380), (1030, 400), 2)
        
        if "right_arm" not in self.lost_parts:
            pygame.draw.line(screen, COLOR_TEXT, (1050, 380), (1070, 400), 2)
        
        if "left_leg" not in self.lost_parts:
            pygame.draw.line(screen, COLOR_TEXT, (1050, 420), (1030, 470), 2)
        
        if "right_leg" not in self.lost_parts:
            pygame.draw.line(screen, COLOR_TEXT, (1050, 420), (1070, 470), 2)
        
        # Show remaining attempts
        font = pygame.font.Font(None, 24)
        attempts_text = font.render(f"Attempts left: {len(self.parts) - len(self.lost_parts)}", True, COLOR_WARNING)
        screen.blit(attempts_text, (875, 500))

class Level3:
    def __init__(self):
        self.editor_text = ""
        self.cursor_pos = 0
        self.message = ""
        self.message_timer = 0
        self.challenge = self.get_challenge()
        self.hangman = HangmanFigure()
    
    def get_challenge(self):
        challenges = [
            {
                "task": "Write a function add(a, b) that returns the sum",
                "hint": "def add(a, b):\n    return a + b"
            },
            {
                "task": "Write code that prints 'Hello World'",
                "hint": "print('Hello World')"
            },
            {
                "task": "Write a for loop that prints numbers 1 to 3",
                "hint": "for i in range(1, 4):\n    print(i)"
            },
            {
                "task": "Write code that checks if x is 5 and prints 'yes'",
                "hint": "if x == 5:\n    print('yes')"
            },
            {
                "task": "Create a list with 3 items: 10, 20, 30",
                "hint": "my_list = [10, 20, 30]"
            },
        ]
        return random.choice(challenges)
    
    def handle_key(self, key):
        if key == "backspace":
            if self.cursor_pos > 0:
                self.editor_text = self.editor_text[:self.cursor_pos - 1] + self.editor_text[self.cursor_pos:]
                self.cursor_pos -= 1
        elif key == "delete":
            if self.cursor_pos < len(self.editor_text):
                self.editor_text = self.editor_text[:self.cursor_pos] + self.editor_text[self.cursor_pos + 1:]
        elif key == "left":
            if self.cursor_pos > 0:
                self.cursor_pos -= 1
        elif key == "right":
            if self.cursor_pos < len(self.editor_text):
                self.cursor_pos += 1
        elif key == "return":
            self.editor_text += "\n"
            self.cursor_pos += 1
        elif len(key) == 1:
            self.editor_text = self.editor_text[:self.cursor_pos] + key + self.editor_text[self.cursor_pos:]
            self.cursor_pos += 1
    
    def check_answer(self):
        text_lower = self.editor_text.lower().strip()
        
        # Basic validation based on challenge type
        success = False
        
        if "function add" in self.challenge["task"].lower():
            if "def" in text_lower and "add" in text_lower and "return" in text_lower:
                success = True
        elif "hello world" in self.challenge["task"].lower():
            if "print" in text_lower and "hello" in text_lower:
                success = True
        elif "loop" in self.challenge["task"].lower():
            if "for" in text_lower and "range" in text_lower and "print" in text_lower:
                success = True
        elif "checks if x is 5" in self.challenge["task"].lower():
            if "if" in text_lower and "x ==" in text_lower and "print" in text_lower:
                success = True
        elif "list with 3 items" in self.challenge["task"].lower():
            if "[" in text_lower and "]" in text_lower and "," in text_lower:
                success = True
        
        if success:
            self.message = "Perfect! Code saved! Press ESC to return to menu."
            self.message_timer = 200
            return "WIN"
        else:
            self.hangman.remove_part()
            
            if self.hangman.is_game_over():
                self.message = f"Game Over! Answer was: {self.challenge['hint']}"
                self.message_timer = 200
                return "LOSE"
            else:
                remaining = 6 - len(self.hangman.lost_parts)
                self.message = f"Wrong! Body part lost! {remaining} tries left"
                self.message_timer = 80
                return "WRONG"
    
    def reset(self):
        self.editor_text = ""
        self.cursor_pos = 0
        self.message = ""
        self.message_timer = 0
        self.challenge = self.get_challenge()
        self.hangman = HangmanFigure()
    
    def draw(self, screen):
        screen.fill(BG_DARK)
        
        font_large = pygame.font.Font(None, 36)
        font_normal = pygame.font.Font(None, 24)
        font_small = pygame.font.Font(None, 20)
        
        title = font_large.render("LEVEL 3: Save the Programmer!", True, COLOR_PRIMARY)
        screen.blit(title, (50, 20))
        
        task = font_normal.render(f"Task: {self.challenge['task']}", True, COLOR_TEXT)
        screen.blit(task, (50, 80))
        
        # Code editor
        editor_x, editor_y = 50, 130
        editor_w, editor_h = 700, 450
        
        pygame.draw.rect(screen, BG_PANEL, (editor_x, editor_y, editor_w, editor_h))
        pygame.draw.rect(screen, COLOR_PRIMARY, (editor_x, editor_y, editor_w, editor_h), 3)
        
        # Draw line numbers and code
        y = editor_y + 10
        lines = self.editor_text.split("\n")
        for i, line in enumerate(lines):
            line_num = font_small.render(f"{i+1}", True, COLOR_MUTED)
            screen.blit(line_num, (editor_x + 5, y))
            
            code = font_small.render(line, True, COLOR_TEXT)
            screen.blit(code, (editor_x + 35, y))
            
            # Cursor on current line
            if i == len(lines) - 1 and not self.editor_text.endswith("\n"):
                pos_in_line = self.cursor_pos - sum(len(l) + 1 for l in lines[:i])
                if pos_in_line >= 0:
                    cursor_x = editor_x + 35 + font_small.size(line[:pos_in_line])[0]
                    if pygame.time.get_ticks() // 500 % 2:
                        cursor = font_small.render("_", True, COLOR_PRIMARY)
                        screen.blit(cursor, (cursor_x, y))
            
            y += 25
        
        submit = font_normal.render("ENTER to Submit | ESC to Quit", True, COLOR_SUCCESS)
        screen.blit(submit, (50, SCREEN_HEIGHT - 80))
        
        if self.message_timer > 0:
            color = COLOR_SUCCESS if "Perfect" in self.message else COLOR_ERROR
            msg = font_large.render(self.message, True, color)
            screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, 630))
            self.message_timer -= 1
        
        # Draw hangman figure
        self.hangman.draw(screen)

# ============ MAIN GAME ============

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Code Defender - Bug Blaster")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MENU
        self.level1 = None
        self.level2 = None
        self.level3 = None
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                # Global ESC key handler
                if event.key == pygame.K_ESCAPE:
                    if self.state == GameState.LEVEL1 and self.level1 and self.level1.editor_active:
                        self.level1.editor_active = False
                        self.level1.editor_text = ""
                        self.level1.cursor_pos = 0
                    elif self.state == GameState.LEVEL2 and self.level2 and self.level2.editor_active:
                        self.level2.editor_active = False
                        self.level2.editor_text = ""
                        self.level2.cursor_pos = 0
                    elif self.state == GameState.LEVEL3 and self.level3:
                        self.level3.reset()
                        self.state = GameState.MENU
                    elif self.state in [GameState.LEVEL1, GameState.LEVEL2]:
                        self.state = GameState.MENU
                
                # MENU state
                elif self.state == GameState.MENU:
                    if event.key == pygame.K_1:
                        self.state = GameState.LEVEL1
                        self.level1 = Level1()
                    elif event.key == pygame.K_2:
                        self.state = GameState.LEVEL2
                        self.level2 = Level2()
                    elif event.key == pygame.K_3:
                        self.state = GameState.LEVEL3
                        self.level3 = Level3()
                
                # LEVEL 1
                elif self.state == GameState.LEVEL1 and self.level1:
                    if event.key == pygame.K_c and not self.level1.editor_active:
                        self.level1.editor_active = True
                        self.level1.editor_text = ""
                        self.level1.cursor_pos = 0
                    elif self.level1.editor_active:
                        if event.key == pygame.K_RETURN:
                            result = self.level1.check_answer()
                            if result == "WIN":
                                self.show_win_screen()
                        elif event.key == pygame.K_BACKSPACE:
                            self.level1.handle_key("backspace")
                        elif event.key == pygame.K_DELETE:
                            self.level1.handle_key("delete")
                        elif event.key == pygame.K_LEFT:
                            self.level1.handle_key("left")
                        elif event.key == pygame.K_RIGHT:
                            self.level1.handle_key("right")
                        elif event.unicode.isprintable():
                            self.level1.handle_key(event.unicode)
                
                # LEVEL 2
                elif self.state == GameState.LEVEL2 and self.level2:
                    if event.key == pygame.K_c and not self.level2.editor_active:
                        self.level2.editor_active = True
                        self.level2.editor_text = ""
                        self.level2.cursor_pos = 0
                    elif self.level2.editor_active:
                        if event.key == pygame.K_RETURN:
                            self.level2.check_answer()
                        elif event.key == pygame.K_BACKSPACE:
                            self.level2.handle_key("backspace")
                        elif event.key == pygame.K_DELETE:
                            self.level2.handle_key("delete")
                        elif event.key == pygame.K_LEFT:
                            self.level2.handle_key("left")
                        elif event.key == pygame.K_RIGHT:
                            self.level2.handle_key("right")
                        elif event.unicode.isprintable():
                            self.level2.handle_key(event.unicode)
                
                # LEVEL 3
                elif self.state == GameState.LEVEL3 and self.level3:
                    if event.key == pygame.K_RETURN:
                        result = self.level3.check_answer()
                        if result in ["WIN", "LOSE"]:
                            if result == "LOSE":
                                pygame.time.wait(3000)
                            self.level3.reset()
                            self.state = GameState.MENU
                    elif event.key == pygame.K_BACKSPACE:
                        self.level3.handle_key("backspace")
                    elif event.key == pygame.K_DELETE:
                        self.level3.handle_key("delete")
                    elif event.key == pygame.K_LEFT:
                        self.level3.handle_key("left")
                    elif event.key == pygame.K_RIGHT:
                        self.level3.handle_key("right")
                    elif event.unicode.isprintable():
                        self.level3.handle_key(event.unicode)
    
    def show_win_screen(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        font_large = pygame.font.Font(None, 72)
        font_normal = pygame.font.Font(None, 36)
        
        win_text = font_large.render("YOU WIN!", True, COLOR_SUCCESS)
        self.screen.blit(win_text, (SCREEN_WIDTH // 2 - win_text.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
        
        sub_text = font_normal.render("Returning to menu...", True, COLOR_TEXT)
        self.screen.blit(sub_text, (SCREEN_WIDTH // 2 - sub_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
        
        pygame.display.flip()
        pygame.time.wait(2000)
        self.state = GameState.MENU
    
    def draw_menu(self):
        self.screen.fill(BG_DARK)
        
        font_title = pygame.font.Font(None, 72)
        font_large = pygame.font.Font(None, 48)
        font_normal = pygame.font.Font(None, 32)
        
        title = font_title.render("CODE DEFENDER", True, COLOR_PRIMARY)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 80))
        
        level1 = font_large.render("1: Monster Boss (Fix Bugs)", True, COLOR_SUCCESS)
        self.screen.blit(level1, (SCREEN_WIDTH // 2 - level1.get_width() // 2, 250))
        
        level2 = font_large.render("2: Scarecrow Defense", True, COLOR_WARNING)
        self.screen.blit(level2, (SCREEN_WIDTH // 2 - level2.get_width() // 2, 350))
        
        level3 = font_large.render("3: Hangman Code Challenge", True, COLOR_ERROR)
        self.screen.blit(level3, (SCREEN_WIDTH // 2 - level3.get_width() // 2, 450))
        
        subtitle = font_normal.render("Press 1, 2, or 3 to play | ESC to quit", True, COLOR_MUTED)
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 600))
    
    def update(self):
        if self.state == GameState.LEVEL2 and self.level2:
            self.level2.update()
            alive_corns = len([c for c in self.level2.corns if c.alive])
            if alive_corns == 0:
                self.state = GameState.MENU
    
    def draw(self):
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.LEVEL1 and self.level1:
            self.level1.draw(self.screen)
        elif self.state == GameState.LEVEL2 and self.level2:
            self.level2.draw(self.screen)
        elif self.state == GameState.LEVEL3 and self.level3:
            self.level3.draw(self.screen)
        
        pygame.display.flip()
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()