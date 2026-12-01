This Blender 5.2 LTS development release adds a dedicated Reom download for CharMorph and restores Reom’s left and right eye-opening expressions.

## Install Reom

- **Online.** With the CharMorph add-on installed, open its preferences, choose **Online**, and select **Download** beside Reom.
- **From disk.** Download `reom-blender-5.2.lts-dev.0.zip` under **Assets**. In CharMorph’s preferences, choose **Local Folder**, select the folder containing the ZIP, and select **Install** beside Reom.

## Model and database changes

- **Reom.** `eyeWideLeft` and `eyeWideRight` now open their corresponding eyes independently while preserving eyelid face orientation throughout the slider range.
- **Antonia.** The database configuration points Rigify to the correct `metarig-antonia` object and uses the model’s embedded eyelashes.
- **MB-Lab assets.** Both asset submodules now resolve through `RandomAffect/mb-assets` at their existing pinned revisions.

## Release packaging

The Reom archive is built from the tagged database commit and records that commit in its ZIP comment. The builder checks required files and portable filenames and rejects unresolved Git LFS pointers. The release workflow names the archive after the tag, marks new numbered development releases as latest, and checks existing attachments byte for byte on reruns.
