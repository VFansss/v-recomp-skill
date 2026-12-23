# Making original assets: 3D models, audio, text

*Last reviewed: 2026-12-23.*

For replacing or adding artwork with original material. It was learned while making 3D characters, music and texts for games that are not recomps, but the tools are the same. Before using anything downloaded, see [legal.md](legal.md#licenses).

- [Meshy: 3D models from text or images](#meshy-3d-models-from-text-or-images)
- [Changing a model without generating it again](#changing-a-model-without-generating-it-again)
- [Blender without installing it](#blender-without-installing-it)
- [Audio](#audio)
- [Large amounts of text](#large-amounts-of-text)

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

**What to keep**
- The GLB is enough as archive: FBX, OBJ, USDZ, STL and `.blend` can be made again from it.
- One exception: the colour texture inside the GLB can be a JPEG, while the FBX archive has the same one as lossless PNG. Take out the PNG files (`unzip -j <file>.zip -x '*.fbx'`) before deleting anything. In one project this went from 1.6 GB to 229 MB.
- Next to the data, note what was deleted, why it existed, the exact commands to rebuild it, and the tool version.

## Changing a model without generating it again

Example: a larger head, with [gltf-transform](https://gltf-transform.dev).

1. `dequantize()`, `flatten()` and `clearNodeTransform` give positions in world coordinates.
2. Scale everything above a plane, around the base of the head.
3. Just below, in a narrow band (2% of the height), widen only the horizontal radius with a smoothstep, so there is no visible step.

Texture coordinates do not change, so textures and masks still fit. Refuse models with a skeleton or morph targets: this method would break them.

**Measure real models before fixing thresholds.** The neck of the test mannequin was at 0.80 of its height, that of a real person at 0.85–0.86. Measure the width in bands of 2% of the height.

## Blender without installing it

Good for converting formats from a script. Checked with Blender 5.3 on Windows.

- Download `blender-<v>-windows-x64.zip` from <https://download.blender.org/release/> with its `.sha256`, and verify it. About 405 MB, 1 GB unpacked. Delete it when finished.
- Run it with no window: `blender.exe -b -P script.py -- <arguments>`. The script finds them in `sys.argv` after `--`.

| Symptom | Cause and fix |
| --- | --- |
| 80 extra triangles, and a small sphere in the FBX | The glTF importer adds an icosphere to draw bones. Remove it (`pose.bones[].custom_shape`) before counting and exporting |
| More bones after FBX export (28 became 34) | Extra end bones. Use `add_leaf_bones=False` |
| Textures missing, "not copying" | `path_mode='COPY'` ignores pictures packed in the GLB. Write `img.packed_file.data` to disk, set `img.filepath`, then `img.unpack(method='REMOVE')` |
| Material looks different in FBX or OBJ | They carry only colour and normal map. Keep roughness and metallic as separate files |
| Warning about `Material.use_nodes` | Deprecated in 5.x |

**The script must check its own result**: import OBJ, FBX and STL again and compare the number of triangles with the GLB; for animated models also bones and frames. Exit with an error code if anything differs.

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
