# Camera clamping, backgrounds and shake, genre-neutral.
# Imported here for CameraShake's own use (its loop needs randint).
import random

def _clamped_camera(x, y):
    # Keeps the camera inside cameraBounds (set by build_tilemap). A map narrower
    # than the viewport is centred; a map shorter than it sits on the bottom edge.
    # Unbounded if cameraBounds was never set.
    bounds = getattr(game, 'cameraBounds', None)
    if bounds is None:
        return (x, y)
    left, right, bottom, top = bounds
    viewport = ENGINE_DEFAULTS['viewport']
    view_w = viewport['width']
    view_h = viewport['height']
    if right - left <= view_w:
        cx = (left + right) / 2
    else:
        cx = min(max(x, left + view_w / 2), right - view_w / 2)
    if top - bottom <= view_h:
        cy = bottom + view_h / 2
    else:
        cy = min(max(y, bottom + view_h / 2), top - view_h / 2)
    return (cx, cy)

def _background_axis(camera, low, high, size, view):
    # Where a background sits along one axis. One no bigger than the view, in a
    # room no bigger than the view, stays on the camera. A bigger one goes from
    # showing its near edge to its far edge as the camera crosses the room, so
    # it scrolls slower than the room the smaller it is; one at least as big as
    # the room moves with the room.
    span = high - low
    if span <= view or size <= view:
        return camera
    if size >= span:
        return (low + high) / 2
    travel = min(max((camera - (low + view / 2)) / (span - view), 0), 1)
    return camera + (size - view) * (0.5 - travel)

def _place_backgrounds(cx, cy):
    # Puts the room's backgrounds (game.backgrounds, back to front) where the
    # camera at (cx, cy) shows them. A camera free of the room's extent keeps
    # them on screen.
    bounds = getattr(game, 'cameraBounds', None)
    viewport = ENGINE_DEFAULTS['viewport']
    layers = list(getattr(game, 'backgrounds', []))
    # A room script may put its own object (even a drawn shape) in game.bg, the
    # frontmost background: it stays on the camera, without measuring it.
    front = getattr(game, 'bg', None)
    if layers and front is not None and front is not layers[-1]:
        layers = [layer for layer in layers[:-1] if layer is not front]
        if not getattr(front, '_destroyed', False):
            front.x = cx
            front.y = cy
    for background in layers:
        if getattr(background, '_destroyed', False):
            continue
        if bounds is None:
            background.x = cx
            background.y = cy
            continue
        left, right, bottom, top = bounds
        background.x = _background_axis(cx, left, right, abs(get_width(background)), viewport['width'])
        background.y = _background_axis(cy, bottom, top, abs(get_height(background)), viewport['height'])

def _add_camera_shake():
    return CameraShake()

def _on_screen(obj):
    # True when any part of obj's sprite is inside the camera's view.
    viewport = ENGINE_DEFAULTS['viewport']
    return (abs(obj.x - camera_x()) * 2 < viewport['width'] + abs(get_width(obj))
            and abs(obj.y - camera_y()) * 2 < viewport['height'] + abs(get_height(obj)))