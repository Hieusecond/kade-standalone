# 10 Nhóm Kỹ Năng Tự Động Hóa Toàn Diện AutoCAD Civil 3D (`AeccDbMgd.dll` — Không Cần Thao Tác Tay)


---

## 1. Bề Mặt Địa Hình & Thiết Kế (`TinSurface`)
- **Thao tác thay thế làm tay**: Tạo bề mặt `EG` từ điểm khảo sát (`COGO Points` / `TEXT` cao độ / `BLOCK` / đường đồng mức `Contours` / `3DFaces`), thêm `Breaklines` (mép đường cũ, bờ kênh, chân taluy), thêm `Boundaries` (`Outer`/`Hide`), dán bề mặt (`PasteSurface`), phân tích lưu vực (`Catchment`).
- **API C# Chuẩn (`Autodesk.Civil.DatabaseServices.TinSurface`)**:
  - `TinSurface.Create(Database db, string surfaceName)`
  - `surface.DrawingObjectsDefinition.AddFromPoints(...)` / `AddFromBlocks(...)` / `AddFrom3DFaces(...)`
  - `surface.ContoursDefinition.AddContours(ObjectIdCollection, ...)`
  - `surface.BreaklinesDefinition.AddStandardBreaklines(...)`
  - `surface.BoundariesDefinition.AddBoundaries(ObjectIdCollection, 1.0, SurfaceBoundaryType.Outer, true)`
  - `surface.Rebuild()`

## 2. Tuyến Bình Đồ, Mở Rộng & Siêu Cao (`Alignment` & `Superelevation`)
- **Thao tác thay thế làm tay**: Tạo tim tuyến từ Polyline (`Create Alignment from Objects`), thiết kế đường cong nằm có/không có chuyển tiếp (`Spiral-Curve-Spiral`), tạo tuyến Offset mở rộng lề/làn xe (`Offset Alignment`), tính toán siêu cao (`Superelevation`), đổi tên/chèn cọc `H`, `KM`, `TD-P-TC`, `Cống/Cầu`.
- **API C# Chuẩn (`Autodesk.Civil.DatabaseServices.Alignment`)**:
  - `Alignment.Create(CivilDocument doc, PolylineOptions opts, string name, ObjectId siteId, ObjectId layerId, ObjectId styleId, ObjectId labelSetId)`
  - `Alignment.CreateOffsetAlignment(string name, ObjectId parentId, double offset, ObjectId styleId)`
  - `alignment.Entities.AddFixedLine(...)` / `AddFreeCurve(...)` / `AddFreeSpiralCurveSpiral(...)`
  - `alignment.SuperelevationCriticalStations` & `alignment.SuperelevationCurves`

## 3. Trắc Dọc Tự Nhiên, Đường Đỏ Thiết Kế & Khung Trắc Dọc (`Profile` & `ProfileView`)
- **Thao tác thay thế làm tay**: Cắt trắc dọc tự nhiên từ `TinSurface`, làm trơn đường đen (`Static`), kẻ đường đỏ `Layout Profile`, bo đường cong đứng Lồi/Lõm (`Parabolic Vertical Curve`), kiểm tra đoạn chêm thẳng & cao độ khống chế cống/cầu, xuất `ProfileView` và điền băng số liệu (`ProfileViewBandSet`).
- **API C# Chuẩn (`Profile`, `ProfilePVICollection`, `ProfileView`)**:
  - `Profile.CreateFromSurface(string name, ObjectId alignmentId, ObjectId surfaceId, ObjectId layerId, ObjectId styleId, ObjectId labelSetId)`
  - `Profile.CreateByLayout(string name, ObjectId alignmentId, ObjectId layerId, ObjectId styleId, ObjectId labelSetId)`
  - `profile.PVIs.AddPVI(double station, double elevation)`
  - `profile.Entities.AddFreeSymmetricParabolaByLength(ObjectId prevEntity, ObjectId nextEntity, VerticalCurveType type, double length, bool passThroughPoint)`
  - `ProfileView.Create(ObjectId alignmentId, Point3d insertPt, string name, ObjectId bandSetId, ObjectId styleId)`

