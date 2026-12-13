"""オセロのルール（表示に依存しない純粋なロジック）。

盤面は 2 次元リスト ``board[y][x]``。 0: 空, 1: 黒(BLACK), 2: 白(WHITE)。
座標は (x, y) で 0 始まり。左上が (0, 0)。
"""
import random

EMPTY = 0
BLACK = 1
WHITE = 2

DIRECTIONS = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]


def make_board(size=6):
    """size x size の初期盤面を作る。size は 4 以上の偶数。"""
    if size < 4 or size % 2 != 0:
        raise ValueError('盤面の大きさは 4 以上の偶数にしてください')
    board = [[EMPTY] * size for _ in range(size)]
    h = size // 2
    board[h - 1][h - 1] = board[h][h] = BLACK
    board[h - 1][h] = board[h][h - 1] = WHITE
    return board


def copy(board):
    """盤面をコピーする。"""
    return [row[:] for row in board]


def _flips(board, stone, x, y):
    """(x, y) に stone を置いたときにひっくり返る石の座標リスト。"""
    h, w = len(board), len(board[0])
    if not (0 <= x < w and 0 <= y < h) or board[y][x] != EMPTY:
        return []
    opponent = 3 - stone
    result = []
    for dx, dy in DIRECTIONS:
        nx, ny = x + dx, y + dy
        line = []
        while 0 <= nx < w and 0 <= ny < h and board[ny][nx] == opponent:
            line.append((nx, ny))
            nx += dx
            ny += dy
        if line and 0 <= nx < w and 0 <= ny < h and board[ny][nx] == stone:
            result.extend(line)
    return result


def can_place_x_y(board, stone, x, y):
    """stone (1:黒, 2:白) を (x, y) に置けるなら True。"""
    return len(_flips(board, stone, x, y)) > 0


def legal_moves(board, stone):
    """stone が置けるすべての座標 [(x, y), ...]。"""
    return [(x, y)
            for y in range(len(board))
            for x in range(len(board[0]))
            if can_place_x_y(board, stone, x, y)]


def can_place(board, stone):
    """stone が置ける場所がどこかにあれば True。"""
    return len(legal_moves(board, stone)) > 0


def random_place(board, stone):
    """置ける場所からランダムに 1 つ選んで (x, y) を返す。"""
    moves = legal_moves(board, stone)
    if not moves:
        raise ValueError('置ける場所がありません')
    return random.choice(moves)


def move_stone(board, stone, x, y):
    """石を置いてひっくり返す（board を直接書き換える）。

    ひっくり返した石の座標リストを返す。置けない場所なら何もせず [] を返す。
    """
    flips = _flips(board, stone, x, y)
    if flips:
        board[y][x] = stone
        for fx, fy in flips:
            board[fy][fx] = stone
    return flips


def count_stone(board):
    """(黒の数, 白の数) を返す。"""
    black = sum(row.count(BLACK) for row in board)
    white = sum(row.count(WHITE) for row in board)
    return black, white


def pandaAI(board, stone):
    """パンダ AI: 左上から順に探して、最初に置ける場所に置く（いつも同じ手を打つ）。

    AI は place(board, stone) という関数で、置く場所 (x, y) を返す。
    これを真似して自分の AI を作ろう。
    """
    for y in range(len(board)):
        for x in range(len(board[0])):
            if can_place_x_y(board, stone, x, y):
                return x, y
    raise ValueError('置ける場所がありません')
