import time
import copy
from functools import lru_cache

BOARD_SIZE   = 9
EMPTY        = 0
PLAYER_BLACK = 1   
PLAYER_WHITE = 2   

WIN_SCORE    = 100_000
INF          = float("inf")

SCORE_FIVE       = 100_000   
SCORE_OPEN_FOUR  =  10_000   
SCORE_HALF_FOUR  =   1_000   
SCORE_OPEN_THREE =     500   
SCORE_HALF_THREE =     100   
SCORE_OPEN_TWO   =      50   
SCORE_ONE        =      10   


def create_board():
    return [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]


def is_valid(row, col):
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE


def is_full(board):
    return all(board[r][c] != EMPTY for r in range(BOARD_SIZE) for c in range(BOARD_SIZE))


def place_stone(board, row, col, player):
    board[row][col] = player


def remove_stone(board, row, col):
    board[row][col] = EMPTY


def check_win(board, player):
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] != player:
                continue
            for dr, dc in directions:
                count = 1
                for step in range(1, 5):
                    nr, nc = r + dr * step, c + dc * step
                    if is_valid(nr, nc) and board[nr][nc] == player:
                        count += 1
                    else:
                        break
                if count >= 5:
                    return True
    return False


def get_candidate_moves(board, radius=2):
    if all(board[r][c] == EMPTY for r in range(BOARD_SIZE) for c in range(BOARD_SIZE)):
        center = BOARD_SIZE // 2
        return [(center, center)]

    candidates = set()
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] != EMPTY:
                for dr in range(-radius, radius + 1):
                    for dc in range(-radius, radius + 1):
                        nr, nc = r + dr, c + dc
                        if is_valid(nr, nc) and board[nr][nc] == EMPTY:
                            candidates.add((nr, nc))
    return list(candidates)


def print_board(board, last_move=None):
    
    col_labels = "ABCDEFGHJKLMNOP"[:BOARD_SIZE]
    print("\n   " + " ".join(col_labels))
    for r in range(BOARD_SIZE):
        row_str = f"{r+1:2d} "
        for c in range(BOARD_SIZE):
            cell = board[r][c]
            if last_move and (r, c) == last_move:
                row_str += "* "
            elif cell == PLAYER_BLACK:
                row_str += "X "
            elif cell == PLAYER_WHITE:
                row_str += "O "
            else:
                row_str += ". "
        print(row_str)
    print()


def _count_pattern(board, player, row, col, dr, dc):

    opponent = PLAYER_WHITE if player == PLAYER_BLACK else PLAYER_BLACK
    count = 1
    open_ends = 0

    # Cek ke depan
    nr, nc = row + dr, col + dc
    while is_valid(nr, nc) and board[nr][nc] == player:
        count += 1
        nr += dr
        nc += dc
    if is_valid(nr, nc) and board[nr][nc] == EMPTY:
        open_ends += 1

    # Cek ke belakang
    nr, nc = row - dr, col - dc
    while is_valid(nr, nc) and board[nr][nc] == player:
        count += 1
        nr -= dr
        nc -= dc
    if is_valid(nr, nc) and board[nr][nc] == EMPTY:
        open_ends += 1

    if count >= 5:
        return SCORE_FIVE
    if count == 4:
        return SCORE_OPEN_FOUR if open_ends == 2 else SCORE_HALF_FOUR
    if count == 3:
        return SCORE_OPEN_THREE if open_ends == 2 else SCORE_HALF_THREE
    if count == 2:
        return SCORE_OPEN_TWO if open_ends == 2 else 0
    if count == 1:
        return SCORE_ONE if open_ends > 0 else 0
    return 0


def evaluate_board(board, player):

    opponent = PLAYER_WHITE if player == PLAYER_BLACK else PLAYER_BLACK
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    visited_player   = set()
    visited_opponent = set()

    score = 0
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] == player:
                for dr, dc in directions:
                    key = (r, c, dr, dc)
                    if key not in visited_player:
                        s = _count_pattern(board, player, r, c, dr, dc)
                        score += s
                        visited_player.add(key)
            elif board[r][c] == opponent:
                for dr, dc in directions:
                    key = (r, c, dr, dc)
                    if key not in visited_opponent:
                        s = _count_pattern(board, opponent, r, c, dr, dc)
                        score -= s
                        visited_opponent.add(key)
    return score


def board_to_key(board):
    return tuple(board[r][c] for r in range(BOARD_SIZE) for c in range(BOARD_SIZE))


