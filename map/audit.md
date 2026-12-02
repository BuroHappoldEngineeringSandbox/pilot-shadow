# Component 1: pre-build dependency map

Installer set: `BHoM/BHoM_Installer` `IncludedRepos/` at `develop` `1d30257`, 45 repositories at their `develop` heads (listed in map.json). MSBuild 18.12.3.55912, evaluation only, nothing built or restored.

Projects: 200 evaluated, 178 in a main solution. Evaluations: 255 succeeded. Edges between repositories: 139.

## Summary

| Check | Count |
|---|---|
| Evaluation failures | 0 |
| Repository problems | 0 |
| Name collisions | 0 |
| Name collisions within a repository | 0 |
| Committed DLL with a BHoM assembly's name | 0 |
| Undeclared, build-order risk | 1 |
| Undeclared, declaration only | 0 |
| Declared but not reached | 5 |
| Unresolved | 7 |
| Resolved only outside a main solution | 0 |
| Resolved only by a committed DLL | 0 |
| Own assembly through ProgramData | 0 |
| HintPath file missing | 0 |
| HintPaths filled by restore | 14 |
| ProjectReference file missing | 0 |
| Cycles | 0 |
| One-version: packages | 3 |
| One-version: committed DLLs | 1 |
| Old-style projects | 5 |

## Build order

Dependencies first, from reference edges; ties by name.

1. BHoM 2. BHoM_Datasets 3. BHoM_Engine 4. BHoM_Adapter 5. BHoM_UI 6. Clipper_Toolkit 7. CSharp_Toolkit 8. EmbodiedSuffering_Toolkit 9. Excel_Toolkit 10. Excel_UI 11. File_Toolkit 12. GSA_Toolkit 13. HTTP_Toolkit 14. IES_Toolkit 15. Karamba3D_Toolkit 16. LifeCycleAssessment_Toolkit 17. Localisation_Toolkit 18. AGS_Toolkit 19. CarbonQueryDatabase_Toolkit 20. ETABS_Toolkit 21. iAuditor_Toolkit 22. Lusas_Toolkit 23. MidasCivil_Toolkit 24. Mongo_Toolkit 25. OpenAI_Toolkit 26. OpenStreetMap_Toolkit 27. PowerPoint_Toolkit 28. Psychrometrics_Toolkit 29. Python_Toolkit 30. LadybugTools_Toolkit 31. RAM_Toolkit 32. RFEM5_Toolkit 33. RFEM6_Toolkit 34. Rhinoceros_Toolkit 35. Grasshopper_UI 36. Robot_Toolkit 37. SAP2000_Toolkit 38. Socket_Toolkit 39. Revit_Toolkit 40. SQLite_Toolkit 41. TriangleNet_Toolkit 42. STL_Toolkit 43. Versioning_Toolkit 44. XML_Toolkit 45. SAP_Toolkit

## Evaluation failures

MSBuild could not evaluate the project, or the solution has no mapping for it.

None.


## Repository problems

Main solution missing, installer configuration absent from it, or a listed project missing.

None.


## Name collisions

One assembly name produced by more than one repository's main solution.

None.


## Name collisions within a repository

Two projects in one solution configuration produce the same assembly name.

None.


## Committed DLL with a BHoM assembly's name

A committed binary shares its name with an assembly a fleet repository builds.

None.


## Undeclared, build-order risk

Edge X to Y with Y outside the closure of X's dependencies.txt.

| assemblies | configs | from | status | to | via |
|---|---|---|---|---|---|
| File_Engine | Release | BHoM/OpenAI_Toolkit | build_order_risk | BHoM/File_Toolkit | ProgramData HintPath |


## Undeclared, declaration only

Y is in the closure of X's dependencies.txt but not listed directly.

None.


## Declared but not reached

Listed in dependencies.txt, but not reached through any reference edge.

| declares | repo |
|---|---|
| BHoM/BHoM | BHoM/BHoM_Datasets |
| BHoM/BHoM_Engine | BHoM/BHoM_Datasets |
| BHoM/CSharp_Toolkit | BHoM/BHoM_UI |
| BHoM/CSharp_Toolkit | BHoM/Excel_UI |
| BHoM/CSharp_Toolkit | BHoM/Grasshopper_UI |


## Unresolved

A reference into ProgramData\BHoM\Assemblies that no fleet project and no committed DLL produces.

| config | project | reference | repo |
|---|---|---|---|
| Release | Grasshopper_UI/Grasshopper_UI.csproj | BHoM_Windows_UI | BHoM/Grasshopper_UI |
| Release | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | BHoM/Revit_Toolkit |
| Release2023 | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | BHoM/Revit_Toolkit |
| Release2024 | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | BHoM/Revit_Toolkit |
| Release2025 | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | BHoM/Revit_Toolkit |
| Release2026 | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | BHoM/Revit_Toolkit |
| Release2027 | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | BHoM/Revit_Toolkit |


## Resolved only outside a main solution

Produced only by a project the installer does not build.

None.


## Resolved only by a committed DLL

No project produces it; a committed binary of that name exists.

None.


## Own assembly through ProgramData

A project references its own repository's output through ProgramData rather than a ProjectReference.

None.


## HintPath file missing

A HintPath outside ProgramData and outside any restore location whose file is not in the clone.

None.


## HintPaths filled by restore

Into the NuGet package root or a packages.config packages folder: absent before restore, checked by the build.

