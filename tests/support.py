"""Shared QGIS test fixtures: isolated settings, message bar and iface."""
from typing import ClassVar

from qgis.core import QgsCoordinateReferenceSystem
from qgis.gui import QgsMapCanvas
from qgis.PyQt.QtWidgets import QMainWindow


class MemorySettings:
    data: ClassVar[dict] = {}

    @classmethod
    def reset(cls, initial=None):
        cls.data = dict(initial or {})

    def value(self, key, default=None, type=None):
        result = self.data.get(key, default)
        return type(result) if type is not None else result

    def setValue(self, key, value):
        self.data[key] = value


class Messages:
    def __init__(self):
        self.rows = []

    @property
    def messages(self):
        return self.rows

    def pushWarning(self, *args):
        self.rows.append(('warning', args))

    def pushSuccess(self, *args):
        self.rows.append(('success', args))


class Iface:
    def __init__(self, layer=None, crs=None):
        self.layer = layer
        self.window = QMainWindow()
        self.canvas = QgsMapCanvas(self.window)
        if crs is not None:
            if isinstance(crs, str):
                crs = QgsCoordinateReferenceSystem(crs)
            self.canvas.setDestinationCrs(crs)
        self.messages = Messages()
        self.bar = self.messages
        self.actions = set()
        self.toolbar = set()
        self.toolbar_actions = []
        self.shortcuts = {}

    def mainWindow(self):
        return self.window

    def activeLayer(self):
        return self.layer

    def setActiveLayer(self, layer):
        self.layer = layer
        return True

    def mapCanvas(self):
        return self.canvas

    def messageBar(self):
        return self.messages

    def registerMainWindowAction(self, action, shortcut):
        self.shortcuts[shortcut] = action
        self.window.addAction(action)
        return True

    def unregisterMainWindowAction(self, action):
        self.shortcuts = {key: value for key, value in self.shortcuts.items() if value != action}
        self.window.removeAction(action)

    def addPluginToMenu(self, menu, action):
        self.actions.add(action)

    def removePluginMenu(self, menu, action):
        self.actions.discard(action)

    def addToolBarIcon(self, action):
        self.toolbar.add(action)
        self.toolbar_actions.append(action)

    def removeToolBarIcon(self, action):
        self.toolbar.discard(action)
        if action in self.toolbar_actions:
            self.toolbar_actions.remove(action)

    def addDockWidget(self, area, dock):
        self.window.addDockWidget(area, dock)

    def removeDockWidget(self, dock):
        self.window.removeDockWidget(dock)
