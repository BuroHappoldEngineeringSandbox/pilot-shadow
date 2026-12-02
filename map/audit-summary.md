# Dependency audit of the installer repositories: summary

This covers the 45 repositories in `BHoM/BHoM_Installer` `IncludedRepos/` at their `develop` heads on 2 December 2026. Every one of them builds on a clean GitHub-hosted Windows runner. What follows are the things that build but are inconsistent, in rough order of how much they could matter to a user. Each has the evidence and a suggested fix. Full tables are in [audit.md](audit.md), with the raw data in `map.json`, `build.json` and `build-installer-order.json`.

How it was measured: every project was evaluated with MSBuild (nothing pattern-matched), then the whole set was built in dependency order and again in the installer's own order, recording every file written to `C:\ProgramData\BHoM` and the exact files each project compiled against.

## 1. SAP2000_Toolkit is built against a different CSiAPIv1.dll from the one installed

ETABS_Toolkit and SAP2000_Toolkit each commit their own `CSiAPIv1.dll` (`libs/CSiAPIv1.dll` and `libs/v26/CSiAPIv1.dll`), and the two files differ. ETABS_Toolkit's build copies its copy into `ProgramData\BHoM\Assemblies`; SAP2000_Toolkit's build does not copy its own. So the installed `CSiAPIv1.dll` is always ETABS_Toolkit's, while `SAP2000_Adapter` was compiled against the other one. At run time SAP2000_Adapter loads a file it was not built against.

Evidence: compiled-against hashes `a4e74cbdb51f` (ETABS_Adapter, all three configurations) and `bc7d11461360` (SAP2000_Adapter); the installed file matches ETABS_Toolkit's committed copy.

Suggested fix: agree one `CSiAPIv1.dll` for both toolkits and commit the same file in each, or have SAP2000_Toolkit ship its copy and check the two are interchangeable for the API calls SAP2000_Adapter makes.

## 2. Ten installed files are written twice with different content

The installer ships whichever copy is written last, so whatever was built before it never reaches users.

- **Five shared .NET libraries, overwritten by Mongo_Toolkit.** `System.Buffers.dll`, `System.Memory.dll`, `System.Text.Encoding.CodePages.dll` and `System.Threading.Tasks.Extensions.dll` are first written by CSharp_Toolkit, and `System.Runtime.CompilerServices.Unsafe.dll` by BHoM_Engine. Mongo_Toolkit later writes different builds of all five. These arrive through package dependencies, so no project file names them. Suggested fix: align the versions of these packages across CSharp_Toolkit, BHoM_Engine and Mongo_Toolkit, or, if the host applications already provide these libraries, stop copying them into `Assemblies`.
- **RFEM6_Engine.dll and RFEM6_oM.dll.** The `Release`, `Release_V682` and `Release_V12` configurations all write the same file names, so only the `Release_V12` build is installed. RFEM6_Toolkit already avoids this for `RFEMWebServiceLibrary.dll`, which goes to a versioned folder per configuration (`Assemblies/RFEM6_Client/RFEM6_V8_2/` and `RFEM6_V12_11/`). Suggested fix: decide whether the 6.8.2 build of the engine and object model should ship; if so, version their file names or folders the same way; if not, drop them from the build.
- **GSA87_Adapter.dll, Revit_Core_Adapter_2023.dll, Revit_Core_Engine_2023.dll.** The plain `Release` configuration of GSA_Toolkit and Revit_Toolkit produces the same files as `Release87` and `Release2023`, and each is built twice. Harmless today, since the later build wins, but it doubles the work. Suggested fix: remove the duplicate build of those configurations.

## 3. OpenStreetMap_Toolkit uses two versions of CoordinateSharp

`OpenStreetMap_oM` references CoordinateSharp 2.3.1.1 and `OpenStreetMap_Engine` references 2.5.1.1. The installed `CoordinateSharp.dll` is 2.5.1.1, so `OpenStreetMap_oM` runs against a version it was not compiled against. Suggested fix: use one version in both projects.

The same check found two smaller cases. RFEM6_Adapter uses `Dlubal.RFEMWebServiceLibrary` 6.12.11 or 6.8.2 depending on configuration, by design, with no conflict since they install side by side. BHoM_Engine restores `Microsoft.Windows.Compatibility` 5.0.2 and SAP_Toolkit 6.0.9; SAP_Toolkit installs none of that package's files, so nothing conflicts today.

## 4. RFEM5_Toolkit's two main projects use different Dlubal binaries

`RFEM5_Adapter` takes the Dlubal assemblies from the `BHoM.Interop.RFEM5` package (its `x86` folder) and `RFEM5_Engine` from `BHoM.Interop.RFEM_5`. `Dlubal.RFEM5.dll`, `Dlubal.DynamPro.dll`, `Dlubal.SteelSurfaces.dll` and `Dlubal.TimberPro.dll` differ between the two; `Dlubal.RFEM3.dll` is the same. The build installs none of them, so at run time both projects use whichever copy the machine provides, and they were compiled against different builds of the same API. Suggested fix: reference one package from both projects.

Also, RFEM5_Toolkit's three projects are old-style and do not set `Deterministic`, so every rebuild produces different bytes even from identical source: two builds of the same commits gave different `RFEM5_Adapter.dll`, `RFEM5_Engine.dll` and `RFEM5_oM.dll`. Suggested fix: add `<Deterministic>true</Deterministic>`, or move the projects to the SDK format. This is the only difference between building the set in dependency order and in the installer's order.

## 5. Two references point at assemblies that no longer exist

- `Revit_Core_Engine` (Revit_Toolkit) references `Dimensional_Engine`.
- `Grasshopper_UI` references `BHoM_Windows_UI`.

No repository in the set produces either, and both projects build without them, with only a "could not resolve this reference" warning (MSB3245), in every configuration. They are stale. Suggested fix: remove the two references.

## 6. OpenAI_Toolkit depends on File_Toolkit without declaring it

`OpenAI_Engine` references `File_Engine` from `ProgramData\BHoM\Assemblies`, but `BHoM/File_Toolkit` is not in OpenAI_Toolkit's `dependencies.txt`, directly or through any repository it lists. It builds today because File_Toolkit happens to be built first; a build that follows OpenAI_Toolkit's declared dependencies alone would not have `File_Engine` available. This is the only undeclared dependency among 139 between repositories. Suggested fix: add `BHoM/File_Toolkit` to `OpenAI_Toolkit/dependencies.txt`.

## 7. Three projects in main solutions install no assembly

None of these is a fault; they are listed so nobody has to rediscover them.

- `BHoM_Datasets/BHoM_Datasets.csproj` contains no code and exists to copy `DataSets\` into `ProgramData\BHoM\Datasets`.
- `IES_Toolkit/IES_Engine` contains no code and exists to copy its `Extensions` folder.
- `SQLite_Toolkit.Tests` is a test project in the main solution, so it is compiled with every installer build. Moving it to a test solution would save that time.

## Also checked, nothing found

No assembly name is produced by two repositories, there are no dependency cycles, and no reference resolves only through a project the installer does not build. Five `dependencies.txt` entries are never used by any reference (BHoM_Datasets lists BHoM and BHoM_Engine; BHoM_UI, Excel_UI and Grasshopper_UI list CSharp_Toolkit). Removing them would not change whether anything builds.
