import pygame
import math
import random
import cv2
import mediapipe as mp
from pygame import mixer
import os

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

# Initialize the game
pygame.init()

# Create the screen
screen = pygame.display.set_mode((800, 600))
# Background
background = pygame.image.load('gamebg.webp')
# Title of icon
pygame.display.set_caption('Cats and Dog')
icon = pygame.image.load('pawprint (1).png')
pygame.display.set_icon(icon)

# Player
playerImg = pygame.image.load('happy.png')
playerX = 370
playerY = 480
playerX_change = 0

# Bullets
bulletsImg = pygame.image.load('bone.png')
bulletsX = 370
bulletsY = 480
bulletsX_change = 0
bulletsY_change = 2
bullet_state = "ready"

# Score
score_value = 0
font = pygame.font.Font('freesansbold.ttf', 32)
textX = 10
textY = 10

# Game over text
over_font = pygame.font.Font('freesansbold.ttf', 64)

# Enemy
EnemyImg = []
EnemyX = []
EnemyY = []
EnemyX_change = []
EnemyY_change = []
num_of_enemies = 8
for i in range(num_of_enemies):
    EnemyImg.append(pygame.image.load('black-cat.png'))
    EnemyX.append(random.randint(0, 736))
    EnemyY.append(random.randint(30, 50))
    EnemyX_change.append(0.3)  # Initial speed
    EnemyY_change.append(20)


def show_score(x, y):
    score = font.render('Score : ' + str(score_value), True, (255, 255, 255))
    screen.blit(score, (x, y))


def game_over_text():
    over_text = over_font.render('Game Over', True, (255, 255, 255))
    screen.blit(over_text, (200, 250))


def player(x, y):
    screen.blit(playerImg, (x, y))


def Enemy(x, y, i):
    screen.blit(EnemyImg[i], (x, y))


def fire_bullets(x, y):
    global bullet_state
    bullet_state = "fire"
    screen.blit(bulletsImg, (x + 12, y + 12))


def isCollison(EnemyX, EnemyY, bulletsX, bulletsY):
    distance = math.sqrt(math.pow(EnemyX - bulletsX, 2) + math.pow(EnemyY - bulletsY, 2))
    if distance < 30:
        return True
    else:
        return False


# Hand tracking setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# Open webcam
cap = cv2.VideoCapture(0)


# Main menu
def show_menu():
    screen.fill((0, 0, 0))  # Black background
    menu_image = pygame.image.load('menuImage.jpg')

    # Stretch the image to fit the screen
    menu_image = pygame.transform.scale(menu_image, (800, 600))
    screen.blit(menu_image, (0, 0))
    title_font = pygame.font.Font('freesansbold.ttf', 64)
    menu_font = pygame.font.Font('freesansbold.ttf', 32)

    title = title_font.render("Cats and Dog", True, (255, 255, 200))
    screen.blit(title, (250, 150))

    option1 = menu_font.render("1. Play with Hand Gesture", True, (255, 255, 200))
    option2 = menu_font.render("2. Play with Keyboard", True, (255, 255, 200))

    option1_rect = pygame.Rect(250, 250, option1.get_width(), option1.get_height())
    option2_rect = pygame.Rect(250, 300, option2.get_width(), option2.get_height())

    # Draw the options
    screen.blit(option1, (250, 250))
    screen.blit(option2, (250, 300))

    # Get mouse position
    mouse_x, mouse_y = pygame.mouse.get_pos()

    # Change color of options when hovering
    if option1_rect.collidepoint(mouse_x, mouse_y):
        pygame.draw.rect(screen, (255, 100, 86), option1_rect, 3)  # Red border when hovered
    if option2_rect.collidepoint(mouse_x, mouse_y):
        pygame.draw.rect(screen, (255, 0, 0), option2_rect, 3)  # Red border when hovered

    pygame.display.update()

    return option1_rect, option2_rect