## 4. Mẫu Mặt Cắt Ngang Thiết Kế (`Assembly` & `Subassembly`)
- **Thao tác thay thế làm tay**: Tạo `Assembly`, gắn các `Subassembly` (Mặt đường nhiều lớp, Lề gia cố, Lề đất, Rãnh biên hình thang/tam giác, Bó vỉa, Dải phân cách, Taluy đào đắp có cơ `DaylightBench`/`DaylightGeneral`, Tường chắn) và chỉnh thông số chiều rộng/chiều dày/độ dốc hàng loạt.
- **API C# Chuẩn (`Assembly`, `Subassembly`)**:
  - `Assembly.Create(string name, AssemblyType type, Point3d location)`
  - `Subassembly.ParametersDouble` / `ParametersLong` / `ParametersString` / `ParametersBool` -> Đọc và ghi động mọi thông số kết cấu áo đường, độ dốc ngang, độ dốc taluy theo file cấu hình dự án.

## 5. Chạy Tuyến Liên Tục Đa Phân Đoạn & Bề Mặt Thiết Kế (`Corridor` & `CorridorSurface`)
- **Thao tác thay thế làm tay**: Tạo `Corridor`, thêm `Baseline`, cắt nhỏ hàng chục `BaselineRegion` (đoạn đường thường, đoạn qua cống, đoạn tường chắn, đoạn mở rộng nút giao), chỉnh bước `Frequency`, gán hàng loạt `Target Surface (EG)` / `Width Offset Target` / `Elevation Target`, tạo bề mặt `Top` & `Datum` và đóng đường bao `Daylight`.
- **API C# Chuẩn (`Corridor`, `Baseline`, `BaselineRegion`, `SubassemblyTargetInfo`, `CorridorSurface`)**:
  - `cdoc.CorridorCollection.Add(string corridorName, string baselineName, ObjectId alignmentId, ObjectId profileId, string regionName, ObjectId assemblyId)`
  - `baseline.BaselineRegions.Add(string regionName, ObjectId assemblyId, double startSta, double endSta)`
  - `region.GetTargets()` $\rightarrow$ Gán `TargetIds` (`Surface`, `Offset`, `Elevation`) $\rightarrow$ `region.SetTargets(targets)`
  - `corridor.CorridorSurfaces.Add(string surfaceName)` $\rightarrow$ `cs.AddLinkCode(string code, bool isTop)`
  - `corridor.Rebuild()`

## 6. Cọc Trắc Ngang, Cắt Mặt Cắt & Dàn Trang Trắc Ngang (`SampleLineGroup`, `Section`, `SectionViewGroup`)
- **Thao tác thay thế làm tay**: Tạo nhóm cọc `SampleLineGroup`, phát sinh cọc tự động theo lý trình + điểm đặc biệt, mở rộng bề rộng lấy mẫu trái/phải (`SwathWidth`) bao trọn chân taluy, tích chọn `Sample More Sources` (`EG`, `Corridor`, `Top`, `Datum`), xuất hàng loạt mặt cắt ngang `SectionViewGroup` và cập nhật băng trắc ngang (`SectionBands`).
- **API C# Chuẩn (`SampleLineGroup`, `SampleLine`, `SectionSource`, `SectionViewGroup`)**:
  - `SampleLineGroup.Create(string name, ObjectId alignmentId)`
  - `SampleLine.Create(string name, ObjectId sampleLineGroupId, double station)`
  - `slg.GetSectionSources()` $\rightarrow$ `source.IsSampled = true`
  - `slg.SectionViewGroups.Add(Point3d insertPt)`

