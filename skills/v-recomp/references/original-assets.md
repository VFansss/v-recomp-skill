# Making original assets: 3D models, audio, text

*Last reviewed: 2026-12-26.*

For replacing or adding artwork with original material. It was learned while making 3D characters, music and texts for games that are not recomps, but the tools are the same. Before using anything downloaded, see [legal.md](legal.md#licenses).

- [Where each file comes from](#where-each-file-comes-from)
- [Meshy: 3D models from text or images](#meshy-3d-models-from-text-or-images)
- [Keep only the GLB, rebuild the rest](#keep-only-the-glb-rebuild-the-rest)
- [Changing a model without generating it again](#changing-a-model-without-generating-it-again)
- [Models for a web page](#models-for-a-web-page)
- [Blender without installing it](#blender-without-installing-it)
- [Audio](#audio)
- [Large amounts of text](#large-amounts-of-text)

## Where each file comes from

Keep one list (`provenance.yaml` or similar) with a line per file: path, author or tool and model, address, license, date, changes made, whether it is published, whether it is temporary. A test fails when a published file is not listed. Rebuilding this list months later is nearly impossible.

A pack with one license can contain only compatible files: CC0 goes anywhere, CC BY needs the credit, CC BY-SA imposes itself on what derives from it. "Free" or "royalty free" is not a license.

Start with simple shapes made by code, and replace them later: the game can be tried at once, and the final size and view are known before paying for a model.

## Meshy: 3D models from text or images

[Meshy](https://www.meshy.ai) creates, textures and animates models, and has an MCP server that agents can use. Models, prices and license terms change: read the current ones, including who owns the result on the user's plan.

**Before spending credits**
1. Read the balance (`get_balance`) and estimate the cost of each piece.
2. Make a cheap 2D picture first (`image_to_image`) and show it to the user. Start the 3D step only after they approve it.

**The reference picture must suit the later steps**
- Arms away from the body and hands below the waist, so that later changes to the head do not catch the hands.
- One piece of clothing in a single plain colour, if it must be recoloured: the mask comes out clean.
- No pedestal, if the game draws one.

Never use a picture of the original game's artwork as reference for something meant to be original. For a real person, ask for their consent and keep pictures and models out of the public repository.

What to keep afterwards: [next section](#keep-only-the-glb-rebuild-the-rest).

## Keep only the GLB, rebuild the rest

Meshy gives each model in many formats, and together they take a lot of space: one archive went from 1.6 GB to 229 MB. Keep the GLB and rebuild the others when somebody needs them, with [`restore_3d_formats.py`](../assets/optional/tools/restore_3d_formats.py) and a temporary copy of Blender.

### What to archive

One folder per model:

| File | Why |
| --- | --- |
| `<model>.glb` | Shape, textures, bones and animation. **Everything else is rebuilt from it** |
| Other `.glb` files, such as `-walking` and `-running` | Meshy gives each animation as a separate file |
| `original-textures/*.png` | Colour, normal, roughness and metallic without loss, from the FBX archive: `unzip -j <file>.zip -d original-textures -x '*.fbx'`. The colour texture inside the GLB can be a JPEG |
| Meshy's answer (`task.json`), preview, source picture | Shows how the model was made |

Download everything before a subscription ends. A GLB that was deleted cannot be rebuilt: it exists only on Meshy, as long as the account keeps it.

### Checking an archive without Blender

A GLB is a header, a JSON and the binary data, so plain Python can read it:

```python
b = open(path, "rb").read()
n = struct.unpack("<I", b[12:16])[0]
j, data = json.loads(b[20:20 + n]), 28 + n  # data: where the binary part begins
```

- The length in bytes 8 to 11 must equal the size of the file: this finds interrupted downloads.
- Triangles are the `count` of the indices accessor divided by 3, bones are `skins[].joints`, and the length of an animation is the highest `max[0]` of its input accessors.
- Each image has a `mimeType`, and its bufferView can be hashed and compared with the archived PNG.

It proves that the file is complete, not that the rebuild works.

**A missing `original-textures/` is not always a loss.** Read the `mimeType` first. In one archive the generated models had a JPEG colour texture (14 of 14), while the remeshed and rigged ones held a PNG identical to the archived one. Their normal and metallic maps had other hashes, so keep both. Seen on one account, not documented by Meshy.

### Before deleting the other formats

1. Check that the GLB opens and that the PNG files are really in `original-textures/`, or inside the GLB.
2. **Look at the topology that was asked for.** A GLB holds only triangles. If the model was made with quads, they exist only in FBX, OBJ or `.blend`, and cannot be rebuilt: keep one of those. Reasoned, not tried.
3. **Rebuild one model of each kind first** (still, with bones, animated) and read the result. Delete only after `ALL OK`.
4. Show the user the list and the space gained, and ask.
5. Write next to the data what was deleted, when, and the command to rebuild it.

### Rebuild

1. Get Blender without installing it: see [below](#blender-without-installing-it).
2. Run the script on one model folder:
   ```
   <blender folder>\blender.exe -b --factory-startup --python-exit-code 1 -P restore_3d_formats.py -- <model folder> [--out <folder>] [--textures <name>]
   ```
   The last option is for archives whose PNG folder is not called `original-textures`. Keep `--python-exit-code 1` **before** `-P`: without it Blender reports success even when the script crashes.
3. The new files are in `<model folder>/restored/`. The script opens each one again and compares triangles, and for FBX, USDZ and `.blend` also bones and length of the animation. Read any `NOTE` line: it says when the lossless texture was not used. Use them only if it ends with `ALL OK`.
4. Delete the Blender folder.

| Format | Used for |
| --- | --- |
| FBX, zipped with textures | Unity, Unreal, Mixamo; the most common for animation |
| OBJ, zipped with `.mtl` and textures | Almost any 3D program, and slicers |
| USDZ | Augmented reality on iPhone and iPad |
| STL | 3D printing, shape only |
| `.blend` | Blender |
| 3MF | Colour 3D printing. Not produced: open the OBJ in a slicer and save it from there |

**What differs from Meshy's files:** they are not identical byte for byte. Downloading an old task again is not the same as generating it again, which costs credits and gives a different model. Some plans count the downloads too. FBX and OBJ link only colour and normal map, so take roughness and metallic from `original-textures/`.

Checked on 2026-12-23 with Blender 5.3.1, on a still model of 30,000 triangles and one with 28 bones and two animations: same triangles, bones and duration. For one animation the pose was also compared frame by frame, and it matched.

## Changing a model without generating it again

Example: a larger head, with [gltf-transform](https://gltf-transform.dev).

1. `dequantize()`, `flatten()` and `clearNodeTransform` give positions in world coordinates.
2. Scale everything above a plane, around the base of the head.
3. Just below, in a narrow band (2% of the height), widen only the horizontal radius with a smoothstep, so there is no visible step.

Texture coordinates do not change, so textures and masks still fit. Refuse models with a skeleton or morph targets: this method would break them.

**Measure real models before fixing thresholds.** The neck of the test mannequin was at 0.80 of its height, that of a real person at 0.85–0.86. Measure the width in bands of 2% of the height.

## Models for a web page

- Keep only the colour texture, at most 1024 px, unless the difference can be seen. When the roughness and metallic texture is removed, **write its average into the material's two values**: otherwise cloth looks like metal.
- Recolouring by a mask: multiply by the ratio between new and old colour, but softened (square root, kept between 0.55 and 1.35), or shadows and highlights disappear.
- gltf-transform's `textureCompress`: the `formats` filter compares MIME types (`image/jpeg`). With a wrong pattern a JPEG silently becomes a much larger PNG.
- Draco needs a decoder downloaded apart. Avoid it when the page must be a single file.
- Reference limits from a game that runs at 60 FPS on a mid-range phone: 3,000 triangles per character, 150,000 in view, 200 draw calls.
- Test the loader with a small figure generated in memory, not with a stored model.

## Blender without installing it

Good for converting formats from a script. Checked with Blender 5.3 on Windows.

- Download `blender-<v>-windows-x64.zip` from <https://download.blender.org/release/> with its `.sha256`, and verify it. About 405 MB, 1 GB unpacked. Delete it when finished.
- Run it with no window: `blender.exe -b -P script.py -- <arguments>`. The script finds them in `sys.argv` after `--`.

| Symptom | Cause and fix |
| --- | --- |
| 80 extra triangles, and a small sphere in the FBX | The glTF importer adds an icosphere to draw bones. Remove it (`pose.bones[].custom_shape`) before counting and exporting |
| More bones after FBX export (28 became 34) | Extra end bones. Use `add_leaf_bones=False` |
| Textures missing, "not copying" | `path_mode='COPY'` ignores pictures packed in the GLB. Write `img.packed_file.data` to disk, set `img.filepath`, then `img.unpack(method='REMOVE')` |
| An animation loses its last or first frame | Three causes together: Blender works at 24 fps while Meshy uses 30; glTF clips start at 0 but the scene at 1; the FBX exporter cuts an end of 18.99999 down to 18. Set the fps before importing, then round the range of each action and of the scene |
| "Success" after a crash | Blender ignores Python errors without `--python-exit-code 1` |
| Material looks different in FBX or OBJ | They carry only colour and normal map. Keep roughness and metallic as separate files |
| Warning about `Material.use_nodes` | Deprecated in 5.x |

The script above already handles these. If you write another one, make it open its own files again and compare them with the source, and exit with an error if anything differs.

In Node, `sharp` turns pictures into three-channel sRGB with `.raw()`. For a one-channel mask use `.toColourspace('b-w')`.

## Audio

- Convert to OGG Vorbis without metadata: `ffmpeg -i in -map_metadata -1 -c:a libvorbis -q:a 0 out.ogg`. This gives about 64 kbit/s: 146 seconds were 1.09 MB.
- Measure how loud it sounds: `ffmpeg -hide_banner -nostats -i <file> -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1`.
- Bring every track to the same level, for example −16 LUFS, with `-af volume=<difference>dB`.
- Compressed audio does not shrink further. In a single-file web page its size is added almost whole.
- Record the exact command, and the level before and after. Some licenses require changes to be declared.

## Large amounts of text

For hundreds of questions, descriptions or translations written by an agent:

- Put everything in one script, and check **before** writing the files: exact count, unique identifiers, same number of answers, no answer repeated ignoring case, translation different from the source.
- Look for duplicates of existing texts: same right answer, or three or more long words in common. Read the matches by hand; most are fine.
- Avoid facts that expire, such as records or "the current...", and texts that give away an answer.
- Show the user counts and a few samples, never the whole list.