class BacktrackingAI:

    def __init__(self, player=PLAYER_BLACK, max_depth=3):
        self.player    = player
        self.opponent  = PLAYER_WHITE if player == PLAYER_BLACK else PLAYER_BLACK
        self.max_depth = max_depth
        self.nodes_explored = 0

    def get_best_move(self, board):
        self.nodes_explored = 0
        best_score = -INF
        best_move  = None
        candidates = get_candidate_moves(board)

        for (r, c) in candidates:
            place_stone(board, r, c, self.player)
            self.nodes_explored += 1


            if check_win(board, self.player):
                remove_stone(board, r, c)
                return (r, c), WIN_SCORE, self.nodes_explored

            score = self._backtrack(board, self.opponent, 1)
            remove_stone(board, r, c)

            if score > best_score:
                best_score = score
                best_move  = (r, c)

        return best_move, best_score, self.nodes_explored

    def _backtrack(self, board, current_player, depth):
        self.nodes_explored += 1


        if depth >= self.max_depth:
            return evaluate_board(board, self.player)


        if is_full(board):
            return 0

        candidates = get_candidate_moves(board)
        if not candidates:
            return 0

        is_maximizing = (current_player == self.player)
        best_score = -INF if is_maximizing else INF
        next_player = self.opponent if is_maximizing else self.player

        for (r, c) in candidates:
            place_stone(board, current_player, r, c)  
            board[r][c] = current_player


            if check_win(board, current_player):
                remove_stone(board, r, c)
                return WIN_SCORE if is_maximizing else -WIN_SCORE

            score = self._backtrack(board, next_player, depth + 1)
            remove_stone(board, r, c)

            if is_maximizing:
                best_score = max(best_score, score)
            else:
                best_score = min(best_score, score)

        return best_score


class DynamicProgrammingAI:

    def __init__(self, player=PLAYER_BLACK, max_depth=3):
        self.player    = player
        self.opponent  = PLAYER_WHITE if player == PLAYER_BLACK else PLAYER_BLACK
        self.max_depth = max_depth
        self.memo: dict = {}         
        self.nodes_explored  = 0
        self.memo_hits = 0

    def get_best_move(self, board):
        self.nodes_explored = 0
        self.memo_hits  = 0
        self.memo.clear()
        best_score = -INF
        best_move  = None
        candidates = get_candidate_moves(board)

        for (r, c) in candidates:
            place_stone(board, r, c, self.player)
            self.nodes_explored += 1

            if check_win(board, self.player):
                remove_stone(board, r, c)
                return (r, c), WIN_SCORE, self.nodes_explored

            score = self._dp_search(board, self.opponent, 1)
            remove_stone(board, r, c)

            if score > best_score:
                best_score = score
                best_move  = (r, c)

        return best_move, best_score, self.nodes_explored

    def _dp_search(self, board, current_player, depth):
        state_key = (board_to_key(board), current_player, depth)


        if state_key in self.memo:
            self.memo_hits += 1
            return self.memo[state_key]


        self.nodes_explored += 1


        if depth >= self.max_depth:
            result = evaluate_board(board, self.player)
            self.memo[state_key] = result
            return result

        if is_full(board):
            self.memo[state_key] = 0
            return 0

        candidates = get_candidate_moves(board)
        if not candidates:
            self.memo[state_key] = 0
            return 0

        is_maximizing = (current_player == self.player)
        best_score = -INF if is_maximizing else INF
        next_player = self.opponent if is_maximizing else self.player

        for (r, c) in candidates:
            board[r][c] = current_player

            if check_win(board, current_player):
                board[r][c] = EMPTY
                result = WIN_SCORE if is_maximizing else -WIN_SCORE
                self.memo[state_key] = result
                return result

            score = self._dp_search(board, next_player, depth + 1)
            board[r][c] = EMPTY

            if is_maximizing:
                best_score = max(best_score, score)
            else:
                best_score = min(best_score, score)

        self.memo[state_key] = best_score
        return best_score


