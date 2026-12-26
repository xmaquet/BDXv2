import os
import random
import time

import pygame

# Sons d’événement système : jamais dans le tirage aléatoire (pad Son, hello idle).
SYSTEM_SOUND_TOKENS = (
    "BLE_OKAY",
    "ENERGY_PROBLEM",
    "WIFI_OKAY",
    "WIFI_PROBLEM",
)


def is_system_sound(filename: str) -> bool:
    name = os.path.basename(str(filename)).upper()
    return any(token in name for token in SYSTEM_SOUND_TOKENS)


def expression_sound_names(filenames) -> list:
    return sorted(n for n in filenames if not is_system_sound(n))


def default_assets_directory():
    """WAV du package, indépendant du cwd.

    sounds.py vit dans mini_bdx_runtime/mini_bdx_runtime/ ;
    les assets sont dans mini_bdx_runtime/assets/.
    """
    return os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    )


class Sounds:
    def __init__(self, volume=1.0, sound_directory=None):
        if sound_directory is None:
            sound_directory = default_assets_directory()
        self.sounds = {}
        self.ok = True
        self._mixer_ready = False
        try:
            pygame.mixer.init()
            pygame.mixer.music.set_volume(volume)
            self._mixer_ready = True
        except pygame.error as e:
            print(f"pygame mixer init failed: {e}")
            self.ok = False
            return
        try:
            for file in os.listdir(sound_directory):
                if file.endswith(".wav"):
                    sound_path = os.path.join(sound_directory, file)
                    try:
                        self.sounds[file] = pygame.mixer.Sound(sound_path)
                        print(f"Loaded: {file}")
                    except pygame.error as e:
                        print(f"Failed to load {file}: {e}")
        except FileNotFoundError:
            print(f"Directory {sound_directory} not found.")
            self.ok = False
        if len(self.sounds) == 0:
            print("No sound files found in the directory.")
            self.ok = False

    def play(self, sound_name):
        if not self.ok:
            print("Sounds not initialized properly.")
            return
        if sound_name in self.sounds:
            self.sounds[sound_name].play()
            print(f"Playing: {sound_name}")
        else:
            print(f"Sound '{sound_name}' not found!")

    def expression_names(self) -> list:
        return expression_sound_names(self.sounds.keys())

    def play_random_sound(self):
        if not self.ok:
            print("Sounds not initialized properly.")
            return
        names = self.expression_names()
        if not names:
            print("No expression sounds to play.")
            return
        sound_name = random.choice(names)
        self.sounds[sound_name].play()
        print(f"Playing: {sound_name}")

    def play_happy(self):
        self.play("happy1.wav")

    def stop(self):
        if not self._mixer_ready:
            return
        try:
            pygame.mixer.stop()
            pygame.mixer.quit()
        except pygame.error as e:
            print(f"pygame mixer stop: {e}")
        self._mixer_ready = False


if __name__ == "__main__":
    sound_player = Sounds(1.0)
    time.sleep(1)
    while True:
        sound_player.play_happy()
        time.sleep(3)
