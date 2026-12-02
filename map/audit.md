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

| from | to | status | assemblies | configs | via |
|---|---|---|---|---|---|
| BHoM/OpenAI_Toolkit | BHoM/File_Toolkit | build_order_risk | File_Engine | Release | ProgramData HintPath |


## Undeclared, declaration only

Y is in the closure of X's dependencies.txt but not listed directly.

None.


## Declared but not reached

Listed in dependencies.txt, but not reached through any reference edge.

| repo | declares |
|---|---|
| BHoM/BHoM_Datasets | BHoM/BHoM |
| BHoM/BHoM_Datasets | BHoM/BHoM_Engine |
| BHoM/BHoM_UI | BHoM/CSharp_Toolkit |
| BHoM/Excel_UI | BHoM/CSharp_Toolkit |
| BHoM/Grasshopper_UI | BHoM/CSharp_Toolkit |


## Unresolved

A reference into ProgramData\BHoM\Assemblies that no fleet project and no committed DLL produces.

| repo | project | config | reference |
|---|---|---|---|
| BHoM/Grasshopper_UI | Grasshopper_UI/Grasshopper_UI.csproj | Release | BHoM_Windows_UI |
| BHoM/Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release | Dimensional_Engine |
| BHoM/Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release2023 | Dimensional_Engine |
| BHoM/Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release2024 | Dimensional_Engine |
| BHoM/Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release2025 | Dimensional_Engine |
| BHoM/Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release2026 | Dimensional_Engine |
| BHoM/Revit_Toolkit | Revit_Core_Engine/Revit_Core_Engine.csproj | Release2027 | Dimensional_Engine |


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

| repo | project | config | reference | hint_path | kind |
|---|---|---|---|---|---|
| BHoM/RAM_Toolkit | RAM_Adapter/RAM_Adapter.csproj | Release | Interop.RAMDATAACCESSLib | C:\__nuget_package_root__\interop.ramdataaccesslib_v15_x64\1.0.0\lib\Interop.RAMDATAACCESSLib.dll | nuget_package_root |
| BHoM/RAM_Toolkit | RAM_Engine/RAM_Engine.csproj | Release | Interop.RAMDATAACCESSLib | C:\__nuget_package_root__\interop.ramdataaccesslib_v15_x64\1.0.0\lib\Interop.RAMDATAACCESSLib.dll | nuget_package_root |
| BHoM/RFEM5_Toolkit | RFEM_Adapter/RFEM5_Adapter.csproj | Release | Dlubal.DynamPro | ..\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.DynamPro.dll | packages_folder |
| BHoM/RFEM5_Toolkit | RFEM_Adapter/RFEM5_Adapter.csproj | Release | Dlubal.RFEM3 | ..\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Dlubal.RFEM3.dll | packages_folder |
| BHoM/RFEM5_Toolkit | RFEM_Adapter/RFEM5_Adapter.csproj | Release | Dlubal.RFEM5 | ..\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.RFEM5.dll | packages_folder |
| BHoM/RFEM5_Toolkit | RFEM_Adapter/RFEM5_Adapter.csproj | Release | Dlubal.SteelSurfaces | ..\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.SteelSurfaces.dll | packages_folder |
| BHoM/RFEM5_Toolkit | RFEM_Adapter/RFEM5_Adapter.csproj | Release | Dlubal.TimberPro | ..\packages\BHoM.Interop.RFEM5.1.0.0\lib\net45\x86\Dlubal.TimberPro.dll | packages_folder |
| BHoM/RFEM5_Toolkit | RFEM_Adapter/RFEM5_Adapter.csproj | Release | Interop.RFEM3 | ..\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Interop.RFEM3.dll | packages_folder |
| BHoM/RFEM5_Toolkit | RFEM_Engine/RFEM5_Engine.csproj | Release | Dlubal.DynamPro | ..\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.DynamPro.dll | packages_folder |
| BHoM/RFEM5_Toolkit | RFEM_Engine/RFEM5_Engine.csproj | Release | Dlubal.RFEM3 | ..\packages\BHoM.Interop.RFEM3.1.0.0\lib\net45\Dlubal.RFEM3.dll | packages_folder |
| BHoM/RFEM5_Toolkit | RFEM_Engine/RFEM5_Engine.csproj | Release | Dlubal.RFEM5 | ..\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.RFEM5.dll | packages_folder |
| BHoM/RFEM5_Toolkit | RFEM_Engine/RFEM5_Engine.csproj | Release | Dlubal.SteelSurfaces | ..\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.SteelSurfaces.dll | packages_folder |
| BHoM/RFEM5_Toolkit | RFEM_Engine/RFEM5_Engine.csproj | Release | Dlubal.TimberPro | ..\packages\BHoM.Interop.RFEM_5.1.0.0\lib\net45\Dlubal.TimberPro.dll | packages_folder |
| BHoM/Robot_Toolkit | Robot_Adapter/Robot_Adapter.csproj | Release | Interop.RobotOM | ..\packages\BHoM.Interop.Robot2018.1.0.0\lib\net45\Interop.RobotOM.dll | packages_folder |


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

| dll | copies |
|---|---|
| CSiAPIv1.dll | {'repo': 'BHoM/ETABS_Toolkit', 'path': 'libs/CSiAPIv1.dll', 'blob': '26c059fcc1eaba30d025ce0e55e1d24b522f4bbd'}, {'repo': 'BHoM/SAP2000_Toolkit', 'path': 'libs/v26/CSiAPIv1.dll', 'blob': '70657150c68370a16200b4d21a3febcc143bfba0'} |


## Old-style projects

Not SDK-style; need MSBuild rather than dotnet build.

| repo | project | in_main_solution |
|---|---|---|
| BHoM/BHoM_UI | .ci/code/UI_Test/UI_Test.csproj | False |
| BHoM/Grasshopper_UI | GHManipulator_Alligator/GHManipulator_Alligator.csproj | False |
| BHoM/RFEM5_Toolkit | RFEM_Adapter/RFEM5_Adapter.csproj | True |
| BHoM/RFEM5_Toolkit | RFEM_Engine/RFEM5_Engine.csproj | True |
| BHoM/RFEM5_Toolkit | RFEM_oM/RFEM5_oM.csproj | True |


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
