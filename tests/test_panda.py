import unittest

import panda
from panda import (BLACK, WHITE, Game, random, pandaAI, make_board, move_stone,
                   can_place_at, legal_moves, count_stone, random)


class Rules(unittest.TestCase):
    def test_initial_6(self):
        b = make_board(6)
        self.assertEqual(b[2][2], BLACK)
        self.assertEqual(b[2][3], WHITE)
        self.assertEqual(count_stone(b), (2, 2))

    def test_initial_8(self):
        b = make_board(8)
        self.assertEqual((b[3][3], b[3][4], b[4][3], b[4][4]), (1, 2, 2, 1))

    def test_bad_size(self):
        with self.assertRaises(ValueError):
            make_board(5)

    def test_legal_first_moves(self):
        self.assertEqual(sorted(legal_moves(make_board(8), BLACK)),
                         sorted([(3, 5), (4, 2), (2, 4), (5, 3)]))

    def test_move_flips(self):
        b = make_board(6)
        flips = move_stone(b, BLACK, 3, 1)
        self.assertEqual(flips, [(3, 2)])
        self.assertEqual(count_stone(b), (4, 1))

    def test_illegal_move_noop(self):
        b = make_board(6)
        self.assertEqual(move_stone(b, BLACK, 0, 0), [])
        self.assertEqual(b, make_board(6))
        self.assertFalse(can_place_at(b, BLACK, 2, 2))   # occupied
        self.assertFalse(can_place_at(b, BLACK, -1, 0))  # out of range

    def test_random_legal(self):
        b = make_board(6)
        for _ in range(20):
            x, y = random(b, BLACK)
            self.assertTrue(can_place_at(b, BLACK, x, y))


class GameFlow(unittest.TestCase):
    def test_ai_vs_ai_finishes(self):
        for _ in range(20):
            g = Game(random, random, 6)
            ev = g.play_all()
            self.assertEqual(ev[-1]['type'], 'end')
            self.assertTrue(g.over)

    def test_human_black_click(self):
        g = Game(None, random, 6)
        self.assertEqual(g.start(), [])
        self.assertTrue(g.state()['human'])
        ev = g.click(3, 1)
        self.assertEqual(ev[0]['type'], 'move')
        self.assertEqual(ev[0]['stone'], BLACK)
        self.assertEqual(ev[1]['stone'], WHITE)  # AI replied
        self.assertTrue(g.state()['human'])

    def test_illegal_click(self):
        g = Game(None, random, 6)
        self.assertEqual(g.click(0, 0)[0]['type'], 'illegal')

    def test_human_white_ai_moves_first(self):
        g = Game(random, None, 6)
        ev = g.start()
        self.assertEqual([e['stone'] for e in ev], [BLACK])
        self.assertTrue(g.state()['human'])

    def test_foul_and_crash(self):
        def bad(board, stone):
            return 0, 0

        def crash(board, stone):
            raise RuntimeError('boom')
        for ai in (bad, crash):
            g = Game(ai, random, 6)
            ev = g.play_all()
            self.assertEqual(ev[-2]['type'], 'foul')
            self.assertEqual(ev[-1]['result'], 'white')

    def test_ai_cannot_mutate_board(self):
        def cheat(board, stone):
            for row in board:
                row[:] = [BLACK] * len(row)
            return 0, 0
        g = Game(cheat, random, 6)
        g.play_all()
        self.assertEqual(count_stone(g.init_board), (2, 2))
        self.assertNotEqual(count_stone(g.board), (36, 0))

    def test_reset(self):
        g = Game(None, random, 6)
        g.click(3, 1)
        r = g.handle('reset')
        self.assertEqual(r['init'], make_board(6))
        self.assertEqual(count_stone(g.board), (2, 2))

    def test_labels(self):
        from panda.game import label
        self.assertEqual(label(pandaAI), '🐼')
        self.assertEqual(label(random), '🤖 random')
        self.assertEqual(label(lambda b, s: (0, 0)), '🤖')

        def my_ai(b, s):
            return 0, 0
        self.assertEqual(label(my_ai), '🤖 my_ai')


