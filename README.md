# Cyber-Skullduggery

Cyberpunk 2D puzzle-adventure built in Godot 4.7. Poptropica-style mouse-driven movement, island-hopping progression, item trading.

---

## Replacing Parallax Placeholder ColorRects with Real Art

Each background layer lives in `scenes/islands/neon_slums.tscn` under `Background > FarLayer / MidLayer`.

**Steps per layer:**

1. Import your `.png` into Godot (drag into FileSystem panel). It will generate a `.import` file automatically.
2. In the scene tree, select the target `ParallaxLayer` (e.g. `FarLayer`).
3. Delete the placeholder `ColorRect` child.
4. Add a `Sprite2D` (or `TextureRect`) child. Assign your PNG to its `Texture` property.
5. Set the key `ParallaxLayer` properties:

| Property | Far BG | Mid BG | Notes |
|---|---|---|---|
| `motion_scale` | `Vector2(0.08, 0.03)` | `Vector2(0.35, 0.12)` | Lower = slower scroll = feels further away |
| `motion_mirroring` | `Vector2(1920, 0)` | `Vector2(1920, 0)` | Match your sprite's pixel width for seamless tiling |

6. For tiling art, enable **Repeat** on the texture import settings (`Texture > Repeat: Enabled`) and use a `Sprite2D` with `region_enabled = true` and a wide region rect, or use a `TextureRect` with `Expand Mode: Keep Tiled`.

**Layer guide:**
- `FarLayer` — deep city skyline / stars. Very slow scroll.
- `MidLayer` — neon building silhouettes / fog. Medium scroll.
- Add a third `NearLayer` with `motion_scale = Vector2(0.7, 0.3)` for foreground details (pipes, signs).
