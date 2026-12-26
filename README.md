# Robola Wallpapers

**此项目由 AI 维护。**

用 Python 和 Inkscape 渲染蓝紫渐变壁纸。44 种主涂鸦和 11 种小装饰采用固定种子排版，渐变加入轻微抖动以减轻色带。

## GitHub Actions

向 main 推送 artwork.json、根目录 Python 文件、requirements.txt 或壁纸工作流的更改，会自动生成下表中的八张壁纸。也可以在 [Render wallpapers](https://github.com/gddagdda89/robola-wallpapers/actions/workflows/wallpapers.yml) 中选择 Run workflow，选取 all、phone、pad 或 desktop。legacy 单独生成标准版 Mate 70 的 2432 × 5376 壁纸。

进入运行详情，在 Artifacts 下载 Phone、Pad 或 Desktop 压缩包。每次保留 14 天，过期后可以手动重新运行。工作流只读取仓库，图片不提交到 Git 历史。

| 下载包 | 设备 | PNG 尺寸 |
| --- | --- | --- |
| Phone | Mate 70 Pro+ | 2632 × 5664 |
| Phone | 小米 14 Pro | 2880 × 6400 |
| Pad | 4:3 横屏与竖屏 | 4096 × 3072、3072 × 4096 |
| Pad | 16:10 横屏与竖屏 | 5120 × 3200、3200 × 5120 |
| Desktop | 16:9 | 6144 × 3456 |
| Desktop | 16:10 MacBook Pro 15 | 5760 × 3600 |

## 电脑桌面

两种电脑尺寸共用一幅完整的涂鸦布局，避免左右重复。与初版相比，图案放大约 10%，密度目标为原来的 75%，线条对比度降至原来的 55%。左侧 17% 的图标区再淡化 40%，到屏幕宽度的 38% 时平滑过渡到正常对比度。背景渐变和移动端布局保持不变。

## 本地运行

使用 Python 3.12，先确保能执行 `inkscape --version`。在项目根目录运行以下命令。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python generate.py --group all
.venv/bin/python check_outputs.py all
```

将两处 all 换成相同的设备组可单独生成和检查。输出在 output/，重复运行会覆盖同名文件。profiles.py 定义设备尺寸、平铺尺寸、渐变光斑与对比度。矢量图形保存在 artwork.json，layout.py 负责无缝排版，generate.py 负责渲染。修改图标时应保留图标名称和顺序，以便复用原有布局。

工作流检查 PNG 完整性、分辨率、颜色模式和对比度。若要在 Inkscape 1.4 下复核新版 MacBook Pro 15 和标准版 Mate 70 壁纸的像素，依次生成 desktop 和 legacy 后执行 `.venv/bin/python verify.py`。渲染器版本变化可能影响抗锯齿像素。

## 测试

安装依赖后运行 `.venv/bin/python -m unittest -v`。测试覆盖设备预设、图案格式、跨边界距离、固定种子排版和图片校验。测试本身无需 Inkscape。
