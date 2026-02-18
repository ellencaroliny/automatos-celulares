import pygame
import numpy as np
import sys

# --- Configurações Gerais ---
WIDTH, HEIGHT = 1000, 700
CELL_SIZE = 5
COLS, ROWS = WIDTH // CELL_SIZE, HEIGHT // CELL_SIZE
FPS = 30

# Cores (Paleta Dark/Cyber)
COLOR_BG = (5, 5, 15)
COLOR_GRID = (20, 20, 40)
COLOR_YOUNG = (0, 255, 200)   # Ciano para células novas
COLOR_OLD = (200, 0, 255)     # Magenta para células persistentes

class CellularAutomaton:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Complex Systems Lab - UFRPE Simulation")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Consolas", 16)
        
        # Grid principal (binário) e Grid de Idade (para cores)
        self.grid = np.zeros((ROWS, COLS), dtype=int)
        self.age_grid = np.zeros((ROWS, COLS), dtype=int)
        
        self.running = False
        self.generation = 0
        self.randomize_grid()

    def randomize_grid(self):
        """Inicializa o grid com densidade controlada."""
        self.grid = np.random.choice([0, 1], size=(ROWS, COLS), p=[0.85, 0.15])
        self.age_grid = np.zeros((ROWS, COLS), dtype=int)
        self.generation = 0

    def add_preset(self, type="glider"):
        """Adiciona estruturas clássicas no centro."""
        mid_r, mid_c = ROWS // 2, COLS // 2
        if type == "glider":
            coords = [(0,1), (1,2), (2,0), (2,1), (2,2)]
        elif type == "gosper": # Gosper Glider Gun (fragmento)
            coords = [(5,1), (5,2), (6,1), (6,2), (5,11), (6,11), (7,11)]
        
        for dr, dc in coords:
            if 0 <= mid_r+dr < ROWS and 0 <= mid_c+dc < COLS:
                self.grid[mid_r+dr, mid_c+dc] = 1

    def update(self):
        """Cálculo vetorial da vizinhança de Moore via NumPy rolls."""
        # Soma dos 8 vizinhos usando rolagem de matriz (periódico/toroidal)
        neighbors = (
            np.roll(np.roll(self.grid, 1, 0), 1, 1) + np.roll(np.roll(self.grid, 1, 0), 0, 1) +
            np.roll(np.roll(self.grid, 1, 0), -1, 1) + np.roll(self.grid, 0, 1) +
            np.roll(self.grid, 0, -1) + np.roll(np.roll(self.grid, -1, 0), 1, 1) +
            np.roll(np.roll(self.grid, -1, 0), 0, 1) + np.roll(np.roll(self.grid, -1, 0), -1, 1)
        )

        # Regras de Conway: B3/S23
        birth = (neighbors == 3) & (self.grid == 0)
        survive = ((neighbors == 2) | (neighbors == 3)) & (self.grid == 1)
        
        new_grid = np.zeros_like(self.grid)
        new_grid[birth | survive] = 1
        
        # Atualiza idade: reseta se morreu, incrementa se sobreviveu
        self.age_grid[new_grid == 1] += 1
        self.age_grid[new_grid == 0] = 0
        
        self.grid = new_grid
        self.generation += 1

    def get_color(self, age):
        """Interpola cor baseada na idade da célula."""
        # Limita a idade para efeito visual (máximo 50 frames)
        ratio = min(age / 50, 1.0)
        r = int(COLOR_YOUNG[0] + (COLOR_OLD[0] - COLOR_YOUNG[0]) * ratio)
        g = int(COLOR_YOUNG[1] + (COLOR_OLD[1] - COLOR_YOUNG[1]) * ratio)
        b = int(COLOR_YOUNG[2] + (COLOR_OLD[2] - COLOR_YOUNG[2]) * ratio)
        return (r, g, b)

    def draw(self):
        self.screen.fill(COLOR_BG)
        
        # Renderização das células
        active_cells = np.argwhere(self.grid == 1)
        for r, c in active_cells:
            age = self.age_grid[r, c]
            color = self.get_color(age)
            pygame.draw.rect(
                self.screen, 
                color, 
                (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE - 1, CELL_SIZE - 1)
            )

        # UI Overlay
        activity = np.mean(self.grid) * 100
        status = "EXECUTANDO" if self.running else "PAUSADO"
        texts = [
            f"Geracao: {self.generation}",
            f"Atividade: {activity:.2f}%",
            f"Status: {status}",
            "--- CONTROLES ---",
            "ESPACO: Play/Pause | R: Reset | C: Clear",
            "G: Glider | 1: Densidade 10% | 2: Densidade 30%"
        ]
        
        for i, t in enumerate(texts):
            img = self.font.render(t, True, (200, 200, 200))
            self.screen.blit(img, (20, 20 + i * 20))

        pygame.display.flip()

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.running = not self.running
                elif event.key == pygame.K_r:
                    self.randomize_grid()
                elif event.key == pygame.K_c:
                    self.grid[:] = 0
                    self.age_grid[:] = 0
                elif event.key == pygame.K_g:
                    self.add_preset("glider")
                elif event.key == pygame.K_1:
                    self.grid = np.random.choice([0, 1], size=(ROWS, COLS), p=[0.9, 0.1])
                elif event.key == pygame.K_2:
                    self.grid = np.random.choice([0, 1], size=(ROWS, COLS), p=[0.7, 0.3])
            
            # Desenho manual com o mouse
            if pygame.mouse.get_pressed()[0]:
                mx, my = pygame.mouse.get_pos()
                c, r = mx // CELL_SIZE, my // CELL_SIZE
                if 0 <= r < ROWS and 0 <= c < COLS:
                    self.grid[r, c] = 1

    def run(self):
        while True:
            self.handle_input()
            if self.running:
                self.update()
            self.draw()
            self.clock.tick(FPS)

if __name__ == "__main__":
    CellularAutomaton().run()