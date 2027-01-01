# AX2 · 机械臂分拣

40 秒 · 960 帧 · 1920 × 1080 · 24 fps · Blender 4.5.3 LTS

[5 秒试片](SORT/08_preview/Trial/SORT_05s.mp4) · [分镜表](SORT/shotlist.csv) · [验收表](SORT/Acceptance.csv) · [验证记录](validation.txt) · [文件清单](downloads.csv) · [发布附件](https://github.com/wsd465/sort-4608/releases/tag/v1.0)

![各镜首中尾](SORT/08_preview/SORT_Contact.jpg)

夹持 370 帧，大件释放 553 帧，小件释放 815 帧，归位 960 帧。 打开 [Guide.md](SORT/Guide.md) 可查复渲帧号和仿真源工程。成片、工程、音效、缓存及图序在本仓库 Release 中。GitHub 自动生成的源码压缩包只含 Git 工作树。

## 先取成片和工程

下载当前 commit 的源码包并解压，在含 restore.py 的目录运行。下面第一条仅需 Python 3.11 以上版本，取回约 78.3 MB。播放 Recovered/SORT/07_output/SORT_Master.mp4，源镜头在 Recovered/SORT/01_project。

    python -B restore.py --download --project-only

## 完整恢复与离线核验

若需打开 VSE 图序，继续执行以下命令。完整压缩数据约 4.95 GB，共 778 卷。下载与还原合计请预留 18 GB。已取回文件会核对摘要并复用。文件可直接匿名取回，无需 GitHub 账号或提取码。

    python -m pip install numpy imagecodecs
    python -B restore.py --download
    blender -b --factory-startup --offline-mode -Y --python-exit-code 1 -P inspect_scene.py -- Recovered/SORT

测试环境 Windows 10 x64、Python 3.12.16、NumPy 2.3.5、imagecodecs 2026.11.11。下载地址、文件名和 SHA-256 见 downloads.csv。脚本按清单保存为本地标准名称，自动拼接工程分片。JPEG XL 无损图序还原为每镜 RGB 16 位 PNG，按 pixels.csv 检查每帧原始像素。PNG 封装字节可能随压缩级别改变。复验在同一台机器不同盘符完成，未测试第二台实体机器。

[权利说明](SORT/Rights.md) · [素材清单](SORT/BOM.csv) · [交付文件附件](SORT/FileIndex.csv) · [后期命令及输出](SORT/05_edit/Verification.txt)
