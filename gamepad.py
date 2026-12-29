"""SDL joystick adapter; stable slots and edge-triggered menu navigation."""
import pygame
from arcade_frontend import pad_input
from entities import PlayerInput


class Gamepads:
    def __init__(self):
        self.slots = [None, None]
        self.ids = [None, None]
        self.previous = [set(), set()]
        self.inputs = [PlayerInput(), PlayerInput()]
        self.edges = [set(), set()]
        self.ready = False
        try:
            pygame.joystick.init()
            self.ready = True
            for i in range(pygame.joystick.get_count()): self.add(i)
        except pygame.error: pass

    def add(self, index):
        if None not in self.slots: return
        try:
            joy = pygame.joystick.Joystick(index)
            joy.init()
            instance = joy.get_instance_id()
            if instance in self.ids: return
            i = self.slots.index(None)
            self.slots[i] = joy
            self.ids[i] = instance
            self.previous[i] = set()
        except pygame.error: pass

    def remove(self, instance):
        for i, joy in enumerate(self.slots):
            if joy is not None and self.ids[i] == instance:
                self.slots[i] = None
                self.ids[i] = None
                self.previous[i] = set()

    def event(self, event):
        if event.type == pygame.JOYDEVICEADDED: self.add(event.device_index)
        elif event.type == pygame.JOYDEVICEREMOVED: self.remove(event.instance_id)

    def poll(self):
        for i, joy in enumerate(self.slots):
            inp = PlayerInput(); current = set()
            if joy is not None:
                try:
                    axis = lambda n: joy.get_axis(n) if n < joy.get_numaxes() else 0.
                    button = lambda n: n < joy.get_numbuttons() and bool(joy.get_button(n))
                    hat = joy.get_hat(0) if joy.get_numhats() else (0,0)
                    inp = pad_input(axis(0),axis(1),hat,button(0),button(1))
                    current = {k for k in ('up','down','left','right','fire','roll') if getattr(inp,k)}
                    if button(7): current.add('start')
                    if button(6): current.add('back')
                    if button(2): current.add('scores')
                    if button(3): current.add('view')
                except pygame.error:
                    self.slots[i] = None
                    self.ids[i] = None
                    inp = PlayerInput(); current = set()
            self.inputs[i] = inp
            self.edges[i] = current - self.previous[i]
            self.previous[i] = current
        return self.inputs, self.edges
