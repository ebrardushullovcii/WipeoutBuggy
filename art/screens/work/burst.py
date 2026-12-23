from PIL import Image, ImageEnhance
i = Image.open('sprites/tank-wide-3.png')
a = i.getchannel('A')
r = ImageEnhance.Color(ImageEnhance.Contrast(i.convert('RGB')).enhance(1.15)).enhance(1.25)
r.putalpha(a)
r = r.crop(a.getbbox())
r.save('../img/props/tank-3.png')
print(r.size, i.size, a.getbbox())
