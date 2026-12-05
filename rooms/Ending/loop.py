self.timer += 1


if self.timer == 200:
    self.message.visible = False
    self.message2.visible = True

if self.timer == 400:
    self.message2.visible = False

if self.timer >= 400:
    self.logo.alpha = 1
if self.credit.y < 300 and self.timer >= 400:
   self.credit.y += 1
elif self.credit.y >= 300 and self.timer >= 400:
    self.title.visible = True
