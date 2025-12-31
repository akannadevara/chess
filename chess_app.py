import pygame
import chess
import sys
import os

# 🔊 Mixer init FIRST
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()

# ================= CONSTANTS =================
BOARD_SIZE = 8
SQUARE_SIZE = 70
BOARD_WIDTH = BOARD_SIZE * SQUARE_SIZE
BOARD_HEIGHT = BOARD_SIZE * SQUARE_SIZE
PANEL_HEIGHT = 80
WINDOW_SIZE = (BOARD_WIDTH, BOARD_HEIGHT + PANEL_HEIGHT)

WHITE = (245, 245, 245)
GRAY = (180, 180, 180)
BLACK = (20, 20, 20)
GREEN = (50, 200, 120)

SELECT_COLOR = (255, 255, 0, 120)
MOVE_COLOR = (50, 200, 50, 120)

FONT = pygame.font.SysFont("Arial", 24)

# ================= SOUND =================
def load_sound(name):
    path = os.path.join("sounds", name)
    if os.path.exists(path):
        s = pygame.mixer.Sound(path)
        s.set_volume(0.8)
        return s
    return None

MOVE_SOUND = load_sound("move.wav")
CAPTURE_SOUND = load_sound("capture.wav")
WIN_SOUND = load_sound("win.wav")
LOSE_SOUND = load_sound("lose.wav")

# ================= AI =================
PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000
}

def evaluate(board):
    score = 0
    for p in PIECE_VALUES:
        score += len(board.pieces(p, chess.BLACK)) * PIECE_VALUES[p]
        score -= len(board.pieces(p, chess.WHITE)) * PIECE_VALUES[p]
    return score

def minimax(board, depth, alpha, beta):
    # ✅ CHECKMATE HANDLING
    if board.is_checkmate():
        if board.turn == chess.WHITE:
            return 100000, None   # Black delivered mate
        else:
            return -100000, None  # White delivered mate

    if board.is_stalemate() or board.is_insufficient_material():
        return 0, None

    if depth == 0:
        return evaluate(board), None

    best_move = None

    # BLACK (AI) maximizes
    if board.turn == chess.BLACK:
        max_eval = -999999
        for move in board.legal_moves:
            board.push(move)
            eval_score, _ = minimax(board, depth - 1, alpha, beta)
            board.pop()

            if eval_score > max_eval:
                max_eval = eval_score
                best_move = move

            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break
        return max_eval, best_move

    # WHITE minimizes
    else:
        min_eval = 999999
        for move in board.legal_moves:
            board.push(move)
            eval_score, _ = minimax(board, depth - 1, alpha, beta)
            board.pop()

            if eval_score < min_eval:
                min_eval = eval_score
                best_move = move

            beta = min(beta, eval_score)
            if beta <= alpha:
                break
        return min_eval, best_move

