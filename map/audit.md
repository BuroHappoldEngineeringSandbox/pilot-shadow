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

| # | repo | result | configs | minutes | first error | failed upstream |
|---|---|---|---|---|---|---|
| 1 | BHoM | pass | Release:ok | 0.9 |  |  |
| 2 | BHoM_Datasets | pass | Release:ok | 0.1 |  |  |
| 3 | BHoM_Engine | pass | Release:ok | 1.2 |  |  |
| 4 | BHoM_Adapter | pass | Release:ok | 0.1 |  |  |
| 5 | BHoM_UI | pass | Release:ok | 0.1 |  |  |
| 6 | Clipper_Toolkit | pass | Release:ok | 0.1 |  |  |
| 7 | CSharp_Toolkit | pass | Release:ok | 0.1 |  |  |
| 8 | EmbodiedSuffering_Toolkit | pass | Release:ok | 0.1 |  |  |
| 9 | Excel_Toolkit | pass | Release:ok | 0.1 |  |  |
| 10 | Excel_UI | pass | Release:ok | 0.1 |  |  |
| 11 | File_Toolkit | pass | Release:ok | 0.1 |  |  |
| 12 | GSA_Toolkit | pass | Release:ok, Release87:ok, Release101:ok, Release102:ok | 0.3 |  |  |
| 13 | HTTP_Toolkit | pass | Release:ok | 0.1 |  |  |
| 14 | IES_Toolkit | pass | Release:ok | 0.1 |  |  |
| 15 | Karamba3D_Toolkit | pass | Release:ok | 0.2 |  |  |
| 16 | LifeCycleAssessment_Toolkit | pass | Release:ok | 0.1 |  |  |
| 17 | Localisation_Toolkit | pass | Release:ok | 0.1 |  |  |
| 18 | AGS_Toolkit | pass | Release:ok | 0.1 |  |  |
| 19 | CarbonQueryDatabase_Toolkit | pass | Release:ok | 0.1 |  |  |
| 20 | ETABS_Toolkit | pass | Release:ok, Release16:ok, Release17:ok | 0.2 |  |  |
| 21 | iAuditor_Toolkit | pass | Release:ok | 0.1 |  |  |
| 22 | Lusas_Toolkit | pass | Release:ok, Release220:ok, Release230:ok, Release240:ok | 0.3 |  |  |
| 23 | MidasCivil_Toolkit | pass | Release:ok | 0.1 |  |  |
| 24 | Mongo_Toolkit | pass | Release:ok | 0.2 |  |  |
| 25 | OpenAI_Toolkit | pass | Release:ok | 0.1 |  |  |
| 26 | OpenStreetMap_Toolkit | pass | Release:ok | 0.1 |  |  |
| 27 | PowerPoint_Toolkit | pass | Release:ok | 0.1 |  |  |
| 28 | Psychrometrics_Toolkit | pass | Release:ok | 0.1 |  |  |
| 29 | Python_Toolkit | pass | Release:ok | 0.2 |  |  |
| 30 | LadybugTools_Toolkit | pass | Release:ok | 0.1 |  |  |
| 31 | RAM_Toolkit | pass | Release:ok | 0.1 |  |  |
| 32 | RFEM5_Toolkit | pass | Release:ok | 0.7 |  |  |
| 33 | RFEM6_Toolkit | pass | Release:ok, Release_V682:ok, Release_V12:ok | 0.4 |  |  |
| 34 | Rhinoceros_Toolkit | pass | Release:ok | 0.1 |  |  |
| 35 | Grasshopper_UI | pass | Release:ok | 0.1 |  |  |
| 36 | Robot_Toolkit | pass | Release:ok | 0.1 |  |  |
| 37 | SAP2000_Toolkit | pass | Release:ok | 0.1 |  |  |
| 38 | Socket_Toolkit | pass | Release:ok | 0.1 |  |  |
| 39 | Revit_Toolkit | pass | Release:ok, Release2023:ok, Release2024:ok, Release2025:ok, Release2026:ok, Release2027:ok | 1.3 |  |  |
| 40 | SQLite_Toolkit | pass | Release:ok | 0.4 |  |  |
| 41 | TriangleNet_Toolkit | pass | Release:ok | 0.1 |  |  |
| 42 | STL_Toolkit | pass | Release:ok | 0.1 |  |  |
| 43 | Versioning_Toolkit | pass | Release:ok | 0.1 |  |  |
| 44 | XML_Toolkit | pass | Release:ok | 0.1 |  |  |
| 45 | SAP_Toolkit | pass | Release:ok | 0.2 |  |  |

