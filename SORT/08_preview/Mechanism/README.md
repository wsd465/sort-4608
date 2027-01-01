# AX2 双规格分拣工作站

先看 AX2_Side_12fps.mp4。侧视图按半速播放两段完整夹放过程，保留原始全局帧号。侧栏依次显示钳口净距、工具中心高度、负载中心高度和全行程。坐标以工作站底座为基准，长度单位为毫米。视频采用 Workbench 工程视图，正片采用 Cycles。

| 工件 | 输送至抓取位 | 夹紧 | 释放 | 首次触底 | 落稳中心坐标 / mm |
|---|---:|---:|---:|---:|---|
| L，270 mm，0.74 kg | 264 | 370 | 553 | 554 | 255，-315，201 |
| S，170 mm，0.39 kg | 639 | 694 | 815 | 816 | 634，66，201 |

视频由 337–580 和 654–840 两段拼接，共 431 帧，12 fps。输入为两种预设宽度的工件，动作时间线按尺寸安排两种夹距和落盘位置。光闸用于表现测径工序，未接入外部传感器。工作站为电驱干式设备，无液体域。

## 调整动作

打开 01_project/S04.blend，选中 AX2 | articulated rig，在姿态模式中选择 Z。J1 和 J2 分别控制 415、390 mm 连杆，WRIST 抵消末端偏航，FINGER.L 和 FINGER.R 沿 X 轴对称移动。零件按刚性骨骼父子关系装配。TCP | load centre 是夹具坐标基准，工件中心在夹紧后受 Pickup | TCP latch 位置约束，松开时由 Bullet 接管。两次抓取分别从第 370、694 帧开始，到 552、814 帧结束。

复测在临时副本中进行。先释放刚体烘焙，在 Z 骨骼的位置曲线上将 384–537 帧间的 55 个键按梯形包络升高，431–497 帧增量为 32 mm。重新烘焙后跳到第 445 帧，对照 A_445.png 和 B_445.png。工具中心和大件中心同时由 472 mm 升至 504 mm，释放后抽查位置偏差为零。C_445.png 是重新打开原工程，仅改橙色共享材质基色后的结果。

## 重算与复核

七个镜头各自内嵌 1–960 帧刚体点缓存。03_cache/solver.json 记录引擎参数和缓存归属，S01_rigid.csv 至 S07_rigid.csv 记录各镜头的逐帧实测数据。Blender 4.5.3 LTS 在本机重开时显示 cache is outdated!，同时 is_baked 为真，内存中有 960 帧。已将副本移到另一目录，跨镜读取全部 960 帧，并在 S04 比对倒序跳读和解除烘焙后重新计算的 17 个取样帧。最大坐标偏差为 0 m。触底瞬间测得最大接触深度约 0.105 mm，随后回稳，工件未穿过承载面。

将 Blender 4.5.3 LTS 加入 PATH，在本目录的 checks 子目录执行下列命令。请在可写副本中运行。复测结果写到 local_results，原来的镜头文件保持不变。控制器和材质测试使用 NVIDIA OptiX。measurements.txt 摘录了运行时的原始控制台输出。

```text
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P audit.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P control_test.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P material.py
```

可选脚本 rebuild_cell.py 使用 Blender 从几何和关键帧生成工作站，写入全新的 generated 目录。side.py 后接 -- 337 840 可生成两段侧视图。annotate.py 使用 Pillow 13.0.0 和 PATH 中的 FFmpeg 将侧视图和 CSV 数据合成工程预览。侧栏使用 Pillow 内置 Aileron Regular 字形，字体元数据署名 Sora Sagano，版权字段为 No Rights Reserved.。字体文件未随包分发。运行 python font_metadata.py 可从本机同版本 Pillow 读取该字库元数据。
