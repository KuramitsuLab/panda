# panda 🐼

パンダオセロ — Google Colab 上でオセロを遊べて、自分でオセロ AI を作って戦わせられる教材ライブラリです。
盤面の表示・アニメーション・クリック操作は JavaScript で動き、AI は Python で書きます。

## インストール (Colab のセルで)

PyPI には登録していません。GitHub から直接インストールします。

```python
!pip install git+https://github.com/KuramitsuLab/panda
```

## 遊ぶ

```python
import panda
panda.play()          # 人間(黒) vs パンダ(pandaAI)。6x6
panda.play(board=8)   # 8x8
```

盤面をクリックして石を置きます（置ける場所には白い点が出ます）。

## AI を作る

AI は `place(board, stone)` という**関数**です。置く場所 `(column, row)`（列, 行）を返します。左上が `(0, 0)` で、列は左から、行は上から数えます。

```python
import panda

def leftmost(board, stone):
    # 置ける場所のうち、いちばん左上を選ぶ
    return panda.legal_moves(board, stone)[0]

panda.play(leftmost)                              # 人間(黒) vs leftmost
panda.play(black=leftmost, white=panda.pandaAI)  # 関数 vs 関数 の対戦を再生
panda.play(black=leftmost)                        # leftmost(黒) vs 人間(白)
panda.run(leftmost, panda.pandaAI)           # 対戦を再生して (黒の数, 白の数) を返す
```

| 呼び方 | 対戦 |
|---|---|
| `play()` | 人間(黒) vs `pandaAI` |
| `play(f)` / `play(white=f)` | 人間(黒) vs `f` |
| `play(black=f)` | `f`(黒) vs 人間(白) |
| `play(black=f1, white=f2)` | `f1` 対 `f2`（人間なし。結果を再生） |

- `board` は `board[row][column]` の 2 次元リスト（行が先）。**返す順番は `column, row`（列が先）で、`board[...]` とは逆**です。`0`: 空, `1`: 黒 (`panda.BLACK`), `2`: 白 (`panda.WHITE`)
- `stone` は自分の石 (`1` または `2`)
- `place` に渡される盤面はコピーなので、書き換えても本番の盤面には影響しません
- 置けない場所を返す・エラーを起こすと反則負けになります
- 画面には 🤖 と関数名が表示されます（`pandaAI` は 🐼）

## 評価表を使った AI

マスごとに点数をつけた「評価表」を使い、置ける場所のうち点数が一番高いマスに置く AI です。
角は高得点、角のとなりは低得点にするのが定番の考え方です。

```python
panda.play(panda.hyoka)                 # 標準の評価表 (盤面の大きさに合わせて自動)
panda.play(black=panda.hyoka, white=panda.pandaAI)

table = panda.eval_table(6)             # 標準の表を取り出す。table[row][column] が点数
table[0][0] = 100                       # 自分好みに書き換える
panda.play(panda.make_hyoka(table))     # 自分の評価表で AI を作る
```

- `hyoka(board, stone)` … 標準の評価表を使う AI（同点なら左上が優先）
- `make_hyoka(table)` … 評価表 `table` を使う AI 関数を作る
- `eval_table(size)` … 標準の評価表を作る。表は `board` と同じ `table[row][column]` の形

### 使える関数

| 関数 | 説明 |
|---|---|
| `hyoka(board, stone)` | 評価表を使う AI |
| `pandaAI(board, stone)` | パンダ AI。左上から探して最初に置ける場所に置く（いつも同じ手） |
| `legal_moves(board, stone)` | 置ける場所 `[(column, row), ...]` |
| `can_place_at(board, stone, column, row)` | `(column, row)` に置けるか |
| `can_place(board, stone)` | どこかに置けるか |
| `random(board, stone)` | 置ける場所からランダムに 1 つ |
| `move_stone(board, stone, column, row)` | 石を置いて board を更新。ひっくり返した座標のリストを返す |
| `copy(board)` | 盤面のコピー（先読み用） |
| `count_stone(board)` | `(黒の数, 白の数)` |

## 構成

```
panda/
  othello.py      ルール（表示に依存しない純 Python）
  game.py         対局進行。JS に渡すイベント列(move/pass/foul/end)を作る
  widget.py       JS ウィジェットの表示と Colab コールバックの登録
  static/         othello.js / othello.css（盤面の描画・アニメーション・クリック）
tests/            python -m unittest discover -s tests -t .
```

対戦モードでは JS からのクリックを `google.colab.output.register_callback` 経由で
Python に渡し、返ってきたイベント列を JS がアニメーション再生します。
そのため **対戦 (`play`) は Colab 上で動作**します。

## ライセンス

MIT
