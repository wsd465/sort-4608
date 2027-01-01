# AX2 · 双规格分拣工作站

订单 #4608。正片 40 秒，共 960 帧。按每秒 25 元计，若全部通过验收，合计 1000 元人民币。实际金额按客户确认的有效秒数计算，试片不另计费。

先看 07_output/SORT_Master.mp4。快速预览可播放 08_preview/SORT_720p.mp4，或打开 08_preview/SORT_Contact.jpg 对照各镜首、中、尾。第 337–456 帧截取为五秒动作试片。

## 复验路径

打开 01_project/S04.blend，跳到第 370 帧查看夹持，第 430 帧查看提起。S05 第 553 帧与 S06 第 815 帧切换为刚体自由运动。第 960 帧可见两个工件分别落盘。 按 F12 复渲。08_preview/Repeat 内每行左图为成片源帧，右图为另一路径重开后复渲，数值记录见 Repeat.csv。重复光追和降噪可能产生微小像素差异。测试机为 Windows 10 x64、RTX 3050 Laptop GPU，工程迁移在同一台电脑的另一盘完成，未在第二台实体电脑测试。

七个镜头内嵌相同的 1–960 帧 Bullet 缓存。03_cache/solver.json 列出质量、摩擦、阻尼等参数，每帧 32 子步、25 次迭代。干式分拣没有液体。重开后 Blender 可能显示 cache is outdated!，17 个采样帧与独立重烘结果的位置差均为零。刚体接触瞬间最大数值穿入约 0.105 mm，随后回稳。08_preview/Mechanism 内有侧面半速片、Z 轴输入增加 32 mm 的复算和材质对照。

## 打开与输出

使用 Blender 4.5.3 LTS。渲染引擎 Cycles，AgX，6 采样，OptiX 降噪，1920 × 1080，24 fps，RGB 16 位 PNG。没有 OptiX 的机器可在副本中切换 CPU 和 OpenImageDenoise。镜头工程独立，帧号全片连续。图序按镜头保存在 04_render，输出前缀见 shotlist.csv。原始渲染只调整 PNG 压缩级别，不改像素精度。

完整还原后打开 05_edit/SORT_Edit.blend，可编辑 VSE 剪辑和 48 kHz 立体声。母版用同一镜序与 WAV 经 FFmpeg 编码 H.264/AAC，未使用外部创意后期。05_edit/Verification.txt 记录运行命令、版本、帧数和音轨。08_preview/Validation/Blender.txt 记录工程检查。仅下载主工程时可查看相机、模型和动画，剪辑播放需要完整图序。

## 使用范围

请阅读 Rights.md、BOM.csv 和 FileIndex.csv。公开下载用于核验，验收和授权以双方约定为准。