| config | hint_path | kind | project | reference | repo |
|---|---|---|---|---|---|
| Release | C:\__nuget_package_root__\interop.ramdataaccesslib_v15_x64\1.0.0\lib\Interop.RAMDATAACCESSLib.dll | nuget_package_root | RAM_Adapter/RAM_Adapter.csproj | Interop.RAMDATAACCESSLib | BHoM/RAM_Toolkit |
| Release | C:\__nuget_package_root__\interop.ramdataaccesslib_v15_x64\1.0.0\lib\Interop.RAMDATAACCESSLib.dll | nuget_package_root | RAM_Engine/RAM_Engine.csproj | Interop.RAMDATAACCESSLib | BHoM/RAM_Toolkit |
| Release | ..\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.DynamPro.dll | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | Dlubal.DynamPro | BHoM/RFEM5_Toolkit |
| Release | ..\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Dlubal.RFEM3.dll | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | Dlubal.RFEM3 | BHoM/RFEM5_Toolkit |
| Release | ..\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.RFEM5.dll | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | Dlubal.RFEM5 | BHoM/RFEM5_Toolkit |
| Release | ..\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.SteelSurfaces.dll | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | Dlubal.SteelSurfaces | BHoM/RFEM5_Toolkit |
| Release | ..\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.TimberPro.dll | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | Dlubal.TimberPro | BHoM/RFEM5_Toolkit |
| Release | ..\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Interop.RFEM3.dll | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | Interop.RFEM3 | BHoM/RFEM5_Toolkit |
| Release | ..\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.DynamPro.dll | packages_folder | RFEM_Engine/RFEM5_Engine.csproj | Dlubal.DynamPro | BHoM/RFEM5_Toolkit |
| Release | ..\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Dlubal.RFEM3.dll | packages_folder | RFEM_Engine/RFEM5_Engine.csproj | Dlubal.RFEM3 | BHoM/RFEM5_Toolkit |
| Release | ..\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.RFEM5.dll | packages_folder | RFEM_Engine/RFEM5_Engine.csproj | Dlubal.RFEM5 | BHoM/RFEM5_Toolkit |
| Release | ..\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.SteelSurfaces.dll | packages_folder | RFEM_Engine/RFEM5_Engine.csproj | Dlubal.SteelSurfaces | BHoM/RFEM5_Toolkit |
| Release | ..\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.TimberPro.dll | packages_folder | RFEM_Engine/RFEM5_Engine.csproj | Dlubal.TimberPro | BHoM/RFEM5_Toolkit |
| Release | ..\packages\BHoM.Interop.Robot2018.1.0.0\lib\net45\Interop.RobotOM.dll | packages_folder | Robot_Adapter/Robot_Adapter.csproj | Interop.RobotOM | BHoM/Robot_Toolkit |


## ProjectReference file missing

A ProjectReference whose file is not in the clone.

None.


## Cycles

Strongly connected repositories on the reference graph.

None.


## One-version: packages

A PackageReference at more than one version across the fleet.

| package | versions |
|---|---|
| CoordinateSharp | 2.3.1.1: BHoM/OpenStreetMap_Toolkit; 2.5.1.1: BHoM/OpenStreetMap_Toolkit |
| Dlubal.RFEMWebServiceLibrary | 6.12.11: BHoM/RFEM6_Toolkit; 6.8.2: BHoM/RFEM6_Toolkit |
| Microsoft.Windows.Compatibility | 5.0.2: BHoM/BHoM_Engine; 6.0.9: BHoM/SAP_Toolkit |


## One-version: committed DLLs

A committed DLL name with different content in different repositories.

| copies | dll |
|---|---|
| {'blob': '26c059fcc1eaba30d025ce0e55e1d24b522f4bbd', 'path': 'libs/CSiAPIv1.dll', 'repo': 'BHoM/ETABS_Toolkit'}, {'blob': '70657150c68370a16200b4d21a3febcc143bfba0', 'path': 'libs/v26/CSiAPIv1.dll', 'repo': 'BHoM/SAP2000_Toolkit'} | CSiAPIv1.dll |


## Old-style projects

Not SDK-style; need MSBuild rather than dotnet build.

| in_main_solution | project | repo |
|---|---|---|
| False | .ci/code/UI_Test/UI_Test.csproj | BHoM/BHoM_UI |
| False | GHManipulator_Alligator/GHManipulator_Alligator.csproj | BHoM/Grasshopper_UI |
| True | RFEM_Adapter/RFEM5_Adapter.csproj | BHoM/RFEM5_Toolkit |
| True | RFEM_Engine/RFEM5_Engine.csproj | BHoM/RFEM5_Toolkit |
| True | RFEM_oM/RFEM5_oM.csproj | BHoM/RFEM5_Toolkit |


## Edges

