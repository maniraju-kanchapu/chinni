Chinni — Cinematic Romantic Memory Website
Original problem statement
Build a premium, highly interactive cinematic romantic website dedicated to a friend, combining a lock-and-roses intro, Netflix-inspired gallery, digital letter, friendship flip cards, personal links, customizable media, responsive motion, and a centralized content configuration.

Architecture decisions
React single-page experience with modular presentational sections in frontend/src/App.js.
Centralized content and media fallbacks in frontend/src/data/siteContent.js.
Framer Motion powers entrance, lightbox, and letter transitions; Lenis powers momentum scrolling.
No backend data is required for this personal, content-led experience.
Implemented
Cinematic unlock intro with rose wreath, heart lock, skip action, reduced-motion CSS path, music controls, and custom favicon.
Hero, continuous paused-on-hover editorial gallery, click-through lightbox, openable letter, independent 3D flip cards, external links, and closing back-to-top action.
Responsive mobile-first visual system with curated fallback photography and clear media replacement guide.
Backlog
P0: Replace fallback photography, audio, and optional video with personal assets.
P1: Add a real hero video and poster thumbnails in siteContent.js.
P2: Add a second gallery row and per-memory video playback when local clips are available.