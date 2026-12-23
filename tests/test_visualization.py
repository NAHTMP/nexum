import os
import random
import sys
import unittest
import math
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
PYTHON_DIR = ROOT / "python"
sys.path.insert(0, str(PYTHON_DIR))

import pygame

from nexum import Nexum
from visualization import (
    Ball,
    BinaryTreeRenderer,
    draw_arrow,
    sync_balls_from_structure,
)


class VisualizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def render_frame(self, count):
        surface = pygame.Surface((800, 600))
        surface.fill((0, 0, 0))
        structure = Nexum.of_size(count, random.Random(count))
        center_x, center_y = 400, 300
        layout_radius = min(800, 600) // (12 if count < 9 else 9)
        balls = []
        for index, primary in enumerate(structure.primaries):
            angle = 2 * 3.141592653589793 * index / count
            ball = Ball(800, 600, primary)
            ball.set_base_position(
                int(center_x + layout_radius * math.cos(angle)),
                int(center_y + layout_radius * math.sin(angle)),
            )
            ball.radius = 17 if count < 9 else 15
            ball.draw(surface)
            balls.append(ball)
        for index, ball in enumerate(balls):
            next_ball = balls[(index + 1) % len(balls)]
            draw_arrow(
                surface, (255, 255, 255),
                (ball.x, ball.y), (next_ball.x, next_ball.y),
                ball.radius, next_ball.radius,
            )
        return surface

    def test_composite_frames_contain_pixels_at_3_5_and_14(self):
        for count in (3, 5, 14):
            with self.subTest(count=count):
                surface = self.render_frame(count)
                content_pixels = sum(
                    1
                    for y in range(surface.get_height())
                    for x in range(surface.get_width())
                    if surface.get_at((x, y)) != (0, 0, 0, 255)
                )
                self.assertGreater(content_pixels, 0)

    def test_bst_leaf_to_external_edge_is_drawn(self):
        surface = pygame.Surface((800, 600))
        structure = Nexum.of_size(3, random.Random(3))
        primary = structure.head
        primary.generate_tree(random.Random(3))
        renderer = BinaryTreeRenderer(80, 30)
        leaves = renderer.draw_tree(
            surface, primary, (400, 300), leaf_positions=[]
        )
        external = (700, 300)
        line_calls = []
        original_line = pygame.draw.line

        def counted_line(*args, **kwargs):
            line_calls.append(args)
            return original_line(*args, **kwargs)

        pygame.draw.line = counted_line
        try:
            for leaf in leaves:
                draw_arrow(
                    surface, (255, 0, 0), leaf, external,
                    renderer.node_radius, 20,
                )
        finally:
            pygame.draw.line = original_line
        self.assertTrue(leaves)
        self.assertGreaterEqual(len(line_calls), len(leaves))

    def test_no_external_image_or_font_asset_loader_is_used(self):
        def forbidden(*args, **kwargs):
            raise AssertionError("external asset loader used")

        original_load = pygame.image.load
        original_sysfont = pygame.font.SysFont
        pygame.image.load = forbidden
        pygame.font.SysFont = forbidden
        try:
            surface = self.render_frame(5)
            self.assertIsInstance(surface, pygame.Surface)
        finally:
            pygame.image.load = original_load
            pygame.font.SysFont = original_sysfont

    def test_structural_append_remove_is_observed_next_frame(self):
        structure = Nexum.of_size(3, random.Random(11))
        balls = []
        sync_balls_from_structure(structure, balls, 800, 600, 400, 300, 17)
        structure.append(5)
        sync_balls_from_structure(structure, balls, 800, 600, 400, 300, 17)
        self.assertEqual(len(balls), 4)
        self.assertEqual(len(balls), structure.count)

        structure.remove(structure.tail)
        sync_balls_from_structure(structure, balls, 800, 600, 400, 300, 17)
        self.assertEqual(len(balls), 3)
        self.assertEqual(len(balls), structure.count)

    def test_rendering_does_not_mutate_structure(self):
        structure = Nexum.of_size(5, random.Random(15))
        structure.head.generate_tree(random.Random(15))

        def snapshot():
            primaries = structure.primaries
            return (
                tuple(id(node) for node in primaries),
                tuple(id(node.direct) if node.direct is not None else None for node in primaries),
                tuple(id(node.auxiliary.target) if node.auxiliary is not None else None for node in primaries),
                tuple(id(node.external) if node.external is not None else None for node in primaries),
                id(structure.current),
                id(structure.head),
                id(structure.tail),
                structure.count,
                tuple(node.tree_expanded for node in primaries),
            )

        before = snapshot()
        surface = self.render_frame(5)
        balls = []
        sync_balls_from_structure(
            structure,
            balls,
            800,
            600,
            400,
            300,
            17,
        )
        for ball in balls:
            ball.draw(surface)
        after = snapshot()
        self.assertEqual(before, after)

    def test_skewed_tree_nodes_stay_inside_surface(self):
        surface = pygame.Surface((800, 600))
        structure = Nexum([9, 5, 7])
        primary = structure.head
        primary.expand_with((9, 10, 11, 12, 13, 14, 15, 16, 17))
        renderer = BinaryTreeRenderer(80, 30)
        drawn_positions = []
        original_circle = pygame.draw.circle

        def counted_circle(target, color, position, radius, *args, **kwargs):
            drawn_positions.append(position)
            return original_circle(target, color, position, radius, *args, **kwargs)

        pygame.draw.circle = counted_circle
        try:
            renderer.draw_tree(
                surface,
                primary,
                (400, 300),
                leaf_positions=[],
            )
        finally:
            pygame.draw.circle = original_circle

        self.assertTrue(drawn_positions)
        for position in drawn_positions:
            x, y = position
            self.assertGreaterEqual(x, renderer.node_radius)
            self.assertGreaterEqual(y, renderer.node_radius)
            self.assertLessEqual(x, 800 - renderer.node_radius)
            self.assertLessEqual(y, 600 - renderer.node_radius)


if __name__ == "__main__":
    unittest.main()