| from | to | status | via | assemblies |
|---|---|---|---|---|
| BHoM/AGS_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | Analytical_oM, BHoM, Geometry_oM, Ground_oM, Quantities_oM |
| BHoM/AGS_Toolkit | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_Engine, Adapter_oM, BHoM_Adapter |
| BHoM/AGS_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Data_Engine, Geometry_Engine, Ground_Engine |
| BHoM/AGS_Toolkit | BHoM/Localisation_Toolkit | declared | ProgramData HintPath | Units_Engine |
| BHoM/BHoM_Adapter | BHoM/BHoM | declared | ProgramData HintPath | Analytical_oM, BHoM, Data_oM, Diffing_oM, Dimensional_oM, Geometry_oM, Spatial_oM, Structure_oM |
| BHoM/BHoM_Adapter | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Data_Engine, Diffing_Engine, Geometry_Engine, Reflection_Engine, Structure_Engine |
| BHoM/BHoM_Engine | BHoM/BHoM | declared | ProgramData HintPath | Acoustic_oM, Analytical_oM, Architecture_oM, BHoM, Classification_oM, Data_oM, Diffing_oM, Dimensional_oM, Environment_oM, Facade_oM, Geometry_oM, Graphics_oM, Ground_oM, Humans_oM, Inspection_oM, Lighting_oM, MEP_oM, Matter_oM, Physical_oM, Planning_oM, Programming_oM, Quantities_oM, Search_oM, Security_oM, Spatial_oM, Structure_oM, Verification_oM, Versioning_oM |
| BHoM/BHoM_UI | BHoM/BHoM | declared | ProgramData HintPath | BHoM, Data_oM, Geometry_oM, Programming_oM, Quantities_oM, Test_oM, Versioning_oM |
| BHoM/BHoM_UI | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_oM, BHoM_Adapter |
| BHoM/BHoM_UI | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Data_Engine, Geometry_Engine, Library_Engine, Reflection_Engine, Serialiser_Engine, Settings_Engine, Versioning_Engine |
| BHoM/CSharp_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | BHoM, Programming_oM |
| BHoM/CSharp_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Library_Engine, Programming_Engine, Reflection_Engine |
| BHoM/CarbonQueryDatabase_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | BHoM, Data_oM, LifeCycleAssessment_oM, Physical_oM |
| BHoM/CarbonQueryDatabase_Toolkit | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_oM, BHoM_Adapter |
| BHoM/CarbonQueryDatabase_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Reflection_Engine, Serialiser_Engine |
| BHoM/CarbonQueryDatabase_Toolkit | BHoM/HTTP_Toolkit | declared | ProgramData HintPath | HTTP_Engine, HTTP_oM |
| BHoM/CarbonQueryDatabase_Toolkit | BHoM/Localisation_Toolkit | declared | ProgramData HintPath | Units_Engine |
| BHoM/Clipper_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | BHoM, Dimensional_oM, Geometry_oM |
| BHoM/Clipper_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Geometry_Engine |
| BHoM/ETABS_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | Analytical_oM, Architecture_oM, BHoM, Data_oM, Dimensional_oM, Geometry_oM, Physical_oM, Quantities_oM, Spatial_oM, Structure_oM |
| BHoM/ETABS_Toolkit | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_Engine, Adapter_oM, BHoM_Adapter, Structure_AdapterModules |
| BHoM/ETABS_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Geometry_Engine, Serialiser_Engine, Spatial_Engine, Structure_Engine |
| BHoM/ETABS_Toolkit | BHoM/Localisation_Toolkit | declared | ProgramData HintPath | Units_Engine |
| BHoM/EmbodiedSuffering_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | BHoM, Physical_oM |
| BHoM/EmbodiedSuffering_Toolkit | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_Engine, Adapter_oM, BHoM_Adapter |
| BHoM/EmbodiedSuffering_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Library_Engine, Reflection_Engine |
| BHoM/Excel_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | BHoM, Data_oM |
| BHoM/Excel_Toolkit | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_Engine, Adapter_oM, BHoM_Adapter |
| BHoM/Excel_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Data_Engine, Reflection_Engine |
| BHoM/Excel_UI | BHoM/BHoM | declared | ProgramData HintPath | BHoM, Data_oM, Versioning_oM |
| BHoM/Excel_UI | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_Engine, Adapter_oM, BHoM_Adapter |
| BHoM/Excel_UI | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Reflection_Engine, Serialiser_Engine |
| BHoM/Excel_UI | BHoM/BHoM_UI | declared | ProgramData HintPath | BHoM_UI, UI_Engine, UI_oM |
| BHoM/File_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | BHoM, Data_oM, Diffing_oM |
| BHoM/File_Toolkit | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_Engine, Adapter_oM, BHoM_Adapter |
| BHoM/File_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Diffing_Engine, Reflection_Engine, Serialiser_Engine |
| BHoM/GSA_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | Analytical_oM, BHoM, Data_oM, Dimensional_oM, Geometry_oM, Physical_oM, Quantities_oM, Spatial_oM, Structure_oM |
| BHoM/GSA_Toolkit | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_Engine, Adapter_oM, BHoM_Adapter, Structure_AdapterModules |
| BHoM/GSA_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Geometry_Engine, Library_Engine, Serialiser_Engine, Spatial_Engine, Structure_Engine |
| BHoM/Grasshopper_UI | BHoM/BHoM | declared | ProgramData HintPath | BHoM, Data_oM, Dimensional_oM, Geometry_oM, Graphics_oM, Planning_oM, Programming_oM |
| BHoM/Grasshopper_UI | BHoM/BHoM_Adapter | declared | ProgramData HintPath | BHoM_Adapter |
| BHoM/Grasshopper_UI | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Data_Engine, Geometry_Engine, Library_Engine, Programming_Engine, Reflection_Engine, Serialiser_Engine |
| BHoM/Grasshopper_UI | BHoM/BHoM_UI | declared | ProgramData HintPath | BHoM_UI, UI_Engine, UI_oM |
| BHoM/Grasshopper_UI | BHoM/Rhinoceros_Toolkit | declared | ProgramData HintPath | Rhinoceros_Engine |
| BHoM/HTTP_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | BHoM, Data_oM |
| BHoM/HTTP_Toolkit | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_Engine, Adapter_oM, BHoM_Adapter |
| BHoM/HTTP_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Reflection_Engine, Serialiser_Engine |
| BHoM/IES_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | Analytical_oM, BHoM, Data_oM, Dimensional_oM, Environment_oM, Geometry_oM |
| BHoM/IES_Toolkit | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_Engine, Adapter_oM, BHoM_Adapter |
| BHoM/IES_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Environment_Engine, Geometry_Engine |
| BHoM/Karamba3D_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | Analytical_oM, BHoM, Data_oM, Dimensional_oM, Geometry_oM, Physical_oM, Spatial_oM, Structure_oM |
| BHoM/Karamba3D_Toolkit | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_Engine, Adapter_oM, BHoM_Adapter |
| BHoM/Karamba3D_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Library_Engine, Reflection_Engine, Spatial_Engine, Structure_Engine |
| BHoM/LadybugTools_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | Analytical_oM, BHoM, Data_oM, Dimensional_oM, Environment_oM, Geometry_oM, Physical_oM, Quantities_oM |
| BHoM/LadybugTools_Toolkit | BHoM/BHoM_Adapter | declared | ProgramData HintPath | Adapter_Engine, Adapter_oM, BHoM_Adapter |
| BHoM/LadybugTools_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Environment_Engine, Geometry_Engine, Serialiser_Engine |
| BHoM/LadybugTools_Toolkit | BHoM/Python_Toolkit | declared | ProgramData HintPath | Python_Engine, Python_oM |
| BHoM/LifeCycleAssessment_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | Analytical_oM, BHoM, Dimensional_oM, Environment_oM, Geometry_oM, LifeCycleAssessment_oM, MEP_oM, Physical_oM, Quantities_oM, Spatial_oM, Structure_oM |
| BHoM/LifeCycleAssessment_Toolkit | BHoM/BHoM_Engine | declared | ProgramData HintPath | BHoM_Engine, Geometry_Engine, Matter_Engine, Physical_Engine, Spatial_Engine |
| BHoM/Localisation_Toolkit | BHoM/BHoM | declared | ProgramData HintPath | BHoM, Quantities_oM |

