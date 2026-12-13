"""オセロのルール（表示に依存しない純粋なロジック）。

盤面は 2 次元リスト ``board[row][column]``。 0: 空, 1: 黒(BLACK), 2: 白(WHITE)。
座標は (column, row) = (列, 行) で 0 始まり。左上が (0, 0)。
盤面は board[row][column] で参照する（行が先、列が後）。
"""
import random as _random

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


def _flips(board, color, column, row):
    """(column, row) に color を置いたときにひっくり返る石の座標リスト。"""
    height, width = len(board), len(board[0])
    if not (0 <= column < width and 0 <= row < height) or board[row][column] != EMPTY:
        return []
    opponent = 3 - color
    result = []
    for dc, dr in DIRECTIONS:
        c, r = column + dc, row + dr
        line = []
        while 0 <= c < width and 0 <= r < height and board[r][c] == opponent:
            line.append((c, r))
            c += dc
            r += dr
        if line and 0 <= c < width and 0 <= r < height and board[r][c] == color:
            result.extend(line)
    return result


def can_place_at(board, color, column, row):
    """color (1:黒, 2:白) を (column, row) = (列, 行) に置けるなら True。"""
    return len(_flips(board, color, column, row)) > 0


def legal_moves(board, color):
    """color が置けるすべての場所 [(column, row), ...]。"""
    return [(column, row)
            for row in range(len(board))
            for column in range(len(board[0]))
            if can_place_at(board, color, column, row)]


def can_place(board, color):
    """color が置ける場所がどこかにあれば True。"""
    return len(legal_moves(board, color)) > 0


def random(board, color):
    """置ける場所からランダムに 1 つ選んで (column, row) を返す。"""
    moves = legal_moves(board, color)
    if not moves:
        raise ValueError('置ける場所がありません')
    return _random.choice(moves)


def move_stone(board, color, column, row):
    """石を置いてひっくり返す（board を直接書き換える）。

    ひっくり返した石の座標リストを返す。置けない場所なら何もせず [] を返す。
    """
    flips = _flips(board, color, column, row)
    if flips:
        board[row][column] = color
        for c, r in flips:
            board[r][c] = color
    return flips


def count_stone(board):
    """(黒の数, 白の数) を返す。"""
    black = sum(row.count(BLACK) for row in board)
    white = sum(row.count(WHITE) for row in board)
    return black, white


def pandaAI(board, color):
    """パンダ AI: 左上から順に探して、最初に置ける場所に置く（いつも同じ手を打つ）。

    AI は place(board, color) という関数で、置く場所 (column, row) = (列, 行) を返す。
    これを真似して自分の AI を作ろう。
    """
    for row in range(len(board)):
        for column in range(len(board[0])):
            if can_place_at(board, color, column, row):
                return column, row
    raise ValueError('置ける場所がありません')