# ================= APP =================
class ChessApp:
    def __init__(self):
        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption("Smart Chess AI")
        self.clock = pygame.time.Clock()

        self.board = chess.Board()
        self.selected = None
        self.status = "Your Turn (White)"
        self.game_over = False
        self.ai_time = None

        self.pieces = self.load_pieces()
        self.play_again_rect = pygame.Rect(
            BOARD_WIDTH//2 - 100, BOARD_HEIGHT//2 + 40, 200, 45
        )

    def load_pieces(self):
        pieces = {}
        for color in [chess.WHITE, chess.BLACK]:
            for p in PIECE_VALUES:
                name = f"{'white' if color else 'black'}_{chess.piece_name(p)}.png"
                img = pygame.image.load(os.path.join("pieces", name))
                pieces[(p, color)] = pygame.transform.scale(
                    img, (SQUARE_SIZE - 10, SQUARE_SIZE - 10)
                )
        return pieces

    def square_to_pixel(self, sq):
        return chess.square_file(sq)*SQUARE_SIZE, (7-chess.square_rank(sq))*SQUARE_SIZE

    def pixel_to_square(self, pos):
        x, y = pos
        if y > BOARD_HEIGHT:
            return None
        return chess.square(x//SQUARE_SIZE, 7-y//SQUARE_SIZE)

    # -------- INPUT --------
    def handle_click(self, pos):
        sq = self.pixel_to_square(pos)
        if sq is None:
            return

        if self.selected is None:
            piece = self.board.piece_at(sq)
            if piece and piece.color == chess.WHITE:
                self.selected = sq
        else:
            move = chess.Move(self.selected, sq)
            if move in self.board.legal_moves:
                self.board.push(move)
                MOVE_SOUND and MOVE_SOUND.play()
                self.selected = None
                self.status = "AI Thinking..."
                self.ai_time = pygame.time.get_ticks() + 2000
                self.check_end()
            else:
                self.selected = None

    # -------- AI --------
    def ai_move(self):
        _, move = minimax(self.board, 3, -999999, 999999)
        if move:
            self.board.push(move)
            CAPTURE_SOUND and CAPTURE_SOUND.play()
        self.status = "Your Turn (White)"
        self.check_end()

    def check_end(self):
        if self.board.is_game_over():
            self.game_over = True
            if self.board.is_checkmate():
                if self.board.turn == chess.WHITE:
                    self.status = "YOU LOSE 😢"
                    LOSE_SOUND and LOSE_SOUND.play()
                else:
                    self.status = "YOU WIN 🎉"
                    WIN_SOUND and WIN_SOUND.play()
            else:
                self.status = "DRAW 🤝"

    # -------- DRAW --------
    def draw_board(self):
        for r in range(8):
            for c in range(8):
                color = WHITE if (r+c)%2==0 else GRAY
                pygame.draw.rect(self.screen, color,
                    (c*SQUARE_SIZE, r*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

    def draw_selected(self):
        if self.selected is None:
            return
        surf = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        surf.fill(SELECT_COLOR)
        x,y = self.square_to_pixel(self.selected)
        self.screen.blit(surf,(x,y))

    def draw_moves(self):
        if self.selected is None:
            return
        surf = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        surf.fill(MOVE_COLOR)
        for m in self.board.legal_moves:
            if m.from_square == self.selected:
                x,y = self.square_to_pixel(m.to_square)
                self.screen.blit(surf,(x,y))

    def draw_pieces(self):
        for sq in chess.SQUARES:
            piece = self.board.piece_at(sq)
            if piece:
                x,y = self.square_to_pixel(sq)
                self.screen.blit(self.pieces[(piece.piece_type,piece.color)],(x+5,y+5))

    def draw_ui(self):
        pygame.draw.rect(self.screen, BLACK, (0,BOARD_HEIGHT,BOARD_WIDTH,PANEL_HEIGHT))
        txt = FONT.render(self.status, True, WHITE)
        self.screen.blit(txt,(20,BOARD_HEIGHT+25))

        if self.game_over:
            pygame.draw.rect(self.screen, GREEN, self.play_again_rect)
            b = FONT.render("PLAY AGAIN", True, BLACK)
            self.screen.blit(b,b.get_rect(center=self.play_again_rect.center))

    # -------- LOOP --------
    def run(self):
        running = True
        while running:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    running=False
                elif e.type == pygame.MOUSEBUTTONDOWN:
                    if self.game_over:
                        if self.play_again_rect.collidepoint(e.pos):
                            self.__init__()
                    elif self.board.turn == chess.WHITE:
                        self.handle_click(e.pos)

            if self.board.turn == chess.BLACK and self.ai_time:
                if pygame.time.get_ticks() >= self.ai_time:
                    self.ai_move()
                    self.ai_time = None

            self.screen.fill(BLACK)
            self.draw_board()
            self.draw_selected()
            self.draw_moves()
            self.draw_pieces()
            self.draw_ui()

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()

# ================= START =================
if __name__ == "__main__":
    ChessApp().run()
