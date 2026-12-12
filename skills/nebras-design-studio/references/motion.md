# Motion rules (الحركة)

Principles adapted from the Motion (motion.dev) and React Bits documentation, written for Nebras.

## When to animate
- **Feedback**: a press, a toggle, a saved state (100–200 ms).
- **Orientation**: a panel or step entering, so the user sees where it came from (200–350 ms).
- **Emphasis**: one hero moment per page (up to ~800 ms), e.g. the lantern glow on core.
- Never animate to fill space, and never block reading or input.

## How
- Animate `transform` and `opacity` only; avoid animating `width`, `height`, `top`, `left`.
- Easing: ease-out for entering (`cubic-bezier(0.22, 1, 0.36, 1)`), ease-in for leaving,
  springs for direct manipulation (drag, toggles).
- Stagger lists by 30–60 ms, max ~6 items; the rest appear together.
- Scroll-triggered reveals run once, with a small distance (8–24 px), never on every scroll.
- In RTL, horizontal motion is mirrored: something that "enters from the start" comes from the right.

## Reduced motion (blocking)
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```
With the Motion library in React, wrap the app in `<MotionConfig reducedMotion="user">`.

## Libraries
- Plain CSS first (static `nebras-web` site has no build step).
- React/Next.js: Motion (`motion` package, MIT). Import from `motion/react`.
- React Bits components (MIT + Commons Clause): copy only the component you need, keep its
  licence header, restyle it with `--nb-*` tokens, and check it against this file. Heavy WebGL
  backgrounds only on Play Forge, and never on the first view on mobile.

## Performance budget
- No more than 2 continuously running animations on screen; pause them off-screen.
- Keep long tasks under 50 ms during animation (check with the Chrome DevTools performance trace,
  see `visual-qa.md`).
