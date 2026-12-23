import pygame
import math
import sys
import random

from nexum import (
    MAX_DISPLAY_NODES,
    MIN_PRIMARY_NODES,
    Nexum,
    parse_primary_count,
)

_font_cache = {}

def get_font(size):
    if size not in _font_cache:
        _font_cache[size] = pygame.font.Font(None, size)
    return _font_cache[size]

def create_fullscreen_window():
    pygame.init()
    info = pygame.display.Info()
    width, height = info.current_w, info.current_h
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Nexum")
    return screen

class Ball:
    def __init__(self, screen_width, screen_height, primary):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.radius = 50
        self.color = (255, 255, 255)
        self.x = screen_width // 2
        self.y = screen_height // 2
        self.primary = primary
        self.value = primary.value
        pygame.font.init()
        self.font = get_font(36)
        self.original_x = screen_width // 2
        self.original_y = screen_height // 2
        self.animation_time = random.random() * 2 * math.pi
        self.animation_speed = 0.06
        self.animation_radius = 3
    def update_position(self):
        self.animation_time += self.animation_speed
        offset_x = math.cos(self.animation_time) * self.animation_radius
        offset_y = math.sin(self.animation_time * 0.7) * self.animation_radius
        self.x = self.original_x + offset_x
        self.y = self.original_y + offset_y
    def set_base_position(self, x, y):
        self.original_x = x
        self.original_y = y
        self.x = x
        self.y = y
    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (self.x, self.y), self.radius)
        text_surface = self.font.render(str(self.value), True, (0, 0, 0))
        text_rect = text_surface.get_rect(center=(self.x, self.y))
        surface.blit(text_surface, text_rect)


def sync_balls_from_structure(structure, balls, screen_width, screen_height,
                              center_x, center_y, ball_radius):
    """Synchronize renderer view objects with the structural primaries."""
    by_primary = {ball.primary: ball for ball in balls}
    layout_radius = max(
        ball_radius + 30,
        int(min(screen_width, screen_height) * 0.28),
    )
    synchronized = []
    for index, primary in enumerate(structure.primaries):
        ball = by_primary.get(primary)
        if ball is None:
            ball = Ball(screen_width, screen_height, primary)
            ball.animation_time = random.random() * 2 * math.pi
        angle = 2 * math.pi * index / structure.count
        ball.set_base_position(
            int(center_x + layout_radius * math.cos(angle)),
            int(center_y + layout_radius * math.sin(angle)),
        )
        ball.radius = ball_radius
        synchronized.append(ball)
    balls[:] = synchronized
    return layout_radius

