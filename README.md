# ChineseClassicalTexts

中文古籍 EPUB 电子书仓库，收录以[维基文库](https://zh.wikisource.org)为底本整理的古典文献，并针对竖排（`writing-mode: vertical-rl`）阅读做了排版处理。

## 书目

| 书名 | 撰著 | 内容 | 来源与授权 |
| --- | --- | --- | --- |
| [春秋左傳正義](books/春秋左傳正義) | 〔周〕左丘明 传，〔晋〕杜预 注，〔唐〕孔颖达 疏 | 春秋经传集解及正义，含《春秋正义序》《春秋经传集解后序》；目录按「鲁公—年份」两级整理 | 维基文库；CC BY-SA 3.0 或 GFDL |
| [脂硯齋重評石頭記](books/脂硯齋重評石頭記) | 曹雪芹 著，脂砚斋 批 | 前八十回（含戚蓼生序、凡例），另附今续第八十一至一百二十回，每回末附「续笔小记」说明取材 | 前八十回据维基文库（CC BY-SA 3.0 或 GFDL）；续文为今续 |

每本书提供两种形态：解包后的 EPUB 源文件目录，以及打包好的 `.epub` 文件。

## 目录结构

```text
books/
  common/main.css          # 九书共用样式
  春秋左傳正義/            # 解包后的 EPUB（OPS/、META-INF/、mimetype）
  春秋左傳正義.epub
  脂硯齋重評石頭記/
  脂硯齋重評石頭記.epub
covers/                    # 封面设计源文件（SVG 及预览页）
AGENTS.md                  # 项目约定
CC-BY-SA-3.0.txt           # 许可证全文
GFDL-1.3.txt
```

## 编辑约定

- 修改排版或文字时，直接编辑 `books/<书名>/OPS/` 下的解包文件，并同步更新 `content.opf`、`nav.xhtml`、`toc.ncx` 等内部引用；除非明确要求，不重新打包 `.epub`。
- 全书采用竖排右起，样式集中在 `books/common/main.css`；各书的 `OPS/main.css` 是指向它的相对符号链接。
- 打包 EPUB 时需将符号链接解引用为普通 CSS 文件；Windows 检出需开启开发者模式或具备符号链接权限。
- 部分浏览器直接打开源目录时不跟随符号链接，预览请使用打包后的 EPUB。
- Windows 检出后若 `OPS/main.css` 目标无法开启，运行 `python books/common/link_windows.py` 重建为 `..\..\common\main.css`；POSIX 可直接使用仓库中的 `/` 分隔目标。
- `.gitattributes` 将 `*.epub` 声明为 Git LFS 对象。
- 提交信息与文档使用中文。

## 贡献者

- 群莺乱飞 排版整理
- 既之 题签

## 授权

各书文本来自维基文库，按 [CC BY-SA 3.0](CC-BY-SA-3.0.txt) 或 [GFDL 1.3](GFDL-1.3.txt) 授权，可任选其一。转载、分发时请保留出处与署名；各书贡献者名单见书内「关于」页。
