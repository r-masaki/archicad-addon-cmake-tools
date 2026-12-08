# Archicad Add-On CMake Tools

This repository contains the tools needed for Archicad Add-On compilation. The recommended way to use these tools is to add this code as a submodule to your own repository. See [archicad-addon-cmake](https://github.com/GRAPHISOFT/archicad-addon-cmake) for a usage example.

## APIDevKitLinks.json

There is a configuration file that consists of an object containing key-value pairs, in which the keys are Archicad version numbers, and their respective values are the direct download URLs to the public API Development Kit releases.

## Build script

The repo includes a BuildAddOn.py python script, that handles the building of the Add-Ons. This script takes the following arguments:

- -c, --configFile (mandatory): Path to the JSON configuration file.
- -v, --acVersion (optional): A list of Archicad version numbers, that the Add-On is built for. These versions must be present in the object keys of the APIDevKitLinks file. When not specified, the `acVersion` list of the JSON configuration file is used, or all versions specified in the APIDevKitLinks file if that is not present either. With --devKitPath only one Archicad version can be used.
- -b, --buildConfig (optional): List of Archicad build configurations. If not specified, defaults to RelWithDebInfo only. Ex: -b Debug Release RelWithDebInfo.
- -l, --allLocalizedVersions (optional): Toggles creating localized builds for all languages listed in the language object of the JSON configuration file. If not enabled, the configured defaultLanguage will be used.
- -d, --devKitPath (optional): Path to a single local APIDevKit folder. When this argument is used, only one Archicad version should be provided in the --acVersion list.
- -x, --lpXMLConverterPath (optional): Path to a single local LP_XMLConverter folder. When this argument is used, only one Archicad version should be provided in the --acVersion list.
- -n, --buildNum (optional): Build number of the used local APIDevKit. Ex: -n 3001. When --devKitPath is used, either this argument or `buildNum` in the JSON configuration file is mandatory.
- -p, --package (optional): Toggles creating zip archive with the built Add-On files.
- -r, --release, --forDistribution (optional): Passes `-DAC_ADDON_FOR_DISTRIBUTION=ON` to the build to mark it as a release workflow. The project is cleaned before building (`--clean-first`, and `xcodebuild clean` on macOS). On macOS the bundle is code signed only in this mode.
- -a, --additionalCMakeParams (optional): A list of additional AddOn-specific CMake parameters as keys or key=value pairs. The build script will forward it to CMake. Ex: -a var1=value1 var2="value 2" var3.
- -q, --quiet (optional): Suppresses output of the build tool.
- --notarize (optional, macOS only): Runs `OSX/Notarize.sh` on the built bundle.
- --copyTo (optional): Copies the built Add-On (`.apx` / `.bundle`) to the given folder. With --notarize the bundle is taken from the `notarized` subfolder.
- --autotest (optional): Builds without `AC_ADDON_FOR_DISTRIBUTION` even if --release is given.

Ex: `python3 Tools/BuildAddOn.py -c config.json -d ../../ -b Debug`

## JSON configuration file

The JSON configuration file contains the following build parameters:

- `addOnName`: name of the Add-On.
- `description`: description of the Add-On.
- `defaultLanguage`: a single language for which the Add-On is built when localization is not enabled. Must be one of the languages specified in `languages`.
- `languages`: list of languages, for which localization can be done / for which the .grc files are present in their respective directories.
- `version`: version of the Add-On. Must have 1, 2 or 3 numeric components (`123`, `1.23` or `1.2.3` respectively) all of which must be in the `0-65535` range.
- `copyright`: an object with fields `name` and `year`. These will be used to embed a copyright notice in the Add-On.
- `additionalCMakeParams` (optional): a list of additional Add-On specific CMake parameters as JSON key-value pairs. The build script will forward it to CMake. `ADDITIONAL_INCLUDE_DIRS` can be given as a list of directories; it is passed to CMake as a space separated string (an empty value is passed when not specified).
- `acVersion` (optional): list of Archicad versions to build for when --acVersion is not given.
- `buildNum` (optional): build number of the local APIDevKit (string or list, the first item is used) when --devKitPath is given without --buildNum.
- `dependencies` (optional): a list of glob patterns specifying additional files or folders from the build output directory to include in the package alongside the Add-On binary. Patterns are resolved relative to the build output folder. If not specified, only the Add-On binary (`.apx` on Windows, `.bundle` on macOS) is packaged. Ex: `["AddOnCore.*", "AddOnData/*"]`. **Note:** On Windows, `.pdb` files are automatically excluded from dependency copying in Release builds.

## CMakeCommon.cmake

- `SetGlobalCompilerDefinitions (acVersion [language])`: the optional language code defines `USE_<language>` (`USE_INT` by default).
- `GenerateAddOnProject (target acVersion devKitDir addOnSourcesFolder addOnResourcesFolder addOnLanguage additionalIncludeDirs)`: `additionalIncludeDirs` is a space separated list of directories (their direct subdirectories are added too), use `__NONE__` if not needed. A custom precompiled header can be set with the `addOnPCH` variable before calling the function, otherwise `AddOn.hpp` is used.

## Library Part Conversion

1. Create an `ACLib/Src` folder in the `R{defaultLanguage}` folder (RINT, RJPN, etc.) and put the library part sources in HSF format there. For localized library parts, an `ACLib/Src` folder can also be placed in other `R{language}` folders; it is used instead of the default one when building for that language.
2. Build the project. CompileResources.py converts the sources with LP_XMLConverter (`hsf2l`) into the resource objects folder, and the library GRC files are compiled from there. LP_XMLConverter is downloaded automatically when its link is present in APIDevKitLinks.json, or a local one can be given with --lpXMLConverterPath. If LP_XMLConverter is not available, the library GRC files are skipped.
3. MakeACLib.py (hsf to gsm, `R{language}/ACLib/Src` to `Bin`) and RevertACLib.py (gsm to hsf, `R{language}/ACLib/Bin` to `Rev`) can be used as standalone tools during development, e.g. `python3 Tools/MakeACLib.py [languageCode] [-c config.json] [-v acVersion] [-d devKitPath] [-x lpXMLConverterPath]`. The language defaults to `defaultLanguage` and the Archicad version to `acVersion` of the config file (project root `config.json` by default). LP_XMLConverter is resolved the same way as in BuildAddOn.py: the folder given with --lpXMLConverterPath, otherwise it is downloaded into the `Support/LP_XMLConverter` folder of the local APIDevKit (--devKitPath) or of `Build/DevKit/APIDevKit-{acVersion}`. `aclibconfig.json` is not used anymore.
