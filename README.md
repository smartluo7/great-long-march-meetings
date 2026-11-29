# 伟大的长征 · 会议全录

在线访问：**https://smartluo7.github.io/great-long-march-meetings/**

《伟大的长征》（2026，60 集）中 24 场“开会的戏”的整理：会议档案、台词纪要、逐场明细、剧照与史实对照。

- 全文版：`index.html`（单文件，52 张剧照内嵌；[在线打开](https://smartluo7.github.io/great-long-march-meetings/)）
- 纯文字台词版：`transcript.html`（[在线打开](https://smartluo7.github.io/great-long-march-meetings/transcript.html)）
- 中文文件名版本：`伟大的长征·会议全录.html`、`伟大的长征·台词明细.html`

## 内容

- 五幕、24 场会议，从 1934 年瑞金二苏大到 1937 年西安事变后的政治局会议。
- 每场包含：正式会议名、时间、地点、在场、议题、会议决定。
- 台词双视图：“台词纪要”用于速查，“逐场明细”按会议进程展开，共 350 条明细（含 86 条场面、14 条可核对短引文），附剧情上下文、会后与史料对照。
- 52 张剧照，点击可放大；支持桌面侧栏导航与手机抽屉目录。
- 封面与封底各有两个下载入口：下载全文 HTML、下载纯文字台词 HTML。
- 附录：50 个节点的时间线、其他会场、人物表、资料来源与整理方法。

## 本地使用

直接双击 `index.html` 即可离线阅读。两个 HTML 都是单文件，剧照与台词数据已内嵌，不需要联网。

## 从源码构建

需要 Python 3，无第三方依赖。

```bash
cd source
python3 build.py
```

构建会生成：

- `../伟大的长征·会议全录.html`
- `../伟大的长征·台词明细.html`
- `../index.html`
- `../transcript.html`

源码结构：

```text
source/
  build.py              # 单文件构建脚本
  content_meta.py       # 剧集信息、时间线、人物表、来源
  content_ch_a.py       # 第 1—6 场
  content_ch_b.py       # 第 7—12 场
  content_ch_c.py       # 第 13—18 场
  content_ch_d.py       # 第 19—24 场
  content_appendix.py   # 其他会场
  assets/style.css      # 全文版样式
  assets/app.js         # 导航、Tab、灯箱、下载
  assets/transcript.css # 纯文字版样式
  img/                  # 海报与剧照
```

## 台词口径

剧集台本未公开。文中带引号并标“剧”的，是分集剧情或剧照字幕中出现的剧集原话；标“纪要”的，是按剧情整理的发言要点；标“史料”的，引自党史文献。逐字台词请以剧集为准。

## 主要来源

- 百度百科 · 伟大的长征（电视剧）
- 电视猫 · 伟大的长征分集剧情与演员表
- 搜视网 · 伟大的长征
- 百度百科 · 长征
- 豆瓣 · 伟大的长征
- 央视网 · 相关报道

## 版权

代码与整理文字可自由用于学习、研究与交流。剧照版权归中央广播电视总台及剧方所有，本仓库仅作个人学习、研究与评论之用；如权利人认为不妥，请联系删除。
