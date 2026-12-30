# Reactive worlds: everything keeps a mark

A reaction feels real when it is immediate (same frame as the contact), sized by the force, and leaves something behind that fades slowly. Two out of three feels like a decal.

## One shared contact event

Make a single event and let every system listen, instead of wiring each pair by hand:

```
contact { position, normal, velocity, mass, radius, surfaceA, surfaceB }
```

Ground, particles, sound, decals, haptics and camera all read it. Look the surface pair up in a table (boot on mud, tyre on gravel), so a new surface is a new row and not new code.

## Reactions worth building, best effect first

| System | Cheap version | Rich version |
|---|---|---|
| Ground | decals with normal and roughness | height state texture: "Soft ground" below |
| Water | ring normals at contact points | small wave simulation (128 to 256 cells) around the player |
| Plants | bend in the vertex shader away from up to 16 positions | trample texture that recovers over 5 to 20 s |
| Objects | dirt and wetness value per object, raised by contact | mask in object space, so only the part that touched is dirty |
| Rain | wetness value up in 20 to 60 s, down in 2 to 5 min | dry areas under roofs from a top-down depth map |
| Cloth, cables, lamps | one damped spring per object | full simulation for the player's own gear |
| Light | flicker when hit, dust in the beam | broken lamps really change the lighting |

## Soft ground: snow, sand, mud, ash, tall grass

Keep one half-float texture around the player, 1 to 3 cm per texel: height offset, water or looseness, wetness.

- **Press**: lower the height by the print shape, less and less as the print gets deeper, so ruts settle at a limit. Move about 75% of the removed volume to a rim 1 to 2 texels wide (powder snow: about 20%, it compacts). The rim sells the depth.
- **Settle**: where a slope is steeper than the material can hold, move a quarter of the excess downhill per tick. Dry sand holds about 34 degrees, stiff mud 55, wet mud 25, packed snow stays vertical.
- **Fill**: wet ground lets water rise in the print over 2 to 6 s. Dry ground does not.
- **Shade**: take the normal from the height texture, then add fine detail that fades with distance.

Drive real displacement with it: dense mesh or tessellation near the player, Nanite displacement in Unreal (clamp the range).

## State textures that follow the player

- Cover 10 to 30 m and move in whole texels; scrolling by fractions smears the marks.
- Wrap around (toroidal addressing) instead of copying the texture.
- Fade the outer 10%, so marks do not pop at the edge.
- Read back on the CPU only what gameplay needs, one or two frames late, or keep a coarse CPU copy.

## Response curves

Attack 0 to 50 ms, then slow recovery. Size follows the square root of impact speed, with a random variation of about 15%. Below a small threshold do nothing: constant tiny reactions become noise and cost time.

## Gameplay side

Reaction must also be felt: deep snow or mud slows by 20 to 50%, ice and wet metal lower grip, tall grass hides and every surface has its own step sound. Keep these values in one table so a designer can tune them, and offer a setting for camera shake.