## Proposed exclusions

Rule (plan section 2.2): a repo that fails at a clean develop head while every repo it depends on passes cannot build on a hosted runner, and is listed and excluded rather than counted as a failure. Failures with a failed upstream repo are not proposed: the upstream failure comes first.

None.

## Unresolved references on the runner

| repo | project | config | reference | answer |
|---|---|---|---|---|
| Grasshopper_UI | Grasshopper_UI/Grasshopper_UI.csproj | Release | BHoM_Windows_UI | build passes without it, MSB3245 warning: unused or stale |
| Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release | Dimensional_Engine | build passes without it, MSB3245 warning: unused or stale |
| Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release2023 | Dimensional_Engine | build passes without it, MSB3245 warning: unused or stale |
| Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release2024 | Dimensional_Engine | build passes without it, MSB3245 warning: unused or stale |
| Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release2025 | Dimensional_Engine | build passes without it, MSB3245 warning: unused or stale |
| Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release2026 | Dimensional_Engine | build passes without it, MSB3245 warning: unused or stale |
| Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release2027 | Dimensional_Engine | build passes without it, MSB3245 warning: unused or stale |

## One-version findings after the full build

Final copies are what `C:\ProgramData\BHoM` holds after the last repo. Consumers are the files each project compiled against, resolved before its build.

### coordinatesharp

Final copies:

| programdata path | sha256 | written by (in order) | matches |
|---|---|---|---|
| Assemblies/CoordinateSharp.dll | bf0ed4952831 | OpenStreetMap_Toolkit Release | C:\Users\runneradmin\.nuget\packages\coordinatesharp\2.5.1.1\lib\netstandard2.0\CoordinateSharp.dll |

Compiled against:

| repo | config | project | compiled against | kind | sha256 |
|---|---|---|---|---|---|
| OpenStreetMap_Toolkit | Release | OpenStreetMap_Engine/OpenStreetMap_Engine.csproj | C:\Users\runneradmin\.nuget\packages\coordinatesharp\2.5.1.1\lib\netstandard2.0\CoordinateSharp.dll | nuget_cache | bf0ed4952831 |
| OpenStreetMap_Toolkit | Release | OpenStreetMap_oM/OpenStreetMap_oM.csproj | C:\Users\runneradmin\.nuget\packages\coordinatesharp\2.3.1.1\lib\netstandard2.0\CoordinateSharp.dll | nuget_cache | 2eb1652d95d7 |

### csiapiv1

Final copies:

| programdata path | sha256 | written by (in order) | matches |
|---|---|---|---|
| Assemblies/CSiAPIv1.dll | a4e74cbdb51f | ETABS_Toolkit Release | ETABS_Toolkit\libs\CSiAPIv1.dll; committed ETABS_Toolkit/libs/CSiAPIv1.dll |

Compiled against:

| repo | config | project | compiled against | kind | sha256 |
|---|---|---|---|---|---|
| ETABS_Toolkit | Release | Etabs_Adapter/ETABS_Adapter.csproj | ETABS_Toolkit\libs\CSiAPIv1.dll | other | a4e74cbdb51f |
| ETABS_Toolkit | Release16 | Etabs_Adapter/ETABS_Adapter.csproj | ETABS_Toolkit\libs\CSiAPIv1.dll | other | a4e74cbdb51f |
| ETABS_Toolkit | Release17 | Etabs_Adapter/ETABS_Adapter.csproj | ETABS_Toolkit\libs\CSiAPIv1.dll | other | a4e74cbdb51f |
| SAP2000_Toolkit | Release | SAP2000_Adapter/SAP2000_Adapter.csproj | SAP2000_Toolkit\libs\v26\CSiAPIv1.dll | other | bc7d11461360 |

