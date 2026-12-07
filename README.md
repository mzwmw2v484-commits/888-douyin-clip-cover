# 888 抖音自动剪辑封面

为直播连麦、歌手弹唱和人物口播制作封面。可以从视频取帧，也可以直接使用指定截图。随包案例记录了作品的歌名订正、风格选择和定稿理由，方便下次按作品找回上一版。

## 安装与使用

将仓库中的 `clip-cover` 文件夹复制到个人 Codex 技能目录 `~/.codex/skills/`。本地渲染需要 Python 3 与 Pillow（建议在虚拟环境中运行 `python3 -m pip install "Pillow>=10"`）。从视频取帧还需 FFmpeg，已有截图可直接制作。

在 Codex 中附上视频或截图，输入「用 $clip-cover 给这条弹唱切片做暖场手写封面」。可以指定真实唱段、歌名、参考图或横竖比例。

- 暖场手写、橙蓝演出海报和春山水墨预设输出 1080 × 1440 的 JPG。
- 连麦和歌词图文版支持 3:4、9:16、16:9。
- [使用说明](clip-cover/SKILL.md) · [封面风格手册](clip-cover/references/封面风格.md) · [历史剪辑案例](clip-cover/references/历史剪辑案例.md)

## 许可

项目代码与原创说明采用 [MIT 许可证](LICENSE)。随附字库使用 [SIL Open Font License 1.1](clip-cover/assets/OFL-Ma-Shan-Zheng.txt)。案例视频帧、参考图及其中的人物和第三方作品仅作案例展示，其权利归各自权利人。制作新封面时请使用自己的素材或已获授权的素材。