79 more rows in the JSON beside this file.

# Fleet build

Run: https://github.com/BuroHappoldEngineeringSandbox/pilot-shadow/actions/runs/46960453147. 2026-12-02T20:12:10+00:00 to 2026-12-02T20:24:56+00:00. Runner win25-vs2026 20261129.326.1, MSBuild 18.12.3.55912, NuGet Version: 8.0.0.137. Each repo in map order at the head the map evaluated; per configuration `nuget restore` then MSBuild on the main solution, as the installer does.

Results: 45 pass. Restore and build time 9.7 min.

## Per-repo results

| # | configs | failed upstream | first error | minutes | repo | result |
|---|---|---|---|---|---|---|
| 1 | Release:ok |  |  | 0.9 | BHoM | pass |
| 2 | Release:ok |  |  | 0.1 | BHoM_Datasets | pass |
| 3 | Release:ok |  |  | 1.2 | BHoM_Engine | pass |
| 4 | Release:ok |  |  | 0.1 | BHoM_Adapter | pass |
| 5 | Release:ok |  |  | 0.1 | BHoM_UI | pass |
| 6 | Release:ok |  |  | 0.1 | Clipper_Toolkit | pass |
| 7 | Release:ok |  |  | 0.1 | CSharp_Toolkit | pass |
| 8 | Release:ok |  |  | 0.1 | EmbodiedSuffering_Toolkit | pass |
| 9 | Release:ok |  |  | 0.1 | Excel_Toolkit | pass |
| 10 | Release:ok |  |  | 0.1 | Excel_UI | pass |
| 11 | Release:ok |  |  | 0.1 | File_Toolkit | pass |
| 12 | Release:ok, Release87:ok, Release101:ok, Release102:ok |  |  | 0.3 | GSA_Toolkit | pass |
| 13 | Release:ok |  |  | 0.1 | HTTP_Toolkit | pass |
| 14 | Release:ok |  |  | 0.1 | IES_Toolkit | pass |
| 15 | Release:ok |  |  | 0.2 | Karamba3D_Toolkit | pass |
| 16 | Release:ok |  |  | 0.1 | LifeCycleAssessment_Toolkit | pass |
| 17 | Release:ok |  |  | 0.1 | Localisation_Toolkit | pass |
| 18 | Release:ok |  |  | 0.1 | AGS_Toolkit | pass |
| 19 | Release:ok |  |  | 0.1 | CarbonQueryDatabase_Toolkit | pass |
| 20 | Release:ok, Release16:ok, Release17:ok |  |  | 0.2 | ETABS_Toolkit | pass |
| 21 | Release:ok |  |  | 0.1 | iAuditor_Toolkit | pass |
| 22 | Release:ok, Release220:ok, Release230:ok, Release240:ok |  |  | 0.3 | Lusas_Toolkit | pass |
| 23 | Release:ok |  |  | 0.1 | MidasCivil_Toolkit | pass |
| 24 | Release:ok |  |  | 0.2 | Mongo_Toolkit | pass |
| 25 | Release:ok |  |  | 0.1 | OpenAI_Toolkit | pass |
| 26 | Release:ok |  |  | 0.1 | OpenStreetMap_Toolkit | pass |
| 27 | Release:ok |  |  | 0.1 | PowerPoint_Toolkit | pass |
| 28 | Release:ok |  |  | 0.1 | Psychrometrics_Toolkit | pass |
| 29 | Release:ok |  |  | 0.2 | Python_Toolkit | pass |
| 30 | Release:ok |  |  | 0.1 | LadybugTools_Toolkit | pass |
| 31 | Release:ok |  |  | 0.1 | RAM_Toolkit | pass |
| 32 | Release:ok |  |  | 0.7 | RFEM5_Toolkit | pass |
| 33 | Release:ok, Release_V682:ok, Release_V12:ok |  |  | 0.4 | RFEM6_Toolkit | pass |
| 34 | Release:ok |  |  | 0.1 | Rhinoceros_Toolkit | pass |
| 35 | Release:ok |  |  | 0.1 | Grasshopper_UI | pass |
| 36 | Release:ok |  |  | 0.1 | Robot_Toolkit | pass |
| 37 | Release:ok |  |  | 0.1 | SAP2000_Toolkit | pass |
| 38 | Release:ok |  |  | 0.1 | Socket_Toolkit | pass |
| 39 | Release:ok, Release2023:ok, Release2024:ok, Release2025:ok, Release2026:ok, Release2027:ok |  |  | 1.3 | Revit_Toolkit | pass |
| 40 | Release:ok |  |  | 0.4 | SQLite_Toolkit | pass |
| 41 | Release:ok |  |  | 0.1 | TriangleNet_Toolkit | pass |
| 42 | Release:ok |  |  | 0.1 | STL_Toolkit | pass |
| 43 | Release:ok |  |  | 0.1 | Versioning_Toolkit | pass |
| 44 | Release:ok |  |  | 0.1 | XML_Toolkit | pass |
| 45 | Release:ok |  |  | 0.2 | SAP_Toolkit | pass |

