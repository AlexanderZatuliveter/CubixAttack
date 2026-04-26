import sys
import pygame
from pygame.event import Event

from game.consts import MENU_FPS
from game.enums.window_enum import WindowEnum
from menus.base_menu import BaseMenu


class PauseMenu(BaseMenu):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)

        def desktop_exit_button_func() -> None:
            pygame.quit()
            sys.exit()

        def continue_button_func() -> None:
            self._game_state.current_window = WindowEnum.GAME_WINDOW
            self._running = False

        def main_menu_button_func() -> None:
            self._game_state.current_window = WindowEnum.MAIN_MENU
            self._running = False

        buttons = {
            "Continue": continue_button_func,
            "Exit to Main Menu": main_menu_button_func,
            "Exit to Desktop": desktop_exit_button_func
        }

        self._buttons = self._create_buttons(buttons)

    def _update_custom_events(self, event: Event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE or \
                (event.type == pygame.JOYBUTTONDOWN and event.button == 7):
            self._game_state.current_window = WindowEnum.GAME_WINDOW
            self._running = False

    def show(self):
        self._music_manager.play_pause_menu_music()
        self._joysticks_manager.current_first_button(self._buttons)
        
        self._running = True

        while self._running:
            events = pygame.event.get()
            self._update_common_events(events)
            for event in events:
                self._update_custom_events(event)
            self._joysticks_manager.update_joystick_selection(events, self._buttons)
            self._update_buttons_input()

            self._draw_base()

            pygame.display.flip()
            self._clock.tick(MENU_FPS)
