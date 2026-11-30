# Keys no cheat code uses are ignored, so moving between presses doesn't break a code.

CHEAT_TOGGLES = ('ability', 'invincible', 'speed', 'jump')
CHEAT_MESSAGE_FRAMES = 90


def _cheat_on(name):
    return name in getattr(game, 'cheatsOn', [])


def _cheat_scale(stat):
    return getattr(game, 'cheatScales', {}).get(stat, 100) / 100


def _apply_cheat_stats(player):
    player.maxSpeed = PLAYER_CONFIG['maxSpeed'] * _cheat_scale('speed')
    player.jumpSpeed = PLAYER_CONFIG['jumpSpeed'] * _cheat_scale('jump')


def _cheat_keys():
    keys = getattr(game, 'cheatKeys', None)
    if keys is None:
        keys = []
        for code in CHEAT_CODES:
            for key in code['keys']:
                if key not in keys:
                    keys.append(key)
        game.cheatKeys = keys
    return keys


def _ends_with(typed, pressed, keys):
    # Keys pressed in one frame match a code's end in any order; other keys pressed with them don't count.
    for count in range(min(len(pressed), len(keys)), 0, -1):
        remaining = list(pressed)
        found = True
        for key in keys[-count:]:
            if key in remaining:
                remaining.remove(key)
            else:
                found = False
                break
        before = keys[:-count]
        if found and (len(before) == 0 or typed[-len(before):] == before):
            return True
    return False


def _orders(keys):
    # Every order of a few keys pressed in one frame.
    if len(keys) <= 1:
        return [keys]
    result = []
    for index in range(len(keys)):
        for rest in _orders(keys[:index] + keys[index + 1:]):
            result.append([keys[index]] + rest)
    return result


def _progress(typed):
    # How far into some code the end of what's been typed already goes.
    best = 0
    for code in CHEAT_CODES:
        keys = code['keys']
        for count in range(min(len(keys), len(typed)), best, -1):
            if typed[-count:] == keys[:count]:
                best = count
                break
    return best


def _typed_cheat_code():
    typed = getattr(game, 'cheatTyped', [])
    pressed = [key for key in _cheat_keys() if key_was_pressed(key)]
    for index in range(len(CHEAT_CODES)):
        if _ends_with(typed, pressed, CHEAT_CODES[index]['keys']):
            game.cheatTyped = []
            return index
    # Keys pressed together mid-code are kept in whichever order carries a code furthest.
    if 1 < len(pressed) <= 4:
        best = 0
        for order in _orders(pressed):
            progress = _progress(typed + order)
            if progress > best:
                best = progress
                pressed = order
    longest = max(len(code['keys']) for code in CHEAT_CODES)
    game.cheatTyped = (typed + pressed)[-longest:]
    return None


def _refresh_cheats():
    on = []
    scales = {}
    for index in getattr(game, 'cheatActive', []):
        for effect in CHEAT_CODES[index]['effects']:
            if effect['kind'] == 'ability':
                on.append(effect['ability'])
            elif effect['kind'] == 'invincible':
                on.append('invincible')
            elif effect['kind'] == 'speed' or effect['kind'] == 'jump':
                scales[effect['kind']] = effect['percent']
    game.cheatsOn = on
    # Speed and jump are only reset when they change, so a room's own changes to them stay.
    changed = scales != getattr(game, 'cheatScales', {})
    game.cheatScales = scales
    player = getattr(game, 'player', None)
    if changed and player is not None and not player._destroyed:
        _apply_cheat_stats(player)


def _cheat_global(effect):
    name = effect['name']
    op = effect['op']
    if op == 'on':
        set_global(name, True)
    elif op == 'off':
        set_global(name, False)
    elif op == 'toggle':
        set_global(name, get_global(name) is not True)
    elif op == 'add':
        set_global(name, get_global(name) + effect['value'])
    else:
        set_global(name, effect['value'])


def _run_cheat_effect(effect):
    if effect['kind'] == 'global':
        _cheat_global(effect)
        return
    player = getattr(game, 'player', None)
    if player is None or player._destroyed:
        return
    if effect['kind'] == 'maxHealth':
        for _ in range(effect['amount']):
            _raise_max_health(player)
    elif effect['kind'] == 'refillHealth':
        player.health = _max_health()


def _show_cheat_message(message):
    old = getattr(game, 'cheatMessage', None)
    if old is not None and not old._destroyed:
        destroy(old)
    label = text(message, camera_x(), camera_y())
    label.fontSize = UI_CONFIG['counter']['fontSize']
    label.color = '#ffffff'
    _apply_game_font(label)
    label.halign = 'center'
    label.valign = 'middle'
    label.z = 999
    game.cheatMessage = label
    game.cheatMessageFrames = CHEAT_MESSAGE_FRAMES


def _step_cheat_message():
    label = getattr(game, 'cheatMessage', None)
    if label is None or label._destroyed:
        return
    game.cheatMessageFrames -= 1
    if game.cheatMessageFrames <= 0:
        destroy(label)
        game.cheatMessage = None
        return
    label.x = camera_x()
    label.y = camera_y() + ENGINE_DEFAULTS['viewport']['height'] / 2 - 40


def _run_cheat_code(index):
    code = CHEAT_CODES[index]
    active = getattr(game, 'cheatActive', [])
    message = code['name']
    turning_off = False
    if any(effect['kind'] in CHEAT_TOGGLES for effect in code['effects']):
        turning_off = index in active
        if turning_off:
            active.remove(index)
            message = code['name'] + ' off'
        else:
            active.append(index)
            message = code['name'] + ' on'
        game.cheatActive = active
        _refresh_cheats()
    # A code that switches something on runs its one-time effects only when switched on.
    if not turning_off:
        for effect in code['effects']:
            if effect['kind'] not in CHEAT_TOGGLES:
                _run_cheat_effect(effect)
    _show_cheat_message(message)


def _step_cheat_codes():
    if not CHEAT_CODES:
        return
    index = _typed_cheat_code()
    if index is not None:
        _run_cheat_code(index)
    _step_cheat_message()