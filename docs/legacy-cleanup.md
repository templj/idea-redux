# IDEA Spec backup cleanup

On December 22, 2026, we removed 250 of the 357 original files from `legacy/`. The cleanup removed 7,173,107 bytes (6.84 MiB), or 60.1% of the original file content. The 107 remaining files include three private signing files that Git ignores. The other 104 files total 4,748,303 bytes (4.53 MiB).

Before removal, we created a private 7z archive and verified every restored file byte for byte against the original. The archive contains signing material and should stay private. It is excluded from Git. The totals below use uncompressed file lengths and exclude the archive.

| Category | Files | Bytes | MiB |
|---|---:|---:|
| Build output and old executables | 152 | 3,808,609 | 3.632 |
| Logs, crash dump and upgrade reports | 14 | 1,266,790 | 1.208 |
| Redundant library and source copies | 8 | 703,095 | 0.671 |
| Superseded source and solutions | 15 | 600,482 | 0.573 |
| Local IDE and operating system files | 24 | 454,981 | 0.434 |
| Standalone SerialComm utility | 32 | 312,832 | 0.298 |
| Visual Studio hosting and XML output | 5 | 26,318 | 0.025 |
| **Files removed** | 250 | 7,173,107 | 6.841 |
| Signing files kept locally | 3 | 5,028 | 0.005 |
| **Total excluded from backup** | 253 | 7,178,135 | 6.846 |
| **Retained in backup** | 104 | 4,748,303 | 4.528 |
| Original legacy folder | 357 | 11,926,438 | 11.374 |

## What the backup preserves

The backup retains the 2018 solution and project, all 30 VB source files listed for compilation, nine embedded resources, hardware libraries, the 2024 executable and installer, and all measurement files. Both `rootdata` directories remain because the application resolves paths from its working directory and the example scripts differ. The file named `bin/temp` also contains measurements.

## Signing files excluded from Git

These files remain in the local working directory and may contain private keys. The original project enables signing with `NEW_UbiSpec_ChrisBlaster_TemporaryKey.pfx`. A signed rebuild requires access to the key or updated signing settings. These three files are excluded from the removal count.

| Repository path | Bytes |
|---|---:|
| `legacy/IDEASpec_05_07_2019_AK/NEW_UbiSpec_03_20_08_TemporaryKey.pfx` | 1,684 |
| `legacy/IDEASpec_05_07_2019_AK/NEW_UbiSpec_ChrisBlaster_TemporaryKey.pfx` | 1,668 |
| `legacy/IDEASpec_05_07_2019_AK/coldQ_dmk1.1_TemporaryKey.pfx` | 1,676 |

## Retained files with Git ignore exceptions

Project-specific exceptions to the general `lib/` and `*.manifest` rules allow these seven files into the backup.

| Repository path | Bytes |
|---|---:|
| `legacy/IDEASpec_05_07_2019_AK/My Project/app.manifest` | 1,235 |
| `legacy/IDEASpec_05_07_2019_AK/bin/NEW_UbiSpec_ChrisBlaster.exe.manifest` | 6,126 |
| `legacy/IDEASpec_05_07_2019_AK/bin/app.publish/Application Files/NEW_UbiSpec_ChrisBlaster_3_0_0_3/NEW_UbiSpec_ChrisBlaster.exe.manifest` | 9,783 |
| `legacy/IDEASpec_05_07_2019_AK/lib/ChrisBlasterWindowsHost.dll` | 53,248 |
| `legacy/IDEASpec_05_07_2019_AK/lib/ChrisBlasterWindowsHost.lib` | 14,484 |
| `legacy/IDEASpec_05_07_2019_AK/lib/ZedGraph.dll` | 307,200 |
| `legacy/IDEASpec_05_07_2019_AK/lib/chrisblasterhost.dll` | 140,401 |

## Complete removal list

Each file appears once. Paths start at the repository root.

### Build output and old executables

152 files · 3,808,609 bytes (3.63 MiB)

The main `obj/` directory contained intermediate files and historical builds, including unique ColdQ and UbiSpec executables. The private archive preserves those versions. The 2024 debug executable and symbols are identical to the retained copies in bin.

