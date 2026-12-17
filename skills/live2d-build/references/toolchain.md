# Choose a Cubism toolchain

Choose the authoring path before installing dependencies. A runtime loads a compiled `.moc3`. It cannot turn a PSD into an editable rig. The versions below describe one working Linux x86-64 build and Web playback combination. They are compatibility anchors, not minimum versions.

## Pick the route by deliverable

| Deliverable | Required capability | What you can skip |
|---|---|---|
| Layered art | A PSD writer that retains offsets, alpha and order | Exporter and Web runtime |
| Manually authored project | Live2D Cubism Editor with export support for the target | JVM bridge and PSD2Live |
| Script-generated `.cmo3` and `.moc3` | Rig generator and a compiler with both targets | Editor for generation; use it separately to confirm native editing |
| Browser review of an existing export | Licensed Web Core and a compatible renderer | Python image pipeline and JVM |
| Recorded regression clips | Frame capture and an encoder | Video tools for stills or geometry checks |

## Reproduce the scripted build

Keep tools outside the deliverable. Record release checksums and the effective versions in the build environment. Keep the PSD and the generated project in different files so regenerating one cannot overwrite edits to the other.

- **Image processing:** use a CPython 3.13 virtual environment. The tested interpreter was 3.13.18. Install the set below from PyPI. NumPy handles point buffers, SciPy interpolation and Pillow raster I/O. `psd-tools` writes the layered document. Use OpenCV for matte repair and `mapbox-earcut` for polygon triangulation. A rectangular grid needs no polygon triangulator.
- **SVG sources:** if the extraction path renders SVG using librsvg, install the system packages for PyGObject, librsvg and Pycairo. Test imports in the interpreter that actually launches the rasterizer. A virtual environment may hide system bindings.
- **Optional:** existing transparent layers need no background remover. For automated matting, isolate `rembg` and its model cache from the build environment. Check weight licensing before use. A diffusion server is unnecessary when approved art exists.

```text
numpy==2.5.5
scipy==1.18.1
Pillow==13.0.0
psd-tools==1.28.0
mapbox-earcut==2.1.0
opencv-python-headless==5.1.0.95
```

Install the pins with `python -m pip install -r requirements.txt` after saving the block in the active environment's working directory. Check native modules with `python -c 'import numpy, scipy, PIL, psd_tools, mapbox_earcut, cv2'`. If a pin lacks a wheel for the target platform, test replacement versions on one small rig before regenerating production art.

### JVM exporter

1. Obtain Eclipse Temurin JDK 25 (tested 25.0.5.1+2) from Adoptium and `kotlin-compiler-2.4.10.zip` from JetBrains' Kotlin releases. Set `JAVA_HOME` to the extracted JDK. Check `java -version` and `kotlinc -version` in the build process's environment. The adapter targets JVM 25.
2. Obtain the platform distribution from GitHub repository `tsunehimatoi/psd2live`, release `v3.13.2`. The Linux archive is `PSD2Live-3.13.2-linux-x64.tar.gz`. Preserve `PSD2Live/lib/app` intact. The matching source revision is `778cd0fe8a74cc7221cecfd83a46a4f5a469f680`. Consult that revision for constructors and internal APIs. The release JARs supply the compiler.
3. Compile a small adapter against those JARs. If Kotlin rejects the target, verify the compiler on PATH. For `UnsupportedClassVersionError`, check the JVM that launches the adapter. For missing symbols, check for mixed release JARs. Recompile cached adapters after changing any of these inputs.

## Assemble the Web runtime

Obtain **Cubism SDK for Web** through Live2D's official SDK download page. Have the license holder complete the agreement and download form. The tested archive was `CubismSdkForWeb-5-r.5.zip` with Core 6.0.1. Check the archive's `Core/live2dcubismcore.min.js` and license notices. Keep licensed runtime files out of the skill and source distribution. Review deployment rights separately.

For the Pixi path, obtain these exact browser builds from the npm packages. Serve local copies with the Core script. The adapter includes its own framework integration.

| Package | Browser file |
|---|---|
| `pixi.js@6.5.10` | `dist/browser/pixi.js` |
| `pixi-live2d-display@0.4.0` | `dist/cubism4.js` |

The `cubism4.js` filename identifies the adapter build. Test actual MOC compatibility with the installed Core. Before changing renderer versions, check a masked eye and a nonzero additive parameter on a real export. A successful load alone cannot demonstrate either feature.

For automated captures the tested setup used `agent-browser` 0.43.0 with headless Chromium. Install Chromium with `agent-browser install` if missing. Other browser drivers can use the same manual frame clock. FFmpeg 8.0 with `libx264` was used for MP4. Check `ffmpeg -encoders` for that encoder before capturing a long sequence.
