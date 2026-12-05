FadeIn()

bg = Background()
bg.sprite = sprite("background.png")
bg.visible = True
self.logo = Background()
self.logo.sprite = sprite("Logo.png")
self.logo.scaleX = 0.5
self.logo.scaleY = 0.5
self.logo.alpha = 0

self.timer = 0

self.message = text("At Last", 0, 0)
self.message.fontSize = 36
self.message.halign = 'center'
self.message.valign = 'middle'
self.message.color = '#ffffff'
self.message.font_family = "VT323"
self.message2 = text("Freedom", 0, 0)
self.message2.fontSize = 36
self.message2.halign = 'center'
self.message2.valign = 'middle'
self.message2.color = '#ffffff'
self.message2.font_family = "VT323"
self.message2.visible = False

creditStr = "Credits: \nDev - Liam M \nDev - Toby W \nSong - Arthur DA \nArt - Everyone \n\n \nRIP Tim Sun"
self.credit = text(creditStr)
self.credit.fontSizw = 6
self.credit.color = "white"
self.credit.halign = "center"
self.credit.valign = 'middle'
self.credit.color = '#ffffff'
self.credit.font_family = "VT323"
self.credit.y = -400

self.title = text("Crestfall", 0, 0)
self.title.fontSize = 36
self.title.halign = 'center'
self.title.valign = 'middle'
self.title.color = '#ffffff'
self.title.visible = False
self.title.font_family = "VT323"