## 7. Tính Khối Lượng Đào Đắp, Bóc Hữu Cơ, Áo Đường & Điều Phối Đất (`QTO` & `MaterialList`)
- **API C# Chuẩn (`QTOMaterialList`, `QuantityTakeoffCriteria`)**:

## 8. Mạng Lưới Thoát Nước Mưa / Nước Thải (`PipeNetwork`, `Pipe`, `Structure`)
- **Thao tác thay thế làm tay**: Chọn `PartsList`, đặt hàng loạt Hố ga (`Structure`) dọc theo tim tuyến/mép đường theo bước lý trình, nối các đoạn Cống dọc/Cống ngang (`Pipe`), tự động cập nhật bề mặt tham chiếu `ReferenceSurfaceId = Top/EG`, chỉnh cao độ đáy cống (`StartInvert`/`EndInvert`) theo độ dốc thiết kế và chiếu lên Trắc dọc (`ProfileViewPart`).
- **API C# Chuẩn (`Network`, `Pipe`, `Structure` trong `Autodesk.Civil.DatabaseServices`)**:
  - `Network.Create(CivilDocument doc, ref string networkName)`
  - `network.AddStructure(ObjectId partFamilyId, ObjectId partSizeId, Point3d location, double rotation, ref ObjectId newStructureId, bool applyRules)`
  - `network.AddPipe(ObjectId partFamilyId, ObjectId partSizeId, LineSegment3d line, ref ObjectId newPipeId, bool applyRules)`
  - `pipe.ConnectToStructure(ConnectorPositionType.Start, structureStartId, true)`
  - `pipe.AddToProfileView(ObjectId profileViewId)` & `structure.AddToProfileView(ObjectId profileViewId)`

## 9. San Nền, Nút Giao & Mặt Bằng Công Trình (`FeatureLine` & `GradingGroup`)
- **Thao tác thay thế làm tay**: Đổi Polyline thành `FeatureLine`, gán cao độ từ bề mặt hoặc theo độ dốc, phóng taluy san nền (`Grading to Surface` / `Grading to Elevation`).
- **API C# Chuẩn (`FeatureLine`, `GradingGroup`)**:
  - `FeatureLine.Create(string name, ObjectId polylineId, ObjectId siteId)`
  - `featureLine.AssignElevationsFromSurface(ObjectId surfaceId, bool insertIntermediateGradeBreakPoints)`

## 10. Tự Động Quản Lý Style, Nhãn & Xuất Hồ Sơ In Ấn (`Styles`, `Labels` & `Batch Plot`)
- **Thao tác thay thế làm tay**: Đồng bộ `LabelStyle`, `ProfileViewStyle`, `SectionViewStyle`, dọn dẹp Style rác (`RichPruneStyles.cs`, `RichCleanTemplate.cs`), chuyển đổi Font `3 - 2D - 2`, và in PDF hàng loạt qua `accoreconsole.exe`.


## Battle-Tested Headless AccoreConsole Lessons (Civil 3D 2025 .NET 8.0)

1. **Legacy `SampleLineGroup` Protection (`ErrorStatus = 53 / FilerError`)**:
   - Never toggle `src.IsSampled = false` on a legacy `SampleLineGroup` that has partially deleted/orphaned `Section` bindings in an existing `.dwg` — doing so causes `ErrorStatus=53` (`FilerError`) when reopening the drawing.
   - Instead, read `(Name, Station)` from the legacy `SampleLineGroup` with `OpenMode.ForRead` (leaving plan stake labels untouched), create a fresh `SampleLineGroup.Create(cleanGroupName, alignmentId)`, and create perpendicular `SampleLine.Create(prefix + st.Name, cleanSlgId, pts)` (prefix required because `SampleLine` names are unique across the parent `Alignment`).
2. **SAC `.pkt` `Side` Double-Setting Trap**:
   - `Subassembly.Side` uses `Left = 0, Right = 1`, whereas internal SAC parameter `sub.ParamsLong["Side"].Value` uses `Right = 0, Left = 1`. Always set both explicitly!