| Repository path | Bytes |
|---|---:|
| `legacy/IDEASpec_05_07_2019_AK/obj/.DS_Store` | 6,148 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/AxInterop.MSChart20Lib.dll` | 61,440 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/ColdQ.DMK_v1.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/ColdQ.Intensity_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/ColdQ.Resources.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/ColdQ.application` | 1,455 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/ColdQ.exe` | 122,880 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/ColdQ.exe.manifest` | 3,302 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/ColdQ.pdb` | 151,040 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/ColdQ.xml` | 652 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/DesignTimeResolveAssemblyReferences.cache` | 34,111 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/DesignTimeResolveAssemblyReferencesInput.cache` | 7,135 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/Interop.MSChart20Lib.dll` | 143,360 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.DMK_v1.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.Filter_Wheel_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.Intensity_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.Resources.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.application` | 1,630 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.exe` | 187,904 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.exe.manifest` | 5,554 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.pdb` | 198,144 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.take_a_note.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.vbproj.GenerateResource.Cache` | 1,113 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.vbproj.ResolveComReference.cache` | 639 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_03_20_08.xml` | 712 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.DMK_v1.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.Filter_Wheel_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.Intensity_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.Resources.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.application` | 1,540 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.exe` | 192,512 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.exe.manifest` | 4,115 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.pdb` | 275,968 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.take_a_note.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.vbproj.GenerateResource.Cache` | 1,049 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.vbproj.ResolveComReference.cache` | 544 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_a.xml` | 720 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_b.vbproj.FileListAbsolute.txt` | 3,180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_b.vbproj.GenerateResource.Cache` | 1,054 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_10_09_b.vbproj.ResolveComReference.cache` | 549 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_13_2010.vbproj.FileListAbsolute.txt` | 4,786 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_13_2010.vbproj.GenerateResource.Cache` | 786 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_04_13_2010.vbproj.ResolveComReference.cache` | 549 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.DMK_v1.resources` | 69,236 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.Form3.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.Intensity_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.Jabber_jabber.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.Resources.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.TeensyControl.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.application` | 1,969 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.exe` | 350,208 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.exe.manifest` | 6,126 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.mat_solver.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.pdb` | 308,736 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.settings_form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.take_a_note.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.vbproj.FileListAbsolute.txt` | 12,202 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.vbproj.GenerateResource.Cache` | 1,241 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.vbproj.ResolveComReference.cache` | 706 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.vbprojResolveAssemblyReference.cache` | 38,792 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/NEW_UbiSpec_ChrisBlaster.xml` | 1,546 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/TempPE/My Project.Resources.Designer.vb.dll` | 12,288 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/TempPE/TeensyControl1.Designer.vb.dll` | 12,800 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec 1.0.vbproj.GenerateResource.Cache` | 979 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec 1.0.vbproj.ResolveComReference.cache` | 639 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_01_21_2018.vbproj.FileListAbsolute.txt` | 4,817 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_01_21_2018.vbproj.GenerateResource.Cache` | 1,481 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_01_21_2018.vbproj.ResolveComReference.cache` | 706 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_01_21_2018.vbprojResolveAssemblyReference.cache` | 29,428 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_11_04_2018.vbproj.AssemblyReference.cache` | 11 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_11_04_2018.vbproj.FileListAbsolute.txt` | 12,183 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_11_04_2018.vbproj.GenerateResource.Cache` | 1,554 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_11_04_2018.vbproj.ResolveComReference.cache` | 734 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_11_04_2018.vbprojResolveAssemblyReference.cache` | 74,038 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_consolidated_01_07_2018.vbproj.FileListAbsolute.txt` | 3,350 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_consolidated_01_07_2018.vbproj.GenerateResource.Cache` | 1,299 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_consolidated_01_07_2018.vbproj.ResolveComReference.cache` | 658 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_consolidated_01_07_2018.vbprojResolveAssemblyReference.cache` | 30,844 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_consolidated_1_5_2018.vbproj.FileListAbsolute.txt` | 2,415 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_consolidated_1_5_2018.vbproj.GenerateResource.Cache` | 1,241 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_consolidated_1_5_2018.vbproj.ResolveComReference.cache` | 658 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_consolidated_1_5_2018.vbprojResolveAssemblyReference.cache` | 21,578 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_with_ChrisBlaster_11_2_2017.vbproj.FileListAbsolute.txt` | 10,467 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_with_ChrisBlaster_11_2_2017.vbproj.GenerateResource.Cache` | 1,241 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_with_ChrisBlaster_11_2_2017.vbproj.ResolveComReference.cache` | 706 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/UbiSpec_with_ChrisBlaster_11_2_2017.vbprojResolveAssemblyReference.cache` | 49,368 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/chrisblasterhost.dll` | 140,401 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/coldQ_dmk1.1.4.vbproj.GenerateResource.Cache` | 915 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/coldQ_dmk1.1.4.vbproj.ResolveComReference.cache` | 592 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/coldQ_dmk1.1.vbproj.GenerateResource.Cache` | 1,049 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/coldQ_dmk1.1.vbproj.ResolveComReference.cache` | 729 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/new_ubi.1.vbproj.GenerateResource.Cache` | 915 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Debug/new_ubi.1.vbproj.ResolveComReference.cache` | 592 |
| `legacy/IDEASpec_05_07_2019_AK/obj/NEW_UbiSpec_03_20_08.vbproj.FileList.txt` | 1,441 |
| `legacy/IDEASpec_05_07_2019_AK/obj/NEW_UbiSpec_04_10_09_a.vbproj.FileList.txt` | 1,497 |
| `legacy/IDEASpec_05_07_2019_AK/obj/NEW_UbiSpec_04_10_09_b.vbproj.FileList.txt` | 819 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/AxInterop.MSChart20Lib.dll` | 61,440 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/Interop.MSChart20Lib.dll` | 143,360 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_03_20_08.DMK_v1.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_03_20_08.Filter_Wheel_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_03_20_08.Intensity_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_03_20_08.Resources.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_03_20_08.application` | 1,530 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_03_20_08.exe` | 176,128 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_03_20_08.exe.manifest` | 4,105 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_03_20_08.take_a_note.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_03_20_08.vbproj.GenerateResource.Cache` | 1,049 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_03_20_08.vbproj.ResolveComReference.cache` | 544 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_03_20_08.xml` | 712 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_04_10_09_a.DMK_v1.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_04_10_09_a.Filter_Wheel_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_04_10_09_a.Intensity_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_04_10_09_a.Resources.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_04_10_09_a.application` | 1,540 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_04_10_09_a.exe` | 180,224 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_04_10_09_a.exe.manifest` | 4,115 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_04_10_09_a.take_a_note.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_04_10_09_a.vbproj.GenerateResource.Cache` | 1,049 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_04_10_09_a.vbproj.ResolveComReference.cache` | 544 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_04_10_09_a.xml` | 720 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.DMK_v1.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.Filter_Wheel_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.Intensity_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.Resources.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.application` | 1,635 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.exe` | 182,272 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.exe.manifest` | 5,669 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.take_a_note.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.vbproj.FileListAbsolute.txt` | 1,765 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.vbproj.GenerateResource.Cache` | 1,050 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.vbproj.ResolveComReference.cache` | 549 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/NEW_UbiSpec_ChrisBlaster.xml` | 728 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/ResolveAssemblyReference.cache` | 124,268 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/TempPE/My Project.Resources.Designer.vb.dll` | 7,680 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/UbiSpec 1.0.vbproj.GenerateResource.Cache` | 915 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/UbiSpec 1.0.vbproj.ResolveComReference.cache` | 544 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/UbiSpec.DMK_v1.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/UbiSpec.Intensity_Form.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/UbiSpec.Resources.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/UbiSpec.application` | 1,465 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/UbiSpec.exe` | 114,688 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/UbiSpec.exe.manifest` | 4,040 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/UbiSpec.xml` | 660 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/chrisblasterhost.dll` | 140,401 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/coldQ_dmk1.1.4.vbproj.GenerateResource.Cache` | 915 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/coldQ_dmk1.1.4.vbproj.ResolveComReference.cache` | 592 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/coldQ_dmk1.1.vbproj.GenerateResource.Cache` | 981 |
| `legacy/IDEASpec_05_07_2019_AK/obj/Release/coldQ_dmk1.1.vbproj.ResolveComReference.cache` | 729 |
| `legacy/IDEASpec_05_07_2019_AK/obj/UbiSpec 1.0.vbproj.FileList.txt` | 913 |
| `legacy/IDEASpec_05_07_2019_AK/obj/coldQ_dmk1.1.4.vbproj.FileList.txt` | 888 |
| `legacy/IDEASpec_05_07_2019_AK/obj/coldQ_dmk1.1.vbproj.FileList.txt` | 1,019 |
| `legacy/IDEASpec_05_07_2019_AK/obj/new_ubi.1.vbproj.FileList.txt` | 397 |

