import pygame
import sys
import random
import math

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 600
PADDLE_WIDTH, PADDLE_HEIGHT = 15, 90
BALL_SIZE = 15
PADDLE_SPEED = 7
BALL_SPEED_X, BALL_SPEED_Y = 5, 5  # Reduced speed for better gameplay

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
ARENA_COLOR = (0, 180, 180)  # Blue-green color
NET_COLOR = (100, 255, 255)  # Lighter blue for the net
TEXT_COLOR = (255, 255, 0)   # Yellow text for better visibility
BUTTON_COLOR = (70, 70, 70)
BUTTON_HOVER = (100, 100, 100)
BUTTON_TEXT = (255, 255, 255)

# Create the game window
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pong")
clock = pygame.time.Clock()

# Game state
player = pygame.Rect(50, HEIGHT // 2 - PADDLE_HEIGHT // 2, PADDLE_WIDTH, PADDLE_HEIGHT)
opponent = pygame.Rect(WIDTH - 50 - PADDLE_WIDTH, HEIGHT // 2 - PADDLE_HEIGHT // 2, PADDLE_WIDTH, PADDLE_HEIGHT)
ball = pygame.Rect(WIDTH // 2 - BALL_SIZE // 2, HEIGHT // 2 - BALL_SIZE // 2, BALL_SIZE, BALL_SIZE)

# Game states
MENU = 0
PLAYING = 1
PAUSED = 2
GAME_OVER = 3
game_state = MENU

# Game state variables
ball_moving = False
countdown = 0
countdown_start_time = 0
score_animation = {'active': False, 'x': 0, 'y': 0, 'alpha': 255, 'text': '+1'}
ball_speed_x = 0
ball_speed_y = 0

# Initialize ball with zero speed (will start after countdown)
ball_speed_x = 0
ball_speed_y = 0

# Score
player_score = 0
opponent_score = 0
font = pygame.font.Font(None, 74)

def reset_ball():
    ball.center = (WIDTH // 2, HEIGHT // 2)
    global ball_moving, countdown, countdown_start_time, ball_speed_x, ball_speed_y
    ball_moving = False
    countdown = 3
    countdown_start_time = pygame.time.get_ticks()
    ball_speed_x = 0
    ball_speed_y = 0
    return ball_speed_x, ball_speed_y

def start_ball():
    # Ensure initial speed is not too slow
    speed_x = BALL_SPEED_X * random.choice((1, -1))
    speed_y = BALL_SPEED_Y * random.uniform(-1, 1)  # More natural angle variation
    
    # Ensure minimum speed
    min_speed = 5
    current_speed = math.sqrt(speed_x**2 + speed_y**2)
    if current_speed < min_speed:
        ratio = min_speed / current_speed
        speed_x *= ratio
        speed_y *= ratio
        
    return speed_x, speed_y

class Button:
    def __init__(self, x, y, width, height, text, action):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.is_hovered = False
        self.font = pygame.font.Font(None, 36)
        
    def draw(self, surface):
        color = BUTTON_HOVER if self.is_hovered else BUTTON_COLOR
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=5)
        
        text_surface = self.font.render(self.text, True, BUTTON_TEXT)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return self.action
        return None

# Create buttons
buttons = [
    Button(WIDTH//2 - 160, 10, 100, 40, "Start", "start"),
    Button(WIDTH//2 - 50, 10, 100, 40, "Pause", "pause"),
    Button(WIDTH//2 + 60, 10, 100, 40, "Reset", "reset")
]

# Game loop
running = True
while running:
    # Event handling
    mouse_pos = pygame.mouse.get_pos()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        # Handle button events
        for button in buttons:
            action = button.handle_event(event)
            if action:
                if action == "start":
                    if game_state in [MENU, PAUSED, GAME_OVER]:
                        game_state = PLAYING
                        if not ball_moving and countdown == 0:
                            countdown = 3
                            countdown_start_time = pygame.time.get_ticks()
                            reset_ball()
                elif action == "pause" and game_state == PLAYING:
                    game_state = PAUSED
                elif action == "pause" and game_state == PAUSED:
                    game_state = PLAYING
                elif action == "reset":
                    game_state = MENU
                    player_score = 0
                    opponent_score = 0
                    reset_ball()
    
    # Only update game elements if playing
    if game_state == PLAYING:
        # Player movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] and player.top > 0:
            player.y -= PADDLE_SPEED
        if keys[pygame.K_DOWN] and player.bottom < HEIGHT:
            player.y += PADDLE_SPEED
    
        # Opponent AI (slightly less skilled)
        if ball_speed_x > 0:  # Ball moving towards opponent
            # Add some delay and imperfection to the AI
            if random.random() > 0.1:  # 90% chance to move correctly
                if opponent.centery < ball.centery - 20 and opponent.bottom < HEIGHT:
                    opponent.y += PADDLE_SPEED * 0.7
                elif opponent.centery > ball.centery + 20 and opponent.top > 0:
                    opponent.y -= PADDLE_SPEED * 0.7
        else:
            # When ball is moving away, slowly return to center
            if opponent.centery < HEIGHT // 2 - 10:
                opponent.y += PADDLE_SPEED * 0.3
            elif opponent.centery > HEIGHT // 2 + 10:
                opponent.y -= PADDLE_SPEED * 0.3
    
    # Ball movement (only if ball is in play and game is not paused)
    if game_state == PLAYING and ball_moving:
        # Store previous position
        prev_x, prev_y = ball.x, ball.y
        
        # Move ball
        ball.x += ball_speed_x
        ball.y += ball_speed_y

        # Ball collision with top and bottom
        if ball.top <= 0 or ball.bottom >= HEIGHT:
            ball_speed_y *= -1.05  # Slight speed increase on bounce
            # Ensure ball stays within bounds
            if ball.top <= 0:
                ball.top = 0
            else:
                ball.bottom = HEIGHT
            
    # Ball collision with paddles (outside the PLAYING state check to ensure it always runs when ball is moving)
    if ball_moving:
        # Player paddle collision
        if ball.colliderect(player) and ball_speed_x < 0:
            # Calculate relative intersect position (-1 to 1)
            relative_intersect_y = (player.centery - ball.centery) / (PADDLE_HEIGHT/2)
            
            # Calculate bounce angle (limit to 75 degrees for more control)
            max_bounce_angle = 75 * (3.14159 / 180)  # Convert to radians
            bounce_angle = relative_intersect_y * max_bounce_angle
            
            # Calculate new speeds
            speed = max(math.sqrt(ball_speed_x**2 + ball_speed_y**2) * 1.05, 5)  # 5% speed increase
            
            # Set new velocities based on angle
            ball_speed_x = speed * math.cos(bounce_angle)
            ball_speed_y = -speed * math.sin(bounce_angle)
            
            # Ensure ball moves to the right after hitting player paddle
            ball_speed_x = abs(ball_speed_x)
            
            # Move ball outside the paddle to prevent sticking
            ball.left = player.right + 1
            
        # Opponent paddle collision
        elif ball.colliderect(opponent) and ball_speed_x > 0:
            # Calculate relative intersect position (-1 to 1)
            relative_intersect_y = (opponent.centery - ball.centery) / (PADDLE_HEIGHT/2)
            
            # Calculate bounce angle (limit to 75 degrees)
            max_bounce_angle = 75 * (3.14159 / 180)  # Convert to radians
            bounce_angle = relative_intersect_y * max_bounce_angle
            
            # Calculate new speeds
            speed = max(math.sqrt(ball_speed_x**2 + ball_speed_y**2) * 1.05, 5)  # 5% speed increase
            
            # Set new velocities based on angle
            ball_speed_x = -speed * math.cos(bounce_angle)
            ball_speed_y = -speed * math.sin(bounce_angle)
            
            # Ensure ball moves to the left after hitting opponent paddle
            ball_speed_x = -abs(ball_speed_x)
            
            # Move ball outside the paddle to prevent sticking
            ball.right = opponent.left - 1
        
        # Ensure minimum speeds
        min_speed = 4
        current_speed = math.sqrt(ball_speed_x**2 + ball_speed_y**2)
        if current_speed < min_speed and current_speed > 0:
            ratio = min_speed / current_speed
            ball_speed_x *= ratio
            ball_speed_y *= ratio
            
            # Ensure minimum speed
            min_speed = 3
            if abs(ball_speed_x) < min_speed:
                ball_speed_x = min_speed if ball_speed_x > 0 else -min_speed
        
        # Score points and handle animations
        if ball.left <= 0:
            opponent_score += 1
            score_animation = {'active': True, 'x': WIDTH * 0.75, 'y': 80, 'alpha': 255, 'text': '+1'}
            ball_speed_x, ball_speed_y = reset_ball()
            if opponent_score >= 10:
                game_state = GAME_OVER
        if ball.right >= WIDTH:
            player_score += 1
            score_animation = {'active': True, 'x': WIDTH * 0.25, 'y': 80, 'alpha': 255, 'text': '+1'}
            ball_speed_x, ball_speed_y = reset_ball()
            if player_score >= 5:  # Changed from 10 to 5 points to win
                game_state = GAME_OVER
    
    # Drawing
    # Draw arena background
    screen.fill(ARENA_COLOR)
    
    # Draw a decorative border
    border_rect = pygame.Rect(10, 10, WIDTH - 20, HEIGHT - 20)
    pygame.draw.rect(screen, (0, 100, 100), border_rect, 2)
    
    # Draw center line (dashed)
    for y in range(0, HEIGHT, 30):
        pygame.draw.line(screen, NET_COLOR, (WIDTH // 2, y), (WIDTH // 2, y + 15), 2)
    
    # Draw paddles and ball
    pygame.draw.rect(screen, WHITE, player, border_radius=5)
    pygame.draw.rect(screen, WHITE, opponent, border_radius=5)
    pygame.draw.ellipse(screen, WHITE, ball)
    
    # Draw scores with shadow effect
    score_font = pygame.font.Font(None, 100)
    shadow_offset = 2
    
    # Player score
    player_text = score_font.render(str(player_score), True, (0, 0, 0))
    player_text2 = score_font.render(str(player_score), True, TEXT_COLOR)
    screen.blit(player_text, (WIDTH // 4 - shadow_offset, 20 + shadow_offset))
    screen.blit(player_text2, (WIDTH // 4, 20))
    
    # Opponent score
    opponent_text = score_font.render(str(opponent_score), True, (0, 0, 0))
    opponent_text2 = score_font.render(str(opponent_score), True, TEXT_COLOR)
    screen.blit(opponent_text, (3 * WIDTH // 4 - shadow_offset, 20 + shadow_offset))
    screen.blit(opponent_text2, (3 * WIDTH // 4, 20))
    
    # Handle countdown before ball starts
    if game_state == PLAYING and not ball_moving and countdown > 0:
        current_time = pygame.time.get_ticks()
        if current_time - countdown_start_time > 1000:  # 1 second has passed
            countdown -= 1
            countdown_start_time = current_time
            if countdown == 0:  # Start the ball moving after countdown
                ball_moving = True
                ball_speed_x, ball_speed_y = start_ball()
                # Ensure the ball starts moving in a good direction with minimum speed
                min_speed = 3
                if abs(ball_speed_x) < min_speed:
                    ball_speed_x = min_speed if ball_speed_x > 0 else -min_speed
                if abs(ball_speed_y) < min_speed:
                    ball_speed_y = min_speed if ball_speed_y > 0 else -min_speed
        
        # Draw countdown
        countdown_font = pygame.font.Font(None, 150)
        countdown_surface = countdown_font.render(str(countdown if countdown > 0 else 'GO!'), True, (255, 255, 255, 200))
        countdown_rect = countdown_surface.get_rect(center=(WIDTH//2, HEIGHT//2))
        screen.blit(countdown_surface, countdown_rect)
    
    # Draw game state specific elements
    if game_state == MENU:
        # Draw menu text
        menu_font = pygame.font.Font(None, 74)
        menu_text = menu_font.render("PONG", True, WHITE)
        menu_rect = menu_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 50))
        screen.blit(menu_text, menu_rect)
        
        instruction_font = pygame.font.Font(None, 36)
        instruction = instruction_font.render("Click START to begin", True, WHITE)
        instruction_rect = instruction.get_rect(center=(WIDTH//2, HEIGHT//2 + 50))
        screen.blit(instruction, instruction_rect)
        
    elif game_state == PAUSED:
        # Draw pause text
        pause_font = pygame.font.Font(None, 74)
        pause_text = pause_font.render("PAUSED", True, WHITE)
        pause_rect = pause_text.get_rect(center=(WIDTH//2, HEIGHT//2))
        screen.blit(pause_text, pause_rect)
        
    elif game_state == GAME_OVER:
        # Draw game over text
        win_font = pygame.font.Font(None, 74)
        if player_score >= 10:
            win_text = win_font.render("You Win! Click Start", True, (255, 255, 0))
        else:
            win_text = win_font.render("Game Over! Click Start", True, (255, 0, 0))
            
        text_rect = win_text.get_rect(center=(WIDTH//2, HEIGHT//2))
        pygame.draw.rect(screen, (0, 0, 0, 180), (text_rect.x-10, text_rect.y-10, text_rect.width+20, text_rect.height+20), border_radius=10)
        screen.blit(win_text, text_rect)
    
    # Draw score animation if active
    if score_animation['active']:
        animation_font = pygame.font.Font(None, 50)
        text_surface = animation_font.render(score_animation['text'], True, (255, 255, 0, score_animation['alpha']))
        text_rect = text_surface.get_rect(center=(score_animation['x'], score_animation['y']))
        screen.blit(text_surface, text_rect)
        
        # Update animation
        score_animation['y'] -= 1
        score_animation['alpha'] -= 5
        if score_animation['alpha'] <= 0:
            score_animation['active'] = False
    
    # Draw buttons
    for button in buttons:
        button.draw(screen)
    
    # Update the display
    pygame.display.flip()
    clock.tick(60)
