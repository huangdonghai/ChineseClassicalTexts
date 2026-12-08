# 中文古籍整理精排

中文古籍 EPUB 电子书仓库，收录以[维基文库](https://zh.wikisource.org)为底本整理的古典文献，并针对竖排（`writing-mode: vertical-rl`）阅读做了排版处理。

## 书目

| 书名 | 撰著 | 内容 | 来源与授权 |
| --- | --- | --- | --- |
| [春秋左傳正義](books/春秋左傳正義) | 〔周〕左丘明 传，〔晋〕杜预 注，〔唐〕孔颖达 疏 | 春秋经传集解及正义，含《春秋正义序》《春秋经传集解后序》；目录按「鲁公—年份」两级整理 | 维基文库；CC BY-SA 3.0 或 GFDL |
| [史記](books/史記) | 〔汉〕司马迁 撰，〔南朝宋〕裴骃 集解，〔唐〕司马贞 索隐，〔唐〕张守节 正义 | 一百三十卷三家注；十表保留原表结构，整表竖排 | 维基文库；CC BY-SA 3.0 或 GFDL |
| [漢書](books/漢書) | 〔汉〕班固 撰，〔唐〕颜师古 注 | 一百篇全颜注，含本纪、表、志、列传 | 维基文库；CC BY-SA 3.0 或 GFDL |
| [後漢書](books/後漢書) | 〔南朝宋〕范晔 撰，〔晋〕司马彪 续志，〔南朝梁〕刘昭 注补，〔唐〕李贤 注 | 一百三十篇全注；含律历等表 | 维基文库；CC BY-SA 3.0 或 GFDL |
| [三國志](books/三國志) | 〔晋〕陈寿 撰，〔南朝宋〕裴松之 注 | 六十七篇，魏书三十、蜀书十五、吴书二十，另附附录；裴注随文标注 | 维基文库；CC BY-SA 3.0 或 GFDL |
| [資治通鑒](books/資治通鑒) | 〔宋〕司马光 撰，〔元〕胡三省 音注 | 二百九十四卷，按卷、纪编次；卷首作者栏使用本书专用覆盖样式 | 维基文库；CC BY-SA 3.0 或 GFDL |
| [續資治通鑑](books/續資治通鑑) | 清 毕沅 撰 | 二百二十卷，记宋、辽、金、元四朝；考异随文标注 | 维基文库；CC BY-SA 3.0 或 GFDL |
| [明通鑑](books/明通鑑) | 清 夏燮 撰 | 一百卷，含前编四卷、正编九十卷、附编六卷；卷三十八至一百为底本简体原文 | 维基文库；CC BY-SA 3.0 或 GFDL |
| [脂硯齋重評石頭記](books/脂硯齋重評石頭記) | 曹雪芹 著，脂砚斋 批 | 前八十回（含戚蓼生序、凡例），另附今续第八十一至一百二十回，每回末附「续笔小记」说明取材 | 前八十回据维基文库（CC BY-SA 3.0 或 GFDL）；续文为今续 |

每本书提供两种形态：解包后的 EPUB 源文件目录，以及打包好的 `.epub` 文件。

## 目录结构

```text
books/
  common/
    main.css                 # 九书共用样式与 :root 变量
    link_windows.py          # Windows 符号链接重建脚本
  春秋左傳正義/              # 解包后的 EPUB（OPS/、META-INF/、mimetype）
  春秋左傳正義.epub
  史記/
  史記.epub
  漢書/
  漢書.epub
  後漢書/
  後漢書.epub
  三國志/
  三國志.epub
  資治通鑒/
    OPS/local.css            # 本书专用覆盖样式
  資治通鑒.epub
  續資治通鑑/
  續資治通鑑.epub
  明通鑑/
  明通鑑.epub
  脂硯齋重評石頭記/
  脂硯齋重評石頭記.epub
covers/                      # 封面设计源文件（SVG 及预览页）
fonts/                       # 字体及授权文件
AGENTS.md                    # 项目约定
CC-BY-SA-3.0.txt             # 许可证全文
GFDL-1.3.txt
```

## 样式与注文

- 九书共用 [books/common/main.css](books/common/main.css)，颜色、字体、字重、字号、行高、缩进、间距、表格、下划线、徽章等参数集中在 `:root`；样式直接使用 `var()`，不兼容不支持 CSS 变量的旧浏览器。
- 配色方案与色值说明见 [books/common/colors.md](books/common/colors.md)，预览图见 [colors.jpg](books/common/colors.jpg)。
- 各书的 `OPS/main.css` 是指向 `books/common/main.css` 的相对符号链接；本书差异放在该书的 `OPS/local.css`，例如资治通鉴的卷首作者栏、春秋左传正义的徽章色。
- 注文层次：
  - `epub-note-1`：注、集解、单注本。
  - `epub-note-2`：音义、索隐、考异。
  - `epub-note-3`：疏、正义。
  - `epub-note-interline`：行间注；`epub-note-margin`：边注。
  - `epub-commentary`：评、臣光曰、朱批；`epub-variant`：异文、旧作异文。
- 行内／行间／边注的排版由 `-hutu-note-placement` 区分；`@supports (-hutu-note-placement: inline)` 是 Hutu 能力检测。
- 封面背景色按各书封面图底纹取色，写在各自的 `cover.xhtml` 内。

## 编辑约定

- 修改排版或文字时，直接编辑 `books/<书名>/OPS/` 下的解包文件，并同步更新 `content.opf`、`nav.xhtml`、`toc.ncx` 等内部引用；除非明确要求，不重新打包 `.epub`。
- 修改公共样式只改 `books/common/main.css`；本书差异改 `OPS/local.css`，并在 `content.opf` manifest 中登记。
- 打包 EPUB 时需将 `main.css` 符号链接解引用为普通 CSS 文件；Windows 检出需开启开发者模式或具备符号链接权限。
- 部分浏览器直接打开源目录时不跟随符号链接，预览请使用打包后的 EPUB。
- Windows 检出后若 `OPS/main.css` 目标无法开启，运行 `python books/common/link_windows.py` 重建为 `..\..\common\main.css`；POSIX 可直接使用仓库中的 `/` 分隔目标。
- `.gitattributes` 将 `*.epub`、封面与字体资源声明为 Git LFS 对象。
- 提交信息与文档使用中文。

## 贡献者

- 群莺乱飞 排版整理
- 既之 题签

## 授权

各书文本来自维基文库，按 [CC BY-SA 3.0](CC-BY-SA-3.0.txt) 或 [GFDL 1.3](GFDL-1.3.txt) 授权，可任选其一。转载、分发时请保留出处与署名；各书贡献者名单见书内「关于」页。
