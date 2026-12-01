# CharMorph character database

This repository holds model data for the [CharMorph add-on](https://github.com/RandomAffect/CharMorph).

## Reom releases

[Release notes for `blender-5.2.lts-dev.0`](release-notes/reom-blender-5.2.lts-dev.0.md)

[Reom's source](characters/reom/config.yaml) contains the body, morphs, textures, eyebrow emitter and styles, Tearline asset, and rigs. The package uses the committed model directory as its source and requires the CharMorph add-on. Rigify generation also requires Rigify. Auto-Rig Pro generation requires Auto-Rig Pro.

From the repository root, build the installable `dist/reom.zip` for the current commit with `python3 scripts/build_reom_zip.py`. Use `--ref` to build a different commit or tag and `--output` for an alternate location. The command prints the output path and source commit. It exits with status 1 on a build failure and status 2 for invalid arguments. The ZIP comment records the source commit.

Push a numbered development tag such as `blender-5.2.lts-dev.0` or a `reom-v*` tag on the intended database commit to run the [Reom release workflow](.github/workflows/release-reom.yml). The workflow attaches `reom-<tag>.zip`, using the full Git tag, for example `reom-blender-5.2.lts-dev.0.zip`. For manual publication, use that filename with `--output` and attach the resulting ZIP to the tag's GitHub release. Install it through CharMorph's character downloader or extract its `reom/` directory into the library's `characters/` directory.