# Updated Game loop - add this to your code
def game_loop(control_type):
    global playerX, playerY, playerX_change, bulletsX, bulletsY, bullet_state, score_value, running
    global EnemyX_change, EnemyY_change  # Access global enemy speed

    # Define control-specific variables
    if control_type == 'gesture':
        player_speed = 0.15  # Faster movement for hand gestures
        bullet_speed = 2
    elif control_type == 'keyboard':
        player_speed = 0.5  # Faster movement for keyboard
        bullet_speed = 5  # Faster bullets for keyboard control

    running = True
    while running:
        # Handle Pygame events (like closing the window)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Fill the screen with background color
        screen.fill((0, 255, 0))  # Green background
        screen.blit(background, (0, 0))  # Your custom background image

        # Capture frame from webcam for hand gesture control
        if control_type == 'gesture':
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame.")
                break

            # Flip the frame horizontally (mirror image)
            frame = cv2.flip(frame, 1)
            height, width, _ = frame.shape

            # Convert the frame to RGB (as OpenCV uses BGR by default)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(frame_rgb)

            # Display the webcam frame for debugging
            cv2.imshow("Webcam Feed", frame)

            # Check if any hands are detected
            if result.multi_hand_landmarks:
                for hand_landmarks in result.multi_hand_landmarks:
                    mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                    wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]
                    index_finger = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                    thumb = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
                    pinky = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_TIP]

                    wrist_x, wrist_y = int(wrist.x * width), int(wrist.y * height)

                    # Map the wrist's horizontal movement to the player's position
                    playerX_change = (wrist_x - 400) * 0.105  # Scaling factor for smooth movement

                    # Check if palm is open by measuring the distance between thumb and pinky
                    distance_thumb_pinky = math.sqrt(math.pow(pinky.x - thumb.x, 2) + math.pow(pinky.y - thumb.y, 2))
                    if distance_thumb_pinky > 100:  # Threshold for open palm
                        if bullet_state == "ready":
                            bullet_sound = mixer.Sound('bullet.mp3')
                            bullet_sound.play()
                            bulletsX = playerX
                            fire_bullets(bulletsX, bulletsY)

                    # Update player position based on wrist movement
                    playerX += playerX_change
                    if playerX <= 0:
                        playerX = 0
                    elif playerX >= 736:
                        playerX = 736

        # If control is via keyboard, use arrow keys to move and space to shoot
        if control_type == 'keyboard':
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        playerX_change = -player_speed
                    if event.key == pygame.K_RIGHT:
                        playerX_change = player_speed
                    if event.key == pygame.K_SPACE:
                        if bullet_state == "ready":
                            bullet_sound = mixer.Sound('bullet.mp3')
                            bullet_sound.play()
                            bulletsX = playerX
                            fire_bullets(bulletsX, bulletsY)
                if event.type == pygame.KEYUP:
                    if event.key == pygame.K_LEFT or event.key == pygame.K_RIGHT:
                        playerX_change = 0

            # Update player position
            playerX += playerX_change
            if playerX <= 0:
                playerX = 0
            elif playerX >= 736:
                playerX = 736

        # Enemy movement logic
        for i in range(num_of_enemies):
            if EnemyY[i] > 440:
                for j in range(num_of_enemies):
                    EnemyY[j] = 2000
                game_over_text()
                break

            EnemyX[i] += EnemyX_change[i]
            if EnemyX[i] <= 0:
                EnemyX_change[i] = 0.7
                EnemyY[i] += EnemyY_change[i]
            elif EnemyX[i] >= 736:
                EnemyX_change[i] = -0.7
                EnemyY[i] += EnemyY_change[i]

            # Check for collision
            collision = isCollison(EnemyX[i], EnemyY[i], bulletsX, bulletsY)
            if collision:
                explosion_sound = mixer.Sound('collision.wav')
                explosion_sound.play()
                bulletsY = 480
                bullet_state = "ready"
                score_value += 1
                EnemyX[i] = random.randint(0, 735)
                EnemyY[i] = random.randint(50, 150)
            Enemy(EnemyX[i], EnemyY[i], i)

        # Bullet movement
        if bulletsY <= 0:
            bulletsY = 480
            bullet_state = "ready"
        if bullet_state == "fire":
            fire_bullets(bulletsX, bulletsY)
            bulletsY -= bullet_speed  # Adjusted speed based on control type

        player(playerX, playerY)
        show_score(textX, textY)

        pygame.display.update()

        # Handle quitting Pygame and OpenCV when the game is done
        if control_type == 'gesture':
            # Check if the user presses the 'q' key to quit the webcam window
            if cv2.waitKey(1) & 0xFF == ord('q'):
                running = False

    # Release resources when done
    cap.release()
    cv2.destroyAllWindows()

# Start the game by showing the menu
option1_rect, option2_rect = show_menu()

# Main menu loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Check if an option is clicked
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = pygame.mouse.get_pos()

            if option1_rect.collidepoint(mouse_x, mouse_y):
                game_loop('gesture')
            elif option2_rect.collidepoint(mouse_x, mouse_y):
                game_loop('keyboard')
