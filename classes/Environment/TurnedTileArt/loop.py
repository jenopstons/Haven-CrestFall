# Draws a turned ground tile for its invisible collision platform: gone when that is destroyed, and moved and faded with it.
owner = getattr(self, 'owner', None)
if owner is None:
    return
if owner._destroyed:
    destroy(self)
    return
self.x = owner.x
self.y = owner.y
self.alpha = owner.alpha