3. **`CalculatedPoint` World Z vs Relative Z**:
   - `cp.StationOffsetElevationToBaseline.Z` is elevation *relative to the Baseline profile* (`Z_world - Z_FG`), NOT world elevation! Always read `cp.XYZ.Z` for true elevation.
4. **Headless QTO `CutArea` / `FillArea` Dual Calculation**:
5. **Cross-Section Scale `1:200` & Pre-Enabling `IsSampled` Before `SampleLine.Create`**:
   - Always check `db.Cannoscale` before creating `SectionViewGroup`! Plan/Profile drawings often have `1:1000` (`1:1`) or `1:10000` (`1:10`), which blows up `SectionView` Band Tables by 5x–50x (`555m` wide!). For metric `1:200` cross sections (`1m` drawing unit, `1mm` paper unit), set `db.Cannoscale = new AnnotationScale { Name = "1:200", PaperUnits = 1.0, DrawingUnits = 0.2 }` (which auto-sets `UnitZoneSettings.DrawingScale = 0.2`, `CurrentHorizontalScale = 200`).
   - Always set `src.IsSampled = true` on `SampleLineGroup.GetSectionSources()` in a committed transaction **BEFORE** calling `SampleLine.Create(name, slgId, pts)`! Otherwise `TinSurface` (`EG`) sections stay at `SectionPoints.Count == 0` in headless `accoreconsole.exe`.
   - Set `svStyle.GridStyle.GridPaddingBottom = 0.0` and explicitly set `sv.IsElevationRangeAutomatic = false` (`ElevationMin = Math.Floor((minZ - 0.8)*2)/2`, setting `ElevationMax` before `ElevationMin` whenever `targetMin > sv.ElevationMax`) + `svg.UpdateLayout()` so cross-sections sit snugly `0.8m–1.3m` right above the Band Table!

6. **TCVN Cross-Section Band & Design-Only Slope Presentation (`SectionDataBandStyle`, `CodeSetStyle`, `SectionDataBandLabelGroup`)**:
   - **Eliminating Default Stalks & Natural Ground Slopes**: Set an empty `SectionLabelSetStyle` (`Count == 0`) on `SettingsSectionView.Styles.SectionLabelSetId.Value` and on every `SectionDisplayOption.LabelSetId` in `SectionDisplayOptionCollection`, AND explicitly erase `GetSectionMinorOffsetLabelGroupIds()`, `GetSectionOffsetLabelGroupIds()`, `GetSectionGradeBreakLabelGroupIds()`, `GetSectionSegmentLabelGroupIds()`, and `GetSectionCorridorPointLabelGroupIds()` on each `SectionView`.
   - **Hiding Auxiliary `CorridorSurface` Lines Without Breaking Band Binding**: Assign a `SectionStyle` with `Segments.Visible = false` and `Points.Visible = false` (`SectionDisplayStyleSectionType`) to `CORR_Top` (keep `SectionDisplayOption.Draw = true` so `SectionViewBandItem.Section1Id = topSecId` continues evaluating design elevations & distances!) and set `Draw = false` on `CORR_Datum`. Add `AddCorridorExtentsBoundary` **after** the initial `Corridor.Rebuild()` plus `TinSurface.BuildOptions.MaximumTriangleLength = 18.0` to prevent curve-webbing outside `Daylight`.
   - **Design-Only Slope Labels Without Double-Stacking (`CodeSetStyle.SubentityStyleType`)**: `CodeSetStyle` has a stateful tab selector (`MarkerType`, `LinkType`, `ShapeType`). Clear `LabelStyleId = ObjectId.Null` across all 3 tabs first (preventing duplicate labels when a PKT link carries multiple codes like `[Top, Pave, MatDuong]` or `[Daylight, Daylight_Cut, TaluyDao]`), then assign proportional `GeneralLinkLabelStyles` (`Height = 0.00095` m paper = `0.19m` at `1:200`) strictly to dedicated codes (`MatDuong`, `TaluyDao`, `TaluyDap`).
   - **Pre-Committing Band `LabelStyle` Edits & Refreshing `SectionDataBandLabelGroup`**: Commit all `SectionDataBandStyle` (`TitleTextLabelStyleId`, `GradeBreaksLabelStyleId`, `IncrementalDistanceLabelStyleId`) edits in a dedicated transaction **before** calling `SectionViewGroups.Add(...)`, and after `sv.Bands.SetBottomBandItems(...)` call `lg.ResetAllSubCommonLabelProperties()` on `SectionDataBandLabelGroup.GetAvailableLabelGroupIds(svId)`. Never call `GetComponents(DirectionArrow / ReferenceText / TextForEach)` on Band `LabelStyle`s (causes unmanaged C++ `0xC0000005`), and never read `AxisStyle.TitleStyle` without precaution.

