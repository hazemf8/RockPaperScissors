import pygame
from network import Network
import pickle

pygame.font.init()

# --- COSMETIC CONFIGURATION ---
WIDTH, HEIGHT = 700, 700
BG_COLOR = (44, 51, 51)        # Deep Charcoal/Teal
PANEL_COLOR = (57, 91, 100)     # Muted Slate Blue
ACCENT_COLOR = (165, 201, 202)  # Light Sage
TEXT_COLOR = (231, 246, 242)    # Off-White
WIN_COLOR = (235, 100, 64)      # Muted Coral (for win alerts)

# Fonts
FONT_MAIN = "verdana"
FONT_BOLD = "verdanabold"

win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tactical Client")

class Button:
    def __init__(self, text, x, y, color):
        self.text = text
        self.x = x
        self.y = y
        self.color = color
        self.width = 160 # Slightly wider for better proportions
        self.height = 80  # Slightly shorter for a sleek look

    def draw(self, win):
        # Draw a subtle shadow/border
        pygame.draw.rect(win, (30, 30, 30), (self.x + 4, self.y + 4, self.width, self.height))
        # Draw main button
        pygame.draw.rect(win, self.color, (self.x, self.y, self.width, self.height))
        # Draw a light top-border for "3D" depth
        pygame.draw.rect(win, ACCENT_COLOR, (self.x, self.y, self.width, self.height), 2)
        
        font = pygame.font.SysFont(FONT_BOLD, 30)
        text = font.render(self.text, 1, TEXT_COLOR)
        win.blit(text, (self.x + (self.width // 2 - text.get_width() // 2), 
                        self.y + (self.height // 2 - text.get_height() // 2)))

    def click(self, pos):
        x1, y1 = pos
        return self.x <= x1 <= self.x + self.width and self.y <= y1 <= self.y + self.height
        
class directionButton:
    def __init__(self, x, y, width, height, color, direction):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.direction = direction

    def draw(self, win):
        x, y, w, h = self.x, self.y, self.width, self.height
        # Smoother triangle coordinates
        if self.direction == "up":
            points = [(x + w//2, y), (x, y + h), (x + w, y + h)]
        elif self.direction == "down":
            points = [(x, y), (x + w, y), (x + w//2, y + h)]
        elif self.direction == "left":
            points = [(x + w, y), (x, y + h//2), (x + w, y + h)]
        elif self.direction == "right":
            points = [(x, y), (x + w, y + h//2), (x, y + h)]
        
        # Shadow
        shadow_points = [(p[0] + 3, p[1] + 3) for p in points]
        pygame.draw.polygon(win, (30, 30, 30), shadow_points)
        pygame.draw.polygon(win, self.color, points)

    def click(self, pos):
        return self.x <= pos[0] <= self.x + self.width and self.y <= pos[1] <= self.y + self.height

def redrawWindow(win, game, p, mode):
    win.fill(BG_COLOR)
    
    if not (game.connected()):
        font = pygame.font.SysFont(FONT_MAIN, 50)
        text = font.render("Connecting to Server...", 1, ACCENT_COLOR)
        win.blit(text, (WIDTH/2 - text.get_width()/2, HEIGHT/2 - text.get_height()/2))
    else:
        # Score UI
        score_font = pygame.font.SysFont(FONT_BOLD, 25)
        opp_p = 1 if p == 0 else 0 
        
        my_score = score_font.render(f"YOU: {game.wins[p]}", 1, ACCENT_COLOR) 
        opp_score = score_font.render(f"OPPONENT: {game.wins[opp_p]}", 1, WIN_COLOR)
        
        # Score Bar Background
        pygame.draw.rect(win, (30, 40, 40), (0, 0, WIDTH, 60))
        win.blit(my_score, (30, 18))
        win.blit(opp_score, (WIDTH - opp_score.get_width() - 30, 18))

        if mode == 0:
            label_font = pygame.font.SysFont(FONT_BOLD, 40)
            move_font = pygame.font.SysFont(FONT_MAIN, 35)
            
            win.blit(label_font.render("YOU", 1, ACCENT_COLOR), (100, 200))
            win.blit(label_font.render("OPPONENT", 1, ACCENT_COLOR), (380, 200))

            move1 = game.get_player_moves(0)
            move2 = game.get_player_moves(1)

            if game.bothWent():
                text1 = move_font.render(move1, 1, TEXT_COLOR)
                text2 = move_font.render(move2, 1, TEXT_COLOR)
            else:
                if game.p1Went and p == 0:
                    text1 = move_font.render(move1, 1, TEXT_COLOR)
                elif game.p1Went:
                    text1 = move_font.render("Ready", 1, (100, 100, 100))
                else:
                    text1 = move_font.render("Thinking...", 1, (80, 80, 80))

                if game.p2Went and p == 1:
                    text2 = move_font.render(move2, 1, TEXT_COLOR)
                elif game.p2Went:
                    text2 = move_font.render("Ready", 1, (100, 100, 100))
                else:
                    text2 = move_font.render("Thinking...", 1, (80, 80, 80))
                
            if p == 1:
                win.blit(text2, (100, 260))
                win.blit(text1, (400, 260))
            else:
                win.blit(text1, (100, 260))
                win.blit(text2, (400, 260))
            
            for btn in btns:
                btn.draw(win)
        
        elif mode == 1:
            font = pygame.font.SysFont(FONT_MAIN, 35)
            if (not game.p1Went and p == 0) or (not game.p2Went and p == 1):
                txt = "Select Vector..."
            elif (game.p1Went and p == 0 and not game.p2Went) or (game.p2Went and p == 1 and not game.p1Went):
                txt = "Synchronizing..."
            else:
                txt = "Vector Locked"
                
            text = font.render(txt, 1, ACCENT_COLOR)
            win.blit(text, (WIDTH/2 - text.get_width()/2, HEIGHT/2 - 30))

            for btn in btnsDirection:
                btn.draw(win)

    pygame.display.update()

# UI Elements with Muted Palette
btns = [
    Button("ROCK", 50, 500, PANEL_COLOR),
    Button("PAPER", 270, 500, PANEL_COLOR), 
    Button("SCISSORS", 490, 500, PANEL_COLOR)
]

btnsDirection = [
    directionButton(325, 100, 50, 50, ACCENT_COLOR, "up"),
    directionButton(325, 550, 50, 50, ACCENT_COLOR, "down"),
    directionButton(100, 325, 50, 50, ACCENT_COLOR, "left"),  
    directionButton(550, 325, 50, 50, ACCENT_COLOR, "right")
]

def main():
    run = True
    clock = pygame.time.Clock()
    n = Network()
    player = int(n.getP())
    current_mode = 0

    while run:
        clock.tick(60)
        try:
            game = n.send("get")
        except:
            run = False
            break

        if game.bothWent():
            redrawWindow(win, game, player, current_mode)
            pygame.time.delay(500)
            roundWinner = game.winner(current_mode) 
            
            try:
                game = n.send("reset")
            except:
                run = False
                break

            font = pygame.font.SysFont(FONT_BOLD, 70)
            if current_mode == 0:
                if (roundWinner == 1 and player == 1) or (roundWinner == 0 and player == 0):
                    text = font.render("VICTORY", 1, ACCENT_COLOR)
                    current_mode = 1
                elif roundWinner == -1:
                    text = font.render("STALEMATE", 1, TEXT_COLOR)
                    current_mode = 0
                else:
                    text = font.render("DEFEAT", 1, WIN_COLOR)
                    current_mode = 1
            
            elif current_mode == 1:
                if (roundWinner == 1 and player == 1) or (roundWinner == 0 and player == 0):
                    text = font.render("POINT GAINED", 1, ACCENT_COLOR)
                elif roundWinner == -1:
                    text = font.render("NO CHANGE", 1, TEXT_COLOR)
                else:
                    text = font.render("MISSED", 1, (150, 150, 150))
                current_mode = 0
            
            # Draw result overlay
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((20, 20, 20, 180)) # Semi-transparent dark overlay
            win.blit(overlay, (0,0))
            win.blit(text, (WIDTH/2 - text.get_width()/2, HEIGHT/2 - text.get_height()/2))
            pygame.display.update()
            pygame.time.delay(1800)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                pygame.quit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                if current_mode == 1:
                    for arrow in btnsDirection:
                        if arrow.click(pos) and game.connected():
                            if player == 0 and not game.p1Went: n.send(arrow.direction)    
                            elif player == 1 and not game.p2Went: n.send(arrow.direction)
                                
                elif current_mode == 0:
                    for btn in btns:
                        if btn.click(pos) and game.connected():
                            if player == 0 and not game.p1Went: n.send(btn.text)    
                            elif player == 1 and not game.p2Went: n.send(btn.text)
                    
        redrawWindow(win, game, player, current_mode)

def menu_screen():
    run = True
    clock = pygame.time.Clock()

    while run:
        clock.tick(60)
        win.fill(BG_COLOR)
        
        font_lg = pygame.font.SysFont(FONT_BOLD, 60)
        font_sm = pygame.font.SysFont(FONT_MAIN, 20)
        
        title = font_lg.render("RPS FIGHTERS", 1, ACCENT_COLOR)
        prompt = font_sm.render("TAP ANYWHERE TO INITIALIZE", 1, TEXT_COLOR)
        
        win.blit(title, (WIDTH/2-title.get_width()/2, HEIGHT/2-title.get_height()))
        win.blit(prompt, (WIDTH/2-prompt.get_width()/2, HEIGHT/2 + 20))
        
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                run = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                run = False

    main()

if __name__ == "__main__":
    while True:
        menu_screen()