### dlubal.dynampro

Final copies:

None.

Compiled against:

| repo | config | project | compiled against | kind | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit | Release | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.DynamPro.dll | packages_folder | ab8ca120aaec |
| RFEM5_Toolkit | Release | RFEM_Engine/RFEM5_Engine.csproj | RFEM5_Toolkit\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.DynamPro.dll | packages_folder | 2fa0a4c99d9d |

### dlubal.rfem3

Final copies:

None.

Compiled against:

| repo | config | project | compiled against | kind | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit | Release | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Dlubal.RFEM3.dll | packages_folder | f41dc4db31a6 |
| RFEM5_Toolkit | Release | RFEM_Engine/RFEM5_Engine.csproj | RFEM5_Toolkit\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Dlubal.RFEM3.dll | packages_folder | f41dc4db31a6 |

### dlubal.rfem5

Final copies:

None.

Compiled against:

| repo | config | project | compiled against | kind | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit | Release | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.RFEM5.dll | packages_folder | 82c164656c4d |
| RFEM5_Toolkit | Release | RFEM_Engine/RFEM5_Engine.csproj | RFEM5_Toolkit\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.RFEM5.dll | packages_folder | f67c06edbcc9 |

### dlubal.rfemwebservicelibrary

Final copies:

None.

Compiled against:

None.

### dlubal.steelsurfaces

Final copies:

None.

Compiled against:

| repo | config | project | compiled against | kind | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit | Release | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.SteelSurfaces.dll | packages_folder | b8127d50abe1 |
| RFEM5_Toolkit | Release | RFEM_Engine/RFEM5_Engine.csproj | RFEM5_Toolkit\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.SteelSurfaces.dll | packages_folder | 7d44b036bb08 |

### dlubal.timberpro

Final copies:

None.

Compiled against:

| repo | config | project | compiled against | kind | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit | Release | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.TimberPro.dll | packages_folder | ec0a91d86d88 |
| RFEM5_Toolkit | Release | RFEM_Engine/RFEM5_Engine.csproj | RFEM5_Toolkit\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.TimberPro.dll | packages_folder | 30f6aee6009d |

### interop.ramdataaccesslib

Final copies:

None.

Compiled against:

| repo | config | project | compiled against | kind | sha256 |
|---|---|---|---|---|---|
| RAM_Toolkit | Release | RAM_Adapter/RAM_Adapter.csproj | C:\Users\runneradmin\.nuget\packages\interop.ramdataaccesslib_v15_x64\1.0.0\lib\Interop.RAMDATAACCESSLib.dll | nuget_cache | a032998db8f7 |
| RAM_Toolkit | Release | RAM_Engine/RAM_Engine.csproj | C:\Users\runneradmin\.nuget\packages\interop.ramdataaccesslib_v15_x64\1.0.0\lib\Interop.RAMDATAACCESSLib.dll | nuget_cache | a032998db8f7 |

### interop.rfem3

Final copies:

None.

Compiled against:

| repo | config | project | compiled against | kind | sha256 |
|---|---|---|---|---|---|
| RFEM5_Toolkit | Release | RFEM_Adapter/RFEM5_Adapter.csproj | RFEM5_Toolkit\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Interop.RFEM3.dll | packages_folder | 7a02bdfd3c95 |

### interop.robotom

Final copies:

None.

Compiled against:

