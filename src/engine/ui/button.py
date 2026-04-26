from OpenGL.GL import *  # type: ignore
from OpenGL.GL.shaders import ShaderProgram
import numpy as np
import ctypes
import pygame

from engine.common import get_resource_path
from game.consts import BLUE, BUTTON_HEIGHT, BUTTON_WIDTH, GREY, GREY_2, ORANGE, WHITE
from engine.ui.text_worker import TextWorker


class Button:
    def __init__(self, x: float, y: float, text: str, shader: ShaderProgram | None, function) -> None:
        self.__rect: pygame.Rect = pygame.Rect(x, y, BUTTON_WIDTH, BUTTON_HEIGHT)
        self.__text = text
        self.__color = GREY

        self.__active = False
        self.__joy_active = False
        self.__joy_current_button = False

        self.__function = function

        # Shader uniform locations
        self.__uColor = glGetUniformLocation(shader, "uColor")
        self.__uUseTexture = glGetUniformLocation(shader, "uUseTexture")
        self.__uIsPlayer = glGetUniformLocation(shader, "uIsPlayer")

        # Background quad (uses positions in screen/game units)
        vertices = np.array([
            0.0, 0.0,
            BUTTON_WIDTH, 0.0,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            0.0, BUTTON_HEIGHT,
        ], dtype=np.float32)

        self.__vertex_count = 4

        # VAO/VBO for background rectangle
        self.__vao = glGenVertexArrays(1)
        glBindVertexArray(self.__vao)

        self.__vbo = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.__vbo)
        glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)

        glEnableVertexAttribArray(0)
        glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, 8, ctypes.c_void_p(0))

        # Dynamic offset buffer (we'll update it per-draw)
        self.__offset_vbo = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.__offset_vbo)
        offset_data = np.array([0.0, 0.0], dtype=np.float32)
        glBufferData(GL_ARRAY_BUFFER, offset_data.nbytes, offset_data, GL_DYNAMIC_DRAW)

        glEnableVertexAttribArray(1)
        glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, 8, ctypes.c_void_p(0))
        glVertexAttribDivisor(1, 1)  # keeps backwards compatibility with instanced usage

        glBindVertexArray(0)

        self.__text_worker = TextWorker(
            x=self.__rect.x,
            y=self.__rect.y + BUTTON_HEIGHT * 0.25,
            text=self.__text,
            rect_size=(self.__rect.width, self.__rect.height * 0.5),
            font=None,
            font_file_path=get_resource_path("src/_content/fonts/Orbitron-VariableFont_wght.ttf"),
            shader=shader,
            color=WHITE
        )

    def contains_field_point(self, gx: float, gy: float) -> bool:
        rx, ry = float(self.__rect.x), float(self.__rect.y)
        return (
            rx <= gx <= rx + BUTTON_WIDTH
            and ry <= gy <= ry + BUTTON_HEIGHT
        )

    def update(self, field_x: float, field_y: float, left_down: bool, prev_left_down: bool) -> None:
        if self.__joy_active:
            self.__joy_current_button = False
            self.__joy_active = False
            self.__perform_function()

        mouse_hover = self.contains_field_point(field_x, field_y)
        mouse_down = left_down and not prev_left_down
        mouse_up = not left_down and prev_left_down

        if mouse_down and mouse_hover:
            self.__active = True
        if mouse_up and self.__active:
            if mouse_hover:
                self.__perform_function()
            self.__active = False

        if self.__active:
            self.__color = BLUE
        elif self.__joy_current_button or mouse_hover:
            self.__color = ORANGE
        else:
            self.__color = GREY_2

    def draw(self) -> None:
        glBindVertexArray(self.__vao)

        # update offset for background
        offset = np.array([float(self.__rect.x), float(self.__rect.y)], dtype=np.float32)
        glBindBuffer(GL_ARRAY_BUFFER, self.__offset_vbo)
        glBufferSubData(GL_ARRAY_BUFFER, 0, offset.nbytes, offset)

        glUniform1i(self.__uIsPlayer, 0)
        glUniform1i(self.__uUseTexture, 0)
        # send RGBA with alpha=1.0
        glUniform4f(self.__uColor, *self.__color)
        glDrawArrays(GL_TRIANGLE_FAN, 0, self.__vertex_count)
        glBindVertexArray(0)

        self.__text_worker.draw()

    def __perform_function(self) -> None:
        if self.__function is None:
            return
        self.__function()

    def set_current_button(self) -> None:
        self.__joy_current_button = True

    def unset_current_button(self) -> None:
        self.__joy_current_button = False

    def is_current(self) -> bool:
        return self.__joy_current_button

    def set_active(self) -> None:
        self.__joy_active = True
