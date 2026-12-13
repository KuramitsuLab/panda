import unittest

import panda
from panda import (BLACK, WHITE, Game, PandaAI, make_board, move_stone,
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
            g = Game(PandaAI(), PandaAI(), 6)
            ev = g.play_all()
            self.assertEqual(ev[-1]['type'], 'end')
            self.assertTrue(g.over)

    def test_human_black_click(self):
        g = Game(None, PandaAI(), 6)
        self.assertEqual(g.start(), [])
        self.assertTrue(g.state()['human'])
        ev = g.click(3, 1)
        self.assertEqual(ev[0]['type'], 'move')
        self.assertEqual(ev[0]['stone'], BLACK)
        self.assertEqual(ev[1]['stone'], WHITE)  # AI replied
        self.assertTrue(g.state()['human'])

    def test_illegal_click(self):
        g = Game(None, PandaAI(), 6)
        self.assertEqual(g.click(0, 0)[0]['type'], 'illegal')

    def test_human_white_ai_moves_first(self):
        g = Game(PandaAI(), None, 6)
        ev = g.start()
        self.assertEqual([e['stone'] for e in ev], [BLACK])
        self.assertTrue(g.state()['human'])

    def test_foul_and_crash(self):
        class Bad:
            def place(self, board, stone):
                return 0, 0
        class Crash:
            def place(self, board, stone):
                raise RuntimeError('boom')
        for ai in (Bad(), Crash()):
            g = Game(ai, PandaAI(), 6)
            ev = g.play_all()
            self.assertEqual(ev[-2]['type'], 'foul')
            self.assertEqual(ev[-1]['result'], 'white')

    def test_ai_cannot_mutate_board(self):
        class Cheat:
            def place(self, board, stone):
                for row in board:
                    row[:] = [BLACK] * len(row)
                return 0, 0
        g = Game(Cheat(), PandaAI(), 6)
        g.play_all()
        self.assertEqual(count_stone(g.init_board), (2, 2))
        self.assertNotEqual(count_stone(g.board), (36, 0))

    def test_reset(self):
        g = Game(None, PandaAI(), 6)
        g.click(3, 1)
        r = g.handle('reset')
        self.assertEqual(r['init'], make_board(6))
        self.assertEqual(count_stone(g.board), (2, 2))


if __name__ == '__main__':
    unittest.main()