class FriendlyErrors(unittest.TestCase):
    def foul(self, fn):
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            ev = Game(fn, pandaAI, 6).play_all()
        f = [e for e in ev if e['type'] == 'foul']
        self.assertEqual(len(f), 1)
        self.assertEqual(ev[-1]['result'], 'white')
        return f[0]

    def test_none(self):
        def f(board, stone):
            pass
        self.assertIn('None', self.foul(f)['reason'])

    def test_single_int(self):
        self.assertIn('2 つ', self.foul(lambda b, s: 3)['reason'])

    def test_three_values(self):
        self.assertIn('3 個', self.foul(lambda b, s: (1, 2, 3))['reason'])

    def test_float_and_str(self):
        self.assertIn('整数', self.foul(lambda b, s: (3.0 / 1, 1))['reason'])
        self.assertIn('int(', self.foul(lambda b, s: ('3', 1))['hint'])

    def test_swapped_xy_detected(self):
        from panda.check import check_move, MoveError
        b = [[0] * 6 for _ in range(6)]
        b[2][2], b[2][3] = BLACK, WHITE   # 黒は x=4, y=2 に置ける
        self.assertEqual(check_move(b, BLACK, (4, 2)), (4, 2))
        with self.assertRaises(MoveError) as c:
            check_move(b, BLACK, (2, 4))  # x と y が逆
        self.assertIn('挟めません', c.exception.reason)
        self.assertIn('(column, row) = (4, 2)', c.exception.hint)

    def test_out_of_range_and_occupied(self):
        self.assertIn('盤面の外', self.foul(lambda b, s: (6, 0))['reason'])
        self.assertIn('すでに石', self.foul(lambda b, s: (2, 2))['reason'])

    def test_exception_has_location(self):
        def f(board, stone):
            return board[99][0]
        e = self.foul(f)
        self.assertIn('IndexError', e['reason'])
        self.assertIn('行目', e['hint'])
        self.assertIn('board[99][0]', e['hint'])

    def test_numpy_like_ints_ok(self):
        class I:
            def __init__(self, v): self.v = v
            def __index__(self): return self.v
        g = Game(lambda b, s: (I(3), I(1)), pandaAI, 6)
        self.assertEqual(g.play_all()[0]['type'], 'move')

    def test_validate_not_callable(self):
        with self.assertRaises(TypeError) as c:
            Game(pandaAI([[0]*6]*6 if False else make_board(6), BLACK), None, 6)
        self.assertIn('関数ではありません', str(c.exception))

    def test_validate_arity(self):
        def one(board):
            return 0, 0
        with self.assertRaises(TypeError) as c:
            Game(one, None, 6)
        self.assertIn('引数を 2 つ', str(c.exception))


class PandaAITest(unittest.TestCase):
    def test_first_legal_from_top_left(self):
        b = make_board(6)
        self.assertEqual(pandaAI(b, BLACK), (3, 1))
        self.assertEqual(pandaAI(b, WHITE), (2, 1))

    def test_deterministic_full_game(self):
        r1 = Game(pandaAI, pandaAI, 8).play_all()
        r2 = Game(pandaAI, pandaAI, 8).play_all()
        strip = lambda ev: [{k: v for k, v in e.items() if k != 'time'} for e in ev]
        self.assertEqual(strip(r1), strip(r2))
        self.assertEqual(r1[-1]['type'], 'end')


class HyokaTest(unittest.TestCase):
    def test_table_shape(self):
        for n in (4, 6, 8):
            t = panda.eval_table(n)
            self.assertEqual((len(t), len(t[0])), (n, n))
            self.assertEqual(t[0][0], 30)
            self.assertEqual(t[0][n - 1], t[n - 1][0])  # 対称
        self.assertEqual(panda.eval_table(8)[1][1], -15)

    def test_prefers_corner(self):
        b = [[0] * 6 for _ in range(6)]
        b[0][1], b[0][2] = WHITE, BLACK      # 黒は (0,0) の角に置ける
        b[3][3], b[3][4], b[3][5] = BLACK, WHITE, 0
        self.assertEqual(panda.hyoka(b, BLACK), (0, 0))

    def test_custom_table_and_size_check(self):
        t = [[0] * 6 for _ in range(6)]
        t[4][2] = 99                          # 初期盤面で黒が置ける (2,4) を最優先
        self.assertEqual(panda.make_hyoka(t)(make_board(6), BLACK), (2, 4))
        with self.assertRaises(ValueError):
            panda.make_hyoka(t)(make_board(8), BLACK)

    def test_full_game_and_label(self):
        from panda.game import label
        ev = Game(panda.hyoka, pandaAI, 8).play_all()
        self.assertEqual(ev[-1]['type'], 'end')
        self.assertEqual(label(panda.hyoka), '🤖 hyoka')

    def test_beats_random_mostly(self):
        wins = 0
        for _ in range(100):
            ev = Game(panda.hyoka, random, 8).play_all()
            wins += ev[-1]['result'] == 'black'
        self.assertGreater(wins, 55)


class PlayAPI(unittest.TestCase):
    def setUp(self):
        import panda.widget as w
        self.shown = []
        self._orig = w.show
        w.show = lambda game, replay=None, width=360: self.shown.append((game, replay))

    def tearDown(self):
        import panda.widget as w
        w.show = self._orig

    def test_default_human_vs_panda(self):
        panda.play()
        g, replay = self.shown[0]
        self.assertIsNone(replay)
        self.assertIsNone(g.players[BLACK])
        self.assertIs(g.players[WHITE], pandaAI)

    def test_positional_ai_is_white(self):
        f = lambda b, s: random(b, s)
        panda.play(f)
        self.assertIs(self.shown[0][0].players[WHITE], f)

    def test_black_only_human_is_white(self):
        panda.play(black=random)
        g, _ = self.shown[0]
        self.assertIsNone(g.players[WHITE])

    def test_func_vs_func_replays(self):
        panda.play(black=random, white=random, board=8)
        g, replay = self.shown[0]
        self.assertEqual(replay[-1]['type'], 'end')

    def test_conflict(self):
        with self.assertRaises(ValueError):
            panda.play(random, black=random)

    def test_run_returns_counts(self):
        b, w = panda.run()
        self.assertEqual(b + w, sum(1 for row in self.shown[0][0].board for v in row if v))


if __name__ == '__main__':
    unittest.main()