## Proposed exclusions

Rule (plan section 2.2): a repo that fails at a clean develop head while every repo it depends on passes cannot build on a hosted runner, and is listed and excluded rather than counted as a failure. Failures with a failed upstream repo are not proposed: the upstream failure comes first.

None.

## Unresolved references on the runner

| answer | config | project | reference | repo |
|---|---|---|---|---|
| build passes without it, MSB3245 warning: unused or stale | Release | Grasshopper_UI/Grasshopper_UI.csproj | BHoM_Windows_UI | Grasshopper_UI |
| build passes without it, MSB3245 warning: unused or stale | Release | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | Revit_Toolkit |
| build passes without it, MSB3245 warning: unused or stale | Release2023 | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | Revit_Toolkit |
| build passes without it, MSB3245 warning: unused or stale | Release2024 | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | Revit_Toolkit |
| build passes without it, MSB3245 warning: unused or stale | Release2025 | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | Revit_Toolkit |
| build passes without it, MSB3245 warning: unused or stale | Release2026 | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | Revit_Toolkit |
| build passes without it, MSB3245 warning: unused or stale | Release2027 | Revit_Core_Engine/Revit_Core_Engine.csproj | Dimensional_Engine | Revit_Toolkit |

## One-version findings after the full build

Final copies are what `C:\ProgramData\BHoM` holds after the last repo. Consumers are the files each project compiled against, resolved before its build.

### coordinatesharp

Final copies:

| matches | programdata path | sha256 | written by (in order) |
|---|---|---|---|
| C:\Users\runneradmin\.nuget\packages\coordinatesharp\2.5.1.1\lib\netstandard2.0\CoordinateSharp.dll | Assemblies/CoordinateSharp.dll | bf0ed4952831 | OpenStreetMap_Toolkit Release |

Compiled against:

| compiled against | config | kind | project | repo | sha256 |
|---|---|---|---|---|---|
| C:\Users\runneradmin\.nuget\packages\coordinatesharp\2.5.1.1\lib\netstandard2.0\CoordinateSharp.dll | Release | nuget_cache | OpenStreetMap_Engine/OpenStreetMap_Engine.csproj | OpenStreetMap_Toolkit | bf0ed4952831 |
| C:\Users\runneradmin\.nuget\packages\coordinatesharp\2.3.1.1\lib\netstandard2.0\CoordinateSharp.dll | Release | nuget_cache | OpenStreetMap_oM/OpenStreetMap_oM.csproj | OpenStreetMap_Toolkit | 2eb1652d95d7 |

### csiapiv1

Final copies:

| matches | programdata path | sha256 | written by (in order) |
|---|---|---|---|
| ETABS_Toolkit\libs\CSiAPIv1.dll; committed ETABS_Toolkit/libs/CSiAPIv1.dll | Assemblies/CSiAPIv1.dll | a4e74cbdb51f | ETABS_Toolkit Release |

Compiled against:

| compiled against | config | kind | project | repo | sha256 |
|---|---|---|---|---|---|
| ETABS_Toolkit\libs\CSiAPIv1.dll | Release | other | Etabs_Adapter/ETABS_Adapter.csproj | ETABS_Toolkit | a4e74cbdb51f |
| ETABS_Toolkit\libs\CSiAPIv1.dll | Release16 | other | Etabs_Adapter/ETABS_Adapter.csproj | ETABS_Toolkit | a4e74cbdb51f |
| ETABS_Toolkit\libs\CSiAPIv1.dll | Release17 | other | Etabs_Adapter/ETABS_Adapter.csproj | ETABS_Toolkit | a4e74cbdb51f |
| SAP2000_Toolkit\libs\v26\CSiAPIv1.dll | Release | other | SAP2000_Adapter/SAP2000_Adapter.csproj | SAP2000_Toolkit | bc7d11461360 |

### dlubal.dynampro