### Logs, crash dump and upgrade reports

14 files · 1,266,790 bytes (1.21 MiB)

These record installation, migration and diagnostic history. The unchanged project file still lists the removed `_UpgradeReport.htm` as a non-build item.

| Repository path | Bytes |
|---|---:|
| `legacy/IDEASpec_05_07_2019_AK/UpgradeLog.XML` | 1,144 |
| `legacy/IDEASpec_05_07_2019_AK/UpgradeLog2.XML` | 9,432 |
| `legacy/IDEASpec_05_07_2019_AK/UpgradeLog3.XML` | 1,096 |
| `legacy/IDEASpec_05_07_2019_AK/_UpgradeReport.htm` | 82,548 |
| `legacy/IDEASpec_05_07_2019_AK/_UpgradeReport_Files/UpgradeReport.css` | 3,348 |
| `legacy/IDEASpec_05_07_2019_AK/_UpgradeReport_Files/UpgradeReport.xslt` | 12,579 |
| `legacy/IDEASpec_05_07_2019_AK/_UpgradeReport_Files/UpgradeReport_Minus.gif` | 69 |
| `legacy/IDEASpec_05_07_2019_AK/_UpgradeReport_Files/UpgradeReport_Plus.gif` | 71 |
| `legacy/IDEASpec_05_07_2019_AK/bin/rootdata/RHDSetup.log` | 734 |
| `legacy/IDEASpec_05_07_2019_AK/bin/rootdata/vcredist_x86.log` | 519,888 |
| `legacy/IDEASpec_05_07_2019_AK/coldQ_dmk1.1.log` | 35,991 |
| `legacy/IDEASpec_05_07_2019_AK/mono_crash.1fb0558ea6.0.json` | 79,268 |
| `legacy/IDEASpec_05_07_2019_AK/rootdata/RHDSetup.log` | 734 |
| `legacy/IDEASpec_05_07_2019_AK/rootdata/vcredist_x86.log` | 519,888 |