7. **Simplified TCVN Cross-Section Presentation (Zero White Columns/Grids, Clipped Drop-Lines & Lightweight Geometry)**:
   - **Zero White Axes & Background Grids (`SectionViewDisplayStyleType`)**: Iterate the explicit safe `SectionViewDisplayStyleType` values (`0..24, 31..40`, avoiding `41` `GridAtSampleLineStations` and `43` `GridAtPGP` which belong to `ProfileView`) and set `Visible = false` on ALL plans except `GraphTitle` (`ACI 2` Yellow: `Tim <Line>\PCỌC: <[Sample Line Name(CP)]>\PKm: ...`) and `LeftAxisAnnotationMajor` (`ACI 2` Yellow `MSS: <ElevMin>` centered above the left Band Header Box via `LeftAxis.MajorTickStyle.Interval = 500.0`, `Size = 0.0005` `>= 0.01mm`, `OffsetX = -boxW/2`, `OffsetY = 0.0018`). Set `ShowTickAndLabel = false` on `RightAxis`, `TopAxis`, `BottomAxis`, `CenterAxis`.
   - **Clipped Vertical Drop-Lines (`PercentLength = 1.0`)**: Create `SectionGradeBreakLabelGroup.Create(svId, secId, styleId)` on `egSecId` (`ACI 8` Grey, `Weeding = 4.00m`) and `topSecId` (`ACI 2` Yellow, `Weeding = 0.35m`) with `((LabelGroup)grp).DefaultDimensionAnchorOption = DimensionAnchorOptionType.ViewBottom` and `DefaultDimensionAnchorValue = 0.0`. Inside `LabelStyleLineComponent`, set `StartAnchorPoint = AnchorPointType.GradeBreakExtension`, `EndAnchorPoint = AnchorPointType.GradeBreak`, `UseEndPointAnchor = true`, `LengthType = LabelStyleLengthType.PercentLength`, and **`PercentLength.Value = 1.0`** (`1.0` = `100%` in Civil 3D `.NET` API — never `100.0`!).
   - **Zero White Band Borders/Ticks & Collinear Centerline Numbers**: Set `Border` and `TitleBox` (`AcDbFace` rectangles) to `ACI 3` (Green) across all 4 rows, hide `TicksAt*` on Elevation Rows 1 & 3 (plus hide any embedded `LabelStyleComponentType.Line` inside `GradeBreaksLabelStyleId` and set `tc.General.AnchorLocation.Value = AnchorPointType.BandMiddle`), and color full-height `TicksAtGradeBreaks` / `TicksAtCenterline` `ACI 2` (Yellow) on Row 2 and `ACI 3` (Green) on Row 4.
   - **Eliminating Duplicate `MaterialSection` Hatches (`-95%` Entity Count)**: Because `CorridorSection` (`CodeSetStyle` `'KCAD'`) already renders crisp structural pavement shapes, assign `"No Display"` (`ShapeStyle` with `Border.Visible = false` and `AreaFill.Visible = false`) to `QTOMaterial.ShapeStyleId` on `Cut`, `Fill`, and `Structure` materials — preserving 100% of QTO volume math while cutting each `SectionView` from `~6,000` entities down to `~250` crisp entities.

