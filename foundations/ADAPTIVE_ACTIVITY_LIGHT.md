# Adaptive Luminous Activity Indicators

## Purpose

Replace conventional notification dots with a restrained, luminous signal integrated into the app identity. The signal lives behind and around the app mark; it must not obscure the icon artwork or become a generic badge.

## Signal model

The back-glow communicates app activity and open-page load. It is a continuous visual signal, not a literal count badge.

| State | Visual behavior | Meaning |
|---|---|---|
| Idle | Very faint, compact halo; near-zero shimmer | No active pages or meaningful recent activity |
| Open | Halo grows gradually in intensity and radius | One or more pages, views, or app surfaces remain active |
| High activity | Brighter, broader layered glow with visible refraction | Multiple active/open surfaces or sustained in-app activity |
| Fresh event | Brief edge shimmer or directional glint, then settles | A new event occurred; distinguish from sustained activity |
| Attention required | Deliberate pulse pattern plus a non-color cue | User action is needed; do not imply urgency from brightness alone |

## Mapping and behavior

- Map halo intensity and radius monotonically to a normalized activity score derived from the app's active/open-page state.
- Use hysteresis and smoothing so the light does not flicker as pages open, close, or background.
- Distinguish persistent open-page load from a short-lived incoming event: the former changes the steady back-glow; the latter creates a transient shimmer/glint.
- Respect operating-system background limits. Do not keep apps awake or poll continuously just to animate the indicator.
- Let each app identity adapt hue, material, and refraction style while preserving the same semantic scale.
- Keep the default idle state subtle and avoid excessive bloom, battery drain, or visual competition between neighboring icons.

## Accessibility and privacy

- Never communicate state by color or brightness alone. Provide a reduced-motion/static equivalent and an accessible semantic label/state.
- Do not expose sensitive page titles, content, or user activity details on the home screen.
- Honor reduced-motion, contrast, battery-saver, and system appearance preferences.
- Provide a way to disable the luminous signal.

## Implementation notes

The canvas shows three sample intensity levels using nested halo rings. Production rendering should use layered translucent light, soft bloom, and glass-like refraction behind the app mark. The native canvas rings are a structural design reference, not a pixel-accurate blur/refraction rendering.

## Validation

- Verify idle, one-open-page, multiple-open-page, fresh-event, and attention-required states.
- Test rapid open/close transitions for flicker and stale glow.
- Confirm the signal settles when the app is backgrounded or its pages are no longer active.
- Measure animation cost and ensure a static/reduced-motion fallback.
- Check legibility against light, dark, and dynamic wallpapers.