class BinaryTreeRenderer:
    def __init__(self, dx, dy, angle=0, node_radius=10, reduction=0.8, left_bias=1.5):
        self.dx = dx
        self.dy = dy
        self.angle = angle
        self.node_radius = node_radius
        self.reduction = reduction
        self.left_bias = left_bias
    @staticmethod
    def rotate_offset(offset, angle):
        ox, oy = offset
        return (ox * math.cos(angle) - oy * math.sin(angle),
                ox * math.sin(angle) + oy * math.cos(angle))
    def adjust_line(self, p1, p2):
        theta = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        new_p1 = (p1[0] + self.node_radius * math.cos(theta),
                  p1[1] + self.node_radius * math.sin(theta))
        new_p2 = (p2[0] - self.node_radius * math.cos(theta),
                  p2[1] - self.node_radius * math.sin(theta))
        return new_p1, new_p2
    @staticmethod
    def _tree_height(node):
        if node is None:
            return 0
        return 1 + max(
            BinaryTreeRenderer._tree_height(node.left),
            BinaryTreeRenderer._tree_height(node.right),
        )
    def draw_subtree(self, surface, node, pos, depth, leaf_positions):
        if node is None:
            return
        drawn_left = False
        drawn_right = False
        if node.left:
            drawn_left = True
            effective_dx = self.dx * (self.left_bias if depth==1 else 1) * (1.0 if depth==1 else self.reduction**(depth-1))
            offset_left = BinaryTreeRenderer.rotate_offset((effective_dx, -self.dy*(1.0 if depth==1 else self.reduction**(depth-1))), self.angle)
            left_pos = (pos[0] + offset_left[0], pos[1] + offset_left[1])
            draw_arrow(surface, (255,255,255), pos, left_pos,
                       start_padding=self.node_radius, end_padding=self.node_radius,
                       arrow_width=2, arrow_size=6)
            pygame.draw.circle(surface, (255,255,255), (int(left_pos[0]), int(left_pos[1])), self.node_radius)
            font = get_font(20)
            text_surface = font.render(str(node.left.value), True, (0,0,0))
            text_rect = text_surface.get_rect(center=(int(left_pos[0]), int(left_pos[1])))
            surface.blit(text_surface, text_rect)
            self.draw_subtree(surface, node.left, left_pos, depth+1, leaf_positions)
        if node.right:
            drawn_right = True
            effective_dx = self.dx * (1.0 if depth==1 else self.reduction**(depth-1))
            offset_right = BinaryTreeRenderer.rotate_offset((effective_dx, self.dy*(1.0 if depth==1 else self.reduction**(depth-1))), self.angle)
            right_pos = (pos[0] + offset_right[0], pos[1] + offset_right[1])
            draw_arrow(surface, (255,255,255), pos, right_pos,
                       start_padding=self.node_radius, end_padding=self.node_radius,
                       arrow_width=2, arrow_size=6)
            pygame.draw.circle(surface, (255,255,255), (int(right_pos[0]), int(right_pos[1])), self.node_radius)
            font = get_font(20)
            text_surface = font.render(str(node.right.value), True, (0,0,0))
            text_rect = text_surface.get_rect(center=(int(right_pos[0]), int(right_pos[1])))
            surface.blit(text_surface, text_rect)
            self.draw_subtree(surface, node.right, right_pos, depth+1, leaf_positions)
        if not drawn_left and not drawn_right:
            pygame.draw.circle(surface, (255,255,255), (int(pos[0]), int(pos[1])), self.node_radius)
            font = get_font(20)
            text_surface = font.render(str(node.value), True, (0,0,0))
            text_rect = text_surface.get_rect(center=(int(pos[0]), int(pos[1])))
            surface.blit(text_surface, text_rect)
            leaf_positions.append(pos)
    def draw_tree(self, surface, root, start_pos, leaf_positions=None):
        if leaf_positions is None:
            leaf_positions = []
        height = self._tree_height(root)
        width, height_px = surface.get_size()
        available_width = max(40, width * 0.24)
        available_height = max(40, height_px * 0.24)
        scale = min(
            1.0,
            available_width / max(40, self.dx * max(1, height)),
            available_height / max(40, self.dy * max(1, height)),
        )
        original_dx, original_dy = self.dx, self.dy
        self.dx *= scale
        self.dy *= scale
        try:
            self.draw_subtree(surface, root, start_pos, 1, leaf_positions)
        finally:
            self.dx, self.dy = original_dx, original_dy
        return leaf_positions

def draw_arrow(surface, color, start, end, start_padding, end_padding, arrow_width=3, arrow_size=8):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length == 0:
        return
    ux, uy = dx/length, dy/length
    new_start = (start[0] + ux*start_padding, start[1] + uy*start_padding)
    new_end = (end[0] - ux*end_padding, end[1] - uy*end_padding)
    pygame.draw.line(surface, color, new_start, new_end, arrow_width)
    angle = math.atan2(new_end[1] - new_start[1], new_end[0] - new_start[0])
    base = (new_end[0] - arrow_size * math.cos(angle), new_end[1] - arrow_size * math.sin(angle))
    left_offset = (arrow_size * math.cos(angle - math.pi/2), arrow_size * math.sin(angle - math.pi/2))
    p_left = (base[0] + left_offset[0], base[1] + left_offset[1])
    pygame.draw.polygon(surface, color, [new_end, p_left, base])

class InputBox:
    def __init__(self, x, y, w, h, text=''):
        self.rect = pygame.Rect(x, y, w, h)
        self.color_inactive = pygame.Color('lightskyblue3')
        self.color_active = pygame.Color('dodgerblue2')
        self.color = self.color_inactive
        self.text = text
        self.font = get_font(32)
        self.txt_surface = self.font.render(text, True, self.color)
        self.active = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = True
            else:
                self.active = False
            self.color = self.color_active if self.active else self.color_inactive
        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_RETURN:
                    pass  
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                else:
                    self.text += event.unicode
                self.txt_surface = self.font.render(self.text, True, self.color)

    def update(self):
        width = max(200, self.txt_surface.get_width() + 10)
        self.rect.w = width

    def draw(self, screen):
        screen.blit(self.txt_surface, (self.rect.x+5, self.rect.y+5))
        pygame.draw.rect(screen, self.color, self.rect, 2)