| repo | config | project | compiled against | kind | sha256 |
|---|---|---|---|---|---|
| Robot_Toolkit | Release | Robot_Adapter/Robot_Adapter.csproj | C:\Users\runneradmin\.nuget\packages\bhom.interop.robot2018\1.0.0\lib\net45\Interop.RobotOM.dll | nuget_cache | 1cc25aa4fbce |
| Robot_Toolkit | Release | Robot_Engine/Robot_Engine.csproj | C:\Users\runneradmin\.nuget\packages\bhom.interop.robot2018\1.0.0\lib\net45\Interop.RobotOM.dll | nuget_cache | 1cc25aa4fbce |

### microsoft.windows.compatibility

Final copies:

None.

Compiled against:

None.

### rfemwebservicelibrary

Final copies:

| programdata path | sha256 | written by (in order) | matches |
|---|---|---|---|
| Assemblies/RFEM6_Client/RFEM6_V12_11/RFEMWebServiceLibrary.dll | 80030c38f6cf | RFEM6_Toolkit Release | C:\Users\runneradmin\.nuget\packages\dlubal.rfemwebservicelibrary\6.12.11\lib\net48\RFEMWebServiceLibrary.dll |
| Assemblies/RFEM6_Client/RFEM6_V8_2/RFEMWebServiceLibrary.dll | 9ad1136580a2 | RFEM6_Toolkit Release_V682 | C:\Users\runneradmin\.nuget\packages\dlubal.rfemwebservicelibrary\6.8.2\lib\net48\RFEMWebServiceLibrary.dll |

Compiled against:

| repo | config | project | compiled against | kind | sha256 |
|---|---|---|---|---|---|
| RFEM6_Toolkit | Release | RFEM6_Adapter/RFEM6_Adapter.csproj | C:\Users\runneradmin\.nuget\packages\dlubal.rfemwebservicelibrary\6.12.11\lib\net48\RFEMWebServiceLibrary.dll | nuget_cache | 80030c38f6cf |
| RFEM6_Toolkit | Release_V12 | RFEM6_Adapter/RFEM6_Adapter.csproj | C:\Users\runneradmin\.nuget\packages\dlubal.rfemwebservicelibrary\6.12.11\lib\net48\RFEMWebServiceLibrary.dll | nuget_cache | 80030c38f6cf |
| RFEM6_Toolkit | Release_V682 | RFEM6_Adapter/RFEM6_Adapter.csproj | C:\Users\runneradmin\.nuget\packages\dlubal.rfemwebservicelibrary\6.8.2\lib\net48\RFEMWebServiceLibrary.dll | nuget_cache | 9ad1136580a2 |

### Package versions restored

A meta-package such as Microsoft.Windows.Compatibility brings its DLLs through dependency packages, so it is not traced by name above; any collision it causes in ProgramData appears in the next section.

| package | repo | project | config | restored version |
|---|---|---|---|---|
| CoordinateSharp | OpenStreetMap_Toolkit | OpenStreetMap_Engine/OpenStreetMap_Engine.csproj | Release | 2.5.1.1 |
| CoordinateSharp | OpenStreetMap_Toolkit | OpenStreetMap_oM/OpenStreetMap_oM.csproj | Release | 2.3.1.1 |
| Dlubal.RFEMWebServiceLibrary | RFEM6_Toolkit | RFEM6_Adapter/RFEM6_Adapter.csproj | Release | 6.12.11 |
| Dlubal.RFEMWebServiceLibrary | RFEM6_Toolkit | RFEM6_Adapter/RFEM6_Adapter.csproj | Release_V12 | 6.12.11 |
| Dlubal.RFEMWebServiceLibrary | RFEM6_Toolkit | RFEM6_Adapter/RFEM6_Adapter.csproj | Release_V682 | 6.8.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Acoustic_Engine/Acoustic_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Analytical_Engine/Analytical_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Architecture_Engine/Architecture_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | BHoM_Engine/BHoM_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Classification_Engine/Classification_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Data_Engine/Data_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Diffing_Engine/Diffing_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Environment_Engine/Environment_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Facade_Engine/Facade_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Geometry_Engine/Geometry_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Graphics_Engine/Graphics_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Ground_Engine/Ground_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Humans_Engine/Humans_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Library_Engine/Library_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Lighting_Engine/Lighting_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | MEP_Engine/MEP_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Matter_Engine/Matter_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Physical_Engine/Physical_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Programming_Engine/Programming_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Reflection_Engine/Reflection_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Results_Engine/Results_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Search_Engine/Search_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Security_Engine/Security_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Serialiser_Engine/Serialiser_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Settings_Engine/Settings_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Spatial_Engine/Spatial_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Structure_Engine/Structure_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Verification_Engine/Verification_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | BHoM_Engine | Versioning_Engine/Versioning_Engine.csproj | Release | 5.0.2 |
| Microsoft.Windows.Compatibility | SAP_Toolkit | Argyle_Adapter/Argyle_Adapter.csproj | Release | 6.0.9 |
| Microsoft.Windows.Compatibility | SAP_Toolkit | SAP_Adapter/SAP_Adapter.csproj | Release | 6.0.9 |

