from PIL import Image

# CHANGE this filename if your image name is different
img = Image.open("dress1.png")

# Crop left side (red dress)
dress1 = img.crop((0, 0, img.width // 2, img.height))
dress1.save("static/dresses/dress1.png")

# Crop right side (blue dress)
dress2 = img.crop((img.width // 2, 0, img.width, img.height))
dress2.save("static/dresses/dress2.png")

print("Dress PNGs saved successfully!")
