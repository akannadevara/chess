import pygame
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()

sound = pygame.mixer.Sound("sounds/move.wav")
sound.play()

input("Press Enter to exit...")
