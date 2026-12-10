# HKerizer 改動頁面

本檔是 `SKILL.md` 的一部分，只在用家點選建立改動頁面或要求附改動頁面時讀取；建立及說明頁面的時機見 `SKILL.md`「輸出」。

## 選項原則

頁面是定稿全文，只為實際改動設下拉選單，提示註明簡短原因即可（無須查條文編號），選項不可加入原文沒有的內容：
- **改寫：** 兩至三個合乎文意的寫法，首項是定稿用字，末項「保留原文：…」；同一個詞按文意給不同選項（「優化課程」可選完善、改良、更新；「優化系統」可選改良、提升、改善）。
- **誇張但有意思的句子：** 首項是改寫，另設「刪去」和「保留原文」。
- **刪去**（完全沒有資訊時）：首項是「刪去」（預設顯示紅色刪除線），次項「保留原文」。
- 頂部三個按鈕切換檢視：「標示改動」（預設）、「定稿」、「原文」，切換不影響用家所選；「複製定稿」按用家所選複製。

## 快速做法（有終端機與 Python 3 時優先使用）

不要手寫 HTML、CSS 或 JavaScript。直接執行同一 skill 資料夾的 `scripts/make_page.py`（常見位置：`~/.gemini/skills/hkerizer/scripts/make_page.py`、`~/.agents/skills/hkerizer/scripts/make_page.py` 或 `~/.claude/skills/hkerizer/scripts/make_page.py`），透過標準輸入傳入極簡標記，直接產出完整 HTML 檔案：

- 段落之間空一行；段內換行（如演講辭稱謂行）保留單行換行。
- 每處改動寫成 `[[原文 => 選項1|選項2|選項3 :: 簡短原因]]`；腳本會自動加上「保留原文」並處理所有 HTML 轉義。
- 誇張句子加刪去選項：`[[原文 => 平實改寫|DEL :: 用語誇張]]`。
- 建議刪去：`[[原文 => DEL :: 空泛套話]]`。
- 若原文含有 `[[` 或 `]]`，改用 `--json` 參數傳入 `{"paragraphs":[["普通文字",{"orig":"原文","options":["選項1","DEL"],"note":"簡短原因"}]]}`。

範例指令（輸出至平台可預覽的 HTML 檔案路徑，例如 Artifact 目錄）：

```bash
python3 ~/.gemini/skills/hkerizer/scripts/make_page.py -o hkerizer-changes.html <<'EOF'
[[聯會依灣而建，業緣相近，情誼相親。 => 聯會在港灣成立，會員業務相近，情誼深厚。|DEL :: 用語誇張、堆砌]]雙方亦將持續[[優化 => 完善|改良|更新 :: 意思含糊]]課程內容。
EOF
```

產出 `.html` 檔後，按平台方式顯示互動預覽（例如在 AGY 中輸出至 Artifact 目錄並以 `<agent-embed>` 或 Artifact 呈現），並在回覆首句提示用家按開頁面逐項選擇。

## 網頁版後備模板（沒有終端機或找不到腳本時）

直接套用以下精簡模板輸出（無須反覆檢查或重寫正文）：

```html
<style>
.chg{position:relative;border-radius:4px;background:#d8f0dc}
.chg select{position:absolute;inset:0;width:100%;opacity:0;cursor:pointer;font:inherit}
.chg.del{background:none;color:#b42318;text-decoration:line-through}
.chg.kept{background:#f3e8c8}
.chg:focus-within{outline:2px solid #1a73e8}
#draft:not(.mark) .chg{background:none;color:inherit;text-decoration:none;outline:0}
#draft.clean .chg.del,#draft:not(.mark) select{display:none}
[aria-pressed=true]{font-weight:bold}
.key{font-style:italic;color:#666;border-bottom:1px solid #ccc;padding-bottom:8px}
#draft.mark .chg:hover::after,#draft.mark .chg:focus-within::after{content:attr(data-note);position:absolute;left:0;top:calc(100% + 2px);z-index:2;width:max-content;max-width:260px;background:#222;color:#fff;font-size:13px;padding:4px 8px;border-radius:4px;pointer-events:none;text-decoration:none}
</style>
<button data-v="mark" aria-pressed="true">標示改動</button><button data-v="clean">定稿</button><button data-v="orig">原文</button> <button id="copy">複製定稿</button>
<p class="key">綠底：已改寫，按一下可選擇其他寫法。紅色刪除線：建議刪去，按一下可保留。黃底：保留原文。把滑鼠移到改動處或點按，可查看依據。</p>
<div id="draft" class="mark">
<p><span class="chg" data-note="用語誇張、堆砌，改寫得平實"><select data-orig="聯會依灣而建，業緣相近，情誼相親。"><option>聯會在港灣成立，會員業務相近，情誼深厚。</option><option value="">刪去</option><option value="聯會依灣而建，業緣相近，情誼相親。">保留原文</option></select></span>雙方亦將持續<span class="chg" data-note="「優化」意思含糊，建議改寫"><select data-orig="優化"><option>完善</option><option>改良</option><option>更新</option><option value="優化">保留原文：優化</option></select></span>課程內容。</p>
</div>
<script>
const d=document.getElementById('draft'),s=[...d.querySelectorAll('select')],b=[...document.querySelectorAll('[data-v]')];
const r=x=>{const o=d.className==='orig',v=o?x.dataset.orig:x.value,c=x.parentNode;c.firstChild.textContent=v||x.dataset.orig;c.classList.toggle('del',!o&&v==='');c.classList.toggle('kept',!o&&v===x.dataset.orig)};
s.forEach(x=>{x.before(document.createElement('span'));x.onchange=()=>r(x);r(x)});
b.forEach(y=>y.onclick=()=>{d.className=y.dataset.v;s.forEach(r);b.forEach(z=>z.setAttribute('aria-pressed',z===y))});
document.getElementById('copy').onclick=()=>{const c=d.cloneNode(true);c.querySelectorAll('.chg').forEach((x,i)=>x.replaceWith(s[i].value));navigator.clipboard.writeText(c.innerText.trim())};
</script>
```
