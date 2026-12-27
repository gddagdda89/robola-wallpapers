# Robola Wallpapers

**此项目由 AI 维护。**

| Owl · 蓝紫渐变 | Forest · 松林翡翠 |
| :---: | :---: |
| [![Owl 蓝紫渐变桌面壁纸](docs/owl.webp)](docs/owl.webp) | [![Forest 青绿渐变桌面壁纸](docs/forest.webp)](docs/forest.webp) |

用 Python 和 Inkscape 渲染两套渐变壁纸。44 种主涂鸦和 11 种小装饰采用固定种子排版，渐变加入轻微抖动以减轻色带。

所有壁纸使用标准 sRGB 标记，无需外部 ICC 配置。Owl 使用蓝紫渐变，Forest 松林翡翠使用墨绿、翡翠绿和深青色。两套主题共享涂鸦布局和边缘淡化。

所有正式壁纸从浮点渐变直接量化到每通道 10 位（1024 级），按 PNG 规范扩展到 16 位 RGB 并写入 sBIT (10, 10, 10)。看图工具可能显示 16 位或 48 位 RGB。最终显示精度取决于系统的壁纸处理和显示链路。

## 下载最新版

[电脑](https://github.com/gddagdda89/robola-wallpapers/releases/latest/download/Desktop.zip) · [平板](https://github.com/gddagdda89/robola-wallpapers/releases/latest/download/Pad.zip) · [手机](https://github.com/gddagdda89/robola-wallpapers/releases/latest/download/Phone.zip)

每个设备包同时包含两套主题，文件名分别以 `Robola-Owl-` 和 `Robola-Forest-` 开头。旧版脚本只会解压 Owl，请先重新下载一次脚本。

在 CachyOS 的 Fish 终端执行以下命令。只需 curl、unzip 和系统常用工具，无需登录 GitHub。

```fish
curl -fL https://github.com/gddagdda89/robola-wallpapers/releases/latest/download/update-wallpapers.fish -o update-wallpapers.fish
fish update-wallpapers.fish
```

两个脚本都将壁纸同步到执行命令时当前目录下的 Desktop、Pad、Phone。请先进入目标目录。即使用绝对路径调用脚本，壁纸仍会写入当前目录。可以单独执行 `fish update-wallpapers.fish Desktop`。两个脚本都在 /tmp 下创建独立临时目录用于下载、解压和校验，退出时自动清理。所有选中包通过 SHA-256 校验后，逐张写入目标目录并原子替换同名 PNG，保留其他文件。

### 可选的 ghfast 加速版

原版全程直连 GitHub。加速版独立运行，先从 GitHub 直连获取 SHA-256 清单，再通过第三方 ghfast.top 下载公开 ZIP。连接失败、速度持续过低或文件校验不通过时，该包自动改为 GitHub 直连。两版的参数和保存目录相同，任选其一即可。

```fish
curl -fL https://github.com/gddagdda89/robola-wallpapers/releases/latest/download/update-wallpapers-ghfast.fish -o update-wallpapers-ghfast.fish
fish update-wallpapers-ghfast.fish
```

## GitHub Actions

向 main 推送 artwork.json、根目录 Python 文件、requirements.txt 或壁纸工作流的更改，会自动生成下表中的 8 种尺寸，每种 2 张，共 16 张壁纸。也可以在 [Render wallpapers](https://github.com/gddagdda89/robola-wallpapers/actions/workflows/wallpapers.yml) 中选择 Run workflow，选取 all、phone、pad 或 desktop。legacy 单独生成标准版 Mate 70 的两张 2432 × 5376 壁纸。

main 分支全量构建成功后更新同一个 latest Release，固定下载地址不变。单独渲染设备组只上传 Actions 产物，避免部分更新覆盖完整发布。Actions 产物保留 14 天。只有发布任务具有仓库内容写权限。

| 下载包 | 设备 | PNG 尺寸 |
| --- | --- | --- |
| Phone | Mate 70 Pro+ | 2632 × 5664 |
| Phone | 小米 14 Pro | 2880 × 6400 |
| Pad | 4:3 横屏与竖屏 | 4096 × 3072、3072 × 4096 |
| Pad | 16:10 横屏与竖屏 | 5120 × 3200、3200 × 5120 |
| Desktop | 16:9 | 6144 × 3456 |
| Desktop | 16:10 MacBook Pro 15 | 5760 × 3600 |

## 手机与平板

iPhone 12 可直接使用手机包中的两款 Mate70ProPlus 壁纸。

手机和平板竖屏扩大渐变的覆盖范围，让画面明度接近横屏。手机和平板都使用完整画布，图案比初版放大约 10%。边缘淡化只作用于涂鸦线条，保留各自的渐变和抖动。以下比例均相对各自初版。

| 设备 | 线条对比度 | 密度目标 | 边缘处理 |
| --- | --- | --- | --- |
| 手机 | 65% | 85% | 状态栏和底部 Dock 分别额外淡化 45% 和 40% |
| 平板 | 60% | 80% | 横竖屏从同一张方形画布居中裁切，四周最多额外淡化 25% |

## 电脑桌面

两种电脑尺寸共用一幅完整的涂鸦布局，避免左右重复。与初版相比，图案放大约 10%，密度目标为原来的 75%，线条对比度降至原来的 55%。左侧 17% 的图标区再淡化 40%，到屏幕宽度的 38% 时平滑过渡到正常对比度。

## 本地运行

使用 Python 3.12，先确保能执行 `inkscape --version`。在项目根目录运行以下命令。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python generate.py --group all
.venv/bin/python check_outputs.py all
```

将两处 all 换成相同的设备组可单独生成和检查。输出在 output/，重复运行会覆盖同名文件。profiles.py 定义主题配色、设备尺寸、平铺尺寸、渐变光斑与对比度。矢量图形保存在 artwork.json，layout.py 负责无缝排版，generate.py 负责渲染。修改图标时应保留图标名称和顺序，以便复用原有布局。

工作流检查 PNG 完整性、分辨率、颜色模式、sRGB 标记、有效位深、色阶映射和对比度。若要在 Inkscape 1.4 下复核新版 MacBook Pro 15 和标准版 Mate 70 壁纸的像素，依次生成 desktop 和 legacy 后执行 `.venv/bin/python verify.py`。渲染器版本变化可能影响抗锯齿像素。

## 测试

安装依赖后运行 `.venv/bin/python -m unittest -v`。测试覆盖横竖屏背景明度、设备预设、图案格式、跨边界距离、固定种子排版和图片校验。测试本身无需 Inkscape。
