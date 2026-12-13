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
panda.play()          # 6x6 の盤面で、パンダ(ランダムAI)と対戦
panda.play(board=8)   # 8x8
panda.play(human=panda.WHITE)  # 後手で遊ぶ
```

盤面をクリックして石を置きます（置ける場所には白い点が出ます）。

## AI を作る

`face()` と `place(board, stone)` を持つクラスを作ります。
`place` は置く場所 `(x, y)` を返します（左上が `(0, 0)`）。

```python
import panda

class MyAI(panda.PandaAI):
    def face(self):
        return '🦊'

    def place(self, board, stone):
        # 置ける場所のうち、いちばん左上を選ぶ
        x, y = panda.legal_moves(board, stone)[0]
        return x, y

panda.play(MyAI())               # 人間 vs MyAI
panda.run(MyAI(), panda.PandaAI())  # AI 同士の対戦を再生 → (黒の数, 白の数)
```

- `board` は `board[y][x]` の 2 次元リスト。`0`: 空, `1`: 黒 (`panda.BLACK`), `2`: 白 (`panda.WHITE`)
- `stone` は自分の石 (`1` または `2`)
- `place` に渡される盤面はコピーなので、書き換えても本番の盤面には影響しません
- 置けない場所を返す・エラーを起こすと反則負けになります

### 使える関数

| 関数 | 説明 |
|---|---|
| `legal_moves(board, stone)` | 置ける場所 `[(x, y), ...]` |
| `can_place_x_y(board, stone, x, y)` | `(x, y)` に置けるか |
| `can_place(board, stone)` | どこかに置けるか |
| `random_place(board, stone)` | 置ける場所からランダムに 1 つ |
| `move_stone(board, stone, x, y)` | 石を置いて board を更新。ひっくり返した座標のリストを返す |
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