Final copies:

None.

Compiled against:

| compiled against | config | kind | project | repo | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.DynamPro.dll | Release | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit | ab8ca120aaec |
| RFEM5_Toolkit\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.DynamPro.dll | Release | packages_folder | RFEM_Engine/RFEM5_Engine.csproj | RFEM5_Toolkit | 2fa0a4c99d9d |

### dlubal.rfem3

Final copies:

None.

Compiled against:

| compiled against | config | kind | project | repo | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Dlubal.RFEM3.dll | Release | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit | f41dc4db31a6 |
| RFEM5_Toolkit\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Dlubal.RFEM3.dll | Release | packages_folder | RFEM_Engine/RFEM5_Engine.csproj | RFEM5_Toolkit | f41dc4db31a6 |

### dlubal.rfem5

Final copies:

None.

Compiled against:

| compiled against | config | kind | project | repo | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.RFEM5.dll | Release | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit | 82c164656c4d |
| RFEM5_Toolkit\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.RFEM5.dll | Release | packages_folder | RFEM_Engine/RFEM5_Engine.csproj | RFEM5_Toolkit | f67c06edbcc9 |

### dlubal.rfemwebservicelibrary

Final copies:

None.

Compiled against:

None.

### dlubal.steelsurfaces

Final copies:

None.

Compiled against:

| compiled against | config | kind | project | repo | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.SteelSurfaces.dll | Release | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit | b8127d50abe1 |
| RFEM5_Toolkit\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.SteelSurfaces.dll | Release | packages_folder | RFEM_Engine/RFEM5_Engine.csproj | RFEM5_Toolkit | 7d44b036bb08 |

### dlubal.timberpro

Final copies:

None.

Compiled against:

| compiled against | config | kind | project | repo | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.TimberPro.dll | Release | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit | ec0a91d86d88 |
| RFEM5_Toolkit\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.TimberPro.dll | Release | packages_folder | RFEM_Engine/RFEM5_Engine.csproj | RFEM5_Toolkit | 30f6aee6009d |

### interop.ramdataaccesslib

Final copies:

None.

Compiled against:

| compiled against | config | kind | project | repo | sha256 |
|---|---|---|---|---|---|
| C:\Users\runneradmin\.nuget\packages\interop.ramdataaccesslib_v15_x64\1.0.0\lib\Interop.RAMDATAACCESSLib.dll | Release | nuget_cache | RAM_Adapter/RAM_Adapter.csproj | RAM_Toolkit | a032998db8f7 |
| C:\Users\runneradmin\.nuget\packages\interop.ramdataaccesslib_v15_x64\1.0.0\lib\Interop.RAMDATAACCESSLib.dll | Release | nuget_cache | RAM_Engine/RAM_Engine.csproj | RAM_Toolkit | a032998db8f7 |

### interop.rfem3

Final copies:

None.

Compiled against:

| compiled against | config | kind | project | repo | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Interop.RFEM3.dll | Release | packages_folder | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit | 7a02bdfd3c95 |

### interop.robotom

Final copies:

None.

Compiled against:

| compiled against | config | kind | project | repo | sha256 |
|---|---|---|---|---|---|
| C:\Users\runneradmin\.nuget\packages\bhom.interop.robot2018\1.0.0\lib\net45\Interop.RobotOM.dll | Release | nuget_cache | Robot_Adapter/Robot_Adapter.csproj | Robot_Toolkit | 1cc25aa4fbce |
| C:\Users\runneradmin\.nuget\packages\bhom.interop.robot2018\1.0.0\lib\net45\Interop.RobotOM.dll | Release | nuget_cache | Robot_Engine/Robot_Engine.csproj | Robot_Toolkit | 1cc25aa4fbce |

### microsoft.windows.compatibility

Final copies:

None.

Compiled against:

None.

### rfemwebservicelibrary

Final copies:

| matches | programdata path | sha256 | written by (in order) |
|---|---|---|---|
| C:\Users\runneradmin\.nuget\packages\dlubal.rfemwebservicelibrary\6.12.11\lib\net48\RFEMWebServiceLibrary.dll | Assemblies/RFEM6_Client/RFEM6_V12_11/RFEMWebServiceLibrary.dll | 80030c38f6cf | RFEM6_Toolkit Release |
| C:\Users\runneradmin\.nuget\packages\dlubal.rfemwebservicelibrary\6.8.2\lib\net48\RFEMWebServiceLibrary.dll | Assemblies/RFEM6_Client/RFEM6_V8_2/RFEMWebServiceLibrary.dll | 9ad1136580a2 | RFEM6_Toolkit Release_V682 |

Compiled against:

| compiled against | config | kind | project | repo | sha256 |
|---|---|---|---|---|---|
| C:\Users\runneradmin\.nuget\packages\dlubal.rfemwebservicelibrary\6.12.11\lib\net48\RFEMWebServiceLibrary.dll | Release | nuget_cache | RFEM6_Adapter/RFEM6_Adapter.csproj | RFEM6_Toolkit | 80030c38f6cf |
| C:\Users\runneradmin\.nuget\packages\dlubal.rfemwebservicelibrary\6.12.11\lib\net48\RFEMWebServiceLibrary.dll | Release_V12 | nuget_cache | RFEM6_Adapter/RFEM6_Adapter.csproj | RFEM6_Toolkit | 80030c38f6cf |
| C:\Users\runneradmin\.nuget\packages\dlubal.rfemwebservicelibrary\6.8.2\lib\net48\RFEMWebServiceLibrary.dll | Release_V682 | nuget_cache | RFEM6_Adapter/RFEM6_Adapter.csproj | RFEM6_Toolkit | 9ad1136580a2 |

