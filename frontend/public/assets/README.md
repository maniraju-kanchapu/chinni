Chinni media guide
Replace the dummy paths in src/data/siteContent.js when you are ready to make this world yours.

assets/images/ — photographs used by the gallery and memory cards
assets/videos/ — hero and memory video files
assets/audio/ — the optional background track (background-music.mp3)
assets/decorations/ — roses, petals, and other optional artwork
The current experience uses curated remote image fallbacks so it still looks complete before local media is added. For best performance, use WebP or AVIF images and short, compressed MP4/WebM videos. Keep the same object shape in siteContent.js: each gallery item needs an image, caption, and date; cards additionally use message and color.