## ProgramData files overwritten during the build

Written with different content by more than one build; the installer ships the last. Not predictable from the map: most are third-party copies that come from transitive packages.

| programdata path | writes, in order | final | kind |
|---|---|---|---|
| Assemblies/GSA87_Adapter.dll | GSA_Toolkit Release 6763b335f09f; GSA_Toolkit Release87 d0127504408f | d0127504408f | configurations of one repo |
| Assemblies/RFEM6_Engine.dll | RFEM6_Toolkit Release 4215dc75596f; RFEM6_Toolkit Release_V682 6d4849ac93fa; RFEM6_Toolkit Release_V12 e176e5461359 | e176e5461359 | configurations of one repo |
| Assemblies/RFEM6_oM.dll | RFEM6_Toolkit Release 4f8beecc038e; RFEM6_Toolkit Release_V682 31e7895b8679; RFEM6_Toolkit Release_V12 32675a67efe1 | 32675a67efe1 | configurations of one repo |
| Assemblies/Revit_Core_Adapter_2023.dll | Revit_Toolkit Release 0f708b48789f; Revit_Toolkit Release2023 7a60bbc18191 | 7a60bbc18191 | configurations of one repo |
| Assemblies/Revit_Core_Engine_2023.dll | Revit_Toolkit Release 6c04f70a5d0b; Revit_Toolkit Release2023 67b2481f1a67 | 67b2481f1a67 | configurations of one repo |
| Assemblies/System.Buffers.dll | CSharp_Toolkit Release 9444b5a41a81; Mongo_Toolkit Release c65fff603b28 | c65fff603b28 | different repos |
| Assemblies/System.Memory.dll | CSharp_Toolkit Release 41b5e1a4c59a; Mongo_Toolkit Release d2e3949fcf3a | d2e3949fcf3a | different repos |
| Assemblies/System.Runtime.CompilerServices.Unsafe.dll | BHoM_Engine Release fd67abc4c4af; Mongo_Toolkit Release 52fb179fb0ec | 52fb179fb0ec | different repos |
| Assemblies/System.Text.Encoding.CodePages.dll | CSharp_Toolkit Release 809a9712030d; Mongo_Toolkit Release 51ce387387a8 | 51ce387387a8 | different repos |
| Assemblies/System.Threading.Tasks.Extensions.dll | CSharp_Toolkit Release 1f54718bbab6; Mongo_Toolkit Release 09901f63ebc4 | 09901f63ebc4 | different repos |

## Declared but not reached: effect on build order

| repo | declares | positions | effect on map order | BHoM_Datasets result |
|---|---|---|---|---|
| BHoM_Datasets | BHoM | 2 and 1 | none, already built first | pass |
| BHoM_Datasets | BHoM_Engine | 2 and 3 | BHoM_Datasets is built before BHoM_Engine | pass |
| BHoM_UI | CSharp_Toolkit | 5 and 7 | BHoM_UI is built before CSharp_Toolkit |  |
| Excel_UI | CSharp_Toolkit | 10 and 7 | none, already built first |  |
| Grasshopper_UI | CSharp_Toolkit | 35 and 7 | none, already built first |  |