### Package versions restored

A meta-package such as Microsoft.Windows.Compatibility brings its DLLs through dependency packages, so it is not traced by name above; any collision it causes in ProgramData appears in the next section.

| config | package | project | repo | restored version |
|---|---|---|---|---|
| Release | CoordinateSharp | OpenStreetMap_Engine/OpenStreetMap_Engine.csproj | OpenStreetMap_Toolkit | 2.5.1.1 |
| Release | CoordinateSharp | OpenStreetMap_oM/OpenStreetMap_oM.csproj | OpenStreetMap_Toolkit | 2.3.1.1 |
| Release | Dlubal.RFEMWebServiceLibrary | RFEM6_Adapter/RFEM6_Adapter.csproj | RFEM6_Toolkit | 6.12.11 |
| Release_V12 | Dlubal.RFEMWebServiceLibrary | RFEM6_Adapter/RFEM6_Adapter.csproj | RFEM6_Toolkit | 6.12.11 |
| Release_V682 | Dlubal.RFEMWebServiceLibrary | RFEM6_Adapter/RFEM6_Adapter.csproj | RFEM6_Toolkit | 6.8.2 |
| Release | Microsoft.Windows.Compatibility | Acoustic_Engine/Acoustic_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Analytical_Engine/Analytical_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Architecture_Engine/Architecture_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | BHoM_Engine/BHoM_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Classification_Engine/Classification_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Data_Engine/Data_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Diffing_Engine/Diffing_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Environment_Engine/Environment_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Facade_Engine/Facade_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Geometry_Engine/Geometry_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Graphics_Engine/Graphics_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Ground_Engine/Ground_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Humans_Engine/Humans_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Library_Engine/Library_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Lighting_Engine/Lighting_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | MEP_Engine/MEP_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Matter_Engine/Matter_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Physical_Engine/Physical_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Programming_Engine/Programming_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Reflection_Engine/Reflection_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Results_Engine/Results_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Search_Engine/Search_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Security_Engine/Security_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Serialiser_Engine/Serialiser_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Settings_Engine/Settings_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Spatial_Engine/Spatial_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Structure_Engine/Structure_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Verification_Engine/Verification_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Versioning_Engine/Versioning_Engine.csproj | BHoM_Engine | 5.0.2 |
| Release | Microsoft.Windows.Compatibility | Argyle_Adapter/Argyle_Adapter.csproj | SAP_Toolkit | 6.0.9 |
| Release | Microsoft.Windows.Compatibility | SAP_Adapter/SAP_Adapter.csproj | SAP_Toolkit | 6.0.9 |

## ProgramData files overwritten during the build

Written with different content by more than one build; the installer ships the last. Not predictable from the map: most are third-party copies that come from transitive packages.

| final | kind | programdata path | writes, in order |
|---|---|---|---|
| d0127504408f | configurations of one repo | Assemblies/GSA87_Adapter.dll | GSA_Toolkit Release 6763b335f09f; GSA_Toolkit Release87 d0127504408f |
| e176e5461359 | configurations of one repo | Assemblies/RFEM6_Engine.dll | RFEM6_Toolkit Release 4215dc75596f; RFEM6_Toolkit Release_V682 6d4849ac93fa; RFEM6_Toolkit Release_V12 e176e5461359 |
| 32675a67efe1 | configurations of one repo | Assemblies/RFEM6_oM.dll | RFEM6_Toolkit Release 4f8beecc038e; RFEM6_Toolkit Release_V682 31e7895b8679; RFEM6_Toolkit Release_V12 32675a67efe1 |
| 7a60bbc18191 | configurations of one repo | Assemblies/Revit_Core_Adapter_2023.dll | Revit_Toolkit Release 0f708b48789f; Revit_Toolkit Release2023 7a60bbc18191 |
| 67b2481f1a67 | configurations of one repo | Assemblies/Revit_Core_Engine_2023.dll | Revit_Toolkit Release 6c04f70a5d0b; Revit_Toolkit Release2023 67b2481f1a67 |
| c65fff603b28 | different repos | Assemblies/System.Buffers.dll | CSharp_Toolkit Release 9444b5a41a81; Mongo_Toolkit Release c65fff603b28 |
| d2e3949fcf3a | different repos | Assemblies/System.Memory.dll | CSharp_Toolkit Release 41b5e1a4c59a; Mongo_Toolkit Release d2e3949fcf3a |
| 52fb179fb0ec | different repos | Assemblies/System.Runtime.CompilerServices.Unsafe.dll | BHoM_Engine Release fd67abc4c4af; Mongo_Toolkit Release 52fb179fb0ec |
| 51ce387387a8 | different repos | Assemblies/System.Text.Encoding.CodePages.dll | CSharp_Toolkit Release 809a9712030d; Mongo_Toolkit Release 51ce387387a8 |
| 09901f63ebc4 | different repos | Assemblies/System.Threading.Tasks.Extensions.dll | CSharp_Toolkit Release 1f54718bbab6; Mongo_Toolkit Release 09901f63ebc4 |

## Declared but not reached: effect on build order

