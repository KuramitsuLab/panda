import unittest

import panda
from panda import (BLACK, WHITE, Game, random_place, pandaAI, make_board, move_stone,
                   can_place_x_y, legal_moves, count_stone, random_place)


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
        self.assertFalse(can_place_x_y(b, BLACK, 2, 2))   # occupied
        self.assertFalse(can_place_x_y(b, BLACK, -1, 0))  # out of range

    def test_random_place_legal(self):
        b = make_board(6)
        for _ in range(20):
            x, y = random_place(b, BLACK)
            self.assertTrue(can_place_x_y(b, BLACK, x, y))


class GameFlow(unittest.TestCase):
    def test_ai_vs_ai_finishes(self):
        for _ in range(20):
            g = Game(random_place, random_place, 6)
            ev = g.play_all()
            self.assertEqual(ev[-1]['type'], 'end')
            self.assertTrue(g.over)

    def test_human_black_click(self):
        g = Game(None, random_place, 6)
        self.assertEqual(g.start(), [])
        self.assertTrue(g.state()['human'])
        ev = g.click(3, 1)
        self.assertEqual(ev[0]['type'], 'move')
        self.assertEqual(ev[0]['stone'], BLACK)
        self.assertEqual(ev[1]['stone'], WHITE)  # AI replied
        self.assertTrue(g.state()['human'])

    def test_illegal_click(self):
        g = Game(None, random_place, 6)
        self.assertEqual(g.click(0, 0)[0]['type'], 'illegal')

    def test_human_white_ai_moves_first(self):
        g = Game(random_place, None, 6)
        ev = g.start()
        self.assertEqual([e['stone'] for e in ev], [BLACK])
        self.assertTrue(g.state()['human'])

    def test_foul_and_crash(self):
        def bad(board, stone):
            return 0, 0

        def crash(board, stone):
            raise RuntimeError('boom')
        for ai in (bad, crash):
            g = Game(ai, random_place, 6)
            ev = g.play_all()
            self.assertEqual(ev[-2]['type'], 'foul')
            self.assertEqual(ev[-1]['result'], 'white')

    def test_ai_cannot_mutate_board(self):
        def cheat(board, stone):
            for row in board:
                row[:] = [BLACK] * len(row)
            return 0, 0
        g = Game(cheat, random_place, 6)
        g.play_all()
        self.assertEqual(count_stone(g.init_board), (2, 2))
        self.assertNotEqual(count_stone(g.board), (36, 0))

    def test_reset(self):
        g = Game(None, random_place, 6)
        g.click(3, 1)
        r = g.handle('reset')
        self.assertEqual(r['init'], make_board(6))
        self.assertEqual(count_stone(g.board), (2, 2))

    def test_labels(self):
        from panda.game import label
        self.assertEqual(label(pandaAI), '🐼')
        self.assertEqual(label(random_place), '🤖 random_place')
        self.assertEqual(label(lambda b, s: (0, 0)), '🤖')

        def my_ai(b, s):
            return 0, 0
        self.assertEqual(label(my_ai), '🤖 my_ai')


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
        f = lambda b, s: random_place(b, s)
        panda.play(f)
        self.assertIs(self.shown[0][0].players[WHITE], f)

    def test_black_only_human_is_white(self):
        panda.play(black=random_place)
        g, _ = self.shown[0]
        self.assertIsNone(g.players[WHITE])

    def test_func_vs_func_replays(self):
        panda.play(black=random_place, white=random_place, board=8)
        g, replay = self.shown[0]
        self.assertEqual(replay[-1]['type'], 'end')

    def test_conflict(self):
        with self.assertRaises(ValueError):
            panda.play(random_place, black=random_place)

    def test_run_returns_counts(self):
        b, w = panda.run()
        self.assertEqual(b + w, sum(1 for row in self.shown[0][0].board for v in row if v))


if __name__ == '__main__':
    unittest.main()
