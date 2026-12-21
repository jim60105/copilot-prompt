# Export a scripted rig through PSD2Live 3.13.2

Use Python to sample art and keyforms. Pass the resulting geometry to a Kotlin adapter that constructs `RigIR` and calls the two Cubism export targets. This workflow uses version-specific library APIs. The staging format below is a proposed contract between your two programs, not a PSD2Live import format. You write the adapter for your rig.

Start with one textured quad under a single warp. Give the warp one parameter with keys `[-1,0,1]`. Translate the right edge at the positive key. Verify the neutral UVs and the half-key interpolation in the player before adding masks or physics.

## Stage the Python output

Use an empty temporary directory for each build. Preserve a separate editable PSD. Sort the art once in painter order. Use the same IDs and order when serializing metadata and point blocks.

| File | Contents |
|---|---|
| `rig.json` | Canvas and origin, parameter ID → `[minimum, maximum, default]`, blend IDs, ordered warps and meshes, part IDs and physics settings |
| `<meshId>.rgba` | Straight RGBA bytes in top-to-bottom row order, exactly `4*w*h` bytes. Keep canvas offset and raster density in the mesh record. |
| `points.bin` | Length-prefixed coordinate arrays in the order below |
| `model/` | Generated `physics3.json`, `motion3.json` and `exp3.json` assets and the runtime target output |
| `project/` | Editable target output, separate from files served by the player |

Each warp needs a parent ID or null, row and column **cell** counts and ordered key axes. Each mesh needs its final deformer parent, part, source rectangle, raster dimensions, triangle indices, masks, opacity and axes. Limit ordinary bindings to three axes for this recipe. Use an ordered list of axes or preserve insertion order on both sides. Sort each axis by value. Emit the Cartesian product of key **indices**, last axis varying fastest. Zero axes produce one cell with an empty index. Store opacity per cell when keyed.

Write each coordinate block with this Python function. Count floats, not points or bytes. A four-vertex quad has count 8 and occupies 36 bytes including the header.

```python
import struct
import numpy as np

def write_xy(stream, x, y):
    xy = np.column_stack((x, y)).astype('>f4')
    if xy.shape[1] != 2 or not np.isfinite(xy).all():
        raise ValueError('Expected finite XY pairs')
    stream.write(struct.pack('>I', xy.size))
    stream.write(xy.tobytes(order='C'))
```

1. **Warps first.** For each cell write absolute parent-local lattice points, row-major with x changing fastest. Expect `2*(rows+1)*(cols+1)` floats. Follow with one absolute lattice per non-neutral blend key of that warp.
2. **Meshes next.** For each mesh write rest positions in the parent frame, crop-local texture pixels, then a block of position offsets for each key cell. Follow with one offset block per non-neutral blend key. Keep the same vertex order in every block.

For a rectangular rest parent `(left,top,width,height)`, map x to `(x-left)/width` and map a local x displacement to `dx/width`. Apply the same rule vertically. Root points use canvas coordinates. If a sample already includes the posed parent's motion, invert the posed parent before calculating the offset. A 2× texture doubles crop-local UV pixels while the canvas rectangle stays fixed.

## Build the Kotlin adapter

Resolve one matching JAR per prefix from the distribution's `lib/app`: `cubism`, `format-model`, `format-compile`, `format-eval`, `kotlin-stdlib`, `kotlin-reflect`, `kotlinx-serialization-core-jvm`, `kotlinx-serialization-json-jvm`, `jdom`, `okio-jvm`. Inspect ambiguous matches rather than taking an arbitrary version. Add `binding` and `algorithm-api` if using those turn algorithms. Join absolute paths with Python's `os.pathsep` to form `CP`.

For a top-level `main` in `Export.kt` without a package, compile with `kotlinc Export.kt -jvm-target 25 -classpath "$CP" -d export.jar`. On Unix launch with `java -Xmx4g -Djava.awt.headless=true -cp "export.jar:$CP" ExportKt "$STAGE"`. On Windows use a semicolon between classpath entries. The sole argument is the staged directory.

Use `io.github.psd2live.format.model` for the IR and `io.github.psd2live.targets.cubism` for the targets. Locate atlas helpers under `targets.cubism.internal` in the same namespace. Parse the JSON with `kotlinx.serialization.json`. For each binary block read `DataInputStream.readInt()`, check the expected float count, then read that many `readFloat()` values into `Floats.wrap(FloatArray(...))`. Both reads are big-endian. Require end-of-stream after the last mesh.