class Button:
    def __init__(self, x, y, w, h, text, callback, font_size=32):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.callback = callback
        self.font = get_font(font_size)
        self.txt_surface = self.font.render(text, True, (255, 255, 255))
        self.color = (70, 70, 70)

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)
        text_rect = self.txt_surface.get_rect(center=self.rect.center)
        screen.blit(self.txt_surface, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.callback()

def run_game(num_balls):
    screen = create_fullscreen_window()
    clock = pygame.time.Clock()
    screen_width, screen_height = screen.get_size()
    structure = Nexum.of_size(num_balls)
    ball_radius = max(
        8,
        min(17, int(min(screen_width, screen_height) / max(18, num_balls * 2))),
    )
    layout_radius = max(
        ball_radius + 30,
        int(min(screen_width, screen_height) * 0.28),
    )
    center_x = screen_width // 2
    center_y = screen_height // 2
    balls = []
    for i, primary in enumerate(structure.primaries):
        angle = 2*math.pi*i/num_balls
        ball_x = int(center_x+layout_radius*math.cos(angle))
        ball_y = int(center_y+layout_radius*math.sin(angle))
        ball = Ball(screen_width, screen_height, primary)
        ball.set_base_position(ball_x, ball_y)
        ball.radius = ball_radius
        ball.animation_time = random.random()*2*math.pi
        balls.append(ball)
    def minimize_window():
        pygame.display.iconify()
    def close_window():
        pygame.quit()
        sys.exit()
    back_to_menu = False
    running = True
    def back_to_menu_callback():
        nonlocal back_to_menu, running
        back_to_menu = True
        running = False
    # Integrate menu, minimize, and close controls.
    back_button_menu = Button(10,10,110,30,"Back to menu", back_to_menu_callback, font_size=16)
    minimize_button = Button(screen_width-120,10,50,30,"_",minimize_window, font_size=24)
    close_button = Button(screen_width-60,10,50,30,"X",close_window, font_size=24)
    while running:
        layout_radius = sync_balls_from_structure(
            structure, balls, screen_width, screen_height,
            center_x, center_y, ball_radius,
        )
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            minimize_button.handle_event(event)
            close_button.handle_event(event)
            back_button_menu.handle_event(event)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and structure.count < MAX_DISPLAY_NODES:
                    structure.append(random.randint(3, 9))
                elif event.key == pygame.K_DOWN and structure.count > MIN_PRIMARY_NODES:
                    structure.remove(structure.tail)
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos
                if event.button == 1:
                    for ball in balls:
                        if math.hypot(ball.x - pos[0], ball.y - pos[1]) <= ball.radius:
                            if not ball.primary.tree_expanded:
                                ball.primary.generate_tree()
        for ball in balls:
            ball.update_position()
        screen.fill((0,0,0))
        for ball in balls:
            ball.draw(screen)
            if ball.primary.tree_expanded:
                angle_rad = math.atan2(ball.y-center_y, ball.x-center_x)
                base_dx = 80
                base_dy = 30
                renderer = BinaryTreeRenderer(base_dx, base_dy, angle=angle_rad)
                ball.leaf_positions = renderer.draw_tree(screen, ball.primary, (ball.x, ball.y), leaf_positions=[])
        for i, ball in enumerate(balls):
            previous_ball = balls[(i-1)%len(balls)]
            draw_arrow(screen, (200,200,200), (ball.x, ball.y), (previous_ball.x, previous_ball.y),
                       start_padding=ball.radius, end_padding=previous_ball.radius)
        # Adjust auxiliary node size and draw arrows.
        aux_radius = int(ball_radius * 0.6)
        aux_positions = []
        for i, ball in enumerate(balls):
            next_ball = balls[(i+1) % len(balls)]
            aux_x = (ball.x + next_ball.x) / 2
            aux_y = (ball.y + next_ball.y) / 2
            aux_x = aux_x * 0.7 + center_x * 0.3
            aux_y = aux_y * 0.7 + center_y * 0.3
            aux_positions.append((aux_x, aux_y))
            # Draw the arrow from the primary to the auxiliary.
            draw_arrow(screen, (255,255,255),
                           (ball.x, ball.y), (aux_x, aux_y),
                           start_padding=ball.radius, end_padding=8, arrow_width=4, arrow_size=10)
            # Draw the arrow from the auxiliary to the next primary.
            draw_arrow(screen, (255,255,255),
                           (aux_x, aux_y), (next_ball.x, next_ball.y),
                           start_padding=8, end_padding=ball.radius, arrow_width=4, arrow_size=10)
            # Draw the auxiliary node.
            pygame.draw.circle(screen, (255,0,0), (int(aux_x), int(aux_y)), 7)

        # Draw the external cycle.
        external_layout_radius = int(min(screen_width,screen_height)*0.48)
        scale_factor = external_layout_radius/layout_radius
        external_positions = []
        for ball in balls:
            ext_x = int(center_x+scale_factor*(ball.original_x-center_x))
            ext_y = int(center_y+scale_factor*(ball.original_y-center_y))
            external_positions.append((ext_x,ext_y))
            pygame.draw.circle(screen,(255,255,255),(ext_x,ext_y), ball.radius+3)
            ext_font = get_font(60)
            text_surface = ext_font.render(str(ball.value),True,(0,0,0))
            text_rect = text_surface.get_rect(center=(ext_x,ext_y))
            screen.blit(text_surface,text_rect)
            if ball.primary.tree_expanded and hasattr(ball, 'leaf_positions'):
                base_dx = 80
                base_dy = 30
                r = BinaryTreeRenderer(base_dx, base_dy, angle=math.atan2(ball.y-center_y, ball.x-center_x))
                for leaf in ball.leaf_positions:
                    draw_arrow(screen, (255,0,0), leaf, (ext_x,ext_y), start_padding=r.node_radius, end_padding=ball.radius)
        for i, pos in enumerate(external_positions):
            previous_pos = external_positions[(i-1)%len(external_positions)]
            draw_arrow(screen, (255,255,255), pos, previous_pos, start_padding=ball_radius+3, end_padding=ball_radius+3, arrow_width=4, arrow_size=9)
        back_button_menu.draw(screen)
        minimize_button.draw(screen)
        close_button.draw(screen)
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()
    if back_to_menu:
        return  

def run_menu(default_value=''):
    screen = create_fullscreen_window()
    clock = pygame.time.Clock()
    # Se inicializa el InputBox con el valor por defecto
    input_box = InputBox(100, 200, 140, 32, text=default_value)
    warning_message = ""
    user_choice = None
    font = get_font(32)
    title_surface = font.render("Number of primary nodes (3-14):", True, (255, 255, 255))
    
    def start_game():
        nonlocal user_choice, warning_message
        try:
            user_choice = parse_primary_count(input_box.text)
        except ValueError as error:
            warning_message = str(error)
    
    start_button = Button(100, 250, 150, 40, "Start", start_game)
    screen_width, screen_height = screen.get_size()
    
    def minimize_window():
        pygame.display.iconify()
    def close_window():
        pygame.quit()
        sys.exit()
    
    minimize_button = Button(screen_width - 120, 10, 50, 30, "_", minimize_window, font_size=24)
    close_button = Button(screen_width - 60, 10, 50, 30, "X", close_window, font_size=24)
    
    while user_choice is None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            input_box.handle_event(event)
            start_button.handle_event(event)
            minimize_button.handle_event(event)
            close_button.handle_event(event)
        input_box.update()
        screen.fill((0, 0, 0))
        screen.blit(title_surface, (100, 150))
        input_box.draw(screen)
        start_button.draw(screen)
        minimize_button.draw(screen)
        close_button.draw(screen)
        if warning_message:
            warning_surface = font.render(warning_message, True, (255, 0, 0))
            screen.blit(warning_surface, (100, 310))
        pygame.display.flip()
        clock.tick(30)
    return user_choice

def main():
    current_value = ''
    while True:
        num_balls = run_menu(current_value)
        if num_balls is None:
            break
        current_value = str(num_balls)
        run_game(num_balls)
        # Preserve the current value when returning to the menu.
        if num_balls:
            current_value = str(num_balls)

if __name__ == "__main__":
    main()