Positions that change if the declarations are added as edges:

| repo | map order | with declarations |
|---|---|---|
| BHoM_Datasets | 2 | 4 |
| BHoM_Engine | 3 | 2 |
| BHoM_Adapter | 4 | 3 |
| BHoM_UI | 5 | 7 |
| Clipper_Toolkit | 6 | 5 |
| CSharp_Toolkit | 7 | 6 |

## Predicted against actual

Assemblies each repo's main solution should produce (map) against what its build wrote. "Predicted, not written" means no file of that name (.dll, .exe or .gha) was written anywhere under `ProgramData\BHoM`. "Written, not predicted" lists DLLs written to `Assemblies` that no project of that repo produces, mostly third-party copies. Repos that match exactly are not listed.

| repo | result | predicted, not written | written, not predicted |
|---|---|---|---|
| BHoM_Datasets | pass | bhom_datasets |  |
| BHoM_Engine | pass |  | accord, accord.machinelearning, accord.math, accord.math.core, deepcloner, fuzzysharp, kellermansoftware.compare-net-objects, microsoft.codeanalysis.csharp.scripting, microsoft.codeanalysis.scripting, mongodb.bson, mono.cecil, mono.cecil.mdb, mono.cecil.pdb, mono.cecil.rocks, mono.reflection, system.drawing.common, system.runtime.compilerservices.unsafe, system.valuetuple |
| Clipper_Toolkit | pass |  | clipper2lib |
| CSharp_Toolkit | pass |  | humanizer, icsharpcode.decompiler, microsoft.codeanalysis, microsoft.codeanalysis.csharp, microsoft.csharp, system.buffers, system.codedom, system.collections.immutable, system.memory, system.numerics.vectors, system.reflection.metadata, system.text.encoding.codepages, system.threading.tasks.extensions |
| Excel_Toolkit | pass |  | closedxml, closedxml.parser, documentformat.openxml, documentformat.openxml.framework, excelnumberformat, microsoft.bcl.hashcode, sixlabors.fonts, system.io.packaging |
| Excel_UI | pass |  | exceldna.intellisense |
| File_Toolkit | pass |  | system.io.filesystem.accesscontrol, system.management.automation, system.security.accesscontrol, system.security.principal.windows |
| IES_Toolkit | pass | ies_engine |  |
| Karamba3D_Toolkit | pass |  | piglet |
| Localisation_Toolkit | pass |  | unitsnet |
| ETABS_Toolkit | pass |  | csiapiv1, etabs2016, etabsv17 |
| Mongo_Toolkit | pass |  | awssdk.core, awssdk.securitytoken, dnsclient, microsoft.bcl.asyncinterfaces, microsoft.extensions.logging.abstractions, microsoft.win32.registry, mongodb.driver, mongodb.driver.core, mongodb.libmongocrypt, sharpcompress, snappier, system.buffers, system.memory, system.runtime.compilerservices.unsafe, system.text.encoding.codepages, system.threading.tasks.extensions, zstdsharp |
| OpenAI_Toolkit | pass |  | system.text.encodings.web, system.text.json |
| OpenStreetMap_Toolkit | pass |  | coordinatesharp |
| Psychrometrics_Toolkit | pass |  | psychrolib |
| RFEM6_Toolkit | pass |  | rfemwebservicelibrary |
| SAP2000_Toolkit | pass |  | sap2000v1 |
| SQLite_Toolkit | pass | sqlite_toolkit.tests | e_sqlite3, microsoft.data.sqlite, sqlitepclraw.batteries_v2, sqlitepclraw.core, sqlitepclraw.provider.e_sqlite3 |
| TriangleNet_Toolkit | pass |  | triangle |
