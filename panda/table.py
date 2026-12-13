"""評価表 (マスごとの点数表) を使った AI。"""
from .othello import legal_moves


def eval_table(size=6):
    """size x size の標準の評価表を作る。table[row][column] が、そのマスの点数。

    角は高得点 (取られにくく、ひっくり返されない)。
    角のとなりは低得点 (置くと相手に角を取られやすい)。
    """
    table = [[0] * size for _ in range(size)]
    for row in range(size):
        for column in range(size):
            a = min(column, size - 1 - column)  # 左右の端からの距離
            b = min(row, size - 1 - row)        # 上下の端からの距離
            near, far = min(a, b), max(a, b)
            if near == 0 and far == 0:
                score = 30      # 角
            elif near == 0 and far == 1:
                score = -12     # 角のとなり (辺)
            elif near == 1 and far == 1:
                score = -15     # 角の斜めとなり
            elif near == 1:
                score = -3      # 内側の一周
            else:
                score = 0
            table[row][column] = score
    return table


def make_hyoka(table=None):
    """評価表 table を使う AI 関数を作る。table が None なら盤面に合わせた標準の表。

    置ける場所のうち、表の点数がいちばん高い場所に置く（同点なら左上が優先）。
    """
    def hyoka(board, stone):
        t = table if table is not None else eval_table(len(board))
        if len(t) != len(board) or any(len(r) != len(board[0]) for r in t):
            raise ValueError(
                f'評価表の大きさ ({len(t)}行 x {len(t[0])}列) が盤面 '
                f'({len(board)}行 x {len(board[0])}列) と合っていません')
        moves = legal_moves(board, stone)
        if not moves:
            raise ValueError('置ける場所がありません')
        return max(moves, key=lambda m: t[m[1]][m[0]])  # max は先に見つけた方を返す
    return hyoka


hyoka = make_hyoka()