- **Atlas:** pass an `AtlasPackItem` per mesh to `packAtlas`. Reserve the full rectangle with `AtlasPackReserve(0,0,w,h)` for art that samples transparent margins. Start with gutter 6 and alpha threshold 1. Reject skipped items. For unrotated tiles use `u=(cropX+pageX-trimLeft)/pageWidth` and `v=(cropY+pageY-trimTop)/pageHeight`. Preserve zero alpha at clear source texels if extrusion thickens ink. Encode packed pages as PNG for `TexturePage`.
- **Editable links:** create a `SourceFile` with a `SourceLayer` per PSD layer. Match each `TextureTile` to a `SourceRef` by source and layer ID. Preserve original RGBA as `TileArt` alongside `TilePlacement` and page assignments in `Textures`. Without these links the runtime can look correct while the editable project loses layer art.
- **Geometry:** create `Parameter` entries with the blend flag where applicable. Map axes and cells to `KeyAxis`, `KeyCell` and `KeyGrid`. Use `Deformer.Warp` with `LatticePoints`, then `MeshGeometry` with rest positions, page UVs and indices. Give `Mesh` a `MeshOffsets` grid, mask IDs, page, tile and draw order. For `BlendBinding`, put null at the neutral index and use `LatticeShape` or `MeshShape` elsewhere. Bind keyed opacity through `Channel.OPACITY`.
- **Hierarchy:** construct `RigIR` with `Canvas`, `Authoring`, parameters and their tree. For a centered canvas of size W × H use `Canvas(W,H,W/2,-H/2,H/2)` with Float arguments. Include parts and root child references, deformers, meshes, textures and a `RenderGroup` containing `RenderMesh` entries. Add `EyeBlink` and `LipSync` roles only for existing IDs. Populate `Physics` and `HitAreaIR` from the same IDs used by the host.

## Export and check both targets

The following Kotlin function accepts an assembled rig. Use separate empty directories and a simple file stem. Treat every loss as a failed export until you have reviewed its object ID and target.

```kotlin
import io.github.psd2live.format.compile.Compiler
import io.github.psd2live.format.compile.ExportOptions
import io.github.psd2live.format.model.RigIR
import io.github.psd2live.targets.cubism.*
import java.io.File

fun exportRig(rig: RigIR, stage: File, stem: String) {
    for (target in listOf(Moc3Target, Cmo3Target())) {
        val editable = target is Cmo3Target
        val dir = stage.resolve(if (editable) "project" else "model")
        val options = if (editable) mapOf("layer_art" to "native") else emptyMap()
        val report = Compiler.export(target, rig, ExportOptions(stem, settings = options)) { path, bytes ->
            val file = dir.resolve(path)
            file.parentFile.mkdirs()
            file.writeBytes(bytes)
        }
        stage.resolve("$stem.${target.id}.report.json").writeText(report.toJson())
        check(report.losses.isEmpty()) { report.toJson() }
    }
}
```

Merge the generated sidecar entries into `FileReferences` in `<stem>.model3.json`. Preserve the compiler's `Moc` and `Textures` entries. Resolve paths relative to the manifest. Check every motion group and expression name against the host contract.

For editable readback, load `Cmo3.read(bytes)`, cast its root to `CModelSource` and call `Cmo3Import.fromModelSource(root)`. Reconstruct pages with `cmo3AtlasPages(root, archive::extractLayerPng)` where `archive` is the read result. Compare mesh IDs, tile placements, source links, UVs and page PNGs with the original IR. For dense art check the material-to-canvas scale equals `1/density`.

This CMO3 target can report unsupported hit-area declarations while retaining the meshes. If accepted, allow only the named CMO3 loss for known hit IDs. Keep the declarations in the Web manifest and restore them after Editor re-export. Reject any unexpected runtime loss. Test a native Editor open, save and re-export separately before claiming round-trip support.

## Preflight the staged runtime package

Run [check_pack.py](../scripts/check_pack.py) after writing the final staged manifest and sidecars, before `publish()` or any copy into the live directory. From the skill directory, use Python 3.10+ with the standard library. Keep the report outside the package.

```sh
python3 scripts/check_pack.py "$STAGE/model/character.model3.json" > "$STAGE/pack-report.json"
```

Stop publication on a nonzero exit. The JSON report lists `ok`, `errors`, `warnings`, cyclic components in `cycles` and an inventory in `files`. Exit 1 means validation failed. Exit 0 allows warnings, so review those before publishing.

- **Files:** `Moc` and at least one PNG texture are required. The checker follows `DisplayInfo`, `Physics`, `Pose`, `UserData`, expression files and motion files including `Sound`. It rejects unsupported reference fields. Use plain slash-separated paths under the manifest directory. Remove URL escapes, queries, fragments and dot segments. A symlink that resolves outside the package fails before the checker opens the target.
- **JSON:** Fix malformed records, duplicate keys, non-finite numbers and duplicate expression names or parameter IDs within an expression. Valid blends are `Add` (the default), `Multiply` and `Overwrite`. A missing ID in an available display-info list is a warning. Check it against the compiled model because the list may be incomplete.
- **Motion:** Check segment tags, widths, increasing endpoint times and curve, point and segment counts. Check host support separately. A well-formed cubic can still fail in a linear-only player.
- **Physics:** Check metadata totals, forces, normalization and vertex fields. Each output needs `1 <= VertexIndex < len(Vertices)` in its own setting. Vertex 0 is fixed. The checker follows parameter inputs through settings to their output IDs. Signed weights count as active. Zero weights and zero output scales break the dependency. A zero-scale output with nonzero weight still writes to its destination. Each feedback component lists all involved parameters and settings and fails preflight. Multiple active writers and a reader preceding its writer are warnings. Review blending and setting order before changing the rig.

This checks nonempty files, the MOC3 header and PNG dimensions. It leaves pixel decoding, audio playback and ArtMesh topology to [runtime validation](runtime-validation.md). Load the published copy in the target Core and keep the render and visual checks in the delivery record.