### Redundant library and source copies

8 files · 703,095 bytes (0.67 MiB)

The active project looks in lib for ChrisBlasterWindowsHost.dll. The backup retains those libraries and the runtime DLLs directly in `bin/`. The project-root C++ copy has one extra blank line in a comment. All other files in this group have byte-identical retained copies.

| Removed file | Bytes | Retained copy |
|---|---:|---|
| `legacy/IDEASpec_05_07_2019_AK/bin/ChrisBlasterWindowsHost.lib` | 14,484 | `legacy/IDEASpec_05_07_2019_AK/lib/ChrisBlasterWindowsHost.lib` |
| `legacy/IDEASpec_05_07_2019_AK/bin/lib/ChrisBlasterWindowsHost.dll` | 53,248 | `legacy/IDEASpec_05_07_2019_AK/lib/ChrisBlasterWindowsHost.dll` |
| `legacy/IDEASpec_05_07_2019_AK/bin/lib/ChrisBlasterWindowsHost.lib` | 14,484 | `legacy/IDEASpec_05_07_2019_AK/lib/ChrisBlasterWindowsHost.lib` |
| `legacy/IDEASpec_05_07_2019_AK/bin/lib/ZedGraph.dll` | 307,200 | `legacy/IDEASpec_05_07_2019_AK/lib/ZedGraph.dll` |
| `legacy/IDEASpec_05_07_2019_AK/bin/lib/chrisblasterhost.dll` | 140,401 | `legacy/IDEASpec_05_07_2019_AK/lib/chrisblasterhost.dll` |
| `legacy/IDEASpec_05_07_2019_AK/chrisblasterhost.dll` | 140,401 | `legacy/IDEASpec_05_07_2019_AK/lib/chrisblasterhost.dll` |
| `legacy/IDEASpec_05_07_2019_AK/lib/ChrisBlasterWindowsHost.cpp` | 32,383 | `legacy/IDEASpec_05_07_2019_AK/ChrisBlasterWindowsHost.cpp` |
| `legacy/IDEASpec_05_07_2019_AK/lib/ChrisBlasterWindowsHost.def` | 494 | `legacy/IDEASpec_05_07_2019_AK/ChrisBlasterWindowsHost.def` |