| BHoM_Datasets result | declares | effect on map order | positions | repo |
|---|---|---|---|---|
| pass | BHoM | none, already built first | 2 and 1 | BHoM_Datasets |
| pass | BHoM_Engine | BHoM_Datasets is built before BHoM_Engine | 2 and 3 | BHoM_Datasets |
|  | CSharp_Toolkit | BHoM_UI is built before CSharp_Toolkit | 5 and 7 | BHoM_UI |
|  | CSharp_Toolkit | none, already built first | 10 and 7 | Excel_UI |
|  | CSharp_Toolkit | none, already built first | 35 and 7 | Grasshopper_UI |

Positions that change if the declarations are added as edges:

| map order | repo | with declarations |
|---|---|---|
| 2 | BHoM_Datasets | 4 |
| 3 | BHoM_Engine | 2 |
| 4 | BHoM_Adapter | 3 |
| 5 | BHoM_UI | 7 |
| 6 | Clipper_Toolkit | 5 |
| 7 | CSharp_Toolkit | 6 |

## Predicted against actual

Assemblies each repo's main solution should produce (map) against what its build wrote. "Predicted, not written" means no file of that name (.dll, .exe or .gha) was written anywhere under `ProgramData\BHoM`. "Written, not predicted" lists DLLs written to `Assemblies` that no project of that repo produces, mostly third-party copies. Repos that match exactly are not listed.

| predicted, not written | repo | result | written, not predicted |
|---|---|---|---|
| bhom_datasets | BHoM_Datasets | pass |  |
|  | BHoM_Engine | pass | accord, accord.machinelearning, accord.math, accord.math.core, deepcloner, fuzzysharp, kellermansoftware.compare-net-objects, microsoft.codeanalysis.csharp.scripting, microsoft.codeanalysis.scripting, mongodb.bson, mono.cecil, mono.cecil.mdb, mono.cecil.pdb, mono.cecil.rocks, mono.reflection, system.drawing.common, system.runtime.compilerservices.unsafe, system.valuetuple |
|  | Clipper_Toolkit | pass | clipper2lib |
|  | CSharp_Toolkit | pass | humanizer, icsharpcode.decompiler, microsoft.codeanalysis, microsoft.codeanalysis.csharp, microsoft.csharp, system.buffers, system.codedom, system.collections.immutable, system.memory, system.numerics.vectors, system.reflection.metadata, system.text.encoding.codepages, system.threading.tasks.extensions |
|  | Excel_Toolkit | pass | closedxml, closedxml.parser, documentformat.openxml, documentformat.openxml.framework, excelnumberformat, microsoft.bcl.hashcode, sixlabors.fonts, system.io.packaging |
|  | Excel_UI | pass | exceldna.intellisense |
|  | File_Toolkit | pass | system.io.filesystem.accesscontrol, system.management.automation, system.security.accesscontrol, system.security.principal.windows |
| ies_engine | IES_Toolkit | pass |  |
|  | Karamba3D_Toolkit | pass | piglet |
|  | Localisation_Toolkit | pass | unitsnet |
|  | ETABS_Toolkit | pass | csiapiv1, etabs2016, etabsv17 |
|  | Mongo_Toolkit | pass | awssdk.core, awssdk.securitytoken, dnsclient, microsoft.bcl.asyncinterfaces, microsoft.extensions.logging.abstractions, microsoft.win32.registry, mongodb.driver, mongodb.driver.core, mongodb.libmongocrypt, sharpcompress, snappier, system.buffers, system.memory, system.runtime.compilerservices.unsafe, system.text.encoding.codepages, system.threading.tasks.extensions, zstdsharp |
|  | OpenAI_Toolkit | pass | system.text.encodings.web, system.text.json |
|  | OpenStreetMap_Toolkit | pass | coordinatesharp |
|  | Psychrometrics_Toolkit | pass | psychrolib |
|  | RFEM6_Toolkit | pass | rfemwebservicelibrary |
|  | SAP2000_Toolkit | pass | sap2000v1 |
| sqlite_toolkit.tests | SQLite_Toolkit | pass | e_sqlite3, microsoft.data.sqlite, sqlitepclraw.batteries_v2, sqlitepclraw.core, sqlitepclraw.provider.e_sqlite3 |
|  | TriangleNet_Toolkit | pass | triangle |

# Build order: installer order against map order

a = map order, https://github.com/BuroHappoldEngineeringSandbox/pilot-shadow/actions/runs/46960453147; b = installer order, https://github.com/BuroHappoldEngineeringSandbox/pilot-shadow/actions/runs/46967093250. Final `C:\ProgramData\BHoM` compared file by file by hash. Files: a 852, b 852; identical 849, different 3, only in a 0, only in b 0.

Build order does not change what ProgramData holds. Every differing file was written last by the same build in both orders from otherwise identical inputs, so the difference is that build's own output varying between rebuilds, not order. The daily build keeps map order.

## By folder

| folder | only_in_a | only_in_b | different |
|---|---|---|---|
| Assemblies | 0 | 0 | 3 |

## Upgrades

None.

## Every differing file

| path | a | b | a written last by | b written last by |
|---|---|---|---|---|
| Assemblies/RFEM5_Adapter.dll | 52e30c8d165e | d90d36ee4b98 | RFEM5_Toolkit Release | RFEM5_Toolkit Release |
| Assemblies/RFEM5_Engine.dll | 44c6f6d1b865 | c7661ff7cc9c | RFEM5_Toolkit Release | RFEM5_Toolkit Release |
| Assemblies/RFEM5_oM.dll | abe35d4ac6a7 | 7699dc9123fb | RFEM5_Toolkit Release | RFEM5_Toolkit Release |

## Only in one run

None.

## Build result differences

None.