8. **Cloning Native Reference `SectionViewStyle` / `BandSet` / `CodeSetStyle` & TCVN Shoulder Earthfill Geometry (`TRACNGANG_recover` Standard)**:
   - **Direct Template Style Cloning (`StyleBase.ExportTo`)**: Use `StyleBase.ExportTo(exportIds, destDb, StyleConflictResolverType.Override)` from an isolated `SideDatabase` (`ReadDwgFile(..., FileOpenMode.OpenForReadAndAllShare)` on a temp copy). Always explicitly include child `SectionDataBandStyle`s, `MarkerStyle`s (`"CO"` + `IdMapping` `WblockCloneObjects` for block `"CO"`), `SectionStyle`s, `ShapeStyle`s, `SectionLabelSetStyle`s (`"Giong TK"`, `"Giong TN"`), `GradeBreakLabelStyle`s, `DASHED2` linetype, and key `C-ROAD-*` layer colors/lineweights, plus `TextStyleTableRecord("arial").XScale = 0.85`.
   - **`AeccDbMgd.dll` Property Swap Bug**: `SectionDataBandStyle.GradeBreaksLabelStyleId` and `.SampleLineVerticesLabelStyleId` are swapped in Civil 3D's .NET wrapper (`LabelsAtGradeBreaks = True` actually renders `.SampleLineVerticesLabelStyleId`). Cloning via `StyleBase.ExportTo` preserves the internal C++ pointers intact without touching the buggy wrapper.
   - **Case-Sensitive Single-Pass `CodeSetStyle` (`"MCN_TT"`)**: Civil 3D `CodeSetStyle` Link codes are **case-sensitive** (`"Ledat" != "LeDat"`). Clear `item.LabelStyleId = ObjectId.Null` on ALL pre-existing Link items (`Pave`, `Top`, `Ledat`, `Daylight_Cut`, `Daylight_Fill`) before assigning `"Độ dốc"` (`%` + arrow) ONLY to `["MatDuong", "LeGiaCo", "LeDat"]` and `"HL-Dốc Taluy đường"` (`1:m`) ONLY to `["Taluy"]`, preventing stacked duplicate slope labels.
   - **TCVN Vertical Shoulder Roadbed Box (`LEGIACO` + `DAODAPTALUY` Pattern)**: Never close the outer roadbed with a steep diagonal slash across `Vai đường` (`+124%`). Instead, extend bottom subbase `CPTN_LGC` (`h = 0.40m`) under `Vai đường` (`X = ±4.50 -> ±5.00m`), drop a **vertical outer wall** at `X = ±5.00m`, enclose the earth shoulder pocket above subbase as `Shape_DAPDMR` / `DapLeDat`, and shoot Cut `SlopeToSurface` (`1:1`) directly from outer ditch bottom `P7` (removing fixed `P8` outer ditch top so shallow cuts never miss daylight).
   - **3-Surface `Dao_Nen` + `Dao_Khuon` Split & Shrink-Wrap Rule**: Split QTO Cut into `Dao_Nen` (`Below EG & Above CORR_Top`, `ShapeStyle = "Đào nền"` `AR-SAND ACI=64`) + `Dao_Khuon` (`Below EG & Below CORR_Top & Above CORR_Datum`, `ShapeStyle = "_No Shading"`). Total `AreaResult.CutArea` equals exact total excavation above `Datum`, while `"Đào nền"` stipple hatch never muddies pavement hatches! Also **never** call `TinSurface.Rebuild()` after `CorridorSurface.Boundaries.AddCorridorExtentsBoundary(...)` + `corr.Rebuild()`, or Civil 3D wipes the shrink-wrap boundary.
