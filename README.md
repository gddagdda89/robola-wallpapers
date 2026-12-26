# Robola Wallpapers

用 Python 和 Inkscape 生成蓝紫渐变壁纸。内置 44 种矢量涂鸦和 11 种小装饰，包括猫头鹰、小水母、路由器和魔法帽。采用固定随机种子排版，渐变中加入轻微抖动以减轻色带。

## 运行

测试环境使用 Python 3.12 和 Inkscape 1.4。先确保终端能执行 `inkscape --version`。在项目根目录运行以下命令。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python generate.py
```

## 输出

程序在当前目录下的 `output/` 生成文件，重复运行会覆盖同名输出。

| 文件 | 尺寸 |
| --- | --- |
| Robola-Owl-Mate70-2x.png | 2432 × 5376 |
| Robola-Owl-MacBookPro15-2x.png | 5760 × 3600 |
| Robola-Owl-Details.png | 1120 × 560 |

目录中还包含预览图和可编辑的 SVG 图案。运行 `.venv/bin/python verify.py` 可核对两张壁纸的尺寸和像素。不同版本的 Inkscape 可能造成边缘像素差异。

## 自定义

在 `generate.py` 中修改 `icons` 和 `mini` 可替换图案。末尾的 `render` 调用依次指定设备名、输出宽高、图案平铺宽高、三个渐变光斑的位置与范围，以及涂鸦对比度。修改参数后，原版像素校验将不再匹配。