class MinimaxAlphaBetaAI:

    def __init__(self, player=PLAYER_BLACK, max_depth=3):
        self.player    = player
        self.opponent  = PLAYER_WHITE if player == PLAYER_BLACK else PLAYER_BLACK
        self.max_depth = max_depth
        self.nodes_explored  = 0
        self.pruned_count = 0

    def get_best_move(self, board):
        self.nodes_explored = 0
        self.pruned_count  = 0
        best_score = -INF
        best_move  = None
        alpha = -INF
        beta  = INF
        candidates = self._order_moves(board, get_candidate_moves(board), self.player)

        for (r, c) in candidates:
            board[r][c] = self.player
            self.nodes_explored += 1

            if check_win(board, self.player):
                board[r][c] = EMPTY
                return (r, c), WIN_SCORE, self.nodes_explored

            score = self._minimax(board, self.opponent, 1, alpha, beta)
            board[r][c] = EMPTY

            if score > best_score:
                best_score = score
                best_move  = (r, c)
            alpha = max(alpha, best_score)

        return best_move, best_score, self.nodes_explored

    def _minimax(self, board, current_player, depth, alpha, beta):
        self.nodes_explored += 1


        if depth >= self.max_depth:
            return evaluate_board(board, self.player)

        if is_full(board):
            return 0

        candidates = self._order_moves(
            board,
            get_candidate_moves(board),
            current_player
        )
        if not candidates:
            return 0

        is_maximizing = (current_player == self.player)
        next_player   = self.opponent if is_maximizing else self.player

        if is_maximizing:
            max_score = -INF
            for (r, c) in candidates:
                board[r][c] = current_player

                if check_win(board, current_player):
                    board[r][c] = EMPTY
                    return WIN_SCORE

                score = self._minimax(board, next_player, depth + 1, alpha, beta)
                board[r][c] = EMPTY
                max_score = max(max_score, score)
                alpha = max(alpha, max_score)

                if beta <= alpha:
                    self.pruned_count += 1
                    break
            return max_score

        else:
            min_score = INF
            for (r, c) in candidates:
                board[r][c] = current_player

                if check_win(board, current_player):
                    board[r][c] = EMPTY
                    return -WIN_SCORE

                score = self._minimax(board, next_player, depth + 1, alpha, beta)
                board[r][c] = EMPTY
                min_score = min(min_score, score)
                beta = min(beta, min_score)

                if beta <= alpha:
                    self.pruned_count += 1
                    break
            return min_score

    def _order_moves(self, board, candidates, player):
        center = BOARD_SIZE // 2

        def move_priority(move):
            r, c = move
            board[r][c] = player
            score = evaluate_board(board, player)
            board[r][c] = EMPTY
            dist  = abs(r - center) + abs(c - center)
            return -(score - dist)

        return sorted(candidates, key=move_priority)


class Benchmark:

    @staticmethod
    def run(board_state, depth=3, label="Skenario"):
        print(f"  {label}  |  Depth = {depth}")
        print_board(board_state)

        results = []

        algorithms = [
            ("Backtracking",           BacktrackingAI(PLAYER_BLACK, depth)),
            ("Dynamic Programming",    DynamicProgrammingAI(PLAYER_BLACK, depth)),
            ("Minimax + Alpha-Beta",   MinimaxAlphaBetaAI(PLAYER_BLACK, depth)),
        ]

        for name, ai in algorithms:
            board_copy = copy.deepcopy(board_state)
            start = time.perf_counter()
            move, score, nodes = ai.get_best_move(board_copy)
            elapsed = (time.perf_counter() - start) * 1000   # ms

            print(f"\n {name}")
            print(f"  Langkah terbaik  : baris {move[0]+1}, kolom {move[1]+1}")
            print(f"  Node dieksplorasi: {nodes:,}")
            print(f"  Waktu eksekusi   : {elapsed:.2f} ms")
            results.append((name, move, score, nodes, elapsed))


        print(f"\n{'─'*65}")
        print(f"  {'Algoritma':<26} {'Node':>10} {'Waktu (ms)':>12} {'Langkah':>10}")
        print(f"{'─'*65}")
        for name, move, score, nodes, elapsed in results:
            m = f"({move[0]+1},{move[1]+1})"
            print(f"  {name:<26} {nodes:>10,} {elapsed:>12.2f} {m:>10}")
        print(f"{'─'*65}\n")
        return results


def build_scenario_early():
    board = create_board()
    board[4][4] = PLAYER_BLACK
    board[4][5] = PLAYER_WHITE
    board[5][4] = PLAYER_WHITE
    return board


def build_scenario_mid():

    board = create_board()
    moves = [
    (4,4,1),(4,5,2),(3,3,2),(3,4,1),
    (5,5,2),(3,5,1),(6,6,2),(5,4,1),(2,3,2),
    (6,4,2),(2,5,1),(6,5,2),(2,4,1),
    ]    
    for r, c, p in moves:
        board[r][c] = p
    return board


def build_scenario_critical():

    board = create_board()

    for c in range(0, 4):
        board[4][c] = PLAYER_WHITE
    for r in range(2, 5):
        board[r][7] = PLAYER_BLACK
    board[5][4] = PLAYER_BLACK
    board[3][2] = PLAYER_BLACK
    board[6][3] = PLAYER_WHITE
    return board


if __name__ == "__main__":


    board1 = build_scenario_early()
    Benchmark.run(board1, depth=3, label="Skenario 1 — Awal Permainan (9×9, depth=3)")

    board2 = build_scenario_mid()
    Benchmark.run(board2, depth=3, label="Skenario 2 — Pertengahan Permainan (9×9, depth=3)")

    board3 = build_scenario_critical()
    Benchmark.run(board3, depth=3, label="Skenario 3 — Situasi Kritis (9×9, depth=3)")