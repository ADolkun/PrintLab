# 材料与装槽

`printlab materials` 读取独立 Bambuddy 的库存与设备槽位。设备报告百分比、账面估算和实称分别标注。每次打印核对材料英文名称、系列、颜色、喷嘴及 AMS/外挂路线。

## 打印设置库

按用途（`standard` / `strong` / `small-tall` / `detail` / `draft`）和材料（`inland-pla`、`inland-pla-plus` 及其 `-small` 变体）选择配置。使用说明见 `settings-guide.md`，规格见 `profile-library.json`。生成的配置在 `Runtime/profiles/library/`，Bambu Studio 更新后运行 `Runtime/tools/build_profile_library.py` 重建。