### Superseded source and solutions

15 files · 600,482 bytes (0.57 MiB)

These include the 2.1 and 2.2 forms, an alternate ChrisBlaster module and nine solutions that reference missing projects. The private archive preserves the historical code.

| Repository path | Bytes |
|---|---:|
| `legacy/IDEASpec_05_07_2019_AK/DMKsChrisBlasterIO_V0-05.vb` | 44,673 |
| `legacy/IDEASpec_05_07_2019_AK/NEW_UbiSpec_03_20_08.sln` | 939 |
| `legacy/IDEASpec_05_07_2019_AK/NEW_UbiSpec_ChrisBlaster.sln` | 966 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec 1.0.sln` | 935 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_01_21_2018.sln` | 932 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_consolidated_01_07_2018.sln` | 958 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_consolidated_1_5_2018.sln` | 954 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_with_ChrisBlaster_11_2_2017.sln` | 966 |
| `legacy/IDEASpec_05_07_2019_AK/coldQ_dmk1.1.sln` | 919 |
| `legacy/IDEASpec_05_07_2019_AK/new_ubi.1.sln` | 913 |
| `legacy/IDEASpec_05_07_2019_AK/new_ubi_2.2.Designer.vb` | 48,643 |
| `legacy/IDEASpec_05_07_2019_AK/new_ubi_2.2.resx` | 7,390 |
| `legacy/IDEASpec_05_07_2019_AK/new_ubi_2.2.vb` | 229,210 |
| `legacy/IDEASpec_05_07_2019_AK/update/new_ubi_2.1.Designer.vb` | 46,515 |
| `legacy/IDEASpec_05_07_2019_AK/update/xnew_ubi_2.1.vb` | 215,569 |

### Local IDE and operating system files

24 files · 454,981 bytes (0.43 MiB)

These are user preferences, session state, caches and desktop metadata.

| Repository path | Bytes |
|---|---:|
| `legacy/.DS_Store` | 10,244 |
| `legacy/IDEASpec_05_07_2019_AK/.DS_Store` | 8,196 |
| `legacy/IDEASpec_05_07_2019_AK/.vs/.DS_Store` | 6,148 |
| `legacy/IDEASpec_05_07_2019_AK/.vs/UbiSpec_11_04_2018/xs/UserPrefs.xml` | 729 |
| `legacy/IDEASpec_05_07_2019_AK/.vs/UbiSpec_11_04_2018/xs/project-cache/UbiSpec_11_04_2018-Debug.json` | 9,490 |
| `legacy/IDEASpec_05_07_2019_AK/NEW_UbiSpec_03_20_08.suo` | 30,208 |
| `legacy/IDEASpec_05_07_2019_AK/NEW_UbiSpec_04_10_09_a.suo` | 16,384 |
| `legacy/IDEASpec_05_07_2019_AK/NEW_UbiSpec_04_10_09_b.suo` | 18,432 |
| `legacy/IDEASpec_05_07_2019_AK/NEW_UbiSpec_04_13_2010.suo` | 30,720 |
| `legacy/IDEASpec_05_07_2019_AK/NEW_UbiSpec_ChrisBlaster.suo` | 57,856 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec 1.0.suo` | 25,088 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_01_21_2018.suo` | 43,008 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_01_21_2018.vbproj.user` | 452 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_11_04_2018.suo` | 58,880 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_11_04_2018.vbproj.user` | 620 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_consolidated_01_07_2018.vbproj.user` | 452 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_consolidated_1_5_2018.suo` | 39,424 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_with_ChrisBlaster_11_2_2017.suo` | 34,816 |
| `legacy/IDEASpec_05_07_2019_AK/UbiSpec_with_ChrisBlaster_11_2_2017.vbproj.user` | 773 |
| `legacy/IDEASpec_05_07_2019_AK/bin/.DS_Store` | 6,148 |
| `legacy/IDEASpec_05_07_2019_AK/coldQ_dmk1.1.suo` | 48,128 |
| `legacy/IDEASpec_05_07_2019_AK/coldQ_dmk1.1.vbproj.user` | 2,081 |
| `legacy/IDEASpec_05_07_2019_AK/desktop.ini` | 48 |
| `legacy/IDEASpec_05_07_2019_AK/new_ubi.1.suo` | 6,656 |

### Standalone SerialComm utility

32 files · 312,832 bytes (0.30 MiB)

This is a separate project with its own Teensy code and compiled output. The main project uses the top-level TeensyControl files. The private archive preserves the separate implementation.

| Repository path | Bytes |
|---|---:|
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/My Project/Application.Designer.vb` | 1,531 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/My Project/Application.myapp` | 477 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/My Project/AssemblyInfo.vb` | 1,191 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/My Project/Resources.Designer.vb` | 2,790 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/My Project/Resources.resx` | 5,612 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/My Project/Settings.Designer.vb` | 3,017 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/My Project/Settings.settings` | 279 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/SerialComm.vbproj` | 5,297 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/SerialComm.vbproj.user` | 143 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/TeensyControl.Designer.vb` | 15,114 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/TeensyControl.resx` | 6,011 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/TeensyControl.vb` | 13,062 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/bin/Debug/SerialComm.exe` | 38,400 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/bin/Debug/SerialComm.pdb` | 56,832 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/bin/Debug/SerialComm.vshost.exe` | 11,600 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/bin/Debug/SerialComm.vshost.exe.manifest` | 490 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/bin/Debug/SerialComm.xml` | 699 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/bin/Debug/WindowsApplication1.vshost.exe` | 11,600 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/bin/Debug/WindowsApplication1.vshost.exe.manifest` | 490 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/obj/x86/Debug/DesignTimeResolveAssemblyReferences.cache` | 3,453 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/obj/x86/Debug/DesignTimeResolveAssemblyReferencesInput.cache` | 6,337 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/obj/x86/Debug/SerialComm.exe` | 38,400 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/obj/x86/Debug/SerialComm.pdb` | 56,832 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/obj/x86/Debug/SerialComm.vbproj.FileListAbsolute.txt` | 1,856 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/obj/x86/Debug/SerialComm.vbproj.GenerateResource.Cache` | 1,041 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/obj/x86/Debug/SerialComm.xml` | 699 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/obj/x86/Debug/TempPE/My Project.Resources.Designer.vb.dll` | 7,680 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/obj/x86/Debug/WindowsApplication1.Form1.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/obj/x86/Debug/WindowsApplication1.Resources.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm/obj/x86/Debug/WindowsApplication1.TeensyControl.resources` | 180 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm.sln` | 879 |
| `legacy/IDEASpec_05_07_2019_AK/SerialComm/SerialComm.suo` | 20,480 |

### Visual Studio hosting and XML output

5 files · 26,318 bytes (0.03 MiB)

The debugger host files and generated XML documentation are separate from the application. The backup retains the 2024 executable, PDB symbols, configuration, manifests and full ClickOnce package.

| Repository path | Bytes |
|---|---:|
| `legacy/IDEASpec_05_07_2019_AK/bin/NEW_UbiSpec_ChrisBlaster.vshost.application` | 1,969 |
| `legacy/IDEASpec_05_07_2019_AK/bin/NEW_UbiSpec_ChrisBlaster.vshost.exe` | 11,600 |
| `legacy/IDEASpec_05_07_2019_AK/bin/NEW_UbiSpec_ChrisBlaster.vshost.exe.config` | 5,077 |
| `legacy/IDEASpec_05_07_2019_AK/bin/NEW_UbiSpec_ChrisBlaster.vshost.exe.manifest` | 6,126 |
| `legacy/IDEASpec_05_07_2019_AK/bin/NEW_UbiSpec_ChrisBlaster.xml` | 1,546 |
